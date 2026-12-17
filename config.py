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
    # --- 第二批补充：高 star / 高产出活跃源（15 个，2026-12 实测验证） ---
    {
        "name": "ermaozi/get_subscribe(clash)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/clash.yml",
        "format": "clash",
    },
    {
        "name": "ermaozi/get_subscribe(v2ray)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/v2ray.txt",
        "format": "v2ray",
    },
    {
        "name": "AzadNetCH/Clash(main)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/AzadNetCH/Clash/main/AzadNet.txt",
        "format": "v2ray",
    },
    {
        "name": "AzadNetCH/Clash(hy)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/AzadNetCH/Clash/main/AzadNet_hy.txt",
        "format": "v2ray",
    },
    {
        "name": "AzadNetCH/Clash(iOS)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/AzadNetCH/Clash/main/AzadNet_iOS.txt",
        "format": "v2ray",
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
        "name": "snakem982/proxypool(clash-meta-2)",
        "url": "https://cdn.jsdelivr.net/gh/snakem982/proxypool@main/source/clash-meta-2.yaml",
        "format": "clash",
    },
    {
        "name": "snakem982/proxypool(v2ray-2)",
        "url": "https://cdn.jsdelivr.net/gh/snakem982/proxypool@main/source/v2ray-2.txt",
        "format": "v2ray",
    },
    {
        "name": "mfbpn/mfbpn_nodes(Eternity-plain)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mfbpn/mfbpn_nodes/main/Eternity",
        "format": "v2ray",
    },
    {
        "name": "licheng527/Free-servers",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/licheng527/Free-servers/main/README.md",
        "format": "v2ray",
    },
    {
        "name": "junjun266/FreeProxyGo",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/junjun266/FreeProxyGo/main/README.md",
        "format": "v2ray",
    },
    {
        "name": "nodesradar/leidahub(v2ray)",
        "url": "https://leidahub.top/v2ray.txt",
        "format": "v2ray",
    },
    {
        "name": "nodesradar/nodesradar-zh(README)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/nodesradar/nodesradar-zh/main/README.md",
        "format": "v2ray",
    },
    {
        "name": "TG-NAV/clashnode(README)",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/TG-NAV/clashnode/main/README.md",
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

# ============ 源质量分级调度 ============
# 机制：前 TIER_RECALC_EVERY 轮全量暖机；此后每 10 轮自动运行后按「近期平均存活
# 产出 × 抓取成功率」重新分级——前 TOP_K_ALWAYS_SCAN 名每轮（6 小时）扫描，
# 其余降权延长扫描间隔，无产出源仅按最长间隔轮询以便复活检测。
TOP_K_ALWAYS_SCAN = 15      # 质量得分前 15 名：每轮扫描（每 6 小时）
TIER_RECALC_EVERY = 10      # 每 10 轮自动运行后重新分级
POOR_SCAN_INTERVAL = 4      # 前 15 名之外有存活产出的源：每 4 轮扫描一次（24 小时）
DEAD_SCAN_INTERVAL = 10     # 无存活产出/抓取失败的源：每 10 轮扫描一次（60 小时）
QUALITY_HISTORY_RUNS = 10   # 质量评估回看窗口（轮）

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
