"""
订阅聚合器 - 配置文件
"""

# ============ 上游订阅源 ============
UPSTREAM_SOURCES = [
    # --- 用户指定的源 ---
    {
        "name": "x.sub",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/0xJins/x.sub/main/README.md",
        "format": "auto",  # auto | clash | v2ray | base64
    },
    {
        "name": "rxsweet/proxies",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/rxsweet/proxies/main/README.md",
        "format": "auto",
    },
    {
        "name": "mksshare",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mksshare/mksshare.github.io/main/README.md",
        "format": "auto",
    },
    {
        "name": "mfbpn/proxy-minging",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mfbpn/proxy-minging/main/README.md",
        "format": "auto",
    },
    {
        "name": "ripaojiedian/freenode",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ripaojiedian/freenode/main/prices",
        "format": "v2ray",
    },
    {
        "name": "passcro",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/zhangkaiitugithub/passcro/main/speednodes.yaml",
        "format": "clash",
    },
    {
        "name": "jwy2008/clash",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/jwy2008/clash/master/data%2020230209",
        "format": "v2ray",
    },
    {
        "name": "ronghuaxueleng/get_v2",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ronghuaxueleng/get_v2/main/README.md",
        "format": "auto",
    },
    {
        "name": "imohammadkhalili/V2RAY",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/imohammadkhalili/V2RAY/main/MKV2RAY",
        "format": "v2ray",
    },
    {
        "name": "ermaozi01/free_clash_vpn",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/ermaozi01/free_clash_vpn/main/README.md",
        "format": "auto",
    },
    {
        "name": "itxve/fetch-clash-node",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/itxve/fetch-clash-node/main/haoye",
        "format": "v2ray",
    },
    {
        "name": "openRunner/clash-freenode",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/openRunner/clash-freenode/main/clash/config.yaml",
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
        "name": "barry-far/V2ray-Configs",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/barry-far/V2ray-Configs/main/All_Configs_Sub.txt",
        "format": "v2ray",
    },
    {
        "name": "mfbpn/mfbpn_nodes",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mfbpn/mfbpn_nodes/main/sub/sub_merge_clash.yaml",
        "format": "clash",
    },
    # --- 补充的活跃源 ---
    {
        "name": "Ruk1ng001/freeSub",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Ruk1ng001/freeSub/main/clash.yaml",
        "format": "clash",
    },
    {
        "name": "Au1rxx/free-vpn-subscriptions",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Au1rxx/free-vpn-subscriptions/main/output/clash.yaml",
        "format": "clash",
    },
    {
        "name": "NoMoreWalls/list",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/NoMoreWalls/list/refs/heads/main/list.txt",
        "format": "v2ray",
    },
    {
        "name": "Epodonios/v2ray-configs",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Epodonios/v2ray-configs/main/Full%20Config%20Sub",
        "format": "v2ray",
    },
    {
        "name": "soroushmirzaei/telegram-configs-collector",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/protocols/trojan",
        "format": "v2ray",
    },
    {
        "name": "soroushmirzaei/vless",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/protocols/vless",
        "format": "v2ray",
    },
    {
        "name": "soroushmirzaei/vmess",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/protocols/vmess",
        "format": "v2ray",
    },
    {
        "name": "MhdiTaheri/V2rayHub",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/MhdiTaheri/V2rayHub/main/Full",
        "format": "v2ray",
    },
    {
        "name": "sprintbd/proxy-v2",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/sprintbd/proxy-v2/master/README.md",
        "format": "auto",
    },
    {
        "name": "aaronpxf/clashfree",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/aaronpxf/clashfree/main/clash.yml",
        "format": "clash",
    },
    {
        "name": "mtdx/v2rayConfig",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mtdx/v2rayConfig/master/README.md",
        "format": "auto",
    },
    {
        "name": "barry-far/V2ray-Configs-Split",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/barry-far/V2ray-Configs/main/Splitted-By-Protocol/vless.txt",
        "format": "v2ray",
    },
    {
        "name": "wzzemm/raw",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/wzzemm/raw/main/subscriptions/base64.txt",
        "format": "v2ray",
    },
    {
        "name": "Fr33TnT/tnb",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Fr33TnT/tnb/main/v2ray.txt",
        "format": "v2ray",
    },
    {
        "name": "mahdibland/SingBox",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/mahdibland/ShadowsocksAggregator/master/Eternity.txt",
        "format": "v2ray",
    },
    {
        "name": "Surfsb0t/MyScripts",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/Surfsb0t/MyScripts/main/merged",
        "format": "v2ray",
    },
    {
        "name": "peonbigd/SurgePremiumUtils",
        "url": "https://gh-proxy.com/https://raw.githubusercontent.com/peonbigd/SurgePremiumUtils/main/config/config",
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
# 并发测速线程数
TEST_CONCURRENCY = 120
# 单轮测速最长等待（秒），超时后保留已完成结果继续
TCP_ROUND_DEADLINE = 180
PROXY_ROUND_DEADLINE = 240
# 每轮最多测速的节点数（超出按地区/协议均匀抽样），控制总耗时
MAX_TEST_NODES = 2000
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
