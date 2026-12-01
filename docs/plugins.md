# Plugins

The career-ops plugins this suite uses or is trying, with what each is for and how to set
it up. Checked against career-ops v1.41.0's registry (`plugins-registry/`, 14 plugins)
on 2026-12-01. A verdict is only given once a plugin has run for a while; until then the
row says "trying" or "not tried".

`bin/career-ops plugins.mjs available` lists the registry; `install <id>` installs one at
the commit the registry pins; `list` shows what is installed and which keys are missing.
Keys go in `career-data/.env`, settings in `career-data/config/plugins.yml`.

## In use or being set up

| Plugin | What for | Keys | Setup | Status |
|---|---|---|---|---|
| `gmail` (registry, supersedes the bundled one) | Job alert emails from a Gmail label into the pipeline. Optional `replies: true`: employer replies become status proposals you accept in `reply-watch.mjs` | Google OAuth client + refresh token, free | [mail-setup.md](mail-setup.md), parts A to C; `bin/gmail-token` gets the token | Being set up |
| `linkedin-alerts` | LinkedIn alert emails, tracking links turned into job links | the same three Gmail keys | mail-setup.md, part C3 | Not tried |

## Worth a look

| Plugin | What for | Keys | Note |
|---|---|---|---|
| `google-calendar` | Upcoming interview events into the pipeline | its own Google OAuth client and token (the same Cloud project works) | For phase 4 (interviews) |
| `keenable` | Searches employers' own ATS pages on demand | none | A `search` hook: you run it per query; it does not scan daily |
| `docx` | Exports `cv.md` as an ATS-friendly Word file | none | When an employer asks for .docx |

## Not used here

| Plugin | Why |
|---|---|
| `obsidian` | No Obsidian in this setup |
| `commute` | Needs your own routing server (OSRM or Valhalla) |
| `startup-boards` | YC, Getro, Consider: mostly US roles |
| `exa`, `tavily`, `serper` | Paid web search with free tiers; not needed while the scanned boards cover the market. If one is added, its row gets steps to get the free key (roadmap rule 7) |
| `outlook-interviews` | Outlook mail only |
| `markdown`, `workspace-mcp` | No need so far |
