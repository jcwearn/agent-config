---
name: job-apply
description: Fill job applications in Chrome for JobSync jobs scoring 70%+ (or ones the user names), stopping for the user to click submit, then mark them applied in JobSync. Use when the user asks to apply to jobs or invokes /job-apply.
---

# /job-apply

Usage: `/job-apply [min_score=70 | company or job URL ...]`

Read `~/.config/job-search/profile.md` first: it holds the standing answers, resume
paths and the JobSync endpoint. Call JobSync with
`python3 -I ~/.claude/skills/job-search/scripts/jobsync.py <tool> <args.json|->`.

## Pick the jobs

- With no arguments, run `list_jobs` with `status: "new"` (`limit: 100`, page with `offset`).
  Read the scores locally, not with a `find_job` per job: JobSync allows 100 MCP calls an
  hour. Every `/job-search` run leaves `~/.local/share/job-search/runs/*/match*.json`, whose
  results pair a `jobId` with a matchText starting `SCORES: match=<n>`. Keep the new jobs
  scoring at or above the minimum. A new job missing from those files was added another way:
  `find_job` it to read `match: NN%`.
- When the user names a job, `find_job` it. If it's missing, fetch the posting, score it,
  and `add_job` it first.
- **Skip anything not `new`.** The user sometimes applies by hand; status is the truth.
- Show the list (company, title, score, pay, ATS) and ask "all of these?" before starting.

## Fill each application (Claude in Chrome)

Load the claude-in-chrome skill. Use a new tab per application.

- Find the real ATS form (Greenhouse, Lever, Ashby, Workday, Eightfold, company site).
  The board link (LinkedIn/Indeed) is not the form.
- Resume: the variant from `~/projects/resume/out/<variant>/jackson-wearn-resume.pdf` that
  fits the role (default `backend`). Chrome only uploads from session-shared directories;
  if the upload is refused, ask the user to `/add-dir ~/projects/resume/out`.
- After a resume parse, **re-check every parsed field**: the email should be the one in
  the profile, not an alias the parser took from the resume. Current company should be blank. Employers should
  be real employer names, not team names. Delete invented skills. Split the name into First/Middle/Last.
- Answer from the profile's standing answers. **Never guess** an attestation (government
  ties, sanctions, conflicts, non-competes) or a fact the profile doesn't cover: ask once,
  then suggest adding the answer to the profile.
- Free-text questions ("why us", "describe a project"): draft from resume.json in the
  user's plain voice, show the draft, and paste it once approved.
- **Mandatory** terms, privacy notices and acknowledgements: accept without asking. Leave
  optional opt-ins (job alerts, marketing, talent community) unticked.
- Account creation (Workday etc.): the user creates the account and types the password.
- **Workday:** dropdowns ignore typed text. Click, then use arrow keys and Enter. Escape can
  select the highlighted option. Role descriptions reject `" < > [ ] { } \`. Re-read
  every page with `get_page_text` before calling it ready.

## Submit and track

- **The user clicks submit.** Stop at the final review, summarise the key answers, and wait
  for "submitted".
- Confirm the confirmation page, then `update_job`: `status: "applied"`, `appliedDate` set to
  now (ISO), `jobUrl` set to the real ATS URL, and `salaryRange` if the posting shows one.
  Close the tab.
- End with a table of applied, skipped (and why) and still-new jobs.
