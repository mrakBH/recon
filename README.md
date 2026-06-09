# /recon

**An AI-agent research tool that reads people, not editors.**

`recon <topic>` searches the social web for any topic over a recent window,
ranks results by **real engagement** — upvotes, comments, stars — and your agent
synthesizes them into one tight brief. Google aggregates editors; recon reads
what real people actually engaged with, this month.

Zero config. **Reddit, Hacker News and GitHub work immediately, no API keys.**

```
/recon nvidia earnings reaction
/recon rust async runtimes
/recon <a person, a product, a trend>
```

---

## Install

**Claude Code** (recommended — auto-updates via marketplace):
```
/plugin marketplace add mrakBH/recon
/plugin install recon
```

**Codex · Cursor · Copilot · Gemini CLI · 50+ [Agent Skills](https://agentskills.io) hosts:**
```
npx skills add mrakBH/recon -g
```
(`-g` installs globally for your user; drop it to scope per-project.)

**Manual:** copy `skills/recon/` into your harness's skills directory.

## Why

Catching up on a fast-moving topic? The community figured it out weeks before
the training data did. Before a meeting, a sales call, a buying decision, or
building anything — `recon` tells you what people are *actually* saying right now,
ranked by what they actually engaged with.

## Sources

| Source | Signal | Auth |
|--------|--------|------|
| **Reddit** | The unfiltered take — top posts & comments, scored by upvotes | none |
| **Hacker News** | The developer consensus — points & comment volume (Algolia) | none |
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

Telegram · [X](https://x.com/ISKIN_GG) · [Instagram](https://www.instagram.com/iskin_db)

MIT © ISKIN
