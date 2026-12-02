# 2. Your profile

30 to 60 minutes. At the end, `career-data/` holds your master CV and profile, and every
fact in them is one you confirmed.

## What career-ops keeps

| File (in `career-data/`) | What |
|---|---|
| `cv.md` | Your master CV: everything you have done, in Markdown. Tailored CVs **select** from it; they never add to it. |
| `article-digest.md` | The longer story behind projects and roles: what each is, numbers, links. Used for proof points. |
| `config/profile.yml` | Name, contact, target roles, salary range, work authorization, CV settings. |
| `modes/_profile.md` | How you want to be presented: archetypes, narrative, deal-breakers. |
| `modes/_custom.md` | Your house rules for the agent ("security projects first for security roles"). |

## Steps

1. **Let career-ops interview you.** In `bin/agent`, say hello: on first launch it walks
   you through setup by chatting (target roles, places, salary, what you want).
2. **Hand it your documents.** Put them in `career-data/documents/` (`cv/`, `linkedin/`,
   diplomas; `.md`, `.txt`, `.tex` or `.pdf`, not `.docx`) and ask for the `intake` mode.
   It proposes each fact with the line it came from; you approve or correct them. Nothing
   is written before your yes.
   - LinkedIn: Profile → More → **Save to PDF**, or the data export.
   - What another AI knows about you: paste the prompt from
     `vendor/career-ops/docs/INTAKE_AI_EXPORT.md` into ChatGPT, Gemini or Claude.ai and
     save the answer in `documents/ai-export/`. Those facts go through the same review.
   - GitHub: the `expand` mode reads your merged PRs and commits (`gh` must be signed in).
3. **Read `cv.md` once, top to bottom.** Fix anything wrong by hand: it is the source of
   truth, and the CV tools refuse facts that are not in it.
4. **Add your house rules** to `modes/_custom.md` (copy
   `vendor/career-ops/modes/_custom.template.md`): section order, what to lead with,
   words to avoid, which links to show.

## Facts that are private or need an OK

- **Never on a CV:** keep it out of `cv.md`. From the career-ops release after v1.41.0,
  `<!-- visibility: hidden -->` above an entry keeps it in `cv.md` but out of every CV.
- **Only with your OK per application:** a house rule in `modes/_custom.md` ("ask before
  using X"). From the next release, `<!-- visibility: ask -->` does it in the CV tools
  (`--allow-ask=<id>`).

## Numbers on your CV

Stars and downloads go stale. Until `cv-metrics.mjs` is in a release (career-ops #8080),
refresh them by hand in `cv.md` and `article-digest.md` before you send a CV.

Next: [3. Searches](03-searches.md).
