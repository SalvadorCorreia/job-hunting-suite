# Plugins

The career-ops plugins this suite uses or is trying, with what each is for and how to set
it up. Checked against career-ops v1.41.0's registry (`plugins-registry/`, 14 plugins)
on 2026-12-01. A verdict is only given once a plugin has run for a while.

`bin/career-ops plugins.mjs available` lists the registry; `install <id>` installs one at
the commit the registry pins; `list` shows what is installed and which keys are missing.
Keys go in `career-data/.env`, settings in `career-data/config/plugins.yml`.

## In use or being set up

| Plugin | What for | Keys | Setup | Status |
|---|---|---|---|---|
| `job-alerts` (ours; registry PR #8238; `bin/local-plugin job-alerts https://github.com/SalvadorCorreia/career-ops-plugin-job-alerts`) | Indeed and LinkedIn alert emails, one lead per job with its title, company and place | the Gmail client + refresh token, free | [setup/05-mail.md](setup/05-mail.md), parts A to C; `bin/gmail-token` gets the token | In use since 2026-12-01: 38 jobs from a week of alerts, daily with the scan |
| `ntfy` (ours; registry PR #8240; `bin/local-plugin ntfy https://github.com/SalvadorCorreia/career-ops-plugin-ntfy`) | Phone notifications through ntfy.sh | a topic name you make up, free, no account | setup/05-mail.md, part C3 | In use since 2026-12-01 |
| `gmail` (bundled, and a registry successor) | Job links from a Gmail label; the successor can also propose statuses from replies | the same Gmail keys | [setup/05-mail.md](setup/05-mail.md) | Off: no titles for Indeed or LinkedIn alerts, so the title filter drops them all |
| `linkedin-alerts` | LinkedIn alert emails | the same Gmail keys | | Not needed: `job-alerts` reads LinkedIn alerts per job |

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
