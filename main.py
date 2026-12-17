"""
订阅聚合器 - 主入口
支持: 单次运行 / 定时循环 / 守护进程模式
"""

import argparse
import sys
import time
import signal
from datetime import datetime, timezone

from config import FETCH_INTERVAL_HOURS, UPSTREAM_SOURCES
from fetcher import fetch_all
from tester import deduplicate, test_all_nodes
from generator import write_output
from quality import load_stats, decide_scan, update_stats, save_stats


running = True


def signal_handler(sig, frame):
    global running
    print("\n[SIGNAL] 收到停止信号，将在本轮结束后退出...")
    running = False


def run_once():
    """执行一次完整的聚合流程（任何阶段失败都尽量产出订阅文件）"""
    print(f"\n{'='*60}")
    print(f"  订阅聚合器 - {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"{'='*60}")

    # 0. 源质量分级调度：决定本轮扫描哪些源
    stats = load_stats()
    scan_set, intervals = decide_scan(stats)
    if scan_set is None:
        print(f"[TIER] 第 {stats.get('run_count', 0) + 1} 轮（暖机期/未分级）：全量扫描 {len(UPSTREAM_SOURCES)} 个源")
    else:
        print(f"[TIER] 第 {stats.get('run_count', 0) + 1} 轮（分级调度）：本轮扫描 {len(scan_set)}/{len(UPSTREAM_SOURCES)} 个源")

    # 1. 抓取上游
    nodes = fetch_all(scan_filter=scan_set)
    if not nodes:
        print("[ERROR] 未抓取到任何节点")
        save_stats(stats)
        return False

    # 2. 去重
    nodes = deduplicate(nodes)

    # 3. 测速（失败则降级：按来源可信度赋中性可用值，仍生成文件）
    try:
        nodes = test_all_nodes(nodes)
    except Exception as e:
        print(f"[WARN] 测速阶段异常: {e}，降级为不测速模式")
        # 仅用前 200 个节点作为兜底，避免空输出
        for n in nodes[:200]:
            n.alive = True
            n.latency = 100
            n.survival_rate = 0.5

    # 4. 生成输出（务必执行）
    try:
        write_output(nodes)
    except Exception as e:
        print(f"[ERROR] 生成输出失败: {e}")
        save_stats(stats)
        return False

    # 5. 更新源质量统计（每 10 轮自动重新分级）
    run_entry = {}
    for n in nodes:
        src = n.source or "unknown"
        e = run_entry.setdefault(src, {"fetched": 0, "alive": 0})
        e["fetched"] += 1
        if n.alive and n.latency > 0:
            e["alive"] += 1
    tiers = update_stats(stats, run_entry)
    save_stats(stats)
    if tiers:
        always = sum(1 for iv in tiers.values() if iv == 1)
        print(f"[TIER] 已完成第 {stats['run_count']} 轮重新分级：{always} 个高质量源每轮扫描，"
              f"其余按降权间隔轮询")

    # 统计
    alive = sum(1 for n in nodes if n.alive and n.latency > 0)
    protocols = {}
    for n in nodes:
        if n.alive and n.latency > 0:
            protocols[n.protocol] = protocols.get(n.protocol, 0) + 1

    print(f"\n可用协议分布:")
    for p, c in sorted(protocols.items(), key=lambda x: -x[1]):
        print(f"  {p}: {c}")

    return True


def run_loop(interval_hours: float):
    """定时循环模式"""
    global running
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print(f"[DAEMON] 启动循环模式，间隔 {interval_hours} 小时")
    while running:
        success = run_once()
        if not success:
            print("[WARN] 本轮失败，30秒后重试")
            time.sleep(30)
            continue

        next_time = time.time() + interval_hours * 3600
        print(f"\n[NEXT] 下次运行: {datetime.fromtimestamp(next_time, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
        print(f"  等待 {interval_hours} 小时... (Ctrl+C 退出)")

        # 分段 sleep 以便响应中断
        elapsed = 0
        while elapsed < interval_hours * 3600 and running:
            time.sleep(min(60, interval_hours * 3600 - elapsed))
            elapsed += 60


def main():
    parser = argparse.ArgumentParser(description="订阅聚合器 - 抓取/去重/测速/生成")
    parser.add_argument("--loop", action="store_true", help="定时循环模式")
    parser.add_argument("--interval", type=float, default=FETCH_INTERVAL_HOURS, help="循环间隔(小时)")
    parser.add_argument("--skip-test", action="store_true", help="跳过测速（仅抓取和去重）")
    parser.add_argument("--fetch-only", action="store_true", help="仅执行一次抓取")
    args = parser.parse_args()

    if args.skip_test:
        import tester
        # 替换测速函数为空操作
        original_test = tester.test_all_nodes
        def no_test(nodes):
            for n in nodes:
                n.alive = True
                n.latency = 100
                n.survival_rate = 1.0
            return nodes
        tester.test_all_nodes = no_test

    if args.loop:
        run_loop(args.interval)
    else:
        success = run_once()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
