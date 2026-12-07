# 6. Evaluate postings and tailor CVs

Per job, in an agent session in the career-ops folder. Paths are in your data folder.

## Evaluate

- One posting: paste its URL or text ("evaluate this: <url>", the `oferta` mode). You
  get a report in `reports/NNN-company-date.md`: fit score (1 to 5), what
  matches, gaps, salary, red flags, and questions to ask the employer. The tracker
  (`data/applications.md`) gets a row.
- Everything new from the scan: "process the pipeline" (`pipeline` mode).
- The dashboard: `npm run ui` opens it in the browser.

## Tailor a CV

1. Ask for a CV for that report ("make the CV for #12", `pdf` mode; `latex` for a LaTeX
   PDF). It selects and rewords from `cv.md` for the posting, in your house rules'
   section order, on one page.
2. The **fact gate** runs before the PDF is written: `verify-cv-facts.mjs` refuses any
   employer, degree, certification or skill that is not in `cv.md` or
   `article-digest.md`. If it blocks, the fact is missing from your master CV, or the
   agent invented it: fix `cv.md`, never the gate.
3. Read the PDF in `output/NNN-company-cv-<you>-<date>.pdf` before sending.
   Refresh stars and download numbers first ([2. Your profile](02-profile.md)).

## Find things later

- `node find.mjs <company>`: the tracker row, report and CV for a company.
- A CV made outside career-ops: name it `NNN-company-cv-<you>-<date>.pdf` with the
  tracker number and put it in `output/`. From the next career-ops release,
  `attach-pdf.mjs` indexes it so the dashboard shows it too.

Next: [7. Apply and track](07-apply-and-track.md).
