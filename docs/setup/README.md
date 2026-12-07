# Setting up career-ops with the kit

**Start with the [quick start](00-quick-start.md)**: about 30 minutes from nothing to
your first evaluated posting and tailored CV. That is enough to use career-ops.

Everything else is optional, in any order, whenever you want it. To see what is set up
and what you could add:

```sh
bin/kit-status        # in the kit folder; reads only, costs nothing
```

Or let your agent lead: open your AI CLI in the kit folder and say "set me up, following
docs/agent-guide.md". It starts with the quick start and, after that, offers the rest
only when you ask.

## More setup

Pick what you want. Each guide says how long it takes and what you have at the end.

| Topic | What you get | Time | Tokens, and what runs on its own |
|---|---|---|---|
| [Install, in detail](01-install.md) | other systems, NixOS, where your data lives, working with career-ops | as needed | none |
| [Your profile, in depth](02-profile.md) | your documents read in (diplomas, LinkedIn, what other AIs know about you, GitHub), every fact confirmed by you, house rules for your CVs, private facts kept out | 1-2 h | an agent session |
| [Searches](03-searches.md) | your roles, places and boards tuned, beyond what the first chat set up | 20 min | none: the scan is code |
| [Daily runs](04-daily-run.md) | the scan every morning; on Linux, timers that catch up after sleep, a weekly prune, optional daily reports | 5 min | the scan runs on its own, no tokens; daily reports about $0.12 each |
| [Mail](05-mail.md) | job alert emails as leads; employer replies sorted every morning; phone alerts | 30 min | alerts: none; sorting: one agent session a day that labels your mail on its own |
| [Evaluate and tailor CVs](06-evaluate-and-cv.md) | batch evaluation, CV options, finding things later | per job | an agent session |
| [Apply and track](07-apply-and-track.md) | forms filled by career-ops (you press Submit), the tracker, follow-ups | per job | an agent session |
| [Interviews](08-interviews.md) | company research, a prep plan, practice and debriefs | per interview | an agent session |
| [Keep it running](09-maintain.md) | updates, backups, privacy, and when to delete the kit | monthly | none |

Optional features with exact on and off steps: [`../extras.md`](../extras.md). Plugins,
with who each suits and what it sends out: [`../plugins.md`](../plugins.md).
Auto-submitting applications is shelved: [`10-auto-apply.md`](10-auto-apply.md) is kept
only for anyone who already set it up.

**Trying the kit out:** do the quick start, then one topic from the menu. Time each part
and write down every step that confused you or failed, with the command and its output.

## Words used in these guides

- **career-ops**: the job-search system you install first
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

- `bin/kit-status` in the kit folder says what is set up and what each next step is.
- `node doctor.mjs` in the career-ops folder checks the install and says what is
  missing.
- career-ops' own docs, in its `docs/` folder: `SETUP.md`, `FAQ.md`, `SCRIPTS.md`.
