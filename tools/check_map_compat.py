"""Check semantic versioning compatibility of catalog/memory-map.json (T-0.48)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def parse_semver(version: str) -> tuple[int, int, int]:
    """Parse MAJOR.MINOR.PATCH string into a 3-tuple of ints."""
    parts = version.split(".")
    if len(parts) != 3:
        raise ValueError(f"Invalid semver: {version}")
    return int(parts[0]), int(parts[1]), int(parts[2])


def check_map_compatibility(base_map: dict, new_map: dict) -> list[str]:
    """Verify CA-09.4.1..CA-09.4.3 compatibility rules between base_map and new_map."""
    errors: list[str] = []
    base_ver = parse_semver(base_map["map_version"])
    new_ver = parse_semver(new_map["map_version"])

    if new_ver < base_ver:
        errors.append(
            f"map_version regressed from {base_map['map_version']} to {new_map['map_version']}"
        )
        return errors

    major_bumped = new_ver[0] > base_ver[0]
    minor_bumped = new_ver[0] == base_ver[0] and new_ver[1] > base_ver[1]

    base_vars = {v["name"]: v for v in base_map["variables"]}
    new_vars = {v["name"]: v for v in new_map["variables"]}

    immutable_fields = ("address", "size", "type", "access", "range", "enum_values")

    for name, old_v in base_vars.items():
        if name not in new_vars:
            if not major_bumped:
                errors.append(f"Removed variable '{name}' requires a major version bump")
            continue
        new_v = new_vars[name]
        for field in immutable_fields:
            if old_v.get(field) != new_v.get(field) and not major_bumped:
                errors.append(
                    f"Changed '{field}' of '{name}' requires a major version bump"
                )

    added_vars = [name for name in new_vars if name not in base_vars]
    if added_vars and not (major_bumped or minor_bumped):
        errors.append(
            f"Added variable(s) {added_vars} require at least a minor version bump"
        )

    # Verify no address overlaps in new_map
    occupied: list[tuple[int, int, str]] = []
    for var in new_map["variables"]:
        start = int(var["address"], 16)
        end = start + int(var["size"])
        for o_start, o_end, o_name in occupied:
            if not (end <= o_start or start >= o_end):
                errors.append(
                    f"Variable '{var['name']}' (0x{start:06X}..0x{end:06X}) overlaps "
                    f"'{o_name}' (0x{o_start:06X}..0x{o_end:06X})"
                )
        occupied.append((start, end, var["name"]))

    return errors


def load_git_file(ref: str, rel_path: str) -> dict | None:
    """Load JSON file from git ref, returning None if it does not exist on that ref."""
    proc = subprocess.run(
        ["git", "show", f"{ref}:{rel_path}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    return json.loads(proc.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check memory-map.json semver compatibility.")
    parser.add_argument("--base-ref", default="origin/main", help="Git ref to compare against")
    parser.add_argument(
        "--map",
        type=Path,
        default=Path("catalog/memory-map.json"),
        help="Path to current memory-map.json",
    )
    args = parser.parse_args(argv)

    base_map = load_git_file(args.base_ref, "catalog/memory-map.json")
    if base_map is None:
        print(f"No baseline memory-map.json on {args.base_ref}; skipping diff check.")
        return 0

    new_map = json.loads(args.map.read_text(encoding="utf-8"))
    errors = check_map_compatibility(base_map, new_map)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: memory-map.json is compatible with baseline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
