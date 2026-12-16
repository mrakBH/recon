"""Engagement scoring + cross-source ranking + dedupe.

Each source's raw engagement (score + 2×comments) is log-normalized to 0–100
within that source, so a hot Reddit thread and a hot HN story are comparable
even though their raw numbers live on different scales. Then everything is
merged, deduped by title, and sorted by normalized engagement.
"""

import math
import re


def _raw(it):
    return max(0, int(it.get("score") or 0) + 2 * int(it.get("comments") or 0))


def _normalize(items):
    if not items:
        return
    mx = max((_raw(it) for it in items), default=0)
    denom = math.log1p(mx) if mx > 0 else 1.0
    for it in items:
        it["engagement"] = round(100 * math.log1p(_raw(it)) / denom, 1)


def _key(it):
    t = re.sub(r"\W+", "", (it.get("title") or "").lower())
    return t or (it.get("url") or "")


def rank(by_source):
    merged = []
    for items in by_source.values():
        _normalize(items)
        merged.extend(items)
    seen = set()
    out = []
    for it in sorted(merged, key=lambda x: x.get("engagement", 0), reverse=True):
        k = _key(it)
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out
