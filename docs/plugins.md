# Plugins

The career-ops plugins the kit's owner uses or tried, with what each is for and how to
set it up. Plugins install into career-ops itself (your data folder) and keep working
without the kit. Checked against the career-ops registry on `main` (`plugins-registry/`,
15 plugins) on 2026-12-07. A verdict is only given once a plugin has run for a while.

In the career-ops folder: `node plugins.mjs available` lists the registry;
`node plugins.mjs add <id>` installs one at the commit the registry approved;
`node plugins.mjs list` shows what is installed and which keys are missing. Keys go in
`.env` in your data folder, settings in `config/plugins.yml`. career-ops' own guide:
its `docs/PLUGINS.md`.

## In use

| Plugin | What for | Keys | Setup | Status |
|---|---|---|---|---|
| `job-alerts` (the owner's; registry PR #8238; until it merges, `bin/local-plugin job-alerts https://github.com/SalvadorCorreia/career-ops-plugin-job-alerts` in the kit folder) | Indeed and LinkedIn alert emails, one lead per job with its title, company and place | the Gmail client + refresh token, free | [setup/05-mail.md](setup/05-mail.md), parts A to C; `bin/gmail-token` gets the token | In daily use since 2026-12-01 |
| `ntfy` (the owner's; registry PR #8240; until it merges, `bin/local-plugin ntfy https://github.com/SalvadorCorreia/career-ops-plugin-ntfy`) | Phone notifications through ntfy.sh, counts only | a topic name you make up, free, no account | setup/05-mail.md, part C3 | In daily use since 2026-12-01 |
| `gmail` (bundled, and a registry successor) | Job links from a Gmail label; the successor can also propose statuses from replies | the same Gmail keys | [setup/05-mail.md](setup/05-mail.md) | Off: no titles for Indeed or LinkedIn alerts, so the title filter drops them all |
| `linkedin-alerts` | LinkedIn alert emails | the same Gmail keys | | Not needed: `job-alerts` reads LinkedIn alerts per job |

## Worth a look

| Plugin | What for | Keys | Note |
|---|---|---|---|
| `google-calendar` | Upcoming interview events into the pipeline | its own Google OAuth client and token (the same Cloud project works) | For interviews ([setup/08-interviews.md](setup/08-interviews.md)) |
| `keenable` | Searches employers' own ATS pages on demand | none | A `search` hook: you run it per query; it does not scan daily |
| `docx` | Exports `cv.md` as an ATS-friendly Word file | none | When an employer asks for .docx |
| `recruiter-signal` | Which agencies post roles in your niche, from your own scan history | none | Local, no network. On `main`, not yet in a release |

## Not used here

| Plugin | Why |
|---|---|
| `obsidian` | No Obsidian in this setup |
| `commute` | Needs your own routing server (OSRM or Valhalla) |
| `startup-boards` | YC, Getro, Consider: mostly US roles |
| `exa`, `tavily`, `serper` | Paid web search with free tiers; not needed while the scanned boards cover the market. If one is added, its row gets steps to get the free key |
| `outlook-interviews` | Outlook mail only |
| `markdown`, `workspace-mcp` | No need so far |
