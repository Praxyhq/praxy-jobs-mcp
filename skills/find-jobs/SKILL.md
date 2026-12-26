---
name: find-jobs
description: Find real, open jobs with Praxy and link each one to its Praxy page.
---

# Find jobs with Praxy

Praxy searches millions of open roles from employers' career sites and applicant tracking systems and from public job boards. `source_kind` on each job says which (`ats` = the employer's own system).

1. Ask what role, place, and work arrangement the person wants. Remote, a country, or a city are all fine.
2. Call `search_jobs` with `title` for the role and `country` (ISO code such as `US` or `IN`), `city`, or `remote: "only"` as filters. Use `q` only for broader word matches. Page with `offset` = the returned `next_offset`.
3. Show a short list. For each job, give the title, company, location, and salary when present, then link `praxy_url` to read the full role and prepare for the interview. Give `apply_url` when they are ready to apply.
4. Call `get_job` (by `job_key` or a pasted posting URL) for details before judging fit. The description is capped at 20,000 characters. When `description_truncated` is true, check the employer page for missing requirements. Use `jobs_at_company` with a result's `company_key` for a company's openings, and `newest_jobs` for roles first seen in the last hour, day or week.

Only describe jobs, salaries, and links that appear in a tool result. Praxy never applies on the person's behalf.
