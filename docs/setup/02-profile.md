# 2. Your profile

About 30 minutes to gather, then 30 to 60 minutes with the agent. At the end, your
data folder holds your master CV and profile, and every fact in them is one you
confirmed.

## What career-ops keeps

| File (in your data folder) | What |
|---|---|
| `cv.md` | Your master CV: everything you have done, in Markdown. Tailored CVs **select** from it; they never add to it. |
| `article-digest.md` | The longer story behind projects and roles: what each is, numbers, links. Used for proof points. |
| `config/profile.yml` | Name, contact, target roles, salary range, work authorization, CV settings. |
| `modes/_profile.md` | How you want to be presented: archetypes, narrative, deal-breakers. |
| `modes/_custom.md` | Your house rules for the agent ("security projects first for security roles"). |

## Gather first

The more you hand over at once, the less you type later. Put files in `documents/` in
your data folder, in the subfolder shown; career-ops' `intake` mode reads `.md`, `.txt`,
`.tex` and `.pdf` (save a `.docx` as PDF first).

| What | Where | How to get it |
|---|---|---|
| Your CV, any version | `documents/cv/` | The newest one you have; older versions too if they list things the new one dropped. |
| LinkedIn | `documents/linkedin/` | Profile → More → **Save to PDF**. The full data export (Settings → Data privacy → Get a copy of your data) has more but takes up to a day: request it first. |
| Diplomas, transcripts, certificates | `documents/diplomas/` | Scans or PDFs. |
| Reference letters | `documents/references/` | |
| What other AIs know about you | `documents/ai-export/` | Paste the prompt from career-ops' `docs/INTAKE_AI_EXPORT.md` into ChatGPT, Gemini or Claude.ai and save the answer. |
| Your GitHub work | nothing to save | Sign `gh` in (`gh auth login`); the `expand` mode reads your merged PRs and commits. |
| Writing you are proud of | `writing-samples/` | Cover letters or posts in your voice; the cover-letter and email modes learn your style from them. |
| Your answers to the usual form questions | keep a note | Salary expectation, notice period, work authorization, languages, how you heard about the job. The `apply` mode asks for each once; auto-apply needs them written down. |
| What you want | in your head | Target roles, places in order (home city first?), remote or not, salary range, deal-breakers. The first session asks. |

## Steps

1. **Let career-ops interview you.** Open a session in the career-ops folder and say
   hello: on the first launch it asks for your target roles, places, salary and what
   you want, and writes `config/profile.yml`, `modes/_profile.md` and `portals.yml`.
2. **Hand it your documents:** ask for the `intake` mode. It proposes each fact with the
   line it came from; you approve or correct them. Nothing is written before your yes.
   Then ask for the `expand` mode for your GitHub work.
3. **Read `cv.md` once, top to bottom.** Fix anything wrong by hand: it is the source of
   truth, and the CV tools refuse facts that are not in it.
4. **Add your house rules** to `modes/_custom.md`: section order, what to lead with,
   words to avoid, which links to show.

## Facts that are private or need an OK

Put a marker on the first line under the entry's heading in `cv.md` (or
`article-digest.md`); the fact gate (`verify-cv-facts.mjs`) enforces it, not only the agent.

- **Never on a CV:** `<!-- visibility: hidden -->` keeps the entry in `cv.md` but out of
  every generated CV.
- **Only with your OK per application:** `<!-- visibility: ask -->`. The CV tools refuse it
  unless you allow it for that application (`--allow-ask=<id>`, the heading as a slug).
  Renaming the heading changes its id.

## Numbers on your CV

Stars and downloads go stale. Until `cv-metrics.mjs` is in a career-ops release
(career-ops #8080), refresh them by hand in `cv.md` and `article-digest.md` before you
send a CV.

Next: [3. Searches](03-searches.md).
