# 1. Install

About 15 minutes. At the end, career-ops runs from this folder and keeps your data in
`career-data/`.

## You need

- git and **Node.js 22 or newer** (`node --version`).
- An AI CLI: [Claude Code](https://claude.com/claude-code) is what this suite is tested
  with; career-ops also supports Codex, OpenCode, Gemini and others
  (`vendor/career-ops/docs/SUPPORTED_CLIS.md`). A subscription is enough; no API key.
- Linux for the timers in guide 4 (macOS and Windows work, with their own schedulers).

## Steps

```sh
git clone --recurse-submodules https://github.com/SalvadorCorreia/job-hunting-suite
cd job-hunting-suite
scripts/install-hooks.sh                          # privacy check before every commit
bin/career-ops npm install
bin/career-ops npx playwright install chromium    # for PDF CVs and form filling
bin/career-ops doctor.mjs
```

On a fresh install `doctor.mjs` reports two errors, `cv.md` and `config/profile.yml`
not found: guide 2 creates them. Anything else it marks ✗ needs fixing now. On Fedora, Arch and other non-Debian systems,
Chromium may need system libraries from your package manager; `doctor.mjs` says which.

### NixOS

`npx playwright install` cannot work on NixOS: the browsers it downloads do not start
there. career-ops' flake dev shell provides Node and browsers built for NixOS
(`vendor/career-ops/docs/NIXOS.md`). Run everything through `bin/nix-dev`, which enters
that shell and runs the command from this folder:

```sh
scripts/install-hooks.sh
bin/nix-dev bin/career-ops npm install
bin/nix-dev bin/career-ops doctor.mjs    # skip the npx playwright line
bin/nix-dev                              # a shell with the browsers, for bin/agent and the rest
```

Don't run `nix develop ./vendor/career-ops` from this folder: on entry the shell pins
npm Playwright in the current folder, so it would install packages here instead of in
`vendor/career-ops`. `bin/nix-dev` enters it from `vendor/career-ops`. After any
`npm install`, leave the shell and run `bin/nix-dev` again so the pin is restored.
`bin/nix-dev` also drops `LD_LIBRARY_PATH`: a desktop session that exports one with
libraries from another nixpkgs makes Chromium fail with `GLIBC_2.43 not found`. For
the agent's browser, configure Playwright MCP as `mcp-server-playwright` (NIXOS.md
section 3). `bin/install-schedule` (guide 4) detects NixOS and runs every timer through
`bin/nix-dev`.

## Where your data goes

`bin/data-root` prints it: `career-data/` inside this folder by default. To keep it
elsewhere (a synced folder, another disk), either:

```sh
mkdir -p ~/.config/job-hunting-suite
echo "data_root: /path/to/folder" > ~/.config/job-hunting-suite/config.yaml
```

or export `CAREER_OPS_ROOT`. A folder inside this repository is refused unless git
ignores it, so nothing personal can be committed by accident.

## Two commands you will use

- `bin/agent` opens your AI CLI inside career-ops with your data root (`bin/agent codex`
  for another CLI). Everything in guides 2, 6, 7 and 8 happens in such a session.
- `bin/career-ops <script.mjs> [args]` runs one career-ops script with your data root,
  without an agent and without tokens: `bin/career-ops scan.mjs`,
  `bin/career-ops find.mjs <company>`.

## Protect your name in this repository (only if you commit to it)

Put words that must never be committed (your name, your city, your employers) one per
line in `~/.config/job-hunting-suite/private-terms`. The pre-commit hook refuses any
commit that contains them. A public string that contains one on purpose (your GitHub
URL) goes in `~/.config/job-hunting-suite/public-strings`.

Next: [2. Your profile](02-profile.md).
