#!/usr/bin/env bash
# Install the pre-commit hook that runs the privacy check on staged changes.
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
hook="$root/.git/hooks/pre-commit"
cat > "$hook" <<'HOOK'
#!/usr/bin/env bash
exec python3 "$(git rev-parse --show-toplevel)/scripts/privacy-check.py" --staged
HOOK
chmod +x "$hook"
echo "pre-commit hook installed: $hook"
