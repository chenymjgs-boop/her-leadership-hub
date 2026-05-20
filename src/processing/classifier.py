"""Client-relevance ranking + pillar grouping helpers (her v1).

Three client segments:
  - women_growth        — 个人层面
  - women_leadership    — 组织层面
  - gender_partnership  — 跨性别合作

Weights come from .env: WEIGHT_WOMEN_GROWTH / WEIGHT_WOMEN_LEADERSHIP /
WEIGHT_GENDER_PARTNERSHIP. Defaults all 1.0 (leadership 1.2 by default).
"""
from __future__ import annotations

import os
from collections import defaultdict
from typing import Dict, List

from .analyzer import AnalyzedItem


CLIENT_SEGMENTS = ("women_growth", "women_leadership", "gender_partnership")
CLIENT_LABELS_ZH = {
    "women_growth":        "女性成长",
    "women_leadership":    "女性领导力",
    "gender_partnership":  "性别伙伴关系",
}


def _weights() -> Dict[str, float]:
    return {
        "women_growth":        float(os.getenv("WEIGHT_WOMEN_GROWTH",        "1.0")),
        "women_leadership":    float(os.getenv("WEIGHT_WOMEN_LEADERSHIP",    "1.2")),
        "gender_partnership":  float(os.getenv("WEIGHT_GENDER_PARTNERSHIP",  "1.0")),
    }


def client_score(item: AnalyzedItem, weights: Dict[str, float] | None = None) -> float:
    w = weights or _weights()
    return (
        item.relevance_women_growth        * w["women_growth"]
        + item.relevance_women_leadership  * w["women_leadership"]
        + item.relevance_gender_partnership * w["gender_partnership"]
    )


def top_client(item: AnalyzedItem) -> str | None:
    pairs = [
        ("women_growth",        item.relevance_women_growth),
        ("women_leadership",    item.relevance_women_leadership),
        ("gender_partnership",  item.relevance_gender_partnership),
    ]
    best_key, best_score = max(pairs, key=lambda x: x[1])
    return best_key if best_score > 0 else None


def rank_by_relevance(
    items: List[AnalyzedItem],
    weights: Dict[str, float] | None = None,
) -> List[AnalyzedItem]:
    w = weights or _weights()
    return sorted(
        items,
        key=lambda a: (client_score(a, w), a.rigor_score, a.overall_relevance),
        reverse=True,
    )


def group_by_pillar(items: List[AnalyzedItem]) -> Dict[str, List[AnalyzedItem]]:
    """Bucket items by pillar (research / corporate / policy).
    An item may appear in multiple buckets if it has multiple pillars.
    Items with empty pillars list go into 'unclassified'."""
    buckets: Dict[str, List[AnalyzedItem]] = defaultdict(list)
    for a in items:
        if not a.pillars:
            buckets["unclassified"].append(a)
            continue
        for p in a.pillars:
            buckets[p].append(a)
    return dict(buckets)


def split_competitors(
    items: List[AnalyzedItem],
) -> tuple[List[AnalyzedItem], List[AnalyzedItem]]:
    comp = [a for a in items if a.raw.is_competitor]
    reg = [a for a in items if not a.raw.is_competitor]
    return comp, reg
