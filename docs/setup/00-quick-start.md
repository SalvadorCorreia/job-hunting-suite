# Quick start

About 30 minutes. At the end you have career-ops installed, your CV and profile, your
searches, one posting evaluated and one CV tailored to it. Everything after that is
optional; `bin/kit-status` says what is set up and what you could add.

You need Node.js 22.13 or newer, git, and an AI CLI you are signed in to (Claude Code,
Codex, OpenCode, Qwen Code, Antigravity, ...; the full list is in career-ops'
`docs/SUPPORTED_CLIS.md`).

## 1. Install career-ops, and point the kit at it

```sh
cd ~
npx @santifer/career-ops init          # career-ops, in ~/career-ops
cd career-ops
npx playwright install chromium        # for PDF CVs and form filling

git clone https://github.com/SalvadorCorreia/job-hunting-suite ~/job-hunting-suite
mkdir -p ~/.config/job-hunting-suite
echo "career_ops: ~/career-ops" >> ~/.config/job-hunting-suite/config.yaml
```

Skip the clone if you already have the kit. More detail, other systems and NixOS:
[guide 1](01-install.md).

## 2. Let career-ops interview you

Open your AI CLI in the career-ops folder (`cd ~/career-ops && claude`, or `codex`, ...)
and say hello. On the first launch it asks for your CV (paste it, give your LinkedIn URL,
or describe your experience), your details, target roles, places and salary, and sets up
the job scanner with companies to watch. It writes `cv.md`, `config/profile.yml` and
`portals.yml`.

Read `cv.md` once when it is done: it is the source of truth, and the CV tools refuse
any fact that is not in it.

## 3. Evaluate one posting

Pick a real posting you are curious about and paste its link: "evaluate this:
<url>". You get a report in `reports/`: a fit score from 1 to 5, what matches, what is
missing, and whether the posting looks genuine.

## 4. Tailor a CV for it

Say "make the CV for it". You get a one-page PDF in `output/`, checked against the facts
in `cv.md`. Read it before you send it anywhere.

## What next

```sh
~/job-hunting-suite/bin/kit-status
```

It lists what is set up and, once the quick start is done, what you could add, each with
its guide. Nothing more is needed to use career-ops: evaluate, tailor and apply this way
whenever you like. Pick more setup when you want it, in any order: the
[menu](README.md#more-setup) says what each part gives you and what it costs.
