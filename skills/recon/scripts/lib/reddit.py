"""Reddit source — keyless. Public search JSON with a browser UA + host fallback.

Reddit aggressively blocks non-browser / datacenter requests. We send a
browser User-Agent and try both www and old hosts; `raw_json=1` keeps text
un-escaped. On a normal residential machine this returns results; when Reddit
blocks (e.g. CI / datacenter IPs) we return [] and the other sources carry the
run. Never raises.
"""

import urllib.parse
from .http import get_json

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def fetch(topic, since_ts, limit=25):
    q = urllib.parse.quote(topic)
    for host in ("www.reddit.com", "old.reddit.com"):
        url = (
            f"https://{host}/search.json?q={q}"
            f"&sort=top&t=month&limit={limit}&raw_json=1"
        )
        data = get_json(url, headers={"User-Agent": BROWSER_UA})
        children = (data or {}).get("data", {}).get("children", [])
        if not children:
            continue
        items = []
        for child in children:
            d = child.get("data", {})
            created = float(d.get("created_utc", 0) or 0)
            if created < since_ts:
                continue
            items.append(
                {
                    "source": "Reddit",
                    "title": d.get("title", "").strip(),
                    "url": "https://www.reddit.com" + d.get("permalink", ""),
                    "score": int(d.get("score", 0) or 0),
                    "comments": int(d.get("num_comments", 0) or 0),
                    "created": created,
                    "author": d.get("author", ""),
                    "snippet": (d.get("selftext", "") or "").strip()[:280],
                    "extra": f"r/{d.get('subreddit', '')}",
                }
            )
        if items:
            return items
    return []
