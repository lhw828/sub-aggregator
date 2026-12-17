# SubAggregator - 订阅聚合器

自动抓取多个公开免费代理节点订阅源，去重、测速、排序后生成全新的合并订阅。

## 功能

- 支持 30+ 上游订阅源（含 GitHub 加速代理）
- 自动解析 Clash YAML / V2Ray base64 / 明文链接格式
- TCP + TLS + 协议握手 多层检测
- 基于 server:port:protocol 指纹去重
- 历史存活率统计（跨多轮）
- 输出 Clash / V2Ray / sing-box 三种格式
- 按地区自动分组
- 内置 url-test 自动选最快节点
- 支持定时循环 / 单次执行

## 快速开始

### 本地运行

```bash
pip install -r requirements.txt
python main.py
```

### 定时循环（每6小时自动更新）

```bash
python main.py --loop --interval 6
```

### 跳过测速（快速生成）

```bash
python main.py --skip-test
```

### Docker 部署

```bash
docker compose up -d
```

输出文件在 `./output/` 目录。

### 配合 Caddy 提供 HTTP 订阅

在 docker-compose.yml 中取消 caddy 服务的注释，订阅地址变为：
- Clash: `http://你的IP:9090/clash.yaml`
- V2Ray: `http://你的IP:9090/v2ray.txt`
- sing-box: `http://你的IP:9090/singbox.json`

## 配置

编辑 `config.py` 修改：
- `UPSTREAM_SOURCES`: 上游订阅源列表
- `FETCH_INTERVAL_HOURS`: 聚合间隔
- `TEST_CONCURRENCY`: 测速并发数
- `SORT_MODE`: 排序方式 (latency/availability/combined)
- `FETCH_PROXY`: 抓取时使用的代理（如上游无法直连）

## 自定义订阅源

在 `config.py` 的 `UPSTREAM_SOURCES` 列表中添加：

```python
{
    "name": "MySource",
    "url": "https://example.com/sub.txt",
    "format": "auto",  # auto / clash / v2ray
},
```

## 输出说明

| 文件 | 格式 | 适用客户端 |
|------|------|------------|
| output/clash.yaml | Clash Meta | Clash Verge, FlClash, ClashX |
| output/v2ray.txt | Base64 链接集 | v2rayN, v2rayNG, Shadowrocket |
| output/singbox.json | sing-box JSON | sing-box, Hiddify |

## 注意事项

- 仅供学习测试使用
- 免费节点安全性无保障，不要用于敏感操作
- 测速需要能直连目标端口，如果在墙内运行需配置 `FETCH_PROXY`
