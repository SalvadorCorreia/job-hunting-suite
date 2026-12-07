# Setting up career-ops with the kit

Follow these in order. Each guide says how long it takes and what you have at the end.
Only 1 to 3 are needed to start; the rest add automation one piece at a time.

Or let your agent lead: open your AI CLI in the kit folder and say "set me up with
docs/setup, following docs/agent-guide.md". After guide 1 it sends you to a session in
the career-ops folder, where career-ops' own modes take over.

| # | Guide | Time | You get |
|---|---|---|---|
| 1 | [Install](01-install.md) | 15 min | career-ops in its own folder, and the kit pointed at it |
| 2 | [Your profile](02-profile.md) | 1-2 h | `cv.md` and the profile, built from everything you gathered, every fact reviewed by you |
| 3 | [Searches](03-searches.md) | 20 min | `portals.yml` with your roles, places and boards; a first scan |
| 4 | [Daily runs](04-daily-run.md) | 5 min | the scan every morning |
| 5 | [Mail](05-mail.md) | 30 min, optional | job alert emails as leads, employer replies sorted, phone alerts |
| 6 | [Evaluate and tailor CVs](06-evaluate-and-cv.md) | per job | a report per posting and a one-page CV checked against your facts |
| 7 | [Apply and track](07-apply-and-track.md) | per job | forms filled (you press Submit), the tracker, follow-ups |
| 8 | [Interviews](08-interviews.md) | per interview | company research, a prep plan, practice and debriefs |
| 9 | [Keep it running](09-maintain.md) | monthly | updates, backups, privacy, and when to delete the kit |
| 10 | [Auto-apply](10-auto-apply.md) | 15 min, optional | forms filled from stored answers; sent only if you turn it on (in testing) |

Optional features and how to turn each on and off: [`../extras.md`](../extras.md).
Plugins used along the way: [`../plugins.md`](../plugins.md).

**Trying the kit out (December 2026):** do 1 to 4 and 6 to 8. Skip 5's part E (its
sorting mode is not in a career-ops release yet, so it needs a branch checkout) and 10
(in testing). Write down every step that confused you or failed, with the command and
its output.

## Words used in these guides

- **career-ops**: the job-search system you install in guide 1
  ([career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops)). "The
  career-ops folder" is where you installed it; commands like `node scan.mjs` run
  there.
- **Data folder**: everything personal: profile, tracker, reports, CVs, keys. By
  default the career-ops folder itself (its git ignores your files); `bin/data-root`
  prints it. Paths like `data/applications.md` are inside it.
- **The kit**: this repository. Commands starting with `bin/` run from its folder.
- **Agent session**: your AI CLI (Claude Code, Codex, ...) opened in the career-ops
  folder. You talk to it in plain words ("evaluate this posting: <url>"); it runs
  career-ops' modes.
- **Mode**: one career-ops workflow (`scan`, `oferta`, `pdf`, `apply`, ...), described in
  `modes/<name>.md` in the career-ops folder.

## Help

- `node doctor.mjs` in the career-ops folder checks the install and says what is
  missing.
- career-ops' own docs, in its `docs/` folder: `SETUP.md`, `FAQ.md`, `SCRIPTS.md`.
