"""
订阅生成模块 - 输出 Clash / V2Ray / sing-box 格式
支持按地区、协议分类
"""

import base64
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timezone

import yaml

from config import (
    OUTPUT_DIR, OUTPUT_CLASH, OUTPUT_V2RAY, OUTPUT_SINGBOX,
    SUBSCRIPTION_NAME, SORT_MODE, SPEED_TEST_URL,
)
from fetcher import Node

# 国家/地区识别
REGION_PATTERNS = [
    (r"(?:🇺🇸|US|美国|America|Los.?Angeles|NY|Chicago|Seattle|San.?Jose|Dallas|Phoenix|Atlanta|Miami|Silicon|Buffalo|Ashburn|Oregon|Oregon)", "🇺🇸 美国"),
    (r"(?:🇯🇵|JP|日本|Japan|Tokyo|Osaka|Tokyo)", "🇯🇵 日本"),
    (r"(?:🇸🇬|SG|新加坡|Singapore)", "🇸🇬 新加坡"),
    (r"(?:🇭🇰|HK|香港|Hong.?Kong)", "🇭🇰 香港"),
    (r"(?:🇹🇼|TW|台湾|Taiwan|台北)", "🇹🇼 台湾"),
    (r"(?:🇰🇷|KR|韩国|Korea|Seoul)", "🇰🇷 韩国"),
    (r"(?:🇬🇧|GB|UK|英国|London|England)", "🇬🇧 英国"),
    (r"(?:🇩🇪|DE|德国|Germany|Frankfurt)", "🇩🇪 德国"),
    (r"(?:🇫🇷|FR|法国|France|Paris)", "🇫🇷 法国"),
    (r"(?:🇨🇦|CA|加拿大|Canada|Toronto|Vancouver|Montreal)", "🇨🇦 加拿大"),
    (r"(?:🇦🇺|AU|澳大利亚|Australia|Sydney|Melbourne)", "🇦🇺 澳洲"),
    (r"(?:🇳🇱|NL|荷兰|Netherlands|Amsterdam)", "🇳🇱 荷兰"),
    (r"(?:🇷🇺|RU|俄罗斯|Russia|Moscow)", "🇷🇺 俄罗斯"),
    (r"(?:🇮🇳|IN|印度|India|Mumbai|Delhi)", "🇮🇳 印度"),
    (r"(?:🇧🇷|BR|巴西|Brazil|Sao.?Paulo)", "🇧🇷 巴西"),
    (r"(?:🇹🇷|TR|土耳其|Turkey|Istanbul)", "🇹🇷 土耳其"),
    (r"(?:🇪🇸|ES|西班牙|Spain|Madrid)", "🇪🇸 西班牙"),
    (r"(?:🇮🇹|IT|意大利|Italy|Rome|Milan)", "🇮🇹 意大利"),
    (r"(?:🇸🇪|SE|瑞典|Sweden|Stockholm)", "🇸🇪 瑞典"),
    (r"(?:🇨🇭|CH|瑞士|Switzerland|Zurich)", "🇨🇭 瑞士"),
    (r"(?:🇵🇱|PL|波兰|Poland|Warsaw)", "🇵🇱 波兰"),
    (r"(?:🇦🇪|AE|阿联酋|Dubai|UAE)", "🇦🇪 阿联酋"),
    (r"(?:🇹🇭|TH|泰国|Thailand|Bangkok)", "🇹🇭 泰国"),
    (r"(?:🇻🇳|VN|越南|Vietnam|Hanoi)", "🇻🇳 越南"),
    (r"(?:🇲🇾|MY|马来西亚|Malaysia|Kuala.?Lumpur)", "🇲🇾 马来"),
    (r"(?:🇵🇭|PH|菲律宾|Philippines|Manila)", "🇵🇭 菲律宾"),
    (r"(?:🇳🇴|NO|挪威|Norway|Oslo)", "🇳🇴 挪威"),
    (r"(?:🇩🇰|DK|丹麦|Denmark|Copenhagen)", "🇩🇰 丹麦"),
    (r"(?:🇫🇮|FI|芬兰|Finland|Helsinki)", "🇫🇮 芬兰"),
    (r"(?:🇦🇹|AT|奥地利|Austria|Vienna)", "🇦🇹 奥地利"),
    (r"(?:🇧🇪|BE|比利时|Belgium|Brussels)", "🇧🇪 比利时"),
    (r"(?:🇵🇹|PT|葡萄牙|Portugal|Lisbon)", "🇵🇹 葡萄牙"),
    (r"(?:🇬🇷|GR|希腊|Greece|Athens)", "🇬🇷 希腊"),
    (r"(?:🇷🇴|RO|罗马尼亚|Romania|Bucharest)", "🇷🇴 罗马尼亚"),
    (r"(?:🇺🇦|UA|乌克兰|Ukraine|Kyiv)", "🇺🇦 乌克兰"),
    (r"(?:🇮🇪|IE|爱尔兰|Ireland|Dublin)", "🇮🇪 爱尔兰"),
    (r"(?:🇳🇿|NZ|新西兰|New.?Zealand)", "🇳🇿 新西兰"),
    (r"(?:🇿🇦|ZA|南非|South.?Africa|Johannesburg)", "🇿🇦 南非"),
    (r"(?:🇲🇽|MX|墨西哥|Mexico)", "🇲🇽 墨西哥"),
    (r"(?:🇦🇷|AR|阿根廷|Argentina|Buenos.?Aires)", "🇦🇷 阿根廷"),
]

COUNTRY_EMOJI_MAP = {
    "🇺🇸": "US", "🇯🇵": "JP", "🇸🇬": "SG", "🇭🇰": "HK", "🇹🇼": "TW",
    "🇰🇷": "KR", "🇬🇧": "GB", "🇩🇪": "DE", "🇫🇷": "FR", "🇨🇦": "CA",
    "🇦🇺": "AU", "🇳🇱": "NL", "🇷🇺": "RU", "🇮🇳": "IN", "🇧🇷": "BR",
    "🇹🇷": "TR", "🇪🇸": "ES", "🇮🇹": "IT", "🇸🇪": "SE", "🇨🇭": "CH",
    "🇵🇱": "PL", "🇦🇪": "AE", "🇹🇭": "TH", "🇻🇳": "VN", "🇲🇾": "MY",
    "🇵🇭": "PH", "🇳🇴": "NO", "🇩🇰": "DK", "🇫🇮": "FI", "🇦🇹": "AT",
    "🇧🇪": "BE", "🇵🇹": "PT", "🇬🇷": "GR", "🇷🇴": "RO", "🇺🇦": "UA",
    "🇮🇪": "IE", "🇳🇿": "NZ", "🇿🇦": "ZA", "🇲🇽": "MX", "🇦🇷": "AR",
}


def detect_region(node: Node) -> str:
    """从节点名识别地区"""
    name = node.name or ""
    for pattern, region in REGION_PATTERNS:
        if re.search(pattern, name, re.IGNORECASE):
            return region
    return "🏳️ 其他"


def sort_nodes(nodes: list[Node]) -> list[Node]:
    """按配置模式排序"""
    if SORT_MODE == "latency":
        return sorted(nodes, key=lambda n: n.latency if n.latency > 0 else 99999)
    elif SORT_MODE == "availability":
        return sorted(nodes, key=lambda n: -n.survival_rate)
    else:  # combined
        return sorted(
            nodes,
            key=lambda n: (
                -n.survival_rate,
                n.latency if n.latency > 0 else 99999,
            )
        )


def node_to_clash_proxy(node: Node) -> dict:
    """节点转 Clash proxy 格式"""
    base = {"name": node.name or node.fingerprint, "server": node.server, "port": node.port, "type": node.protocol}

    if node.protocol == "vmess":
        base.update({
            "uuid": node.extra.get("uuid", ""),
            "alterId": node.extra.get("alterId", 0),
            "cipher": node.extra.get("cipher", "auto"),
            "network": node.extra.get("network", "tcp"),
            "tls": bool(node.extra.get("tls")),
            "servername": node.extra.get("sni", ""),
        })
        if base["network"] == "ws":
            base["ws-path"] = node.extra.get("path", "/")
            if node.extra.get("host"):
                base["ws-headers"] = {"Host": node.extra["host"]}
    elif node.protocol == "vless":
        base.update({
            "uuid": node.extra.get("uuid", ""),
            "network": node.extra.get("type", "tcp"),
            "tls": node.extra.get("security", "") == "tls",
            "servername": node.extra.get("sni", ""),
            "flow": node.extra.get("flow", ""),
            "client-fingerprint": node.extra.get("fp", ""),
            "udp": True,
        })
        if base["tls"]:
            base["reality-opts"] = {}
            if node.extra.get("pbk"):
                base["reality-opts"]["public-key"] = node.extra["pbk"]
            if node.extra.get("sid"):
                base["reality-opts"]["short-id"] = node.extra["sid"]
        if base["network"] == "ws":
            base["ws-path"] = node.extra.get("path", "/")
            if node.extra.get("host"):
                base["ws-headers"] = {"Host": node.extra["host"]}
        if base["network"] == "grpc":
            base["grpc-service-name"] = node.extra.get("serviceName", "")
    elif node.protocol == "trojan":
        base.update({
            "password": node.extra.get("password", ""),
            "sni": node.extra.get("peer", "") or node.extra.get("sni", ""),
            "skip-cert-verify": True,
            "network": node.extra.get("type", "tcp"),
        })
        if base["network"] == "ws":
            base["ws-path"] = node.extra.get("path", "/")
            if node.extra.get("host"):
                base["ws-opts"] = {"headers": {"Host": node.extra["host"]}}
    elif node.protocol == "ss":
        base.update({
            "cipher": node.extra.get("method", "aes-256-cfb"),
            "password": node.extra.get("password", ""),
        })
        if node.extra.get("plugin"):
            plugin_parts = node.extra["plugin"].split(";")
            base["plugin"] = plugin_parts[0]
            if len(plugin_parts) > 1:
                base["plugin-opts"] = dict(p.split("=", 1) for p in plugin_parts[1:] if "=" in p)
    elif node.protocol == "hysteria2":
        base["type"] = "hysteria2"
        base.update({
            "password": node.extra.get("password", ""),
            "sni": node.extra.get("sni", ""),
            "skip-cert-verify": True,
        })
        if node.extra.get("obfs"):
            base["obfs"] = node.extra["obfs"]
            base["obfs-password"] = node.extra.get("obfs-password", "")
    elif node.protocol == "tuic":
        base.update({
            "uuid": node.extra.get("uuid", ""),
            "password": node.extra.get("password", ""),
        })

    # 清理空值
    return {k: v for k, v in base.items() if v != "" and v is not None}


def generate_clash(nodes: list[Node]) -> str:
    """生成 Clash YAML 订阅"""
    alive_nodes = [n for n in nodes if n.alive and n.latency > 0]
    alive_nodes = sort_nodes(alive_nodes)

    # 按地区分组
    regions = defaultdict(list)
    for node in alive_nodes:
        region = detect_region(node)
        regions[region].append(node)

    # 构建 proxies
    proxies = []
    for node in alive_nodes:
        proxies.append(node_to_clash_proxy(node))

    # 构建 proxy-groups
    proxy_groups = []

    # 总选择组
    all_names = [n.name or n.fingerprint for n in alive_nodes]
    proxy_groups.append({
        "name": "🚀 节点选择",
        "type": "select",
        "proxies": ["⚡ 自动最快"] + [f"🌍 {r.strip()}" for r in sorted(regions.keys())] + ["♻️ 手动选择", "DIRECT"],
    })

    # 自动测速组
    proxy_groups.append({
        "name": "⚡ 自动最快",
        "type": "url-test",
        "url": SPEED_TEST_URL,
        "interval": 300,
        "tolerance": 50,
        "proxies": all_names if len(all_names) <= 200 else all_names[:200],
    })

    # 各地区组
    for region in sorted(regions.keys()):
        region_nodes = regions[region]
        names = [n.name or n.fingerprint for n in region_nodes]
        if len(names) >= 2:
            proxy_groups.append({
                "name": f"🌍 {region.strip()}",
                "type": "url-test",
                "url": SPEED_TEST_URL,
                "interval": 300,
                "tolerance": 50,
                "proxies": names,
            })

    # 手动选择组
    proxy_groups.append({
        "name": "♻️ 手动选择",
        "type": "select",
        "proxies": all_names,
    })

    # 直连
    proxies.append({"name": "DIRECT", "type": "direct", "server": "", "port": 0})

    config = {
        "proxies": proxies,
        "proxy-groups": proxy_groups,
        "rules": [
            "GEOIP,LAN,DIRECT,no-resolve",
            "GEOIP,CN,DIRECT",
            "MATCH,🚀 节点选择",
        ],
    }

    return yaml.dump(config, allow_unicode=True, default_flow_style=False, sort_keys=False)


def generate_v2ray(nodes: list[Node]) -> str:
    """生成 V2Ray base64 订阅"""
    alive_nodes = [n for n in nodes if n.alive and n.latency > 0]
    alive_nodes = sort_nodes(alive_nodes)

    lines = []
    for node in alive_nodes:
        uri = node.to_uri()
        if uri:
            lines.append(uri)

    content = "\n".join(lines)
    return base64.b64encode(content.encode()).decode()


def generate_singbox(nodes: list[Node]) -> str:
    """生成 sing-box JSON 订阅"""
    alive_nodes = [n for n in nodes if n.alive and n.latency > 0]
    alive_nodes = sort_nodes(alive_nodes)

    outbounds = [{"type": "direct", "tag": "direct"}]
    selectors = []

    for node in alive_nodes:
        ob = _node_to_singbox_outbound(node)
        if ob:
            outbounds.append(ob)
            selectors.append(ob["tag"])

    # 添加 auto 组
    if selectors:
        outbounds.insert(0, {
            "type": "urltest",
            "tag": "auto",
            "outbounds": selectors[:200],
            "url": SPEED_TEST_URL,
            "interval": "5m",
            "tolerance": 50,
        })

    config = {
        "log": {"level": "info", "timestamp": True},
        "inbounds": [
            {"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1", "listen_port": 2080, "sniff": True}
        ],
        "outbounds": outbounds,
        "route": {
            "rules": [
                {"protocol": "dns", "outbound": "dns-out"},
                {"geoip": ["private"], "outbound": "direct"},
                {"geoip": ["cn"], "outbound": "direct"},
            ],
            "final": "auto",
            "geoip": {"path": ""},
        },
        "dns": {
            "servers": [
                {"tag": "google", "address": "https://dns.google/dns-query", "address_resolver": "local"},
                {"tag": "local", "address": "https://223.5.5.5/dns-query", "detour": "direct"},
            ],
            "rules": [{"outbound": "any", "server": "local"}],
            "strategy": "prefer_ipv4",
            "final": "google",
        },
    }

    return json.dumps(config, indent=2, ensure_ascii=False)


def _node_to_singbox_outbound(node: Node) -> dict | None:
    """节点转 sing-box outbound"""
    tag = node.name or node.fingerprint
    # 清理 tag 中的特殊字符
    tag = re.sub(r"[^\w\s\u4e00-\u9fff\-.\u1f1e0-\u1f1ff]", "", tag).strip()

    if node.protocol == "vmess":
        ob = {
            "type": "vmess",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "uuid": node.extra.get("uuid", ""),
            "security": node.extra.get("cipher", "auto"),
            "alter_id": node.extra.get("alterId", 0),
        }
        if node.extra.get("tls"):
            ob["tls"] = {"enabled": True, "insecure": True, "server_name": node.extra.get("sni", "")}
        if node.extra.get("network") == "ws":
            ob["transport"] = {"type": "ws", "path": node.extra.get("path", "/")}
            if node.extra.get("host"):
                ob["transport"]["headers"] = {"Host": node.extra["host"]}
        return ob
    elif node.protocol == "vless":
        ob = {
            "type": "vless",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "uuid": node.extra.get("uuid", ""),
            "packet_encoding": node.extra.get("packet-encoding", "xudp"),
        }
        security = node.extra.get("security", "")
        if security == "tls":
            ob["tls"] = {"enabled": True, "insecure": True, "server_name": node.extra.get("sni", "")}
            if node.extra.get("pbk"):
                ob["tls"]["reality"] = {
                    "public_key": node.extra["pbk"],
                    "short_id": node.extra.get("sid", ""),
                }
        if node.extra.get("flow"):
            ob["flow"] = node.extra["flow"]
        net_type = node.extra.get("type", "tcp")
        if net_type == "ws":
            ob["transport"] = {"type": "ws", "path": node.extra.get("path", "/")}
            if node.extra.get("host"):
                ob["transport"]["headers"] = {"Host": node.extra["host"]}
        elif net_type == "grpc":
            ob["transport"] = {"type": "grpc", "service_name": node.extra.get("serviceName", "")}
        elif net_type == "xhttp" or net_type == "h2":
            ob["transport"] = {"type": "xhttp", "path": node.extra.get("path", "/"), "mode": node.extra.get("mode", "auto")}
        return ob
    elif node.protocol == "trojan":
        ob = {
            "type": "trojan",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "password": node.extra.get("password", ""),
            "tls": {"enabled": True, "insecure": True, "server_name": node.extra.get("peer", "") or node.extra.get("sni", "")},
        }
        return ob
    elif node.protocol == "ss":
        return {
            "type": "shadowsocks",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "method": node.extra.get("method", "aes-256-cfb"),
            "password": node.extra.get("password", ""),
        }
    elif node.protocol == "hysteria2":
        ob = {
            "type": "hysteria2",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "password": node.extra.get("password", ""),
            "tls": {"enabled": True, "insecure": True, "server_name": node.extra.get("sni", "")},
        }
        return ob
    elif node.protocol == "tuic":
        return {
            "type": "tuic",
            "tag": tag,
            "server": node.server,
            "server_port": node.port,
            "uuid": node.extra.get("uuid", ""),
            "password": node.extra.get("password", ""),
        }
    return None


def write_output(nodes: list[Node]):
    """输出所有格式"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()

    clash = generate_clash(nodes)
    with open(os.path.join(OUTPUT_DIR, OUTPUT_CLASH), "w", encoding="utf-8") as f:
        f.write(f"# {SUBSCRIPTION_NAME} - 更新于 {timestamp}\n")
        f.write(clash)

    v2ray = generate_v2ray(nodes)
    with open(os.path.join(OUTPUT_DIR, OUTPUT_V2RAY), "w") as f:
        f.write(v2ray)

    singbox = generate_singbox(nodes)
    with open(os.path.join(OUTPUT_DIR, OUTPUT_SINGBOX), "w", encoding="utf-8") as f:
        f.write(singbox)

    alive_count = sum(1 for n in nodes if n.alive and n.latency > 0)
    print(f"\n=== 输出完成 ===")
    print(f"  总节点: {len(nodes)}")
    print(f"  可用节点: {alive_count}")
    print(f"  Clash:    {OUTPUT_DIR}/{OUTPUT_CLASH}")
    print(f"  V2Ray:    {OUTPUT_DIR}/{OUTPUT_V2RAY}")
    print(f"  sing-box: {OUTPUT_DIR}/{OUTPUT_SINGBOX}")
