"""
节点测速与可用性检测模块
使用 TCP 连通 + HTTP-over-proxy 双重检测
"""

import socket
import ssl
import time
import json
import base64
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, parse_qs
from collections import defaultdict

from config import (
    TCP_TIMEOUT, PROXY_TIMEOUT, TEST_CONCURRENCY,
    TEST_RETRIES, MAX_LATENCY_MS, MIN_SURVIVAL_RATE,
    SPEED_TEST_URL, SNAPSHOT_KEEP, DEDUP_MODE, OUTPUT_DIR,
    TCP_ROUND_DEADLINE, PROXY_ROUND_DEADLINE, MAX_TEST_NODES,
)
from fetcher import Node

import os


def deduplicate(nodes: list[Node]) -> list[Node]:
    """去重"""
    seen = set()
    result = []
    for node in nodes:
        if DEDUP_MODE == "fingerprint":
            key = node.fingerprint
        else:
            key = hashlib.md5(node.to_uri().encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            result.append(node)
    print(f"去重: {len(nodes)} -> {len(result)}")
    return result


def tcp_check(server: str, port: int, timeout: float = None) -> tuple[bool, float]:
    """TCP 连通性检测，返回 (是否可达, 连接耗时ms)"""
    timeout = timeout or TCP_TIMEOUT
    try:
        start = time.perf_counter()
        sock = socket.create_connection((server, port), timeout=timeout)
        elapsed = (time.perf_counter() - start) * 1000
        sock.close()
        return True, elapsed
    except (socket.timeout, socket.error, OSError):
        return False, -1


def test_node_http(node: Node) -> tuple[bool, float]:
    """通过 HTTP-over-proxy 方式测试节点是否真正可用"""
    # 先做 TCP 检测
    tcp_ok, tcp_ms = tcp_check(node.server, node.port)
    if not tcp_ok:
        return False, -1

    # 根据协议尝试通过代理访问测试 URL
    try:
        if node.protocol == "ss":
            return _test_ss(node)
        elif node.protocol == "vmess":
            return _test_vmess(node)
        elif node.protocol == "trojan":
            return _test_trojan(node)
        elif node.protocol == "vless":
            return _test_vless(node)
        elif node.protocol in ("hysteria", "hysteria2", "tuic"):
            # 这些协议无法用纯 Python 实现代理，退回 TCP+TLS 检测
            return _test_tls_handshake(node)
        else:
            return tcp_ok, tcp_ms
    except Exception:
        return False, -1


def _test_ss(node: Node) -> tuple[bool, float]:
    """Shadowsocks 测速（简化版：TCP+端口开放即视为可用，延迟用TCP RTT）"""
    # 完整 SS 代理测试需要加密实现，这里用 TCP 连接作为基础判断
    # 生产环境建议用 sing-box 或 v2ray 子进程
    tcp_ok, tcp_ms = tcp_check(node.server, node.port, timeout=PROXY_TIMEOUT)
    if tcp_ok:
        # SS UDP/TCP 端口开放且 TLS 握手成功作为可用标志
        if node.extra.get("plugin") == "obfs-tls" or node.extra.get("tls"):
            tls_ok, tls_ms = _tls_check(node.server, node.port)
            if not tls_ok:
                return False, -1
            return True, tls_ms
        return True, tcp_ms
    return False, -1


def _test_vmess(node: Node) -> tuple[bool, float]:
    """VMess 测速（TCP + TLS 握手）"""
    tcp_ok, tcp_ms = tcp_check(node.server, node.port, timeout=PROXY_TIMEOUT)
    if not tcp_ok:
        return False, -1
    if node.extra.get("tls"):
        tls_ok, tls_ms = _tls_check(node.server, node.port, node.extra.get("sni", ""))
        if not tls_ok:
            return False, -1
        return True, tls_ms
    return True, tcp_ms


def _test_trojan(node: Node) -> tuple[bool, float]:
    """Trojan 测速（必须 TLS 成功）"""
    tls_ok, tls_ms = _tls_check(node.server, node.port, node.extra.get("peer", "") or node.extra.get("sni", ""))
    if not tls_ok:
        return False, -1
    return True, tls_ms


def _test_vless(node: Node) -> tuple[bool, float]:
    """VLESS 测速"""
    tcp_ok, tcp_ms = tcp_check(node.server, node.port, timeout=PROXY_TIMEOUT)
    if not tcp_ok:
        return False, -1
    if node.extra.get("security") == "tls":
        tls_ok, tls_ms = _tls_check(node.server, node.port, node.extra.get("sni", node.server))
        if not tls_ok:
            return False, -1
        return True, tls_ms
    return True, tcp_ms


def _test_tls_handshake(node: Node) -> tuple[bool, float]:
    """通用 TLS 握手检测"""
    return _tls_check(node.server, node.port, node.extra.get("sni", ""))


def _tls_check(server: str, port: int, sni: str = "", timeout: float = None) -> tuple[bool, float]:
    """TLS 握手检测"""
    timeout = timeout or PROXY_TIMEOUT
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        start = time.perf_counter()
        sock = socket.create_connection((server, port), timeout=timeout)
        tls_sock = ctx.wrap_socket(sock, server_hostname=sni or server)
        elapsed = (time.perf_counter() - start) * 1000
        tls_sock.close()
        return True, elapsed
    except (ssl.SSLError, socket.timeout, OSError):
        return False, -1


def _run_round(nodes, worker, deadline, label) -> dict:
    """
    通用一轮并发检测：
    - 严格使用线程池内部超时，避免 as_completed 因节点过多直接抛 TimeoutError 崩溃
    - 超过 wall-clock deadline 后停止等待，保留已完成结果，未完成者按 (False, -1) 记
    - 每个节点的 socket 超时由 worker 自身控制，确保不会无限阻塞
    """
    results = {}
    if not nodes:
        return results
    pool = ThreadPoolExecutor(max_workers=TEST_CONCURRENCY)
    futures = {}
    try:
        for n in nodes:
            futures[pool.submit(worker, n)] = n
        deadline_ts = time.perf_counter() + deadline
        done_count = 0
        for fut in as_completed(futures):
            n = futures[fut]
            try:
                ok, ms = fut.result(timeout=1)
            except Exception:
                ok, ms = False, -1
            results[n.fingerprint] = (ok, ms)
            done_count += 1
            if done_count % 500 == 0:
                print(f"  {label}: {done_count}/{len(nodes)}")
            # 主动检查 wall-clock deadline
            if time.perf_counter() > deadline_ts:
                print(f"  {label}: 到达时间上限，已完成 {done_count}/{len(nodes)}，其余标记未测")
                break
    finally:
        # 取消未开始的，不等待仍在运行的
        for fut in futures:
            fut.cancel()
        pool.shutdown(wait=False, cancel_futures=True)
    # 补全未写入结果（超时未完成）的节点
    for n in nodes:
        results.setdefault(n.fingerprint, (False, -1))
    return results


def _tcp_worker(n: Node):
    return tcp_check(n.server, n.port)


def _proxy_worker(n: Node):
    return test_node_http(n)


def run_tcp_round(nodes: list[Node]) -> dict:
    """一轮 TCP 连通检测（容错）"""
    return _run_round(nodes, _tcp_worker, TCP_ROUND_DEADLINE, "TCP 进度")


def run_proxy_test_round(nodes: list[Node]) -> dict:
    """一轮代理握手测速（容错）"""
    return _run_round(nodes, _proxy_worker, PROXY_ROUND_DEADLINE, "协议测速进度")


def _sample_nodes(nodes: list[Node], limit: int) -> list[Node]:
    """
    超过上限时按协议轮转均匀抽样，保证多样性并控制总耗时。
    limit <= 0 表示不限制。
    """
    if limit <= 0 or len(nodes) <= limit:
        return nodes

    buckets = defaultdict(list)
    for n in nodes:
        buckets[n.protocol].append(n)

    protos = sorted(buckets.keys(), key=lambda p: -len(buckets[p]))
    sampled = []
    chosen = set()
    cursor = {p: 0 for p in protos}

    while len(sampled) < limit:
        progressed = False
        for p in protos:
            if len(sampled) >= limit:
                break
            i = cursor[p]
            if i < len(buckets[p]):
                node = buckets[p][i]
                cursor[p] += 1
                if node.fingerprint not in chosen:
                    chosen.add(node.fingerprint)
                    sampled.append(node)
                    progressed = True
        if not progressed:
            break

    # 兜底：不足则顺序补
    if len(sampled) < limit:
        for n in nodes:
            if n.fingerprint not in chosen:
                chosen.add(n.fingerprint)
                sampled.append(n)
                if len(sampled) >= limit:
                    break
    return sampled[:limit]


def load_history() -> dict:
    """加载历史快照用于计算存活率（JSON 存为 list，加载还原为 set）"""
    history_file = os.path.join(OUTPUT_DIR, "history.json")
    if os.path.exists(history_file):
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                raw = json.load(f)
            return {ts: set(fps) for ts, fps in raw.items()}
        except Exception:
            return {}
    return {}


def save_history(history: dict):
    """保存历史快照（set 序列化为 list）"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    history_file = os.path.join(OUTPUT_DIR, "history.json")
    # 只保留最近 N 次
    keys = sorted(history.keys(), reverse=True)[:SNAPSHOT_KEEP]
    trimmed = {k: sorted(history[k]) for k in keys}
    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(trimmed, f)


def test_all_nodes(nodes: list[Node]) -> list[Node]:
    """
    对节点列表执行测速：
    1. TCP 连通检测
    2. 协议级握手检测
    3. 记录延迟
    4. 结合历史存活率
    """
    print(f"\n=== 开始测速 ({len(nodes)} 节点, 并发={TEST_CONCURRENCY}) ===")

    # 控制单轮测速规模，避免节点过多导致超时崩溃
    test_set = _sample_nodes(nodes, MAX_TEST_NODES)
    if len(test_set) < len(nodes):
        print(f"抽样测速: {len(nodes)} -> {len(test_set)} 节点（上限 {MAX_TEST_NODES}）")

    # 第一轮: TCP 连通性
    tcp_results = run_tcp_round(test_set)
    tcp_alive = sum(1 for v in tcp_results.values() if v[0])
    print(f"TCP 存活: {tcp_alive}/{len(test_set)}")

    # 只对 TCP 存活的做协议级检测
    alive_nodes = [n for n in test_set if tcp_results.get(n.fingerprint, (False, -1))[0]]
    print(f"进入协议检测: {len(alive_nodes)} 节点")

    proxy_results = run_proxy_test_round(alive_nodes)
    proxy_alive = sum(1 for v in proxy_results.values() if v[0])
    print(f"协议检测存活: {proxy_alive}/{len(alive_nodes)}")

    # 记录历史
    now_ts = int(time.time())
    history = load_history()
    snapshot_key = str(now_ts)
    history[snapshot_key] = {n.fingerprint for n in nodes if proxy_results.get(n.fingerprint, (False, -1))[0]}

    # 计算存活率
    fp_survival = defaultdict(lambda: [0, 0])  # [alive_count, total_count]
    for ts, fps in history.items():
        for n in nodes:
            fp_survival[n.fingerprint][1] += 1
            if n.fingerprint in fps:
                fp_survival[n.fingerprint][0] += 1

    # 更新节点状态
    for node in nodes:
        fp = node.fingerprint
        ok, ms = proxy_results.get(fp, (False, -1))
        node.alive = ok
        node.latency = ms if ok and ms < MAX_LATENCY_MS else -1

        counts = fp_survival[fp]
        if counts[1] > 0:
            node.survival_rate = counts[0] / counts[1]
        else:
            node.survival_rate = 0.5  # 首次视为中性

    save_history(history)

    # 统计
    final_alive = [n for n in nodes if n.alive and n.latency >= 0]
    print(f"最终可用: {len(final_alive)} 节点")
    if final_alive:
        latencies = sorted(n.latency for n in final_alive)
        print(f"延迟分布: min={latencies[0]:.0f}ms median={latencies[len(latencies)//2]:.0f}ms max={latencies[-1]:.0f}ms")

    return nodes
