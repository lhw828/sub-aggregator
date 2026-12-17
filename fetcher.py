"""
订阅抓取与解析模块
支持格式: Clash YAML, V2Ray (vmess://, vless://, trojan://, ss://), base64 编码订阅
"""

import base64
import json
import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

import requests
import yaml

from config import UPSTREAM_SOURCES, FETCH_PROXY, CDN_PROXIES

# 所有代理链接的正则
PROXY_URI_RE = re.compile(
    r"(vless://|vmess://|trojan://|ss://|ssr://|hysteria://|hysteria2://|tuic://|wireguard://)[^\s\"'<>]+"
)


class Node:
    """统一节点数据结构"""

    def __init__(self, protocol: str, server: str, port: int, name: str = "", **kwargs):
        self.protocol = protocol
        self.server = server
        self.port = port
        self.name = name
        self.extra = kwargs  # 协议特有字段
        self.latency = -1       # 测得延迟 ms
        self.alive = False      # 是否存活
        self.survival_rate = 0.0  # 历史存活率
        self.source = ""        # 来源标识

    @property
    def fingerprint(self) -> str:
        """唯一标识（去重用）"""
        return f"{self.protocol}://{self.server}:{self.port}"

    def to_vmess_uri(self) -> str:
        """输出为 vmess:// 链接（base64编码JSON）"""
        if self.protocol == "vmess":
            obj = {
                "v": "2",
                "ps": self.name,
                "add": self.server,
                "port": str(self.port),
                "id": self.extra.get("uuid", ""),
                "aid": str(self.extra.get("alterId", 0)),
                "scy": self.extra.get("cipher", "auto"),
                "net": self.extra.get("network", "tcp"),
                "type": self.extra.get("header_type", "none"),
                "host": self.extra.get("host", ""),
                "path": self.extra.get("path", ""),
                "tls": self.extra.get("tls", ""),
                "sni": self.extra.get("sni", ""),
            }
            return "vmess://" + base64.b64encode(json.dumps(obj).encode()).decode()
        return self.to_uri()

    def to_uri(self) -> str:
        """输出为通用链接格式"""
        if self.protocol == "vmess":
            return self.to_vmess_uri()
        elif self.protocol == "vless":
            params = []
            for k, v in self.extra.items():
                if k not in ("uuid", "name") and v:
                    params.append(f"{k}={quote_if_needed(str(v))}")
            uuid = self.extra.get("uuid", "")
            qs = "&".join(params)
            frag = self.name or ""
            return f"vless://{uuid}@{self.server}:{self.port}?{qs}#{frag}"
        elif self.protocol == "trojan":
            password = self.extra.get("password", "")
            params = []
            for k, v in self.extra.items():
                if k != "password" and v:
                    params.append(f"{k}={quote_if_needed(str(v))}")
            qs = "&".join(params)
            frag = self.name or ""
            return f"trojan://{password}@{self.server}:{self.port}?{qs}#{frag}"
        elif self.protocol == "ss":
            method = self.extra.get("method", "aes-256-cfb")
            password = self.extra.get("password", "")
            plugin = self.extra.get("plugin", "")
            frag = self.name or ""
            userinfo = base64.b64encode(f"{method}:{password}".encode()).decode()
            result = f"ss://{userinfo}@{self.server}:{self.port}"
            if plugin:
                result += f"?plugin={quote_if_needed(plugin)}"
            result += f"#{frag}"
            return result
        elif self.protocol == "hysteria2":
            password = self.extra.get("password", "")
            frag = self.name or ""
            params = []
            for k, v in self.extra.items():
                if k != "password" and v:
                    params.append(f"{k}={quote_if_needed(str(v))}")
            qs = "&".join(params)
            return f"hysteria2://{password}@{self.server}:{self.port}?{qs}#{frag}"
        return f"{self.protocol}://{self.server}:{self.port}#{self.name}"

    def __repr__(self):
        return f"<Node {self.protocol}://{self.server}:{self.port} [{self.name}] alive={self.alive} latency={self.latency}ms>"


def quote_if_needed(s: str) -> str:
    """URL编码特殊字符"""
    from urllib.parse import quote
    return quote(s, safe="")


def _url_variants(url: str) -> list[str]:
    """
    针对一个 GitHub 资源 URL，生成多种访问变体（国内代理 + 直连 + jsDelivr）。
    兼容 raw.githubusercontent 与 github.com。
    """
    variants = [url]
    # 去掉已知代理前缀，得到原始 URL
    original = url
    for prefix in ("https://gh-proxy.com/", "https://ghfast.top/"):
        if original.startswith(prefix):
            original = original[len(prefix):]
    if original not in variants:
        variants.append(original)

    # 解析 raw.githubusercontent / github .../raw 形式，构造 jsDelivr
    m = re.match(r"https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)", original)
    if not m:
        m = re.match(r"https://github\.com/([^/]+)/([^/]+)/raw/([^/]+)/(.+)", original)
    if m:
        owner, repo, branch, path = m.groups()
        jd = f"https://cdn.jsdelivr.net/gh/{owner}/{repo}@{branch}/{path}"
        if jd not in variants:
            variants.append(jd)

    # 为原始 URL 追加常用国内代理前缀
    for pfx in ("https://gh-proxy.com/", "https://ghfast.top/"):
        cand = pfx + original
        if cand not in variants:
            variants.append(cand)
    return variants


def fetch_url(url: str, timeout: int = 25) -> str:
    """按多种镜像变体依次尝试抓取，返回首个成功内容"""
    proxies = {}
    if FETCH_PROXY:
        proxies = {"http": FETCH_PROXY, "https": FETCH_PROXY}

    for test_url in _url_variants(url):
        try:
            resp = requests.get(test_url, timeout=timeout, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "*/*",
            }, proxies=proxies, allow_redirects=True)
            if resp.status_code == 200 and resp.text:
                return resp.text
        except Exception:
            continue
    return ""


def parse_vmess_link(link: str) -> Node | None:
    """解析 vmess:// 链接"""
    try:
        payload = link[len("vmess://"):]
        # 处理 URL-safe base64
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += "=" * padding
        decoded = base64.b64decode(payload).decode("utf-8", errors="ignore")
        obj = json.loads(decoded)
        return Node(
            protocol="vmess",
            server=obj.get("add", ""),
            port=int(obj.get("port", 0)),
            name=obj.get("ps", "") or obj.get("remarks", ""),
            uuid=obj.get("id", ""),
            alterId=int(obj.get("aid", 0)),
            cipher=obj.get("scy", "auto"),
            network=obj.get("net", "tcp"),
            header_type=obj.get("type", "none"),
            host=obj.get("host", "") or obj.get("h", ""),
            path=obj.get("path", "") or obj.get("p", ""),
            tls=obj.get("tls", ""),
            sni=obj.get("sni", ""),
        )
    except Exception:
        return None


def parse_vless_link(link: str) -> Node | None:
    """解析 vless:// 链接"""
    try:
        # vless://uuid@server:port?params#fragment
        content = link[len("vless://"):]
        frag = ""
        if "#" in content:
            content, frag = content.rsplit("#", 1)
            frag = unquote(frag)

        at_idx = content.index("@")
        uuid = content[:at_idx]
        rest = content[at_idx + 1:]

        # server:port?params
        if "?" in rest:
            addr_part, query = rest.split("?", 1)
            params = parse_qs(query)
        else:
            addr_part = rest
            params = {}

        colon_idx = addr_part.rindex(":")
        server = addr_part[:colon_idx]
        port = int(addr_part[colon_idx + 1:])

        kwargs = {}
        for k, v in params.items():
            kwargs[k] = v[0] if len(v) == 1 else v

        return Node(
            protocol="vless",
            server=server,
            port=port,
            name=frag,
            uuid=uuid,
            **kwargs
        )
    except Exception:
        return None


def parse_trojan_link(link: str) -> Node | None:
    """解析 trojan:// 链接"""
    try:
        content = link[len("trojan://"):]
        frag = ""
        if "#" in content:
            content, frag = content.rsplit("#", 1)
            frag = unquote(frag)

        at_idx = content.index("@")
        password = content[:at_idx]
        rest = content[at_idx + 1:]

        if "?" in rest:
            addr_part, query = rest.split("?", 1)
            params = parse_qs(query)
        else:
            addr_part = rest
            params = {}

        colon_idx = addr_part.rindex(":")
        server = addr_part[:colon_idx]
        port = int(addr_part[colon_idx + 1:])

        kwargs = {}
        for k, v in params.items():
            kwargs[k] = v[0] if len(v) == 1 else v

        return Node(
            protocol="trojan",
            server=server,
            port=port,
            name=frag,
            password=password,
            **kwargs
        )
    except Exception:
        return None


def parse_ss_link(link: str) -> Node | None:
    """解析 ss:// 链接"""
    try:
        content = link[len("ss://"):]
        frag = ""
        if "#" in content:
            content, frag = content.rsplit("#", 1)
            frag = unquote(frag)

        # 新格式: ss://method:password@server:port 或 ss://base64(method:password)@server:port
        at_idx = content.rindex("@")
        userinfo = content[:at_idx]
        rest = content[at_idx + 1:]

        # 尝试 base64 解码 userinfo
        try:
            padding = 4 - len(userinfo) % 4
            if padding != 4:
                userinfo_decoded = base64.b64decode(userinfo + "=" * padding).decode()
            else:
                userinfo_decoded = base64.b64decode(userinfo).decode()
            if ":" in userinfo_decoded:
                method, password = userinfo_decoded.split(":", 1)
            else:
                method = "aes-256-cfb"
                password = userinfo_decoded
        except Exception:
            if ":" in userinfo:
                method, password = userinfo.split(":", 1)
            else:
                method = "aes-256-cfb"
                password = userinfo

        # server:port?plugin
        plugin = ""
        if "?" in rest:
            addr_part, query = rest.split("?", 1)
            qp = parse_qs(query)
            plugin = qp.get("plugin", [""])[0]
        else:
            addr_part = rest

        if ":" in addr_part:
            server, port_str = addr_part.rsplit(":", 1)
            port = int(port_str)
        else:
            return None

        kwargs = {"method": method, "password": password}
        if plugin:
            kwargs["plugin"] = plugin

        return Node(
            protocol="ss",
            server=server,
            port=port,
            name=frag,
            **kwargs
        )
    except Exception:
        return None


def parse_hysteria2_link(link: str) -> Node | None:
    """解析 hysteria2:// 链接"""
    try:
        content = link[len("hysteria2://"):]
        frag = ""
        if "#" in content:
            content, frag = content.rsplit("#", 1)
            frag = unquote(frag)

        at_idx = content.index("@")
        password = content[:at_idx]
        rest = content[at_idx + 1:]

        if "?" in rest:
            addr_part, query = rest.split("?", 1)
            params = parse_qs(query)
        else:
            addr_part = rest
            params = {}

        colon_idx = addr_part.rindex(":")
        server = addr_part[:colon_idx]
        port = int(addr_part[colon_idx + 1:])

        kwargs = {"password": password}
        for k, v in params.items():
            kwargs[k] = v[0] if len(v) == 1 else v

        return Node(
            protocol="hysteria2",
            server=server,
            port=port,
            name=frag,
            **kwargs
        )
    except Exception:
        return None


def parse_single_link(link: str) -> Node | None:
    """根据前缀分发解析"""
    link = link.strip().rstrip(",;")
    if link.startswith("vmess://"):
        return parse_vmess_link(link)
    elif link.startswith("vless://"):
        return parse_vless_link(link)
    elif link.startswith("trojan://"):
        return parse_trojan_link(link)
    elif link.startswith("ss://"):
        return parse_ss_link(link)
    elif link.startswith("hysteria2://") or link.startswith("hy2://"):
        return parse_hysteria2_link(link)
    return None


def _strip_yaml_tags(content: str) -> str:
    """
    移除 YAML 中的自定义标签，避免 SafeLoader 报 'could not determine a
    constructor for the tag' 错误。常见如 `!<str> 123`、`!!python/...`、`!local ...`。
    仅去掉标签 token，保留其后的值。
    """
    # verbatim 形式 !<xxx>
    content = re.sub(r"!<[^>\s]+>\s*", "", content)
    # 缩写形式 !!xxx 或 !xxx（出现在 key: 之后或序列项 - 之后）
    content = re.sub(r"(:\s*)!(?:![A-Za-z0-9_\-/]+|[A-Za-z0-9_\-/]+)\s+", r"\1", content)
    content = re.sub(r"(^\s*-\s*)!(?:![A-Za-z0-9_\-/]+|[A-Za-z0-9_\-/]+)\s+", r"\1", content, flags=re.M)
    return content


def parse_clash_yaml(content: str) -> list[Node]:
    """解析 Clash YAML 配置"""
    nodes = []
    try:
        try:
            data = yaml.safe_load(content)
        except yaml.constructor.ConstructorError:
            # 含自定义标签（如 !<str>）时，去除标签后重试
            data = yaml.safe_load(_strip_yaml_tags(content))
        if not data or "proxies" not in data:
            return nodes
        for proxy in data["proxies"]:
            name = proxy.get("name", "")
            ptype = proxy.get("type", "").lower()
            server = proxy.get("server", "")
            port = int(proxy.get("port", 0))
            if not server or not port:
                continue

            node = None
            if ptype == "vmess":
                node = Node("vmess", server, port, name,
                            uuid=proxy.get("uuid", ""),
                            alterId=proxy.get("alterId", 0),
                            cipher=proxy.get("cipher", "auto"),
                            network=proxy.get("network", "tcp"),
                            header_type=proxy.get("ws-headers", {}).get("Host", "") if ptype == "ws" else proxy.get("headers", {}).get("Host", ""),
                            path=proxy.get("ws-path", "") or proxy.get("grpc-service-name", ""),
                            tls="tls" if proxy.get("tls") or proxy.get("skip-cert-verify") else "",
                            sni=proxy.get("servername", ""),
                            )
            elif ptype == "vless":
                kwargs = {
                    "uuid": proxy.get("uuid", ""),
                    "encryption": proxy.get("packet-encoding", "none"),
                    "type": proxy.get("network", "tcp"),
                }
                for k in ("flow", "security", "sni", "fp", "pbk", "sid", "alpn",
                          "host", "path", "serviceName", "mode"):
                    if k in proxy:
                        kwargs[k] = proxy[k]
                node = Node("vless", server, port, name, **kwargs)
            elif ptype == "trojan":
                kwargs = {"password": proxy.get("password", "")}
                for k in ("sni", "type", "host", "path", "network"):
                    if k in proxy:
                        kwargs[k] = proxy[k]
                node = Node("trojan", server, port, name, **kwargs)
            elif ptype == "ss":
                kwargs = {
                    "method": proxy.get("cipher", "aes-256-cfb"),
                    "password": proxy.get("password", ""),
                }
                node = Node("ss", server, port, name, **kwargs)
            elif ptype in ("hysteria2", "hy2"):
                kwargs = {"password": proxy.get("password", "")}
                if "obfs" in proxy:
                    kwargs["obfs"] = proxy["obfs"]
                    kwargs["obfs-password"] = proxy.get("obfs-password", "")
                if "sni" in proxy:
                    kwargs["sni"] = proxy["sni"]
                node = Node("hysteria2", server, port, name, **kwargs)
            elif ptype == "hysteria":
                kwargs = {"password": proxy.get("password", "")}
                node = Node("hysteria", server, port, name, **kwargs)
            elif ptype == "tuic":
                kwargs = {
                    "uuid": proxy.get("uuid", ""),
                    "password": proxy.get("password", ""),
                }
                node = Node("tuic", server, port, name, **kwargs)

            if node:
                nodes.append(node)
    except Exception as e:
        print(f"[WARN] Clash YAML 解析失败: {e}")
    return nodes


def parse_v2ray_content(content: str) -> list[Node]:
    """解析 V2Ray 订阅（base64编码或明文链接列表）"""
    nodes = []
    # 先尝试 base64 解码
    try:
        cleaned = content.strip()
        padding = 4 - len(cleaned) % 4
        if padding != 4:
            cleaned += "=" * padding
        decoded = base64.b64decode(cleaned).decode("utf-8", errors="ignore")
        if "://" in decoded:
            content = decoded
    except Exception:
        pass

    # 提取所有代理链接
    for match in PROXY_URI_RE.finditer(content):
        link = match.group(0)
        node = parse_single_link(link)
        if node:
            nodes.append(node)
    return nodes


def parse_content(content: str, fmt: str = "auto") -> list[Node]:
    """根据格式解析内容"""
    if not content:
        return []
    if fmt == "auto":
        # 自动判断
        if "proxies:" in content[:2000] or "proxy-groups:" in content[:2000]:
            fmt = "clash"
        elif content.strip().startswith("vmess://") or "vless://" in content[:500] or "trojan://" in content[:500]:
            fmt = "v2ray"
        else:
            # 尝试 base64 解码后判断
            fmt = "v2ray"

    if fmt == "clash":
        return parse_clash_yaml(content)
    else:
        return parse_v2ray_content(content)


def fetch_all(scan_filter: set | None = None) -> list[Node]:
    """
    抓取上游源，返回合并节点列表。
    scan_filter: 本轮需扫描的源名称集合；None 表示全量扫描。
                 （源质量分级调度：低质量源降权后按间隔轮询）
    """
    all_nodes = []
    tier_skipped = 0
    for src in UPSTREAM_SOURCES:
        name = src["name"]
        url = src["url"]
        fmt = src["format"]
        if scan_filter is not None and name not in scan_filter:
            tier_skipped += 1
            continue
        print(f"[FETCH] {name} -> {url[:80]}...")
        try:
            content = fetch_url(url)
            if not content:
                print(f"  [SKIP] 内容为空")
                continue
            nodes = parse_content(content, fmt)
            for n in nodes:
                n.source = name
            print(f"  [OK] 解析到 {len(nodes)} 个节点")
            all_nodes.extend(nodes)
        except Exception as e:
            print(f"  [ERROR] {e}")
    if scan_filter is not None and tier_skipped:
        print(f"[TIER] 本轮降权跳过 {tier_skipped} 个低质量源（按间隔轮询中）")
    print(f"\n总计抓取: {len(all_nodes)} 个节点（去重前）")
    return all_nodes


if __name__ == "__main__":
    nodes = fetch_all()
    print(f"\n协议分布:")
    from collections import Counter
    proto_count = Counter(n.protocol for n in nodes)
    for p, c in proto_count.most_common():
        print(f"  {p}: {c}")
