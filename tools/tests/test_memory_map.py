"""Tests for memory-map verification and semver compatibility (T-0.46..T-0.48)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from tools.check_map_compat import check_map_compatibility
from tools.check_memory_map import verify_memory_map

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_verify_memory_map_against_symbol_txt() -> None:
    """T-0.47: pass with matching symbols and fail when an address is altered."""
    memory_map = json.loads((REPO_ROOT / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    symbol_path = REPO_ROOT / "platforms" / "genesis" / "out" / "symbol.txt"
    symbol_text = symbol_path.read_text(encoding="utf-8")

    assert verify_memory_map(symbol_text, memory_map) == []

    altered = copy.deepcopy(memory_map)
    altered["variables"][0]["address"] = "0xFF0099"
    errors = verify_memory_map(symbol_text, altered)
    assert any("game_state" in err for err in errors)


def test_memory_map_semver_compatibility() -> None:
    """T-0.48: fail on type change without major bump, pass on added var with minor bump."""
    base_map = json.loads((REPO_ROOT / "catalog" / "memory-map.json").read_text(encoding="utf-8"))

    # Changing type without major bump -> fail
    bad_type = copy.deepcopy(base_map)
    bad_type["variables"][4]["type"] = "uint16"
    errors = check_map_compatibility(base_map, bad_type)
    assert any("player_health" in err and "major" in err for err in errors)

    # Adding a non-overlapping variable with minor bump -> pass
    good_add = copy.deepcopy(base_map)
    good_add["map_version"] = "1.1.0"
    good_add["variables"].append(
        {
            "name": "extra_counter",
            "address": "0xFF0022",
            "size": 2,
            "type": "uint16",
            "access": "ro",
            "range": {"min": 0, "max": 65535},
            "rest": 0,
            "meaning": "Extra diagnostic counter",
            "since": "1.1.0",
        }
    )
    assert check_map_compatibility(base_map, good_add) == []
