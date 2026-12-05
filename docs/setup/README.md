# Setting up the suite

Follow these in order. Each guide says how long it takes and what you have at the end.
Only 1 to 3 are needed to start; the rest add automation one piece at a time.

**Trying the suite out (December 2026):** do 1 to 4 and 6 to 8. Skip 5 (its sorting mode
is not in a career-ops release yet, so it needs a branch checkout) and 10 (in testing).
Write down every step that confused you or failed, with the command and its output.

| # | Guide | Time | You get |
|---|---|---|---|
| 1 | [Install](01-install.md) | 15 min | career-ops running from this folder, your data in `career-data/` |
| 2 | [Your profile](02-profile.md) | 30-60 min | `cv.md` and the profile, built from your CV and LinkedIn, every fact reviewed by you |
| 3 | [Searches](03-searches.md) | 20 min | `portals.yml` with your roles, places and boards; a first scan |
| 4 | [Daily runs](04-daily-run.md) | 5 min | the scan every morning (Linux timer; macOS and Windows links) |
| 5 | [Mail](05-mail.md) | 30 min, optional | job alert emails as leads, employer replies sorted, phone alerts |
| 6 | [Evaluate and tailor CVs](06-evaluate-and-cv.md) | per job | a report per posting and a one-page CV checked against your facts |
| 7 | [Apply and track](07-apply-and-track.md) | per job | forms filled (you press Submit), the tracker, follow-ups |
| 8 | [Interviews](08-interviews.md) | per interview | company research, a prep plan, practice and debriefs |
| 9 | [Keep it running](09-maintain.md) | monthly | updates, backups, privacy |
| 10 | [Auto-apply](10-auto-apply.md) | 15 min, optional | forms filled from stored answers; sent only if you turn it on (in testing) |

Plugins used along the way: [`../plugins.md`](../plugins.md).

## Words used in these guides

- **career-ops**: the job-search system this suite wraps
  ([career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops)). It lives in
  `vendor/career-ops`, pinned to a tested version (a release, or a newer `main` commit).
- **Data root**: `career-data/`, the folder with everything personal: profile, tracker,
  reports, CVs, keys. Git ignores it, so it never enters this repository.
- **Agent session**: your AI CLI (Claude Code, Codex, ...) opened with `bin/agent`. You
  talk to it in plain words ("evaluate this posting: <url>"); it runs career-ops' modes.
- **Mode**: one career-ops workflow (`scan`, `oferta`, `pdf`, `apply`, `mailbox`, ...),
  described in `vendor/career-ops/modes/<name>.md`.

## Help

- `bin/career-ops doctor.mjs` checks the install and says what is missing.
- career-ops' own docs: `vendor/career-ops/docs/` (`SETUP.md`, `FAQ.md`, `SCRIPTS.md`).
