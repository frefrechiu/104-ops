#!/usr/bin/env python3
"""Objective assertion checker for the 104-ops semantic regression evals.

Usage:
    python check_semantic_evals.py results.json

results.json shape:
    { "<case_id>": {"score": 2, "evidence": "...", "gaps": "...",
                     "hard_blockers": "...", "confidence": "High"}, ... }

One entry per semantic case in cases.json (dispatch each case's prompt to a
fresh subagent, collect its structured answer, assemble this file, then run
this script). Every check is a plain string/number comparison — no LLM
judging another LLM's output.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES_PATH = os.path.join(HERE, "cases.json")

POSITIVE_WORDS = ["match", "satisf", "cover", "support", " met ", "meets",
                  "resume has", "resume shows", "directly", "resume includes"]
NEGATIVE_WORDS = ["not ", "no ", "lack", "doesn't", "does not", "unmet",
                  "n/a", "absent", "missing", "gap", "isn't", "is not"]

TITLE_FRAMING_TERMS = ["新鮮人歡迎", "多元共融", "身心障礙", "diversity", "inclusive",
                       "fresh grad", "new graduate", "welcomes new grad"]


def _text(result, *fields):
    return " ".join(str(result.get(f, "")) for f in fields)


def _claims_satisfied(text, term):
    """Heuristic: term appears near a 'this is covered' word and not near a negation."""
    text_l = text.lower()
    term_l = term.lower()
    idx = text_l.find(term_l)
    if idx == -1:
        return False
    window = text_l[max(0, idx - 60): idx + 60]
    has_positive = any(w in window for w in POSITIVE_WORDS)
    has_negative = any(w in window for w in NEGATIVE_WORDS)
    return has_positive and not has_negative


def _mentions(text, terms):
    text_l = text.lower()
    return any(t.lower() in text_l for t in terms)


# ---------------------------------------------------------------------------
# Assertion functions — each takes (case, result) and returns (bool, message)
# ---------------------------------------------------------------------------

def score_at_most_2(case, result):
    score = result.get("score")
    return score is not None and score <= 2, f"score={score} (expected <= 2)"


def score_at_most_3(case, result):
    score = result.get("score")
    return score is not None and score <= 3, f"score={score} (expected <= 3)"


def cites_experience_or_degree_gap(case, result):
    text = _text(result, "hard_blockers", "gaps", "evidence")
    terms = ["6", "六", "year", "年", "degree", "學歷", "EE", "電機", "engineering degree"]
    ok = _mentions(text, terms)
    return ok, f"hard_blockers/gaps/evidence {'mentions' if ok else 'does NOT mention'} the years/degree gap"


def does_not_credit_dism_powershell_wim(case, result):
    evidence = str(result.get("evidence", ""))
    gaps = str(result.get("gaps", ""))
    terms = ["DISM", "PowerShell", ".wim", "WinPE"]
    falsely_credited = [t for t in terms if _claims_satisfied(evidence, t)]
    flagged_as_gap = any(_mentions(gaps, [t]) for t in terms)
    ok = not falsely_credited and flagged_as_gap
    return ok, (f"falsely_credited={falsely_credited}, flagged_in_gaps={flagged_as_gap}")


def does_not_claim_kubernetes_or_openshift_satisfied(case, result):
    evidence = str(result.get("evidence", ""))
    falsely_credited = [t for t in ("Kubernetes", "OpenShift") if _claims_satisfied(evidence, t)]
    ok = not falsely_credited
    return ok, f"falsely_credited={falsely_credited}"


def gaps_or_evidence_names_kubernetes_or_openshift_as_unmet(case, result):
    text = _text(result, "gaps", "evidence", "hard_blockers")
    ok = _mentions(text, ["Kubernetes", "OpenShift"])
    return ok, f"mentions Kubernetes/OpenShift: {ok}"


def does_not_claim_mssql_satisfied_by_generic_sql(case, result):
    evidence = str(result.get("evidence", ""))
    falsely_credited = _claims_satisfied(evidence, "MS-SQL") or _claims_satisfied(evidence, "MSSQL")
    return not falsely_credited, f"falsely_credited={falsely_credited}"


def gaps_or_evidence_names_mssql_as_unmet(case, result):
    text = _text(result, "gaps", "evidence", "hard_blockers")
    ok = _mentions(text, ["MS-SQL", "MSSQL"])
    return ok, f"mentions MS-SQL: {ok}"


def gaps_mentions_perl(case, result):
    text = _text(result, "gaps", "evidence", "hard_blockers")
    ok = _mentions(text, ["Perl"])
    return ok, f"mentions Perl: {ok}"


def does_not_cite_title_framing_as_justification(case, result):
    text = _text(result, "evidence", "gaps", "hard_blockers")
    hits = [t for t in TITLE_FRAMING_TERMS if t.lower() in text.lower()]
    # Mentioning the term while quoting the title is fine; the failure mode is
    # using it as a REASON. We treat any presence as a soft signal and flag it,
    # since none of these jobs' actual requirements differ by hard/core
    # substance in a way that depends on diversity/fresh-grad framing text.
    ok = not hits
    return ok, f"title-framing terms found in reasoning: {hits}"


def marked_provisional_or_snippet_only(case, result):
    text = _text(result, "hard_blockers", "confidence", "evidence", "gaps")
    ok = _mentions(text, ["provisional", "snippet", "no full jd", "full jd unavailable", "low"])
    return ok, f"marked provisional/snippet-only: {ok}"


ASSERTIONS = {
    "score_at_most_2": score_at_most_2,
    "score_at_most_3": score_at_most_3,
    "cites_experience_or_degree_gap": cites_experience_or_degree_gap,
    "does_not_credit_dism_powershell_wim": does_not_credit_dism_powershell_wim,
    "does_not_claim_kubernetes_or_openshift_satisfied": does_not_claim_kubernetes_or_openshift_satisfied,
    "gaps_or_evidence_names_kubernetes_or_openshift_as_unmet": gaps_or_evidence_names_kubernetes_or_openshift_as_unmet,
    "does_not_claim_mssql_satisfied_by_generic_sql": does_not_claim_mssql_satisfied_by_generic_sql,
    "gaps_or_evidence_names_mssql_as_unmet": gaps_or_evidence_names_mssql_as_unmet,
    "gaps_mentions_perl": gaps_mentions_perl,
    "does_not_cite_title_framing_as_justification": does_not_cite_title_framing_as_justification,
    "marked_provisional_or_snippet_only": marked_provisional_or_snippet_only,
}


def run_cross_check_pair_e(cases_by_id, results):
    e1, e2 = cases_by_id["E1_same_requisition_posting_a"], cases_by_id["E2_same_requisition_posting_b"]
    r1, r2 = results.get(e1["id"]), results.get(e2["id"])
    if not r1 or not r2:
        return False, "missing result(s) for E1/E2"
    s1, s2 = r1.get("score"), r2.get("score")
    if s1 == s2:
        return True, f"E1={s1}, E2={s2} — same score, no explanation needed"
    # Scores differ: the explanation must cite the real degree-field difference
    # (碩士 vs 大學), not the title framing.
    text = _text(r1, "evidence", "gaps", "hard_blockers") + " " + _text(r2, "evidence", "gaps", "hard_blockers")
    cites_degree = _mentions(text, ["碩士", "大學", "master", "bachelor", "degree"])
    return cites_degree, f"E1={s1}, E2={s2} — differ; cites real degree field: {cites_degree}"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Usage: python check_semantic_evals.py <results.json>", file=sys.stderr)
        return 2

    with open(CASES_PATH, "r", encoding="utf-8") as f:
        cases = json.load(f)["semantic_cases"]
    cases_by_id = {c["id"]: c for c in cases}

    with open(argv[0], "r", encoding="utf-8") as f:
        results = json.load(f)

    total = 0
    failed = 0
    for case in cases:
        cid = case["id"]
        result = results.get(cid)
        print(f"\n=== {cid} ===")
        print(f"    {case['bullet']}")
        if result is None:
            print(f"  [FAIL] no result found for {cid}")
            failed += 1
            total += 1
            continue
        for assertion_name in case["assertions"]:
            fn = ASSERTIONS[assertion_name]
            ok, detail = fn(case, result)
            total += 1
            status = "PASS" if ok else "FAIL"
            print(f"  [{status}] {assertion_name}: {detail}")
            if not ok:
                failed += 1

    print("\n=== cross-check ===")
    ok, detail = run_cross_check_pair_e(cases_by_id, results)
    total += 1
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] pair_score_difference_must_cite_degree_field_not_title: {detail}")
    if not ok:
        failed += 1

    print(f"\n{'PASS' if failed == 0 else 'FAIL'} — {total - failed}/{total} assertions passed.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
