---
name: 104-archetype
description: Use when the user runs /104-archetype (with a company name, 104.com.tw URL, or PTT job-referral link) to map that company's 104 openings to AI-era role archetypes (LLMOps, Agentic, PM, SA, FDE, Transformation) and get an A-F fit evaluation with salary data and STAR interview prep against their CV
---

# 104-archetype

## Overview

Company lead → that company's 104.com.tw openings → each classified into an AI-era archetype or **None** → archetype-relevant jobs deep-evaluated **A-F** against the CV, with sourced comp research and CV-anchored STAR stories → one report in `output/`. A grade is a claim: every Match pairs a quoted JD line with a quoted CV line.

**REQUIRED SUB-SKILL:** 104-ops (`~/.claude/skills/104-ops/SKILL.md`) — follow its steps 0–3 verbatim for the job104-mcp connection check, company resolution (never WebFetch a 104 URL), search + exact-company filtering, dedup, and full-JD fetches, then its **step 3b Posting Legitimacy & Industry-Risk Screen** on every exact-company job before archetype detection — a **None**-archetype job can still be a scam-adjacent listing worth flagging, so screening never waits on relevance; apply its **False equivalences** table when grading; follow its **Scoring at scale** batching rule for parallel runs. This skill replaces 104-ops steps 4–7 with the pipeline below.

## 1. CV — first use only

Check `~/.claude/skills/104-archetype/cv.md`.
- **Missing**: if `~/.claude/skills/104-ops/resume.md` exists, copy it to `cv.md` and continue. Otherwise ask for the resume file path and run `markitdown "<path>" -o ~/.claude/skills/104-archetype/cv.md`.
- **Present**: reuse silently; only regenerate when the user hands over a new resume or asks.

## 2. Archetype detection — every exact-company job

Classify from the job's **core responsibilities** (工作內容 — what the role does day-to-day), never from keyword mentions, the job title alone, or the company being an AI company. Title + snippet is enough for detection; the full JD is required later for grading.

| Archetype | Core-duty signals |
|---|---|
| LLMOps | Builds/operates model serving & inference platforms (vLLM, Triton, TGI), GPU scheduling, model-deployment CI/CD, model monitoring/eval infrastructure |
| Agentic | Builds LLM application systems: agents, multi-agent orchestration, RAG pipelines, tool/function calling, MCP, prompt/eval engineering as a core duty |
| PM | Owns an AI product's roadmap/PRD, cross-functional coordination, user interviews, metrics-driven product decisions |
| SA | Solutions/technical architect: pre/post-sales solution design, PoC ownership, customer-facing cloud/AI architecture consulting |
| FDE | Forward-deployed: 駐點/on-site at customers, deploys & integrates the vendor's AI product into client environments, production firefighting, feeds requirements back |
| Transformation | Drives internal AI adoption: digital-transformation programs, process re-engineering with AI, enablement/training/change management |

**None is a first-class outcome, not a fallback.** A job whose core duties match no row is **None** — conventional backend/frontend/QA/IT/data/non-AI-PM roles at an AI company are still None. Never pick the "nearest" archetype; nearest-fit labels are exactly how a 資深後端工程師 req gets mislabeled SA. None jobs go in the report's *Not archetype-relevant* table (title, link, one-line reason) and are **not** deep-evaluated. If two archetypes genuinely fit the core duties, pick the dominant one and note the secondary in parentheses.

## 3. A-F evaluation — archetype-relevant jobs only

Pull `get_job_detail` before grading; decompose the JD per 104-ops step 4 (hard requirements / core responsibilities / preferred / seniority gate).

Grades are the closed set **A, B, C, D, F** — no plus/minus, no invented scales, no "D+".

| Grade | Rule |
|---|---|
| A | Every hard requirement and core responsibility has explicit CV evidence; seniority gate met; only preferred items missing |
| B | No hard blocker; most core requirements evidenced; 1–2 minor gaps |
| C | Meaningful overlap but one major core gap or a modest seniority gap; worth a tailored application |
| D | A hard blocker (unmet 必備 requirement) or multiple core gaps; long shot |
| F | Different function, domain, or career stage entirely |

**Caps override the rubric** (mirrors 104-ops step 5):

| Condition | Max grade |
|---|---|
| Explicit 3+ year requirement, unmet | D |
| Explicit 1–2 year requirement, unmet | C |
| Senior/Staff/Lead/Manager title, no equivalent CV experience | D |
| Required degree/domain the CV lacks | D |
| Snippet-only (full JD unavailable) | C, labeled **provisional** |
| Any job | Never A or B without the full JD pulled |

## 4. Per-job evaluation sections

Every archetype-relevant job gets this section, in this order. **Comp** and **STAR** are filled only for grades A/B/C; for D/F write `skipped — grade below C` so the omission is visible.

```markdown
### <Grade> — <Title>（<Archetype>）
Link: <104 URL> · Salary posted: <verbatim from JD, e.g. 面議（經常性薪資達4萬元） or the posted range>

**Match:** <JD line quoted> ↔ <CV line quoted> (one pair per met requirement; "none" if none)
**Gaps:** <unmet hard/core items>; cap applied: <which row of the caps table, or "none">
**Comp:** <see recipe>
**STAR:** <see recipe>
**Verdict:** <one line: apply / tailored attempt / do not apply, and why>
```

**Comp recipe** (A/B/C only): (1) record the JD-posted salary verbatim first — note that 「經常性薪資達4萬元」 is a legal-floor disclosure, not a range; (2) search company-specific Taiwan sources — levels.fyi company page, 比薪水 salary.tw, GoodJob — and attach the source link to **every** figure; (3) only if nothing company-specific exists, give one role-level Taiwan market range, cited, and say it is not company-specific; (4) an uncited number is a defect, and skip generic trend claims ("X% premium") entirely.

**STAR recipe** (A/B/C only): 2–3 stories, each anchored to a **named** CV project/role and mapped to a quoted JD duty. The CV is the only source of facts — if no honest story covers a duty, write `no CV basis — gap to close`, don't invent or inflate one. Reframing real work honestly is fine; claiming experience the CV doesn't contain is not.

## 5. Report

Write `output/104-archetype-<company-slug>-<YYYY-MM-DD>.md` (slug rule as in 104-ops step 6; create `output/` if missing):

```markdown
# 104-archetype: <Company> — <date>
Source: <original input> · CV: ~/.claude/skills/104-archetype/cv.md

**Counts:** <raw hits> raw → <exact-company> exact-company → <unique requisitions> unique requisitions → <N> archetype-relevant (deep-evaluated) + <N> None (listed only).

## Archetype map
| Archetype | Count | Jobs |
|---|---|---|
(one row per archetype that matched, plus a None row)

## Deep evaluations
(per-job sections from step 4, ordered A → F)

## Not archetype-relevant (None)
| Title | Link | Why None |
|---|---|---|

## Posting Legitimacy
Screened: <N> exact-company jobs (archetype-relevant + None combined) · Flagged: <N> (ghost-job/stale: <n>, industry-risk: <n>)

| Title | Link | Type | Signals (quoted) | Note |
|---|---|---|---|---|
(one row per flagged requisition only — omit this table entirely if nothing was flagged, but always keep the Screened/Flagged summary line; per 104-ops step 3b)

## Grade summary
A: <n> · B: <n> · C: <n> · D: <n> · F: <n> · None: <n>
Coverage: <what was actually reviewed — never "all"/"exhaustive" if filtered or sampled (104-ops step 3 count rules apply)>
```

Before declaring the report done, verify: counts line matches the tables; every grade is in {A,B,C,D,F}; every A/B has a full JD behind it; every comp figure has a link; every STAR story names a CV item; every exact-company job (archetype-relevant or None) was screened per 104-ops step 3b, not just the deep-evaluated ones.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Labeling a conventional SWE/IT job with the "nearest" archetype (e.g. backend → SA) | None is the correct classification — list it, don't deep-evaluate it |
| Grade modifiers like "D+" or a self-invented scale | Closed set A/B/C/D/F; the rubric and caps tables are the only scale |
| Comp numbers without a source link, or generic "X% premium" trend claims | Every figure cited per the Comp recipe; JD-posted salary recorded verbatim first |
| STAR story asserting experience the CV doesn't contain | Anchor every story to a named CV item, or write "no CV basis — gap to close" |
| Treating 「經常性薪資達4萬元」 as the offer range | It's a legal-floor disclosure; say so |
| Grading A/B from a snippet | Full JD required; snippet-only caps at C provisional |
| Counting Docker as Kubernetes, or AI-assisted coding as building LLM/RAG/agent systems | Apply the 104-ops False equivalences table |
| Skipping the archetype step and deep-evaluating everything | Detection is the relevance filter — None jobs cost one table row, nothing more |
| Only screening archetype-relevant jobs for posting legitimacy | Screen every exact-company job, None included — a scam-adjacent listing doesn't stop being one just because it's off-archetype |
