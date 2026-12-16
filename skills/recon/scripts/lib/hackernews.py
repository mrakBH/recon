"""Hacker News source — keyless via the Algolia search API.

Reliable, fast, no auth. Filters to stories created within the window.
"""

import urllib.parse
from .http import get_json


def fetch(topic, since_ts, limit=25):
    q = urllib.parse.quote(topic)
    url = (
        f"https://hn.algolia.com/api/v1/search?query={q}"
        f"&tags=story&numericFilters=created_at_i>{int(since_ts)}"
        f"&hitsPerPage={limit}"
    )
    data = get_json(url)
    items = []
    if not isinstance(data.get("hits"), list):
        raise ValueError("unexpected HN response")
    for h in data.get("hits", []):
        oid = h.get("objectID")
        hn_url = f"https://news.ycombinator.com/item?id={oid}"
        items.append(
            {
                "source": "Hacker News",
                "title": (h.get("title") or h.get("story_title") or "").strip(),
                "url": h.get("url") or hn_url,
                "score": int(h.get("points") or 0),
                "comments": int(h.get("num_comments") or 0),
                "created": float(h.get("created_at_i") or 0),
                "author": h.get("author", ""),
                "snippet": (h.get("story_text") or "").strip()[:280],
                "extra": hn_url,
            }
        )
    return items
