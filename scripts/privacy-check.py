#!/usr/bin/env python3
"""Fail if tracked files (or staged changes) contain personal data or secrets.

Two layers:
- generic patterns, run everywhere including CI: email addresses, phone numbers,
  API keys and tokens, private keys;
- private terms, run only on the owner's machine: one term per line in
  ~/.config/job-hunting-suite/private-terms (names, places, employers, handles...).
  That file never enters the repo, so CI cannot know the terms.

Usage: scripts/privacy-check.py [--staged]
A line can opt out of the generic patterns with the marker `privacy-check: allow`.
Strings that contain a private term but are public on purpose (such as the
owner's GitHub URL prefix) go one per line in
~/.config/job-hunting-suite/public-strings; each is blanked out of a line before
the private terms are checked, so the term still fails anywhere else.
"""
import os, re, subprocess, sys

ALLOWED_EMAIL = re.compile(r"@(example\.(com|org|net)|users\.noreply\.github\.com)$|^(noreply|no-reply)@", re.I)
PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"(?<![\w.])\+\d{1,3}[ -]?\d{2,4}[ -]?\d{3}[ -]?\d{3,4}(?![\w.])"),
    "secret": re.compile(r"(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{35}|xox[abp]-[A-Za-z0-9-]{10,})"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
SKIP_DIRS = ("vendor/",)

def private_terms():
    path = os.path.expanduser(os.environ.get(
        "SUITE_PRIVATE_TERMS", "~/.config/job-hunting-suite/private-terms"))
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [t.strip() for t in f if t.strip() and not t.startswith("#")]

def public_strings():
    path = os.path.expanduser(os.environ.get(
        "SUITE_PUBLIC_STRINGS", "~/.config/job-hunting-suite/public-strings"))
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [t.strip() for t in f if t.strip() and not t.startswith("#")]

def files_and_text(staged):
    if staged:
        diff = subprocess.run(["git", "diff", "--cached", "-U0", "--no-color"],
                              capture_output=True, text=True, check=True).stdout
        current, lineno, out = None, 0, {}
        for line in diff.splitlines():
            if line.startswith("+++ "):
                current = line[6:] if line.startswith("+++ b/") else None
            elif line.startswith("@@"):
                lineno = int(re.search(r"\+(\d+)", line).group(1))
            elif line.startswith("+") and current:
                out.setdefault(current, []).append((lineno, line[1:]))
                lineno += 1
        return out
    names = subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                           check=True).stdout.split("\n")
    out = {}
    for n in names:
        if not n or n.startswith(SKIP_DIRS) or not os.path.isfile(n):
            continue
        try:
            with open(n, encoding="utf-8") as f:
                out[n] = list(enumerate(f.read().splitlines(), 1))
        except UnicodeDecodeError:
            continue
    return out

def main():
    staged = "--staged" in sys.argv
    terms = private_terms()
    term_res = [re.compile(re.escape(t), re.I) for t in terms]
    public_res = [re.compile(re.escape(t), re.I) for t in public_strings()]
    problems = []
    for name, text in files_and_text(staged).items():  # text: [(line number, line)]
        if name.startswith(SKIP_DIRS):
            continue
        for i, line in text:
            checked = line
            for rx in public_res:
                checked = rx.sub(" ", checked)
            for rx in term_res:
                if rx.search(checked):
                    problems.append(f"{name}:{i}: private term")  # never print the term itself
            if "privacy-check: allow" in line:
                continue
            for kind, rx in PATTERNS.items():
                for m in rx.finditer(line):
                    if kind == "email" and ALLOWED_EMAIL.search(m.group(0)):
                        continue
                    problems.append(f"{name}:{i}: {kind}")
    note = "" if terms else " (no private-terms file: generic patterns only)"
    if problems:
        print("privacy-check FAILED" + note)
        print("\n".join(sorted(set(problems))))
        return 1
    print("privacy-check ok" + note)
    return 0

if __name__ == "__main__":
    sys.exit(main())
