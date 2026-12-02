#!/usr/bin/env bash
# Install Playwright for bin/apply in a private environment. bin/apply is the one
# suite tool that needs it. It drives the Chrome you already have, so no browser
# is downloaded. Safe to rerun.
set -euo pipefail
venv="${XDG_DATA_HOME:-$HOME/.local/share}/job-hunting-suite/venv"
python3 -m venv "$venv"
"$venv/bin/pip" install --quiet --upgrade playwright
command -v google-chrome-stable >/dev/null || command -v google-chrome >/dev/null \
  || echo "Chrome not found. Install it, or run: $venv/bin/playwright install chrome"
echo "Ready: bin/apply --help"
