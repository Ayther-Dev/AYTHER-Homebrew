"""Verify that every changed reference has an entry in references/CHANGES.md (T-0.78)."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def extract_documented_refs(changes_md: str) -> set[str]:
    """Extract referenced '<SCENARIO>/<FRAME>' tokens from references/CHANGES.md."""
    return set(re.findall(r"\b(?:VID|AUD|SYS|DEMO)-\d{2}/\d+\b", changes_md))


def check_changed_references(changed_files: list[str], changes_md_text: str) -> list[str]:
    """Return list of changed '<ID>/<frame>' references missing from CHANGES.md."""
    documented = extract_documented_refs(changes_md_text)
    changed_refs: set[str] = set()
    for rel in changed_files:
        m = re.match(r"^references/((?:VID|AUD|SYS|DEMO)-\d{2}/\d+)/", rel.replace("\\", "/"))
        if m:
            changed_refs.add(m.group(1))
    return sorted(changed_refs - documented)


def get_git_changed_files(base_ref: str) -> list[str]:
    """Return list of files changed relative to base_ref."""
    proc = subprocess.run(
        ["git", "diff", "--name-only", base_ref],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check references/CHANGES.md entries.")
    parser.add_argument("--base-ref", default="origin/main")
    parser.add_argument("--changes", type=Path, default=Path("references/CHANGES.md"))
    args = parser.parse_args(argv)

    changed_files = get_git_changed_files(args.base_ref)
    changes_text = args.changes.read_text(encoding="utf-8") if args.changes.exists() else ""
    missing = check_changed_references(changed_files, changes_text)
    if missing:
        print(f"ERROR: missing CHANGES.md entries for: {', '.join(missing)}", file=sys.stderr)
        return 1

    print("OK: all changed references are documented in references/CHANGES.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
