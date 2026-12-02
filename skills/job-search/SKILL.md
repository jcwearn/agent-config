---
name: job-search
description: Find fresh job postings with JobSpy, drop ones already in JobSync, score the rest against the resume and log them to JobSync. Use when the user asks to run the daily job search, find new jobs, or invokes /job-search.
---

# /job-search

Usage: `/job-search [hours_old]` (default 48).

Private inputs live outside this (public) repo in `~/.config/job-search/profile.md`:
JobSync endpoint, target criteria, searches table, resume paths. Read it first. Never
copy its personal details into this repo.

JobSync's MCP endpoint allows 100 calls per user per hour (hardcoded upstream), and every
item in a batch counts as one call. A run must fit inside that budget: one paged
`list_jobs` for dedupe, then the batch writes. Never `find_job` per candidate. The counter is
in memory; a pod restart clears it.

## Steps

1. **Setup.** `RUN=~/.local/share/job-search/runs/$(date +%F)`; `mkdir -p $RUN`.
   `git -C ~/projects/resume pull --ff-only -q` and read `out/resume.json`.
   Write the profile's searches table to `$RUN/searches.json`.

2. **Search.** From `$RUN` (timeout 580 s; LinkedIn may 429, which is fine):
   ```
   uv run -q --no-project --with "python-jobspy @ git+https://github.com/speedyapply/JobSpy.git@fda080a373e8226f3fd60635323f5da9af9892b1" python -I ~/.claude/skills/job-search/scripts/search.py raw.json <hours_old> searches.json
   ```
   Read `raw.json` with a short `python3 -I` summary (company, title, location, pay,
   site, description length). Don't cat it; it is large.

3. **Pre-filter** by eye on the summary: drop non-senior/staff-IC titles, managers,
   onsite roles outside Atlanta, clearance-required, contract/agency spam, and known pay
   below the floor. Keep roughly the top 25.

4. **Dedupe against JobSync.** Load everything tracked, any status, in one pass:
   `echo '{"limit": 100, "offset": N}' | python3 -I ~/.claude/skills/job-search/scripts/jobsync.py list_jobs -`
   from offset 0, adding 100 while a page comes back full, into `$RUN/tracked.txt`. Drop a
   candidate whose company and title both match a tracked row, compared case-insensitively
   with legal suffixes (Inc, LLC, Ltd, Corp) and punctuation stripped. That is the same
   company/title key `find_job` uses. Also drop companies on the profile's
   "already interviewed" list.

5. **Score** each survivor 0–100 against the resume and the profile's target. Read the
   full description. Company names in the profile are a taste profile, not a target list.
   Write a short match note: **Why it fits**, **Gaps**, **Pay**, **Arrangement**,
   **Company appeal**. Be honest about required stacks he lacks.

6. **Log** everything that scores 50 or more with `add_jobs_batch` (max 10 per call,
   `upsert: true`, `status: "new"`). Fields: the full `jobDescription` (JobSync skips scoring
   under 40 words), `jobUrl`, `source` (LinkedIn/Indeed), `location`, `workplaceType`,
   `salaryRange` (e.g. `$170k–$210k`), `jobType`, 3–5 `tags`. Then
   `save_match_results_batch` with `{"jobId", "matchText"}` where matchText begins
   `SCORES: match=<n> recommendation=<strong|good|partial>` and is followed by the note.
   Build the payload as a JSON file in `$RUN` and pipe it to `jobsync.py`.

7. **Report** a table sorted by score: company, title, location, pay, score, one-line
   reason. Call out every 70+ job as ready for `/job-apply`. Give the count dropped as duplicates.
   Do not apply to anything.
