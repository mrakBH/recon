![recon](cover.jpg)

# /recon

Rank public posts and repositories for a topic, then inspect the sources before writing a brief. Uses Python 3.10+ and its standard library.

```sh
python3 skills/recon/scripts/recon.py "local inference" --sources hackernews,github --days 14 --limit 5 --json
python3 -m unittest
```

## Reading a result

Each source is scored separately. Points plus twice the comment count are log-scaled relative to the strongest item in that source. GitHub uses total stars for public repos pushed in the window. Issues do not count as comments. A score of 100 may represent a single result in a small sample. It cannot establish consensus or growth.

JSON includes an errors object. Exit status 1 means every requested source failed. Partial results retain status 0 and emit diagnostics on stderr. A source may limit access or return a subset. TLS verification stays enabled. Check your system trust store if it fails. With an optional GITHUB_TOKEN the client sends credentials only to the GitHub API and declines redirects.

## Install

**Claude Code**:
```
/plugin marketplace add mrakBH/recon
/plugin install recon
```

**Clients that support [Agent Skills](https://agentskills.io):**
```
npx skills add mrakBH/recon -g
```
(`-g` installs globally for your user; drop it to scope per-project.)

**Manual:** copy `skills/recon/` into your harness's skills directory.

## Sources

| Source | Signal | Auth |
|--------|--------|------|
| **Reddit** | Recent posts, upvotes and comment counts | none |
| **Hacker News** | Stories, points and comment counts (Algolia) | none |
| **GitHub** | What's being built — repos active in-window, ranked by stars | none (optional `GITHUB_TOKEN`) |

Each source is normalized to a 0–100 engagement score so a hot Reddit thread and
a hot HN story are comparable, then merged, deduped, and ranked.

## CLI

```bash
python3 skills/recon/scripts/recon.py "<topic>" --days 30
#   --days N       lookback window (default 30)
#   --sources …    reddit,hackernews,github (default all)
#   --limit N      max ranked results (default 25)
#   --json         raw JSON instead of markdown
```

No dependencies — pure Python stdlib (3.10+).

## Extend it

Each source is one file in `skills/recon/scripts/lib/` exposing
`fetch(topic, since_ts, limit) -> list[dict]`. Add a module, register it in
`recon.py`'s `SOURCES`, and it joins the ranking. PRs for new keyless sources
welcome.

---

Part of **[Grimoire](https://github.com/mrakBH/grimoire)** — skills, agents &
spells for your AI coding agent. recon is free and open. The full grimoire
(261 skills, 64 agents, 84 commands) → [grimoire-dv1.pages.dev](https://grimoire-dv1.pages.dev).

[Telegram](https://t.me/mrak_dev) · [X](https://x.com/ISKIN_GG) · [Instagram](https://www.instagram.com/iskin_db)

MIT © ISKIN
