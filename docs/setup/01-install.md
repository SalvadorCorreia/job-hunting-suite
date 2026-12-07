# 1. Install

About 15 minutes. At the end, career-ops runs on your machine from its own folder, and
this kit knows where it is.

You keep career-ops and your data. The kit is only the path there, plus extras you may
turn on later ([`../extras.md`](../extras.md)); if you use no extra, you can delete the
kit when you are done.

## You need

- git and **Node.js 22.13 or newer** (`node --version`).
- An AI CLI: [Claude Code](https://claude.com/claude-code) is what this kit is tested
  with; career-ops also supports Codex, OpenCode, Gemini, Antigravity and others
  (career-ops' `docs/SUPPORTED_CLIS.md`). A subscription is enough; no API key. On a
  tight budget, career-ops' `docs/FREE_TIER.md` runs it on a free tier.
- Linux, macOS or Windows. The kit's timers are Linux only; career-ops has recipes for
  macOS and Windows ([4. Daily runs](04-daily-run.md)).

## Steps

1. **Install career-ops** in the folder that should hold it (your home folder is fine).
   The installer clones the newest release into `./career-ops` and installs what it
   needs:

   ```sh
   cd ~
   npx @santifer/career-ops init
   cd career-ops
   npx playwright install chromium    # for PDF CVs and form filling
   node doctor.mjs
   ```

   On a fresh install `doctor.mjs` says your CV and profile are missing: guide 2 creates
   them. Anything else it marks ✗ needs fixing now. On Fedora, Arch and other
   non-Debian systems, Chromium may need system libraries; `doctor.mjs` says which.
   To clone by hand instead: career-ops' `docs/SETUP.md`, "Advanced".

2. **Get the kit** next to it, and tell the kit where career-ops is:

   ```sh
   git clone https://github.com/SalvadorCorreia/job-hunting-suite ~/job-hunting-suite
   cd ~/job-hunting-suite
   mkdir -p ~/.config/job-hunting-suite
   echo "career_ops: ~/career-ops" >> ~/.config/job-hunting-suite/config.yaml
   bin/career-ops-dir      # prints your career-ops folder
   bin/data-root           # prints your data folder (next section)
   ```

## Where your data lives

By default, in the career-ops folder itself. career-ops' git ignores your files there
(`cv.md`, `config/profile.yml`, `data/`, `reports/`, `output/`, ...), and its updater
keeps them.

To keep them in a folder of their own (easier to back up, or to keep in a private git
repository), follow "Step 0: move your data into its own folder" in career-ops'
`docs/BACKUP_STRATEGIES.md`: it moves the files and writes a `.career-ops-data` marker
into the career-ops folder. career-ops and the kit both read that marker. Don't put the
data inside the kit's folder: the kit is meant to be deletable.

## Working with career-ops

Everything happens in the career-ops folder:

- `cd ~/career-ops && claude` (or `codex`, ...) opens an agent session. You talk to it
  in plain words ("evaluate this posting: <url>"); it runs career-ops' modes. On the
  first launch it walks you through setup (guide 2).
- `node <script>.mjs` runs one career-ops script, without an agent and without tokens:
  `node scan.mjs`, `node find.mjs <company>`.

The kit has the same two as shortcuts that work from any folder: `bin/agent` and
`bin/career-ops <script>.mjs`. The extras use them.

## NixOS

`npx playwright install` cannot work on NixOS: the browsers it downloads do not start
there. Follow career-ops' `docs/NIXOS.md`: its flake dev shell provides Node and
browsers built for NixOS. The kit's `bin/nix-dev <command>` runs a command inside that
shell, entered from the career-ops folder, and `bin/install-schedule` (guide 4) uses it
for every timer. Don't run `nix develop` from another folder: on entry the shell pins
npm Playwright in the folder it starts in. After any `npm install`, leave the shell and
enter it again so the pin is restored. `bin/nix-dev` also drops
`LD_LIBRARY_PATH`: a desktop session that exports one with libraries from another
nixpkgs makes Chromium fail with `GLIBC_2.43 not found`. For the agent's browser, configure Playwright MCP
as `mcp-server-playwright` (NIXOS.md section 3).

## Working on the kit itself

Only if you commit to this repository: `scripts/install-hooks.sh` installs a pre-commit
privacy check. Put words that must never be committed (your name, your city, your
employers) one per line in `~/.config/job-hunting-suite/private-terms`; a public string
that contains one on purpose (your GitHub URL) goes in
`~/.config/job-hunting-suite/public-strings`. `git clone --recurse-submodules` also
fetches `vendor/career-ops`, the career-ops version the kit's CI tests against; the
kit's tools use it only when `career_ops:` is not set.

Next: [2. Your profile](02-profile.md).
