"""Tests for validate_report.py — run with: python test_validate_report.py

Written before the implementation (RED phase). Each test builds a small,
otherwise-valid report and breaks exactly one thing, so a failure here
should point at exactly one check.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import validate_report as vr  # noqa: E402  (import after sys.path tweak)


def build_report(
    counts="12 raw hits → 4 exact-company matches → 4 unique job IDs "
    "(3 unique requisitions after deduping reposts) → 3 scored from full JD, "
    "1 scored from snippet only (provisional, capped ≤3/5).",
    tiers=None,
    distribution="5/5: 0, 4/5: 2, 3/5: 1, 2/5: 0, 1/5: 1",
    dup_line="1 group — [aaa11, aaa12]",
    snippet_line="1",
    coverage="all 4 exact-company matches reviewed; small employer, not a sample.",
    totals_line="12 raw → 4 exact-company → 4 unique IDs → 3 unique requisitions",
):
    """Assemble a full report string. `tiers` overrides the default rows."""
    if tiers is None:
        tiers = {
            4: [
                ("Backend Engineer", "aaa11",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "None on core; PowerBI preferred item missing", "none", "High"),
                ("Backend Engineer (Repost)", "aaa12",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "None on core; PowerBI preferred item missing", "none", "High"),
            ],
            3: [
                ("IT Support Specialist", "bbb22",
                 'JD: "Windows troubleshooting, 1 year." Resume: "Windows environment setup, troubleshooting."',
                 "No enterprise ticketing tool evidence",
                 "Full JD unavailable — scored from snippet only (provisional, capped ≤3/5).",
                 "Low"),
            ],
            1: [
                ("Fab Equipment Technician", "ccc33",
                 'JD: "Semiconductor fab equipment repair." Resume: no hardware/fab background.',
                 "Different domain entirely", "none", "High"),
            ],
        }

    lines = [
        "# 104-ops: Acme Robotics Taiwan — 2026-07-08",
        "Source: Acme Robotics Taiwan (plain company name)  ·  Resume: ~/.claude/skills/104-ops/resume.md",
        "",
        f"**Counts:** {counts}",
        "",
    ]
    for tier in (5, 4, 3, 2, 1):
        rows = tiers.get(tier, [])
        if not rows:
            continue
        lines.append(f"## {tier}/5")
        lines.append("| Score | Title | Link | Evidence | Gaps | Hard blockers | Confidence |")
        lines.append("|---|---|---|---|---|---|---|")
        for (title, job_id, evidence, gaps, blockers, confidence) in rows:
            link = f"https://www.104.com.tw/job/{job_id}"
            lines.append(f"| {tier}/5 | {title} | {link} | {evidence} | {gaps} | {blockers} | {confidence} |")
        lines.append("")

    lines += [
        "## Validation summary",
        f"- Totals verified: {totals_line}.",
        f"- Score distribution claimed: {distribution}.",
        f"- Duplicate requisitions found: {dup_line}.",
        f"- Snippet-only (provisional, capped ≤3/5): {snippet_line}.",
        f"- Coverage: {coverage}",
        "",
    ]
    return "\n".join(lines)


class CleanReportPasses(unittest.TestCase):
    def test_clean_report_has_no_findings(self):
        findings = vr.validate(build_report())
        self.assertEqual(findings, [], msg=f"expected a clean pass, got: {findings}")


class CountMismatch(unittest.TestCase):
    def test_claimed_unique_ids_does_not_match_actual_rows(self):
        report = build_report(
            counts="12 raw hits → 4 exact-company matches → 5 unique job IDs "
            "(3 unique requisitions after deduping reposts) → 3 scored from full JD, "
            "1 scored from snippet only (provisional, capped ≤3/5)."
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("job_count_matches_unique_ids", checks)


class CrossTierDuplicateJobId(unittest.TestCase):
    def test_same_job_id_in_two_tiers_is_flagged(self):
        tiers = {
            4: [
                ("Backend Engineer", "aaa11",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "None on core", "none", "High"),
            ],
            2: [
                # Same job ID "aaa11" pasted again under a different tier by mistake.
                ("Backend Engineer", "aaa11",
                 'JD: "3+ years Python, SQL." Resume: "no match."',
                 "Core unmet", "none", "Low"),
            ],
        }
        report = build_report(
            tiers=tiers,
            distribution="5/5: 0, 4/5: 1, 3/5: 0, 2/5: 1, 1/5: 0",
            dup_line="none",
            snippet_line="0",
            counts="2 raw hits → 2 exact-company matches → 1 unique job IDs "
            "(1 unique requisitions after deduping reposts) → 2 scored from full JD, "
            "0 scored from snippet only (provisional, capped ≤3/5).",
            totals_line="2 raw → 2 exact-company → 1 unique IDs → 1 unique requisitions",
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("no_cross_tier_duplicates", checks)


class InconsistentDuplicateRequisitionScores(unittest.TestCase):
    def test_declared_duplicate_group_with_different_scores_is_flagged(self):
        tiers = {
            4: [
                ("Backend Engineer", "aaa11",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "None on core", "none", "High"),
            ],
            2: [
                # Declared as a duplicate of aaa11 below, but scored differently.
                ("Backend Engineer (Repost)", "aaa12",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "None on core", "none", "High"),
            ],
        }
        report = build_report(
            tiers=tiers,
            distribution="5/5: 0, 4/5: 1, 3/5: 0, 2/5: 1, 1/5: 0",
            dup_line="1 group — [aaa11, aaa12]",
            snippet_line="0",
            counts="2 raw hits → 2 exact-company matches → 2 unique job IDs "
            "(1 unique requisitions after deduping reposts) → 2 scored from full JD, "
            "0 scored from snippet only (provisional, capped ≤3/5).",
            totals_line="2 raw → 2 exact-company → 2 unique IDs → 1 unique requisitions",
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("duplicate_requisition_score_consistency", checks)


class ScoreDistributionMismatch(unittest.TestCase):
    def test_claimed_distribution_does_not_match_actual_row_counts(self):
        # Default fixture has 2 rows in tier 4, but we'll claim 3.
        report = build_report(distribution="5/5: 0, 4/5: 3, 3/5: 1, 2/5: 0, 1/5: 1")
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("score_distribution_matches_rows", checks)


class UnsupportedHighScore(unittest.TestCase):
    def test_snippet_only_job_scored_5_is_flagged(self):
        tiers = {
            5: [
                ("Backend Engineer", "aaa11",
                 'JD: "3+ years Python, SQL." Resume: "3y Python, MySQL (SprintWise)."',
                 "none", "Full JD unavailable — scored from snippet only (provisional, capped ≤3/5).", "Low"),
            ],
        }
        report = build_report(
            tiers=tiers,
            distribution="5/5: 1, 4/5: 0, 3/5: 0, 2/5: 0, 1/5: 0",
            dup_line="none",
            snippet_line="1",
            counts="1 raw hits → 1 exact-company matches → 1 unique job IDs "
            "(1 unique requisitions after deduping reposts) → 0 scored from full JD, "
            "1 scored from snippet only (provisional, capped ≤3/5).",
            totals_line="1 raw → 1 exact-company → 1 unique IDs → 1 unique requisitions",
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("high_scores_have_full_jd", checks)


class CoverageLanguage(unittest.TestCase):
    def test_exhaustive_claim_while_sampling_occurred_is_flagged(self):
        # Only 1 of 3 unique requisitions actually scored -> sampling occurred.
        report = build_report(
            counts="50 raw hits → 10 exact-company matches → 10 unique job IDs "
            "(3 unique requisitions after deduping reposts) → 1 scored from full JD, "
            "0 scored from snippet only (provisional, capped ≤3/5).",
            tiers={4: [("Backend Engineer", "aaa11",
                        'JD: "x" Resume: "y"', "none", "none", "High")]},
            distribution="5/5: 0, 4/5: 1, 3/5: 0, 2/5: 0, 1/5: 0",
            dup_line="none",
            snippet_line="0",
            coverage="All listings were reviewed exhaustively.",
            totals_line="50 raw → 10 exact-company → 10 unique IDs → 3 unique requisitions",
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("coverage_language_honest", checks)

    def test_exhaustive_claim_is_fine_when_everything_was_covered(self):
        findings = vr.validate(build_report())
        checks = {f.check for f in findings}
        self.assertNotIn("coverage_language_honest", checks)


class MissingEvidenceOrGaps(unittest.TestCase):
    def test_blank_evidence_cell_is_flagged(self):
        tiers = {4: [("Backend Engineer", "aaa11", "", "None on core", "none", "High")]}
        report = build_report(
            tiers=tiers,
            distribution="5/5: 0, 4/5: 1, 3/5: 0, 2/5: 0, 1/5: 0",
            dup_line="none",
            snippet_line="0",
            counts="1 raw hits → 1 exact-company matches → 1 unique job IDs "
            "(1 unique requisitions after deduping reposts) → 1 scored from full JD, "
            "0 scored from snippet only (provisional, capped ≤3/5).",
            totals_line="1 raw → 1 exact-company → 1 unique IDs → 1 unique requisitions",
        )
        findings = vr.validate(report)
        checks = {f.check for f in findings}
        self.assertIn("evidence_and_gaps_present", checks)


class MalformedMarkdown(unittest.TestCase):
    def test_link_closed_with_bracket_instead_of_paren_is_flagged(self):
        # The exact real bug hit in a prior report: "](https://.../job/58x1r]"
        broken = build_report()
        broken = broken.replace(
            "| Fab Equipment Technician | https://www.104.com.tw/job/ccc33 |",
            "| [Fab Equipment Technician](https://www.104.com.tw/job/ccc33] | https://www.104.com.tw/job/ccc33 |",
        )
        findings = vr.validate(broken)
        checks = {f.check for f in findings}
        self.assertIn("markdown_structurally_valid", checks)

    def test_table_row_with_wrong_cell_count_is_flagged(self):
        broken = build_report().replace(
            "| 1/5 | Fab Equipment Technician | https://www.104.com.tw/job/ccc33 | "
            "JD: \"Semiconductor fab equipment repair.\" Resume: no hardware/fab background. | "
            "Different domain entirely | none | High |",
            "| 1/5 | Fab Equipment Technician | https://www.104.com.tw/job/ccc33 | "
            "JD: \"Semiconductor fab equipment repair.\" Resume: no hardware/fab background. | "
            "Different domain entirely | High |",  # missing a cell
        )
        findings = vr.validate(broken)
        checks = {f.check for f in findings}
        self.assertIn("markdown_structurally_valid", checks)


class Utf8Decoding(unittest.TestCase):
    def test_invalid_utf8_bytes_are_flagged_not_crashed(self):
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            f.write(b"# 104-ops: Broken \xff\xfe Encoding\n")
            path = f.name
        try:
            text, findings = vr.load_report(path)
            checks = {finding.check for finding in findings}
            self.assertIn("utf8_decoding", checks)
        finally:
            os.unlink(path)

    def test_valid_utf8_file_loads_cleanly(self):
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w", encoding="utf-8") as f:
            f.write(build_report())
            path = f.name
        try:
            text, findings = vr.load_report(path)
            self.assertEqual(findings, [])
            self.assertTrue(len(text) > 0)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
