# 104-ops

Two Claude Code (and friends) skills that turn a company lead into a scored,
evidence-cited shortlist of that company's openings on [104.com.tw](https://www.104.com.tw),
Taiwan's largest job bank — matched against your resume, with a separate
posting-legitimacy screen for ghost jobs and disguised gambling-recruitment
scams.

- **`/104-ops <company>`** — every open listing at that company, scored 1–5
  against your resume, with score caps and a false-equivalences table so
  keyword overlap can't inflate a score.
- **`/104-archetype <company>`** — the same search, but classified into
  AI-era role archetypes (LLMOps, Agentic, Product Manager, Solutions
  Architect, Forward Deployed Engineer, Transformation) first, then deep-graded
  A–F with sourced comp research and CV-anchored STAR interview stories.

A score or grade is a claim, not a vibe: every match pairs a quoted line from
the job description with a quoted line from your resume. Nothing gets a 4 or
5 without the full job description actually being fetched.

## Why this exists

104's search is a firehose — a company name search returns staffing agencies
naming the target as a client, sister legal entities, reposted duplicates, and
a long tail of irrelevant hits alongside the real openings. Manually reading
40+ postings to find the handful worth applying to doesn't scale. This skill
does the filtering, decomposes each JD into hard requirements vs. nice-to-haves,
and refuses to credit a resume with something it doesn't actually say.

It also screens every listing — independent of fit score — for two safety
signals: whether the posting looks like an actual active opening (ghost-job
detection from posting age, applicant count, and reposting pattern), and
whether it matches a documented pattern of disguised gambling-platform
recruitment on 104 (see [`SKILL.md`'s step 3b](.claude/skills/104-ops/SKILL.md)
for the full signal table). Neither ever changes the fit score — a job you
don't qualify for can still be a scam risk for someone who does.

## Prerequisites

- [Claude Code](https://claude.com/claude-code) (or another supported CLI —
  see [Supported CLIs](#supported-clis) below)
- [`job104-mcp`](https://pypi.org/project/job104-mcp/) — the MCP server this
  skill uses to search and fetch listings from 104.com.tw:
  ```json
  { "mcpServers": { "job104": { "command": "uvx", "args": ["job104-mcp@latest"] } } }
  ```
- [`markitdown`](https://github.com/microsoft/markitdown) — converts your
  resume (PDF/DOCX/etc.) to Markdown on first use:
  ```bash
  pip install 'markitdown[all]'
  ```
- Python 3 (for the report validator) — no third-party dependencies.

## Install

Clone this repo, then copy (or symlink) the skill directories into your CLI's
skills location. For Claude Code:

```bash
git clone https://github.com/frefrechiu/104-ops.git
cp -r 104-ops/.claude/skills/104-ops ~/.claude/skills/104-ops
cp -r 104-ops/.claude/skills/104-archetype ~/.claude/skills/104-archetype
```

Other CLIs work the same way, from their own mirror directory in this repo
(`.agents/skills/`, `.grok/skills/`, `.kimi/skills/`, `.opencode/skills/`,
`.qwen/skills/`, `.antigravitycli/skills/`) — copy the `104-ops`/`104-archetype`
folder from whichever mirror matches your tool into that tool's skills path.

On first use, the skill asks for your resume file path once and caches a
Markdown conversion (`resume.md` for 104-ops, `cv.md` for 104-archetype) —
never re-asks after that. See `resume.example.md`/`cv.example.md` in each
skill's directory for the expected shape.

## Usage

```
/104-ops Acme Robotics Taiwan
/104-archetype Acme Robotics Taiwan
```

Accepts a plain company name, a 104.com.tw job/company URL (asks you to
confirm the company name, since those URLs can't be resolved directly — see
`SKILL.md` step 2 for why), or a PTT job-referral post URL.

Each run writes a report to `output/104-ops-<company-slug>-<date>.md` (or
`104-archetype-...`) and — for `/104-ops` — validates it with a deterministic
Python script before declaring it done, catching count mismatches, unsupported
high scores, and other structural defects before you ever see the report.

### Example report shape

```markdown
# 104-ops: Acme Robotics Taiwan — 2026-01-15

**Counts:** 12 raw hits → 8 exact-company matches → 8 unique job IDs → 8 scored from full JD, 0 snippet-only.

## 4/5
| Score | Title | Link | Evidence | Gaps | Hard blockers | Confidence |
|---|---|---|---|---|---|---|
| 4/5 | Backend Engineer | https://www.104.com.tw/job/abc12 | JD: "3+ years Go" ↔ Resume: "3y Go (ProjectX)" | Kubernetes preferred, not required | none | High |

## Posting Legitimacy
Screened: 8 requisitions · Flagged: 0
```

## How scoring works

| Rule | What it means |
|---|---|
| Score caps override the base rubric | An unmet explicit 3+ year requirement caps at 2/5, no matter how well everything else matches |
| Snippet-only caps at 3/5, labeled provisional | Never 4/5 or 5/5 without the full job description actually fetched |
| False equivalences table | Angular ≠ AngularJS, generic SQL ≠ Oracle/MS-SQL, Docker ≠ Kubernetes/OpenShift, using an AI coding assistant ≠ building LLM/RAG/agent systems — keyword overlap alone never counts |
| Posting Legitimacy screen (step 3b) | Ghost-job/freshness tier + a 2-signal-minimum industry-risk flag for disguised gambling-recruitment patterns — both independent of the fit score |

Full rubric, score-cap table, and the legitimacy screen's signal list live in
[`.claude/skills/104-ops/SKILL.md`](.claude/skills/104-ops/SKILL.md).

## Regression testing

Both skills ship a regression eval suite guarding the scoring rubric against
real failure modes found during development (crediting Docker as Kubernetes,
letting "fresh graduates welcome" wording excuse a hard requirement, scoring
a snippet as if it were a full JD, and more). See
[`.claude/skills/104-ops/evals/README.md`](.claude/skills/104-ops/evals/README.md)
and [`.claude/skills/104-archetype/evals/fixtures.md`](.claude/skills/104-archetype/evals/fixtures.md).

## Supported CLIs

Claude Code, and mirrored for Codex-family/generic agents (`.agents/`), Grok,
Kimi, OpenCode, Qwen, and Antigravity CLI — see
[CONTRIBUTING.md](CONTRIBUTING.md) for how the mirrors are kept in sync.

## License

[MIT](LICENSE)
