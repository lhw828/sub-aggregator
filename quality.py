"""
源质量分级与分级扫描调度模块

机制：
- 每轮运行记录各源的「抓取节点数 / 存活节点数」到 source_stats.json（随仓库持久化）
- 前 TIER_RECALC_EVERY 轮为暖机期，全量扫描所有源
- 此后每 10 轮自动重新分级：
  * 质量得分前 TOP_K_ALWAYS_SCAN 名 → 每轮（6 小时）都扫描
  * 其余有存活产出的源 → 每 POOR_SCAN_INTERVAL 轮扫描一次（降权）
  * 无存活产出 / 抓取失败的源 → 每 DEAD_SCAN_INTERVAL 轮扫描一次
- 新加入配置的源无历史数据 → 立即扫描收集数据
"""

import json
import os

from config import (
    OUTPUT_DIR, TOP_K_ALWAYS_SCAN, TIER_RECALC_EVERY,
    POOR_SCAN_INTERVAL, DEAD_SCAN_INTERVAL, QUALITY_HISTORY_RUNS,
    UPSTREAM_SOURCES,
)

STATS_FILE = os.path.join(OUTPUT_DIR, "source_stats.json")


def _all_source_names() -> list:
    return [s["name"] for s in UPSTREAM_SOURCES]


def load_stats() -> dict:
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"run_count": 0, "sources": {}, "tiers": {}}


def save_stats(stats: dict):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)


def _score(name: str, sources: dict) -> float:
    """
    质量得分 = 近期平均每轮存活节点数 × (0.5 + 0.5 × 抓取成功率)
    无历史数据的源返回 -1（视为新源，优先扫描）
    """
    hist = sources.get(name, [])
    if not hist:
        return -1.0
    alive_avg = sum(e.get("alive", 0) for e in hist) / len(hist)
    succ = sum(1 for e in hist if e.get("fetched", 0) > 0) / len(hist)
    return alive_avg * (0.5 + 0.5 * succ)


def compute_tiers(stats: dict) -> dict:
    """计算各源扫描间隔（轮数），返回 {name: interval}"""
    sources = stats.get("sources", {})
    names = _all_source_names()
    scores = {n: _score(n, sources) for n in names}
    # 按得分降序；无历史的新源排最前（优先收集数据）
    ranked = sorted(names, key=lambda n: -scores[n])
    tiers = {}
    for i, n in enumerate(ranked):
        if scores[n] < 0:
            tiers[n] = 1          # 新源：立即扫描
        elif i < TOP_K_ALWAYS_SCAN:
            tiers[n] = 1          # 质量前 K 名：每轮扫描
        elif scores[n] > 0:
            tiers[n] = POOR_SCAN_INTERVAL
        else:
            tiers[n] = DEAD_SCAN_INTERVAL
    return tiers


def decide_scan(stats: dict):
    """
    决定本轮要扫描哪些源。
    返回 (scan_names: set | None, intervals: dict)：
    - None 表示全量扫描（暖机期 / 尚未分级）
    """
    run_no = stats.get("run_count", 0) + 1
    tiers = stats.get("tiers") or {}
    if run_no <= TIER_RECALC_EVERY or not tiers:
        return None, tiers

    scan = set()
    intervals = {}
    for name in _all_source_names():
        iv = tiers.get(name)
        if iv is None:
            iv = 1  # 新源
            scan.add(name)
        elif iv <= 1:
            scan.add(name)
        elif run_no % iv == 0:
            scan.add(name)
        intervals[name] = iv
    return scan, intervals


def update_stats(stats: dict, run_entry: dict) -> dict | None:
    """
    记录本轮各源表现，并在达标时重新分级。
    run_entry: {source_name: {"fetched": int, "alive": int}}
    返回本次重算的 tiers（未到重算点则返回 None）
    """
    stats["run_count"] = stats.get("run_count", 0) + 1
    sources = stats.setdefault("sources", {})
    for name, e in run_entry.items():
        hist = sources.setdefault(name, [])
        hist.append({"fetched": e.get("fetched", 0), "alive": e.get("alive", 0)})
        if len(hist) > QUALITY_HISTORY_RUNS:
            del hist[:-QUALITY_HISTORY_RUNS]

    rc = stats["run_count"]
    if rc >= TIER_RECALC_EVERY and rc % TIER_RECALC_EVERY == 0:
        tiers = compute_tiers(stats)
        stats["tiers"] = tiers
        return tiers
    return None
