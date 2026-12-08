"""Tests for all repository JSON schemas and validate_repo (T-0.16, T-0.18..T-0.23)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from tools.validate_repo import (
    ValidationError,
    load_schema,
    validate_json_against_schema,
    validate_repository,
    validate_sequence,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMAS_DIR = REPO_ROOT / "schemas"


def test_oracles_lock_schema_valid_and_invalid() -> None:
    """T-0.16: accept valid oracles.lock.json and reject invalid one."""
    schema = load_schema(SCHEMAS_DIR / "oracles.lock.schema.json")
    valid = json.loads((REPO_ROOT / "oracles.lock.json").read_text(encoding="utf-8"))
    validate_json_against_schema(valid, schema, "oracles.lock.json")

    invalid = copy.deepcopy(valid)
    invalid["gpgx"]["sha256"] = "not-a-sha256"
    with pytest.raises(ValidationError):
        validate_json_against_schema(invalid, schema, "invalid_oracles")


def test_memory_map_schema_valid_and_missing_fields() -> None:
    """T-0.18: accept complete memory-map entry, reject missing access or rest."""
    schema = load_schema(SCHEMAS_DIR / "memory-map.schema.json")
    valid = {
        "schema_version": "1.0.0",
        "map_version": "1.0.0",
        "block_start": "0xFF0000",
        "block_size": 256,
        "variables": [
            {
                "name": "player_health",
                "address": "0xFF0004",
                "size": 1,
                "type": "uint8",
                "access": "rw",
                "range": {"min": 0, "max": 8},
                "rest": 8,
                "meaning": "Player health points",
                "since": "1.0.0",
            }
        ],
    }
    validate_json_against_schema(valid, schema, "memory-map")

    no_access = copy.deepcopy(valid)
    del no_access["variables"][0]["access"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(no_access, schema, "no_access")

    no_rest = copy.deepcopy(valid)
    del no_rest["variables"][0]["rest"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(no_rest, schema, "no_rest")


def test_sequence_schema_ordered_and_invalid() -> None:
    """T-0.19: accept ordered segments, reject decreasing frames or unknown masks."""
    schema = load_schema(SCHEMAS_DIR / "sequence.schema.json")
    valid = {
        "schema_version": "1.0.0",
        "segments": [
            {"frame": 0, "buttons": []},
            {"frame": 150, "buttons": ["start"]},
            {"frame": 152, "buttons": []},
            {"frame": 160, "buttons": ["down", "a"]},
        ],
    }
    validate_sequence(valid, schema, "valid_seq")

    decreasing = copy.deepcopy(valid)
    decreasing["segments"][2]["frame"] = 100
    with pytest.raises(ValidationError):
        validate_sequence(decreasing, schema, "decreasing_seq")

    unknown_btn = copy.deepcopy(valid)
    unknown_btn["segments"][1]["buttons"] = ["x"]
    with pytest.raises(ValidationError):
        validate_sequence(unknown_btn, schema, "unknown_btn")


def test_scenarios_schema_vid04_and_missing_control_frames() -> None:
    """T-0.20: accept VID-04 example from plan.md, reject missing control_frames."""
    schema = load_schema(SCHEMAS_DIR / "scenarios.schema.json")
    valid = {
        "schema_version": "1.0.0",
        "scenarios": [
            {
                "id": "VID-04",
                "scenario_id": 14,
                "name_key": "scn.vid04.name",
                "objective": "Same sprite without flip, H flip, V flip, and H+V flip",
                "manual": True,
                "seed": "0x00C0FFEE",
                "initial_state": "Four 2x2 sprites at x=64, 128, 192, 256; y=96; palette 0",
                "representation": (
                    "Tiles 0x0100-0x0103 once; 4 SAT entries with H/V flags 00,10,01,11"
                ),
                "entry_sequence": "sequences/entry/VID-04.json",
                "auto_sequence": "sequences/auto/VID-04.json",
                "control_frames": [1, 120],
                "covers": ["CA-06.4.1", "CA-06.4.2", "CA-06.12", "CA-05.7"],
                "vram_delta": False,
            }
        ],
    }
    validate_json_against_schema(valid, schema, "scenarios")

    missing_cf = copy.deepcopy(valid)
    del missing_cf["scenarios"][0]["control_frames"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(missing_cf, schema, "missing_cf")


def test_reference_manifest_schema_valid_and_missing_hashes() -> None:
    """T-0.21: accept manifest with hashes and oracle version, reject without hashes."""
    schema = load_schema(SCHEMAS_DIR / "reference-manifest.schema.json")
    valid = {
        "schema_version": "1.0.0",
        "scenario_id": "VID-11",
        "frame": 1,
        "oracle": {
            "name": "genesis_plus_gx",
            "tag": "ayther-abi-1.10-r4",
            "commit": "7109a7c2c615abd199336a3e25093ccb6bc5b39e",
        },
        "files": {
            "frame.png": "a" * 64,
            "vram.bin": "b" * 64,
        },
    }
    validate_json_against_schema(valid, schema, "manifest")

    no_hashes = copy.deepcopy(valid)
    del no_hashes["files"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(no_hashes, schema, "no_hashes")


def test_resources_and_provenance_schemas() -> None:
    """T-0.22: reject provenance without originality and resource without domain."""
    res_schema = load_schema(SCHEMAS_DIR / "resources.schema.json")
    prov_schema = load_schema(SCHEMAS_DIR / "provenance.schema.json")

    valid_res = {
        "schema_version": "1.0.0",
        "resources": [
            {
                "id": "spr.hero",
                "type": "metasprite",
                "domain": "character",
                "size": "32x48 px, 12 poses",
                "used_in": ["VID-02", "DEMO-01"],
                "content_hash": "c" * 64,
            }
        ],
    }
    validate_json_against_schema(valid_res, res_schema, "resources")

    no_domain = copy.deepcopy(valid_res)
    del no_domain["resources"][0]["domain"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(no_domain, res_schema, "no_domain")

    valid_prov = {
        "schema_version": "1.0.0",
        "asset": "spr.hero",
        "author": "David Lazarte",
        "date": "2026-12-08",
        "tool": "LibreSprite 1.1",
        "license": "CC0-1.0",
        "source": "assets-src/sprites/hero.png",
        "originality": (
            "Created from scratch without copying, deriving, or imitating third-party works."
        ),
    }
    validate_json_against_schema(valid_prov, prov_schema, "provenance")

    no_orig = copy.deepcopy(valid_prov)
    del no_orig["originality"]
    with pytest.raises(ValidationError):
        validate_json_against_schema(no_orig, prov_schema, "no_orig")


def test_validate_repository_passes_and_reports_corrupted_file(tmp_path: Path) -> None:
    """T-0.23: validate real repo and fail with filename if a file is corrupted."""
    validated = validate_repository(REPO_ROOT)
    assert any(p.name == "oracles.lock.json" for p in validated)

    # Copy schemas + corrupt oracles.lock.json into tmp_path
    schemas_copy = tmp_path / "schemas"
    schemas_copy.mkdir()
    for s in SCHEMAS_DIR.glob("*.json"):
        (schemas_copy / s.name).write_text(s.read_text(encoding="utf-8"), encoding="utf-8")

    bad_lock = tmp_path / "oracles.lock.json"
    bad_lock.write_text('{"schema_version": "1.0.0"}', encoding="utf-8")

    with pytest.raises(ValidationError, match="oracles.lock.json"):
        validate_repository(tmp_path)
