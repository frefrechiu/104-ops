---
name: 104-ops
description: Use when the user runs /104-ops (optionally with a PTT job-referral link, a 104.com.tw job/company URL, or a plain company name) to find that company's open listings on Taiwan's 104 job bank and score how well each one matches their resume
---

# 104-ops

## Overview

Turns a company lead (PTT referral post, 104 URL, or plain company name) into a scored shortlist of that company's 104.com.tw openings, matched against the user's resume out of 5. Scoring is conservative and evidence-based — a score is a claim, and every claim needs a quoted JD line and a quoted resume line behind it, not a keyword impression. Depends on two external tools: **markitdown** (resume → Markdown) and the **job104-mcp** MCP server (job search/detail lookup).

## 0. Confirm job104-mcp is connected

Run `ToolSearch("job104 search_jobs get_job_detail lookup_code")`. If no matching MCP tool surfaces, STOP and tell the user to add it, then ask them to reconnect/restart before continuing:

```json
{ "mcpServers": { "job104": { "command": "uvx", "args": ["job104-mcp@latest"] } } }
```

Never invent `search_jobs`/`get_job_detail`/`lookup_code` calls if the tool isn't actually present — check first.

## 1. Resume — first use only

Check `~/.claude/skills/104-ops/resume.md`.

- **Missing**: ask for the resume file path, then run:
  ```bash
  pip install 'markitdown[all]'   # once, if not already installed
  markitdown "<path>" -o ~/.claude/skills/104-ops/resume.md
  ```
- **Present**: reuse it silently. Don't re-ask on every run — only re-run the conversion if the user explicitly asks to update/replace the resume, or hands you a new resume file path unprompted.

## 2. Resolve the target company

The `/104-ops` argument can be:

| Input | How to resolve |
|---|---|
| PTT post URL | `WebFetch` it. Extract the hiring company and any named role(s) from the post body. |
| 104 job/company URL | Don't try to extract it. Company/job IDs in these URLs (e.g. `/company/13u3sbvs`) are opaque, `WebFetch` on 104.com.tw reliably fails with HTTP 403 (Cloudflare — the exact protection job104-mcp exists to get around), and job104-mcp itself has no "resolve company name from URL/ID" tool. Just ask the user what company the link points to — they're already looking at the page. |
| Plain text | Treat it as the company name. |
| Any other URL | `WebFetch` it and apply the same rule below — this covers links the other rows don't (GitHub repos, LinkedIn posts, company career pages, etc). |

If the fetched page names no company or job (off-topic, a discussion thread, deleted, a code repo, or — like job104-mcp's own PTT announcement post — not a hiring post at all), **stop and ask the user to confirm the company** instead of guessing one. Same if it names more than one company — ask which one to target. Use the company's name exactly as written in the source (Chinese name and all) — don't invent a translation or romanization.

## 3. Search 104 for that company's openings

- `search_jobs(keyword=<company name>, ...)` — keyword search isn't company-scoped, so **filter results to listings whose employer name actually matches** the target company (fuzzy match on the returned name field, excluding staffing firms that merely name the target as a client and separate sister legal entities in the same corporate group). Leave other filters (area, jobcat, salary, etc.) unset unless the user asked for them; use `lookup_code` only if you need to resolve a specific area/jobcat name the user mentioned.
- **Deduplicate by 104 job ID**, then separately **identify duplicate requisitions** — the same underlying job reposted under a different ID (identical or near-identical title + description, sometimes at a different office/location or with different diversity-hiring framing). Note which IDs are duplicates of which; they get scored once and share that score (see step 5).
- `get_job_detail(detail_id)` for each unique requisition where the snippet doesn't already contain the full description (cap full fetches at ~15 per the "Scoring at scale" note below if orchestrating via parallel subagents; note in the report if more requisitions existed than were fetched). Anything scored without a full JD is **snippet-only** — flag it as such; see the score caps in step 5.
- Zero matches → say so plainly; don't fabricate listings.
- **Track five counts separately and verify them before writing the report:** raw hits (unfiltered), exact-company matches (after filtering), unique job IDs, unique requisitions (after deduping reposts), and full-JD vs snippet-only evaluation counts. Never describe a sampled, filtered, or narrowed search as "all listings" or exhaustive — say what was actually covered.

## 3b. Posting Legitimacy & Industry-Risk Screen

Screen every unique requisition for two signals that are **independent of the resume-fit score** — neither one ever changes a step-5 score, even when the fit score is 1/5. A job a candidate doesn't qualify for can still be a scam risk for someone who does, so this runs regardless of fit.

### Ghost-job / freshness tier

| Tier | Trigger |
|---|---|
| Fresh | `appear_date` ≤30 days old, no repost detected in step 3's dedup |
| Aging | 31–90 days old, or exactly one repost detected |
| Stale/Reposted | `appear_date` >90 days old despite still surfacing in an active search (104 listings expire in ~1 month, so surviving this long means it's been manually renewed), OR 2+ reposts detected in step 3, OR `applied_count` is 0 on a listing ≥30 days old |

Only **Stale/Reposted** requisitions get a report row — Fresh/Aging need no comment beyond the summary count in step 6.

### Industry-risk signals (Taiwan gambling/scam-recruitment pattern)

104 carries a well-documented pattern of disguised gambling-platform (博弈/現金網) recruitment, often framed as an ordinary customer-service or finance role and sometimes a front for overseas-relocation scams. Never flag on one signal alone — most single signals have an innocent explanation. **Flag only when 2 or more of these co-occur** in the same posting's title, description, or requirements:

| # | Signal | What it looks like |
|---|---|---|
| 1 | Self-denial | JD preemptively states it is *not* gambling/betting ("非博弈"/"非博奕"/"非賭博") — legitimate postings essentially never need to say this unprompted |
| 2 | Unnamed platform | Duties are "用戶服務"/"客服"/"用戶諮詢" for a "國際金融平台"/"B2C網路平台"/"娛樂平台" — a platform or product that is never actually named anywhere in the JD |
| 3 | Pay disproportionate to bar | "經驗不拘"/免經驗 paired with a monthly pay ceiling of NT$50,000+ for a pure text/phone support role |
| 4 | Betting-operations vocabulary | Duties list "活動推薦"、"儲值"、"提領"、"VIP維繫"、"洗碼"、"對敲"、"運彩"、"棋牌"、"百家樂", or "OP" |
| 5 | Odd-hours shift structure | Night-shift allowance ("夜班津貼") or 24/7-style rotating shifts for a role framed as ordinary domestic B2C support |
| 6 | Shell-like employer name | Generic, newly-invented-sounding company name with no recognizable brand or named product (weak alone — only counts toward the 2+ threshold combined with another row) |

When 2+ signals fire, quote the exact triggering phrases verbatim — never paraphrase, the user needs to see precisely what tripped it. Frame it as an observation, not an accusation: state the pattern, quote the evidence, and add one concrete self-protection step (verify the actual product/employer via 經濟部商工登記公示查詢 before interviewing; never pay a fee or hand over ID/bank details; treat any push toward overseas relocation as a hard stop). Never assert the posting *is* a scam — only that it matches a documented disguised-recruitment pattern, and let the user decide.

## 4. Decompose the JD before scoring

For every requisition, split what you know into four buckets — mark a bucket "not stated" if the JD (or snippet) doesn't cover it, don't invent content to fill it:

| Bucket | What goes here |
|---|---|
| Hard requirements | Skills/tools/certs/degree stated as required, with no "preferred"/"plus" qualifier |
| Core responsibilities | The actual day-to-day function — what the role *does*, not just what it name-drops |
| Preferred qualifications | Anything marked "nice to have", "a plus", "preferred", "bonus" |
| Seniority/experience gate | Explicit years required, plus title-implied level (Senior/Staff/Lead/Manager/Director) even when no years are stated |

Score against hard requirements + core responsibilities + the seniority gate. A missing preferred item never drops a score by itself — it only breaks a tie between an otherwise-earned 4 and 5.

## 5. Score each job against the resume (out of 5)

### Score rules

| Score | Rule |
|---|---|
| 5 | Every hard requirement and core responsibility has explicit resume evidence; seniority gate is met; only preferred/optional items are missing. |
| 4 | No hard blocker; most core requirements have explicit resume evidence; only 1-2 minor gaps. |
| 3 | Meaningful overlap, but one major core requirement is unmet, or there's a modest seniority gap. |
| 2 | Multiple core requirements missing, an explicit experience requirement substantially unmet, or the overlap is keyword-level only (see False equivalences). |
| 1 | Different function, domain, or career stage — not really the same kind of work. |

### Score caps

Caps override the rule above — never score higher than the cap applies, even if the rule table above would suggest it:

| Condition | Max score |
|---|---|
| Explicit 3+ year requirement, unmet | 2/5 |
| Explicit 1-2 year requirement, unmet | 3/5 |
| Title is Manager/Staff/Lead/Senior, resume shows no equivalent experience | 2/5 |
| JD requires a specific degree/domain (e.g. EE, Materials Science) the resume lacks | 2/5 |
| Full JD unavailable — scored from snippet only | 3/5, and label it **provisional** |
| Any job, regardless of snippet quality | Never assign 4/5 or 5/5 without having pulled `get_job_detail` first |

If the title implies seniority (Senior/Staff/Lead/Manager) but the JD's own structured experience field explicitly contradicts it (e.g. title says "Sr." but the requirements field states no experience needed), the explicit field wins — don't apply the title cap. Note the conflict in Hard blockers and set Confidence to Medium, since a contradiction inside one posting is inherently less certain than an unambiguous JD.

### False equivalences — same word, not the same requirement

Keyword-level overlap is exactly what inflates scores. None of these count as a match unless the resume states the specific item on the right:

| JD says | This resume item does NOT satisfy it |
|---|---|
| AngularJS | Angular (2+) — a different framework, not a version bump |
| Oracle / MS-SQL / PL-SQL / NoSQL | "SQL" alone, or a different RDBMS (MySQL/PostgreSQL/SQLite) |
| Kubernetes / OpenShift | Docker alone |
| PowerShell / DISM / WinPE / .wim / Group Policy / enterprise endpoint administration | General "Windows troubleshooting" from coursework or personal projects |
| Building LLM/RAG/agent/MCP systems | Using Claude Code, Copilot, or another AI coding assistant |
| Professional experience | A coursework topic or a skills-list keyword with no project/work evidence behind it |
| Enterprise production ownership | A personal project, however sophisticated |

If a JD requirement and a resume line only share a word, not the actual thing, treat the requirement as unmet.

### Evidence — record for every score, not just the borderline ones

| Field | Content |
|---|---|
| JD requirement | Exact line/phrase quoted from the JD, not paraphrased |
| Resume evidence | Exact resume line that supports it, quoted — or "none" |
| Missing requirements | Hard/core items with no resume evidence |
| Hard blockers | Which cap from the table above applied, and why (or "none") |
| Confidence | High (full JD, unambiguous evidence) / Medium (full JD, some ambiguity) / Low (snippet-only, or the JD itself is ambiguous) |

## 6. Write the report

Create `./output/` (relative to the current project) if missing. Write `output/104-ops-<company-slug>-<YYYY-MM-DD>.md` — slug is the company name lowercased, non-alphanumeric runs collapsed to single hyphens (e.g. "Acme Robotics Taiwan" → `acme-robotics-taiwan`). Jobs sorted highest score first, grouped by tier. **Every job gets a full table row in its tier, including 1/5s — no grouped/compacted link lists.** This keeps the report machine-checkable (step 7) and keeps the "every score has evidence" rule uniform; a 1/5's Evidence/Gaps can be terse ("JD: fab equipment repair. Resume: no hardware background.") but it must exist as a real row. Duplicate requisitions each still get their own row (same score, same evidence) — don't collapse them into one row, since the validator counts rows against claimed job-ID counts.

The **Counts** and **Validation summary** lines below must match this exact wording — the validator in step 7 parses them:

```markdown
# 104-ops: <Company> — <date>
Source: <original link/name>  ·  Resume: ~/.claude/skills/104-ops/resume.md

**Counts:** <raw hits> raw hits → <exact-company matches> exact-company matches → <unique job IDs> unique job IDs (<unique requisitions> unique requisitions after deduping reposts) → <N> scored from full JD, <N> scored from snippet only (provisional, capped ≤3/5).

## 5/5
| Score | Title | Link | Evidence | Gaps | Hard blockers | Confidence |
|---|---|---|---|---|---|---|
| 5/5 | Senior Backend Engineer | https://www.104.com.tw/job/abc12 | JD: "5+ years Go, K8s required." Resume: "5y Go, K8s (SprintWise)." | none (core) | none | High |

## Posting Legitimacy
Screened: <N> requisitions · Flagged: <N> (ghost-job/stale: <n>, industry-risk: <n>)

| Title | Link | Type | Signals (quoted) | Note |
|---|---|---|---|---|
(one row per flagged requisition only — omit this table entirely if nothing was flagged, but always keep the Screened/Flagged summary line)

## Validation summary
- Totals verified: <raw> raw → <exact> exact-company → <unique ids> unique IDs → <unique reqs> unique requisitions.
- Score distribution claimed: 5/5: <N>, 4/5: <N>, 3/5: <N>, 2/5: <N>, 1/5: <N>.
- Duplicate requisitions found: <N> groups — [id1, id2]; [id3, id4, id5]. (or "none")
- Snippet-only (provisional, capped ≤3/5): <N>.
- Coverage: <state plainly what was actually reviewed — never "all"/"exhaustive" if anything was filtered or sampled>.
```

## 7. Validate before declaring the report complete

Run the validator on the file you just wrote — **never tell the user the report is done until it passes**:

```bash
python "$HOME/.claude/skills/104-ops/scripts/validate_report.py" output/104-ops-<company-slug>-<date>.md
```

A clean report:
```
PASS — output/104-ops-acme-robotics-taiwan-2026-07-08.md has no findings.
```
(exit code 0)

A broken one:
```
FAIL — 2 finding(s) in output/104-ops-acme-robotics-taiwan-2026-07-08.md:

  [job_count_matches_unique_ids] Counts line claims 7 unique job IDs, but 6 distinct job IDs actually appear in the report's tables.
  [high_scores_have_full_jd] Job 92ggz is scored 5/5 but its row is marked 'provisional' (snippet-only) — snippet-only caps at 3/5.
```
(exit code 1)

Any finding means the report has a real defect — a miscount, a cross-tier duplicate, an inconsistent duplicate-requisition score, a 4/5+ scored from a snippet, a missing evidence/gap cell, "all"/"exhaustive" coverage language while sampling occurred, a malformed link/table, or a decoding error. **Fix the report and rerun the validator — don't argue with it or ship a failing report.** If a finding looks wrong, re-read the check in `scripts/validate_report.py` before assuming it's a bug; these checks encode real mistakes made in earlier reports (see `scripts/test_validate_report.py` for the exact cases each check exists to catch — run `python scripts/test_validate_report.py` to confirm the validator itself is intact).

## Scoring at scale (parallel subagents / Workflow only)

If steps 3b-5 are orchestrated through parallel subagents (e.g. a Workflow's `parallel()`/`pipeline()`), **batch ~10-15 jobs per scoring agent call — never spawn one agent per job.** Each batch's prompt must still include the step 3b screen — it's easy for a batching prompt that only names "steps 4-5" to drop it silently, and a job skipped this way ships with no legitimacy read at all, not a false "clean" one. This skill routinely surfaces 45-90+ genuine listings once staffing noise and name collisions are filtered out; one-agent-per-job at that volume reliably triggers "Server is temporarily limiting requests" failures partway through (observed repeatedly at these scales) — a shared infrastructure throttle, not a usage limit. Batching cuts total agent count ~10x and avoids the throttle instead of just recovering from it afterward.

If a batch still fails: resume the same run (`Workflow({scriptPath, resumeFromRunId})`) — it replays every cached success and retries only the failed batch, never restart the whole script from scratch. If failures repeat immediately across two resumes, wait several minutes before resuming again; the throttle needs time to clear, not more back-to-back attempts.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Calling `search_jobs`/`get_job_detail` without checking they're connected | Run the ToolSearch check in step 0 first |
| Treating any URL as a hiring post | Read it — if it names no company, ask, don't guess |
| Trying to `WebFetch` a 104 job/company URL to get the company name | It 403s — ask the user instead, don't waste the call |
| Re-asking for the resume every run | Cache at `~/.claude/skills/104-ops/resume.md`, reuse silently |
| Scoring without citing resume/JD specifics | Every score needs the five Evidence fields, not a vague impression |
| Writing output outside `./output/` | Always write there, creating the folder if needed |
| One scoring agent per job in a parallel/Workflow run | Batch ~10-15 jobs per agent call instead — avoids the rate-limit throttle at 45-90+ listings |
| Treating "AngularJS"/"MS-SQL"/"Kubernetes"/"DISM" JD asks as satisfied by "Angular"/"SQL"/"Docker"/generic "Windows troubleshooting" on the resume | Check the False equivalences table — same word ≠ same requirement |
| Scoring 4/5 or 5/5 from a search snippet alone | Always pull `get_job_detail` first; snippet-only caps at 3/5, labeled provisional |
| Reporting "all listings reviewed" after filtering or narrowing the search | Report raw vs exact-company vs unique-ID vs unique-requisition vs scored counts separately, verified before writing |
| Declaring the report done without running the validator | Step 7 is mandatory — run `scripts/validate_report.py` and get a clean PASS first |
| Compacting a large 1/5 tier into a grouped link list | Every job gets a full table row, even 1/5s — the validator counts rows, not prose |
| Skipping the legitimacy screen because the fit score is already low (e.g. 1/5) | Step 3b runs regardless of fit — a job this candidate doesn't qualify for can still be a scam risk for a candidate who does |
| Flagging industry-risk on one signal alone (e.g. just a high posted salary) | Require 2+ co-occurring signals from the table before flagging — most single signals have an innocent explanation |
| Treating a reposted/stale listing as only a scoring dedup detail | The same repost data also feeds the ghost-job tier in step 3b — surface it in Posting Legitimacy too, not just the duplicate-requisition note |
