"""Read Reddit search results and respect source access errors."""
import time
import urllib.parse
from .http import get_json


def fetch(topic, since_ts, limit=25):
    q = urllib.parse.quote(topic)
    window = "month" if since_ts >= time.time() - 31 * 86400 else "all"
    url = f"https://www.reddit.com/search.json?q={q}&sort=top&t={window}&limit={limit}&raw_json=1"
    data = get_json(url)
    children = data["data"]["children"]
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
    return items
