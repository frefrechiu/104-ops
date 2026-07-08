# Contributing

## The one rule

**Only edit files under `.claude/skills/104-ops/` and `.claude/skills/104-archetype/`.**
Every other CLI's directory (`.agents/`, `.grok/`, `.kimi/`, `.opencode/`,
`.qwen/`, `.antigravitycli/`) is a generated mirror. Editing a mirror directly
gets silently overwritten (or flagged as drift by CI) the next time someone
runs the sync script.

After changing anything under `.claude/skills/*`, regenerate the mirrors:

```bash
node scripts/sync-skills.mjs
```

Commit the mirror changes alongside your source edit — CI's `mirrors-in-sync`
job fails the build if you forget.

## Running the eval suite

Before opening a PR that touches scoring logic (`SKILL.md`'s Score rules,
Score caps, False equivalences, or the step 3b legitimacy screen), re-run the
regression suite:

```bash
# Deterministic checks — no setup needed
python .claude/skills/104-ops/scripts/test_validate_report.py
python .claude/skills/104-ops/evals/check_count_regressions.py

# Semantic checks — need a live subagent per case, see
# .claude/skills/104-ops/evals/README.md for the exact procedure
python .claude/skills/104-ops/evals/check_semantic_evals.py results.json
```

For `104-archetype`, re-run its fixture in `.claude/skills/104-archetype/evals/fixtures.md`
against the must-hold table in its header.

If a case fails, revise `SKILL.md` and re-dispatch **all** semantic cases, not
just the failing one — a rubric change can shift other scores too.

## Testing locally

Copy `resume.example.md` to `resume.md` (104-ops) and `cv.example.md` to
`cv.md` (104-archetype) to try the skill end-to-end, or use your own real
resume — both filenames are gitignored, so neither can end up in a commit.

## Pull requests

- Keep PRs scoped to one change (a rubric tweak, a new signal, a doc fix).
- Describe *why*, not just *what* — the eval cases exist because a specific
  real scoring bug was found; new rubric changes should reference the failure
  mode they close.
- No secrets, no real personal data (resumes, application history, employer
  names tied to a real job search) in any file that ships — see the eval
  fixtures for the pattern (fictional candidate, fictional or genericized
  companies, same bug-catching JD substance).
