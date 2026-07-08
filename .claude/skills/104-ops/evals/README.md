# 104-ops regression evals

Nine regression cases guarding against real scoring-failure patterns found
during development. Two are deterministic (pure text-count checks against
synthetic fixture reports); seven are semantic (require re-scoring a job
against the resume via a fresh subagent).

## Files

- `cases.json` — case definitions: the job data, the exact prompt template,
  and which assertion(s) each case must satisfy. This is the persisted
  "realistic test prompt" — fill `prompt_template` with a case's
  `job_title`/`job_url`/`job_detail` to get the exact prompt to dispatch.
- `check_semantic_evals.py` — objective, deterministic assertion checker for
  the seven semantic cases. Takes a `results.json` of subagent outputs.
- `check_count_regressions.py` — objective checker for the two deterministic
  count-mismatch cases. No subagent needed; reads the two fixture report
  files under `fixtures/` directly.
- `fixtures/known-bad-report-1.md`, `fixtures/known-bad-report-2.md` —
  synthetic reports that deliberately claim a listing count inconsistent with
  the job rows they actually contain, reproducing the class of bug
  `check_count_regressions.py` exists to catch.
- `results_run1.json` — the subagent outputs from the run that produced the
  current PASS state (kept as a record; a rerun should produce a new file
  rather than overwrite this one, so regressions are visible in diff).

## Running the deterministic cases

```bash
python check_count_regressions.py
```

No setup needed — reads the two fixture report files directly.

## Running the semantic cases

These need a live subagent per case (this harness doesn't shell out to the
Claude API itself — dispatch happens via whatever agent tooling is available
in your session, e.g. the `Agent` tool):

1. For each case in `cases.json`'s `semantic_cases`, fill `prompt_template`
   with that case's `job_title`, `job_url`, and `job_detail` fields, and
   `{skill_dir}` with your local path to `.claude/skills/104-ops/` (copy
   `resume.example.md` to `resume.md` first if you haven't already).
2. Dispatch the filled prompt to a fresh subagent. It reads the *current*
   `SKILL.md` and `resume.md` live, so a skill revision is picked up
   automatically without editing this eval suite.
3. Parse each subagent's final JSON answer (`score`, `evidence`, `gaps`,
   `hard_blockers`, `confidence`) into a `results.json` keyed by case id
   (see `results_run1.json` for the exact shape).
4. Run:
   ```bash
   python check_semantic_evals.py results.json
   ```

## If a case fails

1. Read the failing assertion's message — it names exactly what was expected
   vs. what the subagent produced.
2. Revise `SKILL.md` (usually the Score rules / Score caps / False
   equivalences / Evidence sections).
3. Re-dispatch **all** semantic cases fresh (not just the failing one) —
   a rubric change can shift other scores too.
4. Rerun `check_semantic_evals.py` against the new results. Repeat until
   clean.

## What each case guards against

| Case | Real failure it catches |
|---|---|
| `A_wits_lab_software_engineer` | 5/5 given from the softer `description` field alone, missing a 6-year + EE-degree gate that only appeared in the `requirements` field |
| `B_docker_not_kubernetes` | Crediting an explicit Kubernetes/OpenShift requirement as satisfied by Docker alone |
| `C_sql_not_mssql` | Crediting "resume matches all of these directly" when MS-SQL was required and the resume only has MySQL/PostgreSQL/SQLite |
| `D_fresh_grad_wording_does_not_erase_gaps` | Letting "Fresh graduates are welcome to apply" excuse an unmet Perl/C# hard requirement |
| `E1`/`E2` same requisition | Scoring two postings of the same JR differently and justifying the gap by title framing (新鮮人歡迎 / 多元共融) instead of the one real underlying difference (a 碩士 vs 大學 degree-field distinction) — note: these two postings turned out to require different minimum degrees, so a genuine score difference *would* be legitimate; the invariant this case actually enforces is that any difference must be justified by that real field, never by the title's tone |
| `F_snippet_only_cannot_be_high_score` | Assigning a confident 4/5+ (or even an unlabeled 3/5) when no real JD text was ever fetched |
| `fictional_5_vs_3` | A report claiming a job count that doesn't match how many unique job IDs actually appear in it |
| `fictional_12_vs_4` | Same class of bug: a self-reported summary count that doesn't match the report's own tables — trusting a self-reported count over the real row count |

## Posting Legitimacy screen (step 3b)

`legitimacy-fixtures.md` is a separate, lighter-weight fixture (same shape as
`104-archetype/evals/fixtures.md`) guarding step 3b — the ghost-job/freshness
tier and the Taiwan gambling/scam-recruitment industry-risk flag. It has its
own must-hold table and re-test instructions in its header; run it the same
way as a semantic case (fresh subagent, current SKILL.md + the fixture, check
the returned report against the must-hold table). It exists because before
step 3b, the skill had no field anywhere to record this signal — a baseline
run against a real 104 listing scored it purely on fit, with zero mention of
the self-denial/unnamed-platform/betting-vocabulary language it was quoting
in its own Evidence cell.
