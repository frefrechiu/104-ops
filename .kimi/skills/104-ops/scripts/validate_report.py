#!/usr/bin/env python3
"""Deterministic validator for 104-ops report output.

Checks a report markdown file against the counting, scoring-cap, and
formatting rules in SKILL.md. Every check here exists because an earlier
104-ops report actually got it wrong — see test_validate_report.py for the
exact cases (count mismatches, duplicate IDs, inconsistent duplicate scores,
unsupported 5/5s, a malformed link that shipped in a real report, etc).

Usage:
    python validate_report.py output/104-ops-acme-robotics-taiwan-2026-07-08.md

Exit code 0 + "PASS" = the report may be declared complete.
Exit code 1 + a list of findings = fix the report and rerun this script.

No third-party dependencies (stdlib only), so it runs anywhere Python 3 does.
"""
import re
import sys
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Finding:
    check: str
    message: str

    def __str__(self):
        return f"[{self.check}] {self.message}"


@dataclass
class Row:
    tier: int
    cells: list
    job_id: str = None
    raw_line: str = ""

    @property
    def evidence(self):
        return self.cells[3] if len(self.cells) > 3 else ""

    @property
    def gaps(self):
        return self.cells[4] if len(self.cells) > 4 else ""

    @property
    def hard_blockers(self):
        return self.cells[5] if len(self.cells) > 5 else ""

    @property
    def confidence(self):
        return self.cells[6] if len(self.cells) > 6 else ""


@dataclass
class ReportData:
    counts: dict = None
    distribution: dict = None
    dup_groups: list = field(default_factory=list)
    coverage_text: str = ""
    tiers: dict = field(default_factory=dict)  # tier(int) -> list[Row]


# ---------------------------------------------------------------------------
# Regexes
# ---------------------------------------------------------------------------

TIER_HEADER_RE = re.compile(r'^##\s*([1-5])/5\s*$')
JOB_ID_RE = re.compile(r'104\.com\.tw/job/([A-Za-z0-9]+)')
MALFORMED_LINK_RE = re.compile(r'\[[^\]\n]*\]\([^)\n]*\]')

COUNTS_RE = re.compile(
    r'\*\*Counts:\*\*\s*(?P<raw>\d+)\s*raw hits\s*→\s*(?P<exact>\d+)\s*exact-company matches\s*→\s*'
    r'(?P<unique_ids>\d+)\s*unique job IDs\s*\((?P<unique_reqs>\d+)\s*unique requisitions[^)]*\)\s*→\s*'
    r'(?P<full_jd>\d+)\s*scored from full JD,\s*(?P<snippet_only>\d+)\s*scored from snippet only'
)

DIST_RE = re.compile(
    r'[Ss]core distribution claimed:\s*'
    r'5/5:\s*(?P<t5>\d+),\s*4/5:\s*(?P<t4>\d+),\s*3/5:\s*(?P<t3>\d+),\s*2/5:\s*(?P<t2>\d+),\s*1/5:\s*(?P<t1>\d+)'
)

DUP_LINE_RE = re.compile(r'[Dd]uplicate requisitions found:\s*(.*?)(?:\n|$)')
GROUP_RE = re.compile(r'\[([^\]]+)\]')
COVERAGE_RE = re.compile(r'-\s*Coverage:\s*(.*?)(?:\n|$)')
ALL_WORD_RE = re.compile(r'\ball\b', re.IGNORECASE)
EXHAUSTIVE_RE = re.compile(r'exhaustive', re.IGNORECASE)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def _parse_tables(text, findings):
    lines = text.split("\n")
    tiers = {}
    current_tier = None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = TIER_HEADER_RE.match(line.strip())
        if m:
            current_tier = int(m.group(1))
            tiers.setdefault(current_tier, [])
            i += 1
            continue
        if current_tier is not None and line.strip().startswith("|"):
            header_cells = _split_row(line)
            i += 1
            if i < len(lines) and lines[i].strip().startswith("|"):
                i += 1  # skip the "|---|---|" separator row
            while i < len(lines) and lines[i].strip().startswith("|"):
                data_line = lines[i]
                cells = _split_row(data_line)
                if len(cells) != len(header_cells):
                    findings.append(Finding(
                        "markdown_structurally_valid",
                        f"Row in ## {current_tier}/5 has {len(cells)} cells, "
                        f"expected {len(header_cells)} (header: {header_cells}): {data_line.strip()!r}",
                    ))
                else:
                    link_cell = cells[2] if len(cells) > 2 else ""
                    jm = JOB_ID_RE.search(link_cell)
                    job_id = jm.group(1) if jm else None
                    if job_id is None:
                        findings.append(Finding(
                            "markdown_structurally_valid",
                            f"Row in ## {current_tier}/5 has no parseable 104 job link: {data_line.strip()!r}",
                        ))
                    tiers[current_tier].append(Row(current_tier, cells, job_id, data_line))
                i += 1
            current_tier = None
            continue
        i += 1
    return tiers


def parse_report(text):
    """Parse a report's markdown text into a ReportData, plus any structural findings."""
    findings = []

    if MALFORMED_LINK_RE.search(text):
        for m in MALFORMED_LINK_RE.finditer(text):
            findings.append(Finding(
                "markdown_structurally_valid",
                f"Markdown link opens with '](' but closes with ']' instead of ')': {m.group(0)!r}",
            ))

    counts = None
    cm = COUNTS_RE.search(text)
    if cm:
        counts = {k: int(v) for k, v in cm.groupdict().items()}
    else:
        findings.append(Finding("report_format", "Could not find/parse the '**Counts:**' line."))

    distribution = None
    dm = DIST_RE.search(text)
    if dm:
        distribution = {5: int(dm.group("t5")), 4: int(dm.group("t4")), 3: int(dm.group("t3")),
                         2: int(dm.group("t2")), 1: int(dm.group("t1"))}
    else:
        findings.append(Finding("report_format", "Could not find/parse the 'Score distribution claimed:' line."))

    dup_groups = []
    dl = DUP_LINE_RE.search(text)
    if dl:
        for gm in GROUP_RE.finditer(dl.group(1)):
            ids = [x.strip() for x in gm.group(1).split(",") if x.strip()]
            if ids:
                dup_groups.append(ids)

    coverage_text = ""
    cov = COVERAGE_RE.search(text)
    if cov:
        coverage_text = cov.group(1)

    tiers = _parse_tables(text, findings)

    data = ReportData(counts=counts, distribution=distribution, dup_groups=dup_groups,
                       coverage_text=coverage_text, tiers=tiers)
    return data, findings


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def _all_rows(data):
    for tier_rows in data.tiers.values():
        for row in tier_rows:
            yield row


def check_job_count_matches_unique_ids(data, findings):
    if not data.counts:
        return
    actual_ids = {row.job_id for row in _all_rows(data) if row.job_id}
    claimed = data.counts.get("unique_ids")
    if claimed is not None and len(actual_ids) != claimed:
        findings.append(Finding(
            "job_count_matches_unique_ids",
            f"Counts line claims {claimed} unique job IDs, but {len(actual_ids)} distinct "
            f"job IDs actually appear in the report's tables.",
        ))


def check_score_distribution(data, findings):
    if not data.distribution:
        return
    for tier in (5, 4, 3, 2, 1):
        actual = len(data.tiers.get(tier, []))
        claimed = data.distribution.get(tier, 0)
        if actual != claimed:
            findings.append(Finding(
                "score_distribution_matches_rows",
                f"Validation summary claims {claimed} jobs at {tier}/5, but {actual} rows "
                f"actually appear under '## {tier}/5'.",
            ))


def check_no_cross_tier_duplicates(data, findings):
    tiers_by_id = {}
    for row in _all_rows(data):
        if row.job_id:
            tiers_by_id.setdefault(row.job_id, set()).add(row.tier)
    for job_id, tier_set in tiers_by_id.items():
        if len(tier_set) > 1:
            findings.append(Finding(
                "no_cross_tier_duplicates",
                f"Job ID {job_id} appears in more than one score tier: {sorted(tier_set)}.",
            ))


def check_duplicate_requisition_consistency(data, findings):
    score_by_id = {row.job_id: row.tier for row in _all_rows(data) if row.job_id}
    for group in data.dup_groups:
        scores = {score_by_id[jid] for jid in group if jid in score_by_id}
        if len(scores) > 1:
            findings.append(Finding(
                "duplicate_requisition_score_consistency",
                f"Duplicate requisition group {group} has inconsistent scores: "
                f"{ {jid: score_by_id.get(jid) for jid in group} }.",
            ))


def check_high_scores_have_full_jd(data, findings):
    for tier in (4, 5):
        for row in data.tiers.get(tier, []):
            if any("provisional" in cell.lower() for cell in row.cells):
                findings.append(Finding(
                    "high_scores_have_full_jd",
                    f"Job {row.job_id or '(unknown)'} is scored {tier}/5 but its row is marked "
                    f"'provisional' (snippet-only) — snippet-only caps at 3/5.",
                ))


def check_evidence_and_gaps_present(data, findings):
    for row in _all_rows(data):
        if len(row.cells) < 7:
            continue  # already flagged by the cell-count check
        if not row.evidence.strip() or row.evidence.strip() in ("-", "none", "None"):
            findings.append(Finding(
                "evidence_and_gaps_present",
                f"Job {row.job_id or '(unknown)'} ({row.tier}/5) has no Evidence recorded.",
            ))
        if not row.gaps.strip():
            findings.append(Finding(
                "evidence_and_gaps_present",
                f"Job {row.job_id or '(unknown)'} ({row.tier}/5) has no Gaps analysis recorded.",
            ))


def check_coverage_language_honest(data, findings):
    if not data.counts:
        return
    scored = data.counts.get("full_jd", 0) + data.counts.get("snippet_only", 0)
    unique_ids = data.counts.get("unique_ids", scored)
    sampling_occurred = scored < unique_ids
    if sampling_occurred and (ALL_WORD_RE.search(data.coverage_text) or EXHAUSTIVE_RE.search(data.coverage_text)):
        findings.append(Finding(
            "coverage_language_honest",
            f"Only {scored} of {unique_ids} unique job IDs were scored (sampling occurred), "
            f"but the Coverage line claims completeness: {data.coverage_text!r}",
        ))


CHECKS = [
    check_job_count_matches_unique_ids,
    check_score_distribution,
    check_no_cross_tier_duplicates,
    check_duplicate_requisition_consistency,
    check_high_scores_have_full_jd,
    check_evidence_and_gaps_present,
    check_coverage_language_honest,
]


def validate(text):
    """Parse + run every check. Returns a list of Findings (empty = pass)."""
    data, findings = parse_report(text)
    for check in CHECKS:
        check(data, findings)
    return findings


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------

def load_report(path):
    """Read a report file as strict UTF-8. Returns (text, findings)."""
    findings = []
    with open(path, "rb") as f:
        raw = f.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        findings.append(Finding("utf8_decoding", f"{path} is not valid UTF-8: {e}"))
        return "", findings
    return text, findings


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("Usage: python validate_report.py <report.md>", file=sys.stderr)
        return 2

    path = argv[0]
    text, findings = load_report(path)
    if not findings:
        findings = validate(text)

    if findings:
        print(f"FAIL — {len(findings)} finding(s) in {path}:\n")
        for f in findings:
            print(f"  {f}")
        return 1

    print(f"PASS — {path} has no findings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
