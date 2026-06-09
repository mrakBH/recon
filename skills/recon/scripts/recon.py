#!/usr/bin/env python3
"""recon — research what people actually say about any topic, recently.

Searches Reddit, Hacker News and GitHub in parallel (all keyless), scores
results by real engagement, dedupes, and prints a ranked brief that an AI
agent synthesizes into a short answer.

    python3 recon.py "nvidia earnings reaction" --days 30
    python3 recon.py "rust async runtimes" --sources hackernews,github --json

Zero config. No API keys required for the core sources. Optional GITHUB_TOKEN
raises the GitHub rate limit. New sources are just another module in lib/.
"""

import os
import sys
import time
import json as _json
import argparse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib import reddit, hackernews, github, rank, render  # noqa: E402

SOURCES = {
    "reddit": reddit.fetch,
    "hackernews": hackernews.fetch,
    "github": github.fetch,
}
DEFAULT_SOURCES = "reddit,hackernews,github"


def parse_args(argv):
    ap = argparse.ArgumentParser(prog="recon", description="Recent multi-source research.")
    ap.add_argument("topic", nargs="+", help="the topic / person / product to research")
    ap.add_argument("--days", type=int, default=30, help="lookback window (default 30)")
    ap.add_argument("--limit", type=int, default=25, help="max results to print")
    ap.add_argument("--sources", default=DEFAULT_SOURCES,
                    help=f"comma list from {','.join(SOURCES)} (default all)")
    ap.add_argument("--json", action="store_true", help="emit raw JSON instead of markdown")
    return ap.parse_args(argv)


def run(topic, days, sources):
    since = time.time() - days * 86400
    chosen = [s.strip() for s in sources.split(",") if s.strip() in SOURCES]
    if not chosen:
        chosen = list(SOURCES)
    results = {}
    with ThreadPoolExecutor(max_workers=len(chosen)) as ex:
        futures = {ex.submit(SOURCES[s], topic, since): s for s in chosen}
        for fut in futures:
            src = futures[fut]
            try:
                results[src] = fut.result(timeout=22) or []
            except Exception:
                results[src] = []
    return results


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    topic = " ".join(args.topic)
    results = run(topic, args.days, args.sources)
    items = rank.rank(results)

    if args.json:
        print(_json.dumps(
            {"topic": topic, "days": args.days, "items": items},
            ensure_ascii=False, indent=2,
        ))
        return 0

    print(render.render(topic, args.days, items, args.limit))
    counts = " · ".join(f"{s}:{len(v)}" for s, v in results.items())
    print(f"\n<!-- recon sources → {counts} | {len(items)} ranked -->")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
