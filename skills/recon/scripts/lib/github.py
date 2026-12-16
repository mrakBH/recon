"""GitHub source — keyless via the public search API.

Unauthenticated search is rate-limited (~10 req/min) but one query per run is
fine. Surfaces repositories pushed within the window, ranked by stars.
Optional: set GITHUB_TOKEN to raise the rate limit.
"""

import os
import calendar
import datetime
import urllib.parse
from .http import get_json


def _iso_to_ts(iso):
    try:
        dt = datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
        return calendar.timegm(dt.timetuple())
    except Exception:
        return 0


def fetch(topic, since_ts, limit=20):
    since = datetime.datetime.fromtimestamp(since_ts, datetime.timezone.utc).strftime("%Y-%m-%d")
    q = urllib.parse.quote(f"{topic} is:public pushed:>={since}")
    url = (
        f"https://api.github.com/search/repositories?q={q}"
        f"&sort=stars&order=desc&per_page={limit}"
    )
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = get_json(url, headers=headers)
    items = []
    if not isinstance(data.get("items"), list):
        raise ValueError("unexpected GitHub response")
    for r in data.get("items", []):
        pushed = _iso_to_ts(r.get("pushed_at", ""))
        if r.get("private") or pushed < since_ts:
            continue
        owner = (r.get("owner") or {}).get("login", "")
        stars = int(r.get("stargazers_count") or 0)
        lang = r.get("language") or ""
        items.append(
            {
                "source": "GitHub",
                "title": r.get("full_name", ""),
                "url": r.get("html_url", ""),
                "score": stars,
                "comments": 0,  # Open issues are not comments.
                "created": pushed,
                "author": owner,
                "snippet": (r.get("description") or "").strip()[:280],
                "extra": f"★{stars}" + (f" · {lang}" if lang else ""),
            }
        )
    return items
