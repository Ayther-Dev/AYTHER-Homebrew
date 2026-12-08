"""Validate repository JSON files against versioned JSON Schemas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import jsonschema


class ValidationError(Exception):
    """Raised when a repository file fails schema or semantic validation."""


def load_schema(schema_path: Path) -> dict:
    """Load a JSON Schema from disk."""
    return json.loads(schema_path.read_text(encoding="utf-8"))


def validate_json_against_schema(data: object, schema: dict, label: str) -> None:
    """Validate parsed JSON data against a schema, raising ValidationError on failure."""
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        raise ValidationError(f"{label}: {exc.message}") from exc


def validate_sequence(data: dict, schema: dict, label: str) -> None:
    """Validate an input sequence against schema and monotonic frame ordering."""
    validate_json_against_schema(data, schema, label)
    prev_frame = -1
    for idx, seg in enumerate(data["segments"]):
        frame = seg["frame"]
        if frame < prev_frame:
            raise ValidationError(
                f"{label}: segment {idx} frame {frame} is less than previous frame {prev_frame}"
            )
        prev_frame = frame


def validate_file(file_path: Path, schema_path: Path, is_sequence: bool = False) -> None:
    """Load and validate a single JSON file against schema_path."""
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValidationError(f"{file_path}: invalid JSON ({exc})") from exc

    schema = load_schema(schema_path)
    if is_sequence:
        validate_sequence(data, schema, str(file_path))
    else:
        validate_json_against_schema(data, schema, str(file_path))


def validate_repository(repo_root: Path) -> list[Path]:
    """Validate all tracked JSON files in the repository. Returns validated paths."""
    schemas_dir = repo_root / "schemas"
    validated: list[Path] = []

    checks: list[tuple[Path, Path, bool]] = []

    oracles_lock = repo_root / "oracles.lock.json"
    if oracles_lock.exists():
        checks.append((oracles_lock, schemas_dir / "oracles.lock.schema.json", False))

    catalog_map = [
        ("memory-map.json", "memory-map.schema.json"),
        ("scenarios.json", "scenarios.schema.json"),
        ("resources.json", "resources.schema.json"),
    ]
    for filename, schema_name in catalog_map:
        path = repo_root / "catalog" / filename
        if path.exists():
            checks.append((path, schemas_dir / schema_name, False))

    sequences_dir = repo_root / "sequences"
    if sequences_dir.exists():
        seq_schema = schemas_dir / "sequence.schema.json"
        for seq_file in sorted(sequences_dir.rglob("*.json")):
            checks.append((seq_file, seq_schema, True))

    references_dir = repo_root / "references"
    if references_dir.exists():
        manifest_schema = schemas_dir / "reference-manifest.schema.json"
        for manifest_file in sorted(references_dir.rglob("manifest.json")):
            checks.append((manifest_file, manifest_schema, False))

    provenance_dir = repo_root / "assets-src" / "provenance"
    if provenance_dir.exists():
        prov_schema = schemas_dir / "provenance.schema.json"
        for prov_file in sorted(provenance_dir.rglob("*.json")):
            checks.append((prov_file, prov_schema, False))

    for file_path, schema_path, is_sequence in checks:
        validate_file(file_path, schema_path, is_sequence=is_sequence)
        validated.append(file_path)

    return validated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate repository JSON files.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Repository root directory",
    )
    args = parser.parse_args(argv)

    try:
        validated = validate_repository(args.root)
    except (OSError, ValidationError) as exc:
        print(f"VALIDATION FAILED: {exc}", file=sys.stderr)
        return 1

    print(f"Validated {len(validated)} file(s) successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
