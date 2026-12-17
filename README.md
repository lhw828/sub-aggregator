<div align="center">

# 🌐 SubAggregator

**多源订阅聚合器** · 自动抓取 → 去重 → 测速 → 排序 → 重新分发

把分散的免费代理订阅源合并成一份干净、可用、按质量排序的全新订阅

<br>

[![Python](https://img.shields.io/badge/Python-3.11-3776ab?logo=python&logoColor=white)](#-快速开始)
[![Sources](https://img.shields.io/badge/上游源-48-green)](#-上游订阅源)
[![Formats](https://img.shields.io/badge/格式-Clash%20·%20V2Ray%20·%20sing--box-orange)](#-输出格式)
[![Auto-Update](https://img.shields.io/badge/自动更新-每6小时-blue?logo=githubactions)](#-部署方式)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](#-免责声明)

</div>

---

## ✨ 特性

- **多源聚合** — 内置 48 个活跃上游源（全部实测验证），支持一键增删
- **多格式解析** — 自动识别并解析 `Clash YAML` / `V2Ray base64` / 明文链接，支持 `vmess` `vless` `trojan` `ss` `hysteria2` 等协议
- **指纹去重** — 基于 `protocol://server:port` 唯一标识，合并时剔除重复节点
- **死链清理** — TCP 连通 + TLS 握手 + 协议级探测，三层检测剔除失效节点
- **质量分级调度** — 每 10 轮自动评估各源存活产出：**质量前 15 名每轮（6 小时）扫描**，低质量源自动降权、延长扫描间隔（4/10 轮），死源定期复活检测
- **质量排序** — 综合「历史存活率 + 实测延迟」双维度排序，越稳定越快越靠前
- **地区分组** — 自动从节点名识别国家/地区旗标，生成地区策略组
- **自动选优** — 内置 `url-test` 策略组，客户端每 5 分钟实测并自动切换最快节点
- **国内加速** — 抓取自动尝试 `gh-proxy` / `ghfast` / `jsDelivr` 等多镜像变体
- **定时自治** — 支持本地循环、Docker、GitHub Actions 三种部署方式

---

## 🧩 工作原理

```
  ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
  │  抓取上游  │──▶│  格式解析  │──▶│   去重     │──▶│  测速排序  │──▶│  生成订阅  │
  │  fetcher   │   │  多协议    │   │  fingerprint│   │  tester    │   │ generator  │
  └────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘
        │                                                      │
   33+ 上游源                                          Clash / V2Ray / sing-box
   多镜像加速                                          + 历史存活率快照
```

---

## 🧭 源质量分级调度

```
 前 10 轮（暖机期）      全量扫描 48 个源，累积各源「抓取量/存活量」到 source_stats.json
        │
        ▼ 每 10 轮自动运行后重新分级（质量分 = 近期平均存活产出 × 抓取成功率）
        │
 ┌──────┴───────────────────────────────┐
 │ 质量前 15 名                          │ 每轮扫描（6 小时/次，始终最新）
 │ 其余有存活产出                        │ 每 4 轮扫描一次（降权，24 小时/次）
 │ 无存活产出 / 抓取失败                 │ 每 10 轮扫描一次（60 小时/次，留复活窗口）
 └──────────────────────────────────────┘
        │ 新增源无历史数据 → 立即扫描收集
```

分级结果持久化在 `output/source_stats.json`（随仓库提交），跨轮次生效；本地运行同样参与统计。

---

## 📦 快速开始

### 环境要求

- Python 3.11+
- 网络可访问上游订阅源（国内建议配置代理或依赖内置镜像加速）

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行

```bash
# 单次完整聚合（抓取 → 去重 → 测速 → 生成）
python main.py

# 快速模式（跳过测速，立即生成全部节点）
python main.py --skip-test

# 守护循环（每 6 小时自动更新）
python main.py --loop --interval 6
```

运行完成后，合并订阅位于 `output/` 目录。

---

## 📤 输出格式

| 文件 | 格式 | 适用客户端 |
|:---:|:---|:---|
| `output/clash.yaml` | Clash Meta | Clash Verge · FlClash · ClashX · Mihomo |
| `output/v2ray.txt` | Base64 链接集 | v2rayN · v2rayNG · Shadowrocket · NekoBox |
| `output/singbox.json` | sing-box JSON | sing-box · Hiddify · Karing |
| `output/history.json` | 存活率快照 | 程序内部用于跨轮次计算稳定性 |

Clash 订阅自动包含 **🚀 节点选择 / ⚡ 自动最快 / 🌍 各地区组 / ♻️ 手动选择** 策略组，开箱即用。

---

## 🚀 部署方式

### 方案 A · GitHub Actions（推荐，免服务器）

仓库已配置 [`.github/workflows/update.yml`](.github/workflows/update.yml)，**每 6 小时自动运行一次**并将结果推送回仓库，订阅链接直接走 GitHub Raw（可叠加国内镜像）。

1. 将本仓库设为 **Private**，并确认 Actions 具备 **读写** 权限（Settings → Actions → General → Workflow permissions → *Read and write permissions*）
2. 等待首次定时运行，或在 **Actions → Update Subscriptions → Run workflow** 手动触发
3. 订阅地址（国内建议用 `gh-proxy` 前缀）：

```
# Clash
https://gh-proxy.com/https://raw.githubusercontent.com/lhw828/sub-aggregator/main/output/clash.yaml

# V2Ray / Shadowrocket
https://gh-proxy.com/https://raw.githubusercontent.com/lhw828/sub-aggregator/main/output/v2ray.txt

# sing-box
https://gh-proxy.com/https://raw.githubusercontent.com/lhw828/sub-aggregator/main/output/singbox.json
```

### 方案 B · Docker 本地常驻

```bash
docker compose up -d
```

`output/` 已挂载到宿主目录。如需对外提供 HTTP 订阅，取消 `docker-compose.yml` 中 `caddy` 服务注释，并加载附带的 `Caddyfile`，订阅地址即变为 `http://<你的IP>:9090/clash.yaml`。

---

## ⚙️ 配置项

所有可调参数集中在 [`config.py`](config.py)：

| 参数 | 说明 | 默认值 |
|:---|:---|:---|
| `UPSTREAM_SOURCES` | 上游订阅源列表 | 48 个源 |
| `FETCH_INTERVAL_HOURS` | 聚合间隔（小时） | `6` |
| `TEST_CONCURRENCY` | 测速并发线程数 | `40` |
| `MAX_TEST_NODES` | 单轮最大测速节点数（`0` = 全测） | `0` |
| `TCP_TIMEOUT` / `PROXY_TIMEOUT` | TCP / 代理探测超时（秒） | `2.5 / 6` |
| `SORT_MODE` | 排序方式 `latency` `availability` `combined` | `combined` |
| `DEDUP_MODE` | 去重方式 `fingerprint` `full` | `fingerprint` |
| `TOP_K_ALWAYS_SCAN` | 质量前 K 名每轮扫描 | `15` |
| `TIER_RECALC_EVERY` | 每 N 轮自动运行后重新分级 | `10` |
| `POOR_SCAN_INTERVAL` | 降权源扫描间隔（轮） | `4` |
| `DEAD_SCAN_INTERVAL` | 无产出源扫描间隔（轮） | `10` |
| `FETCH_PROXY` | 抓取上游时使用的代理（留空直连） | `""` |

### 增删上游源

在 `UPSTREAM_SOURCES` 中追加即可，`format` 可填 `auto` 让程序自动识别：

```python
{
    "name": "MySource",
    "url": "https://gh-proxy.com/https://raw.githubusercontent.com/user/repo/main/sub.txt",
    "format": "auto",   # auto / clash / v2ray
},
```

---

## 🧭 上游订阅源

> 涵盖 GitHub 仓库直链与 jsDelivr / CDN 镜像，均为公开免费资源，程序会自动尝试多镜像变体。

<details>
<summary><b>点击展开 48 个内置源（全部经实测验证）</b></summary>

**用户原始需求中仍有效（13 条）**

| 源 | 格式 | 实测节点 |
|:---|:---:|:---:|
| `0xJins/x.sub`（sub.txt / sub3.txt / trial.yaml） | v2ray × 2 + clash | 63 / 73 / 690 |
| `ripaojiedian/freenode`（sub / clash） | v2ray + clash | 3 / 15 |
| `zhangkaiitugithub/passcro`（speednodes.yaml） | clash | 5 |
| `jwy2008/clash`（data/clash.yaml） | clash | 3 |
| `imohammadkhalili/V2RAY`（Mkhalili） | v2ray | 32 |
| `itxve/fetch-clash-node`（node/merge.yaml） | clash | 84 |
| `imyaoxp/clashnode`（sub_merge_yaml.yml） | clash | 456 |
| `mahdibland/V2RayAggregator`（sub_merge_base64.txt） | v2ray | 4515 |
| `mfbpn/mfbpn_nodes`（base64 + Eternity.yaml） | v2ray + clash | 1126 / 1135 |

**第一批补充活跃源（20 条）**

| 源 | 格式 | 实测节点 |
|:---|:---:|:---:|
| `anaer/Sub`（clash.yaml） | clash | 2465 |
| `Barabama/FreeNodes`（clashmeta/nodev2ray × yaml+txt） | clash + v2ray | 1667 / 1583 / 2167 / 3200 |
| `Au1rxx/free-vpn-subscriptions`（clash + v2ray-b64） | clash + v2ray | 1937 / 1937 |
| `yy1588133/proxy-pool`（clash + v2ray） | clash + v2ray | 907 / 891 |
| `Ruk1ng001/freeSub`（clash + v2ray） | clash + v2ray | 316 / 58 |
| `free18/v2ray`（v.txt + c.yaml） | v2ray + clash | 384 / 384 |
| `mahdibland/ShadowsocksAggregator`（Eternity + Air） | v2ray × 2 | 200 / 61 |
| `mlabalabala/v2ray-node`（4 个文件） | clash + v2ray | 11 / 10 / 30 / 30 |
| `Pawdroid/Free-servers`（sub） | v2ray | 16 |

**第二批补充：高 star / 高产出活跃源（15 条）**

| 源 | 格式 | 实测节点 |
|:---|:---:|:---:|
| `ermaozi/get_subscribe`（clash.yml + v2ray.txt） | clash + v2ray | 443 / 460 |
| `AzadNetCH/Clash`（main / hy / iOS） | v2ray × 3 | 1366 / 214 / 6 |
| `Barabama/FreeNodes`（clashmeta.txt + nodev2ray.txt） | v2ray × 2 | 2167 / 3487 |
| `snakem982/proxypool`（clash-meta-2 + v2ray-2） | clash + v2ray | 86 / 64 |
| `mfbpn/mfbpn_nodes`（Eternity） | v2ray | 1124 |
| `nodesradar`（leidahub.top + README） | v2ray × 2 | 500 / 35 |
| `licheng527/Free-servers`（README） | v2ray | 33 |
| `junjun266/FreeProxyGo`（README） | v2ray | 33 |
| `TG-NAV/clashnode`（README） | v2ray | 98 |

> 已失效并移除：NoMoreWalls、Epodonios、soroushmirzaei、MhdiTaheri/V2rayHub、barry-far、wzzemm、aaronpxf、rxsweet、mksshare、ermaozi01/free_clash_vpn、openRunner、aiboboxx、vpei 等（仓库删除/改名/迁移，原链接 404）。

</details>

---

## ⚠️ 免责声明

- 本项目**仅供学习与网络调试测试使用**，请勿用于任何违反当地法律法规的行为。
- 所有节点均来自互联网公开资源，本仓库仅做聚合、去重与测速，**不运行任何服务器**，不对节点的可用性与安全性负责。
- 免费节点的运营者**可见你的全部流量**，切勿用于登录网银、支付或传输敏感信息。
- 私有部署时请妥善保管 GitHub Token，**切勿提交**含密钥的文件（`.env` 已在 `.gitignore` 中排除）。

---

## 📄 License

[MIT](LICENSE)
