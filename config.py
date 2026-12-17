"""
订阅聚合器 - 配置文件
"""

# ============ 上游订阅源（33 个，全部经 2026-12 实测验证可抓取、可解析） ============
# 说明：许多原仓库（NoMoreWalls / Epodonios / soroushmirzaei / MhdiTaheri /
# barry-far / wzzemm / aaronpxf / rxsweet / mksshare / ermaozi / openRunner /
# aiboboxx / vpei 等）已删除、改名或迁移，原链接 404，已替换为当前有效源。
UPSTREAM_SOURCES = [
    # --- 用户原始需求中仍有效的源（已修正路径/分支/文件名） ---
    {
        "name": "0xJins/x.sub(sub)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/0xJins/x.sub/main/sub.txt",
        "format": "v2ray",
    },
    {
        "name": "0xJins/x.sub(sub3)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/0xJins/x.sub/main/sub3.txt",
        "format": "v2ray",
    },
    {
        "name": "0xJins/x.sub(trial)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/0xJins/x.sub/main/trial.yaml",
        "format": "clash",
    },
    {
        "name": "ripaojiedian/freenode(sub)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ripaojiedian/freenode/main/sub",
        "format": "v2ray",
    },
    {
        "name": "ripaojiedian/freenode(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ripaojiedian/freenode/main/clash",
        "format": "clash",
    },
    {
        "name": "passcro",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/zhangkaiitugithub/passcro/main/speednodes.yaml",
        "format": "clash",
    },
    {
        "name": "jwy2008/clash",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/jwy2008/clash/main/data/clash.yaml",
        "format": "clash",
    },
    {
        "name": "imohammadkhalili/V2RAY",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/imohammadkhalili/V2RAY/main/Mkhalili",
        "format": "v2ray",
    },
    {
        "name": "itxve/fetch-clash-node",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/itxve/fetch-clash-node/main/node/merge.yaml",
        "format": "clash",
    },
    {
        "name": "imyaoxp/clashnode",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/imyaoxp/clashnode/main/sub/sub_merge_yaml.yml",
        "format": "clash",
    },
    {
        "name": "mahdibland/V2RayAggregator",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/sub_merge_base64.txt",
        "format": "v2ray",
    },
    {
        "name": "mfbpn/mfbpn_nodes(base64)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mfbpn/mfbpn_nodes/main/sub/sub_merge_base64.txt",
        "format": "v2ray",
    },
    {
        "name": "mfbpn/mfbpn_nodes(Eternity)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mfbpn/mfbpn_nodes/main/Eternity.yaml",
        "format": "clash",
    },
    # --- 补充的当前活跃源（20 个） ---
    {
        "name": "Ruk1ng001/freeSub(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Ruk1ng001/freeSub/main/clash.yaml",
        "format": "clash",
    },
    {
        "name": "Ruk1ng001/freeSub(v2ray)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Ruk1ng001/freeSub/main/v2ray",
        "format": "v2ray",
    },
    {
        "name": "Au1rxx/free-vpn-subscriptions(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Au1rxx/free-vpn-subscriptions/main/output/clash.yaml",
        "format": "clash",
    },
    {
        "name": "Au1rxx/free-vpn-subscriptions(v2ray)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Au1rxx/free-vpn-subscriptions/main/output/v2ray-base64.txt",
        "format": "v2ray",
    },
    {
        "name": "yy1588133/proxy-pool(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/yy1588133/proxy-pool/main/clash.yaml",
        "format": "clash",
    },
    {
        "name": "yy1588133/proxy-pool(v2ray)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/yy1588133/proxy-pool/main/v2ray.txt",
        "format": "v2ray",
    },
    {
        "name": "free18/v2ray(v2ray)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/free18/v2ray/refs/heads/main/v.txt",
        "format": "v2ray",
    },
    {
        "name": "free18/v2ray(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/free18/v2ray/refs/heads/main/c.yaml",
        "format": "clash",
    },
    {
        "name": "mahdibland/ShadowsocksAggregator(Eternity)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mahdibland/ShadowsocksAggregator/master/Eternity.txt",
        "format": "v2ray",
    },
    {
        "name": "mahdibland/ShadowsocksAggregator(EternityAir)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mahdibland/ShadowsocksAggregator/master/EternityAir.txt",
        "format": "v2ray",
    },
    {
        "name": "anaer/Sub",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/anaer/Sub/main/clash.yaml",
        "format": "clash",
    },
    {
        "name": "Pawdroid/Free-servers",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Pawdroid/Free-servers/main/sub",
        "format": "v2ray",
    },
    {
        "name": "Barabama/FreeNodes(clashmeta.yaml)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Barabama/FreeNodes/main/nodes/clashmeta.yaml",
        "format": "clash",
    },
    {
        "name": "Barabama/FreeNodes(nodev2ray.yaml)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Barabama/FreeNodes/main/nodes/nodev2ray.yaml",
        "format": "clash",
    },
    {
        "name": "Barabama/FreeNodes(clashmeta.txt)",
        "url": "https://cdn.jsdelivr.net/gh/Barabama/FreeNodes@main/nodes/clashmeta.txt",
        "format": "v2ray",
    },
    {
        "name": "Barabama/FreeNodes(nodev2ray.txt)",
        "url": "https://cdn.jsdelivr.net/gh/Barabama/FreeNodes@main/nodes/nodev2ray.txt",
        "format": "v2ray",
    },
    {
        "name": "mlabalabala/v2ray-node(clash_more_group)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mlabalabala/v2ray-node/main/clash_more_group.txt",
        "format": "clash",
    },
    {
        "name": "mlabalabala/v2ray-node(nodefree4clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mlabalabala/v2ray-node/main/nodefree4clash.txt",
        "format": "clash",
    },
    {
        "name": "mlabalabala/v2ray-node(nodefree_mod)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mlabalabala/v2ray-node/main/nodefree_nodes_mod.txt",
        "format": "v2ray",
    },
    {
        "name": "mlabalabala/v2ray-node(nodefree_ori)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mlabalabala/v2ray-node/main/nodefree_nodes_ori.txt",
        "format": "v2ray",
    },
]

# ============ 测速配置 ============
# 测速目标URL（用于判断节点是否真正可用）
SPEED_TEST_URL = "http://www.gstatic.com/generate_204"
# TCP 连通性检测超时（秒）
TCP_TIMEOUT = 2.5
# HTTP 代理测速超时（秒）
PROXY_TIMEOUT = 6
# 并发测速线程数（按要求调低并行，避免过载；配合更长的轮次时间上限尽量全测）
TEST_CONCURRENCY = 40
# 单轮测速最长等待（秒），超时后保留已完成结果继续
TCP_ROUND_DEADLINE = 1800
PROXY_ROUND_DEADLINE = 1800
# 每轮最多测速的节点数；0 = 不限制，全部节点进入测速
MAX_TEST_NODES = 0
# 每个节点测速重试次数
TEST_RETRIES = 2
# 最低存活延迟阈值（毫秒），超过视为不可用
MAX_LATENCY_MS = 5000
# 节点存活率最低要求（0-1），低于此值的节点剔除
MIN_SURVIVAL_RATE = 0.5

# ============ 去重配置 ============
# 去重方式: fingerprint (server:port:protocol) 或 full (完整配置hash)
DEDUP_MODE = "fingerprint"

# ============ 输出配置 ============
OUTPUT_DIR = "output"
# 订阅文件名
OUTPUT_CLASH = "clash.yaml"
OUTPUT_V2RAY = "v2ray.txt"
OUTPUT_SINGBOX = "singbox.json"
# Clash 订阅名称（显示在客户端）
SUBSCRIPTION_NAME = "SubAggregator"
# 节点排序方式: latency | availability | combined
SORT_MODE = "combined"

# ============ 调度配置 ============
# 聚合间隔（小时）
FETCH_INTERVAL_HOURS = 6
# 每次运行前保留最近N次快照用于对比（用于计算存活率）
SNAPSHOT_KEEP = 3

# ============ 网络代理（用于抓取上游源） ============
# 如果上游源需要代理才能访问，设置此处（留空则不使用代理）
# 示例: "http://127.0.0.1:7890"
FETCH_PROXY = ""

# ============ GitHub CDN 代理列表 ============
# 用于抓取 GitHub raw 内容的国内加速前缀
CDN_PROXIES = [
    "https://gh-proxy.com/",
    "https://ghfast.top/",
    "https://cdn.jsdelivr.net/gh/",
    "",  # 直连
]
