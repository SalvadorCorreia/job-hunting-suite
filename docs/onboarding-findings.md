# Onboarding findings: what the kit adds, and what could go to career-ops

What the kit adds to career-ops' own setup, and whether each part would suit every
career-ops user. When the owner uses the setup every day and a friend has been through
it (roadmap phases K4 and K5), this file becomes one career-ops issue per "propose"
row (phase K6). Each claim about career-ops was checked against its `main` at the date
given; re-check before proposing.

| # | What the kit adds | career-ops today (checked 2026-12-07) | Verdict |
|---|---|---|---|
| F1 | **Gather first** (guide 2): one table of what to collect before the first session, where each file goes in `documents/`, and what to request early (the LinkedIn data export takes up to a day) | The first-run onboarding asks for the CV in chat; `intake` documents its `documents/` subfolders in `modes/intake.md`; `docs/SETUP.md` does not mention them | Propose: a short "before your first session" section in `docs/SETUP.md` |
| F2 | **Mail setup guide** (guide 5, parts A and B): a `+jobs` address, forwarding to a separate agent mailbox, filters, a read-only Gmail key with the "publish the app" step that stops the 7-day token expiry | Each mail plugin documents only its own OAuth setup | Propose, as planned (P16), after the `mailbox` mode (#8303) lands |
| F3 | **Linux timers that catch up** (`bin/install-schedule`): systemd user timers with `Persistent=true`, so a laptop asleep at 09:00 scans when it wakes | `docs/AUTOMATION.md` gives cron for Linux; it says itself that cron has no wake catch-up, and recommends launchd on macOS for that reason | Propose: a systemd user timer recipe next to the cron one |
| F4 | **Weekly prune**: `check-liveness.mjs` on the pipeline and the Evaluated rows every Monday, `close-stale.mjs` optional | Both scripts exist; `docs/AUTOMATION.md` has recipes for the scan, triage and the follow-up sweep, not for these | Propose after a few weeks of use: a recipe in `docs/AUTOMATION.md` |
| F5 | **Daily reports** (`bin/evaluate-run`): rank the day's new postings with a cheap model, then write reports for the top N with the batch runner | `rank-pipeline.mjs`, triage and `batch/batch-runner.sh` exist separately | Propose after a few weeks of use, with measured costs: a recipe that chains them |
| F6 | **NixOS wrapper** (`bin/nix-dev`): enters career-ops' dev shell from the career-ops folder, because on entry the shell pins npm Playwright in whatever folder it starts in | `docs/NIXOS.md` explains the pin and re-entering after `npm install`, not that starting the shell from another folder installs packages there | Propose: one paragraph in `docs/NIXOS.md` (docs fix, straight to a PR) |
| F7 | **Install a plugin from its repository** (`bin/local-plugin`), for a plugin waiting for registry review | `plugins.mjs add` installs approved plugins only; `new` scaffolds a local one; `trust` re-pins | Kit only: the registry review is career-ops' trust model, and the gap closes when a plugin is approved |
| F8 | **Plugin suggestions with reasons** (`docs/plugins.md`): for every plugin, who it suits, when to skip it, free-tier steps and what it sends out | The registry lists each plugin with a one-line description; `enable` shows a capability card | Propose after friends used it: "who it suits" and "what leaves your machine" lines in `docs/PLUGINS.md` |
| F9 | **Extras with on and off steps, and an agent guide** (`docs/extras.md`, `docs/agent-guide.md`) | Plugins are opt-in with a consent card (`plugins.mjs enable`); features outside plugins have no catalogue | Watch: propose only if friends find it the most useful part of the kit |
| F10 | **Data root refused inside a tracked git folder** (`bin/data-root`): a data root inside the kit's public repo is refused unless git ignores it | career-ops refuses a data root inside a Claude Code plugin copy, not inside a git repo where it could be committed | Propose if a friend hits it: a `doctor.mjs` warning when the data root is inside a git work tree that does not ignore it |
| F11 | **Auto-submit** (`bin/apply`) | Out of career-ops' core and registry by design (`docs/PLUGINS.md`, "Not a plugin") | Shelved (roadmap D5) |
| F12 | **A first day that ends with a result** (the quick start): install, the first-run chat, then one posting evaluated and one CV tailored, about 30 minutes | `docs/SETUP.md` ends at "Verify Setup"; the first-run chat ends with "You're all set" and offers a recurring scan | Propose after the trial: a "your first half hour" section in `docs/SETUP.md` |
| F13 | **What is set up, and what could come next** (`bin/kit-status`): read-only, from `doctor.mjs --json` plus files, timers and config; the agent guide runs it when the user asks for more | `doctor.mjs` checks the install and the profile files, not the optional parts (schedule, mail, plugins chosen, backups) | Watch: propose only if friends use it; it would be a `doctor.mjs --next` or a mode |

## The two onboardings side by side (2026-12-07)

| | career-ops | The kit |
|---|---|---|
| Install | `npx @santifer/career-ops init`, then open your AI CLI | the same command (quick start, step 1) |
| Profile | first-run chat: CV (paste, LinkedIn URL or interview), profile questions, 180+ companies to scan, "get to know you" questions, remembers the CLI | hands off to the same chat; in depth (optional): a gather-first table, `intake` on documents, `expand` for GitHub, reading `cv.md`, house rules, private facts |
| Searches | asks for keywords on top of the pre-configured portals | the same, then optional tuning |
| First result | not part of setup | the quick start ends with one evaluated posting and one tailored CV |
| Daily runs | a `/loop` or `/schedule` scan while a session is open, or cron (`docs/AUTOMATION.md`) | optional: systemd timers that catch up after sleep, the weekly prune, daily reports |
| Mail | each mail plugin documents its own OAuth | optional: one guide (mailboxes, filters, a read-only key, sorting) |
| Plugins | the registry, one line each | optional: who each suits, what it costs, what it sends out |
| What next | nothing after "You're all set" | `bin/kit-status` and a menu |

The kit does not repeat career-ops' onboarding: it hands over to the first-run chat and
adds what comes before it (gathering) and after it (a first result, automation, mail,
plugins). Its weak point was length: nine guides in a row. Since 2026-12-07 the path is
a 30-minute quick start, then a menu, with `bin/kit-status` saying what is open.

## Notes from trials

- 2026-12-05, clean-room run of guides 1 to 4 (the owner): a fresh `doctor.mjs`
  reports `cv.md` and `config/profile.yml` missing, which reads like a failure;
  guide 1 now says so. A data root set only in the environment did not reach the
  timers; fixed in `bin/install-schedule`.
