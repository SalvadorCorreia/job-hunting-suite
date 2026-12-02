# 3. Searches

About 20 minutes. At the end, `career-data/portals.yml` says what to look for and
where, and a first scan has filled your pipeline.

## Steps

1. **Ask the agent to set up `portals.yml`** for your roles, cities and countries. It
   starts from `vendor/career-ops/templates/portals.example.yml`. Check three parts:
   - `title_filter.positive` / `negative`: words a job title must or must not have.
   - The location filter: your city first, then the places you would move to, remote
     roles you can take.
   - The boards: national boards for your country (for Portugal: ITJobs.pt,
     Net-Empregos, Landing.jobs), remote boards, and `tracked_companies` for employers
     you want to follow. The employer registry (`vendor/career-ops/employers/`) already
     lists many companies' job boards; ask the agent to add the ones in your country.
   Every source career-ops supports: `vendor/career-ops/docs/SUPPORTED_JOB_BOARDS.md`.
2. **Run a scan:** `bin/career-ops scan.mjs`. No tokens: code fetches and filters. New
   postings land in `career-data/data/pipeline.md`.
3. **Look at what came in** and tune: too many off-target titles → add `negative` words;
   too few → widen `positive` or add boards. Run the scan again; it skips what it has
   seen.
4. **Read new postings** with the agent: "process the pipeline" (the `pipeline` mode)
   evaluates each one; guide 6 explains the reports.

## Notes

- LinkedIn and Glassdoor are not scanned (login, terms). LinkedIn jobs reach career-ops
  through alert emails: [5. Mail](05-mail.md).
- `scan.mjs` honours each board's pacing and terms; a board that blocks the scan shows
  in `career-data/data/portal-health.tsv`.
- Closed postings: `bin/career-ops check-liveness.mjs --tracker` checks the ones in
  your tracker.

Next: [4. Daily runs](04-daily-run.md).
