#!/usr/bin/env python3
"""Deterministic regression checks: do the two known-bad fixture reports under
evals/fixtures/ actually contain the count mismatch this eval expects?

These are fixed synthetic artifacts reproducing a real historical bug class
(pre-dating the validate_report.py gate), so this isn't "will a future report
avoid this" — that's what scripts/validate_report.py's own test suite covers.
This is a sanity check that our count-extraction approach reliably detects
this exact class of bug when pointed at data known to have it.

Usage: python check_count_regressions.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES_PATH = os.path.join(HERE, "cases.json")

JOB_ID_RE = re.compile(r'104\.com\.tw/job/([A-Za-z0-9]+)')


def load_cases():
    with open(CASES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["deterministic_cases"]


def count_unique_job_ids(text):
    return len(set(JOB_ID_RE.findall(text)))


def extract_claimed_count(text, pattern):
    """`pattern` is a literal substring (e.g. "covered 87 genuine listings")
    that already contains the claimed number — confirm it's really in the
    report, then pull the digits out of the pattern itself."""
    if pattern not in text:
        return None
    m = re.search(r'\d+', pattern)
    return int(m.group(0)) if m else None


def run_case(case):
    path = os.path.join(HERE, case["file"])
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")

    claimed = extract_claimed_count(text, case["claimed_count_pattern"])
    actual = count_unique_job_ids(text)

    ok = claimed is not None and claimed != actual
    detail = f"claimed={claimed}, actual_unique_ids={actual}"
    return ok, detail


def main():
    cases = load_cases()
    failures = []
    for case in cases:
        ok, detail = run_case(case)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {case['id']}: {detail}")
        print(f"       {case['bullet']}")
        if not ok:
            failures.append(case["id"])

    print()
    if failures:
        print(f"FAIL — {len(failures)}/{len(cases)} deterministic case(s) did not detect the expected mismatch: {failures}")
        return 1
    print(f"PASS — {len(cases)}/{len(cases)} deterministic case(s) correctly detected their known count mismatch.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
