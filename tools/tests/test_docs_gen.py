"""Tests for generated documentation matching catalogs and provenance (T-5.02..T-5.05)."""

from __future__ import annotations

import json
from pathlib import Path

from tools.gen_docs import (
    render_memory_map,
    render_provenance,
    render_resources,
    render_scenarios,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_generated_docs_match_catalogs() -> None:
    docs = REPO_ROOT / "docs"
    mem_map = json.loads((REPO_ROOT / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    scenarios = json.loads((REPO_ROOT / "catalog" / "scenarios.json").read_text(encoding="utf-8"))
    resources = json.loads((REPO_ROOT / "catalog" / "resources.json").read_text(encoding="utf-8"))

    mm_md = (docs / "memory-map.md").read_text(encoding="utf-8")
    assert mm_md == render_memory_map(mem_map)
    assert len(mem_map["variables"]) == 18
    for v in mem_map["variables"]:
        assert v["name"] in mm_md
        assert v["address"] in mm_md

    scn_md = (docs / "scenarios.md").read_text(encoding="utf-8")
    assert scn_md == render_scenarios(scenarios)
    assert len(scenarios["scenarios"]) == 30
    for s in scenarios["scenarios"]:
        assert s["id"] in scn_md

    res_md = (docs / "resources.md").read_text(encoding="utf-8")
    assert res_md == render_resources(resources)
    for r in resources["resources"]:
        assert r["id"] in res_md

    prov_md = (docs / "provenance.md").read_text(encoding="utf-8")
    assert prov_md == render_provenance(REPO_ROOT / "assets-src" / "provenance")
