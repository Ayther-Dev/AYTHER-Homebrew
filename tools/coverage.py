"""Verify spec requirement coverage (CA-* / CL-*) against tests and checklist (T-0.81)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

MANDATORY_SECTIONS = ("RF-02", "RF-03", "RF-05", "RF-07", "RF-09", "RF-10")


def extract_spec_requirements(spec_text: str) -> set[str]:
    """Extract mandatory CA-* and CL-* IDs from docs/spec.md."""
    reqs: set[str] = set()
    in_mandatory = False
    for line in spec_text.splitlines():
        if line.startswith("### RF-"):
            in_mandatory = any(line.startswith(f"### {sec}") for sec in MANDATORY_SECTIONS)
        elif line.startswith("## 6. Casos límite"):
            in_mandatory = True
        elif line.startswith("## 7."):
            in_mandatory = False

        if in_mandatory:
            for m in re.finditer(r"\b(CA-\d+\.\d+(?:\.\d+)?|CL-\d+)\b", line):
                reqs.add(m.group(1))
    return reqs


def collect_covered_ids(repo_root: Path) -> set[str]:
    """Collect covered CA-* / CL-* IDs from scenarios, host tests, and release-checklist."""
    covered: set[str] = set()

    scenarios_path = repo_root / "catalog" / "scenarios.json"
    if scenarios_path.exists():
        data = json.loads(scenarios_path.read_text(encoding="utf-8"))
        for scn in data.get("scenarios", []):
            covered.update(scn.get("covers", []))

    for test_dir in (repo_root / "tests" / "host", repo_root / "tools" / "tests"):
        if test_dir.exists():
            for tf in test_dir.glob("*"):
                if tf.is_file():
                    text = tf.read_text(encoding="utf-8", errors="ignore")
                    for m in re.finditer(r"\b(CA-\d+\.\d+(?:\.\d+)?|CL-\d+)\b", text):
                        covered.add(m.group(1))

    checklist = repo_root / "docs" / "release-checklist.md"
    if checklist.exists():
        text = checklist.read_text(encoding="utf-8")
        for m in re.finditer(r"\b(CA-\d+\.\d+(?:\.\d+)?|CL-\d+)\b", text):
            covered.add(m.group(1))

    return covered


def check_coverage(repo_root: Path) -> list[str]:
    """Return sorted list of uncovered mandatory requirement IDs."""
    spec_path = repo_root / "docs" / "spec.md"
    required = extract_spec_requirements(spec_path.read_text(encoding="utf-8"))
    covered = collect_covered_ids(repo_root)
    return sorted(required - covered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check CA-*/CL-* requirement coverage.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root")
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Report uncovered requirements without failing (exit 0)",
    )
    args = parser.parse_args(argv)

    uncovered = check_coverage(args.root)
    if uncovered:
        print(f"Uncovered requirements ({len(uncovered)}): {', '.join(uncovered)}")
        return 0 if args.report_only else 1

    print("OK: all mandatory CA-*/CL-* requirements are covered.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
