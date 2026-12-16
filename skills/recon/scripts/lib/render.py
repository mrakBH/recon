"""Render ranked items into a compact markdown brief for the agent to synthesize."""

import datetime
import html
import re


def _clean(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _age(created):
    try:
        days = (datetime.datetime.now(datetime.timezone.utc)
                - datetime.datetime.fromtimestamp(float(created), datetime.timezone.utc)).days
        if days <= 0:
            return "today"
        if days == 1:
            return "1d ago"
        return f"{days}d ago"
    except Exception:
        return ""


def render(topic, days, items, limit=25):
    lines = []
    lines.append(f"# recon · {topic} · last {days} days")
    lines.append(
        f"_{len(items)} ranked results, ranked within each source "
        f"(points and comments, or stars for GitHub)._\n"
    )
    for i, it in enumerate(items[:limit], 1):
        meta = " · ".join(
            x
            for x in [
                it.get("source", ""),
                it.get("extra", ""),
                f"▲{it.get('score', 0)}",
                f"💬{it.get('comments', 0)}",
                _age(it.get("created", 0)),
                f"eng {it.get('engagement', 0)}",
            ]
            if x
        )
        lines.append(f"{i}. **{_clean(it.get('title', ''))}**")
        lines.append(f"   {it.get('url', '')}")
        lines.append(f"   {meta}")
        snip = _clean(it.get("snippet", ""))
        if snip:
            lines.append(f"   > {snip}")
        lines.append("")
    return "\n".join(lines)
