"""Tests for oracle pipeline, provenance, CHANGES.md, and coverage (T-0.71..T-0.82)."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

from tools.check_provenance import check_provenance
from tools.check_ref_changes import check_changed_references
from tools.coverage import collect_covered_ids
from tools.oracle_pipeline import (
    check_determinism,
    compare_against_reference,
    generate_pr_evidence,
)
from tools.run_tessera_report import format_tessera_report
from tools.sequence_conv import pad_script_to_sequence, sequence_to_pad_script

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_sequence_pad_script_round_trip() -> None:
    """T-0.71: converting to --pad-script and back yields the original sequence."""
    seq = json.loads(
        (REPO_ROOT / "sequences" / "entry" / "VID-11.json").read_text(encoding="utf-8")
    )
    expected = {
        "schema_version": seq["schema_version"],
        "segments": [
            {"frame": s["frame"], "buttons": sorted(s["buttons"])}
            for s in seq["segments"]
        ],
    }
    pad_script = sequence_to_pad_script(seq)
    round_trip = pad_script_to_sequence(pad_script)
    assert round_trip == expected


def test_compare_against_reference_states_and_lag_check(tmp_path: Path) -> None:
    """T-0.75: produce identical, diff, missing_reference, not_executed; fail lag > 0."""
    ref_dir = REPO_ROOT / "references" / "VID-11" / "1"

    # not_executed
    status, _ = compare_against_reference(None, ref_dir)
    assert status == "not_executed"

    # identical
    cap_dir = tmp_path / "cap"
    shutil.copytree(ref_dir, cap_dir)
    status, details = compare_against_reference(cap_dir, ref_dir)
    assert status == "identical"
    assert details == []

    # determinism (T-0.76)
    m1 = json.loads((ref_dir / "manifest.json").read_text(encoding="utf-8"))
    m2 = json.loads((cap_dir / "manifest.json").read_text(encoding="utf-8"))
    assert check_determinism(m1, m2)

    # missing_reference
    status, _ = compare_against_reference(cap_dir, tmp_path / "missing_ref")
    assert status == "missing_reference"

    # diff via altered manifest
    bad_m = copy.deepcopy(m2)
    bad_m["files"]["vram.bin"] = "0" * 64
    (cap_dir / "manifest.json").write_text(json.dumps(bad_m), encoding="utf-8")
    status, diffs = compare_against_reference(cap_dir, ref_dir)
    assert status == "diff"
    assert "vram.bin" in diffs

    # lag_frames > 0 fails
    (cap_dir / "manifest.json").write_text(json.dumps(m2), encoding="utf-8")
    pub = json.loads((cap_dir / "public_ram.json").read_text(encoding="utf-8"))
    pub["lag_frames"] = 1
    (cap_dir / "public_ram.json").write_text(json.dumps(pub), encoding="utf-8")
    status, details = compare_against_reference(cap_dir, ref_dir)
    assert status == "diff"
    assert any("lag_frames" in d for d in details)


def test_generate_pr_evidence_on_altered_reference(tmp_path: Path) -> None:
    """T-0.77: generate before/after images and readable diff summary."""
    ref_dir = REPO_ROOT / "references" / "VID-11" / "1"
    new_dir = tmp_path / "new"
    shutil.copytree(ref_dir, new_dir)

    vram = bytearray((new_dir / "vram.bin").read_bytes())
    vram[0] ^= 0xFF
    (new_dir / "vram.bin").write_bytes(bytes(vram))

    out_dir = tmp_path / "evidence"
    diff_md = generate_pr_evidence(ref_dir, new_dir, out_dir)
    assert (out_dir / "before.png").exists()
    assert (out_dir / "after.png").exists()
    assert "vram.bin" in diff_md.read_text(encoding="utf-8")


def test_check_changed_references() -> None:
    """T-0.78: fail when changed ref lacks CHANGES.md entry, pass when present."""
    changed = ["references/VID-11/1/frame.png"]
    assert check_changed_references(changed, "") == ["VID-11/1"]
    changes_text = (REPO_ROOT / "references" / "CHANGES.md").read_text(encoding="utf-8")
    assert check_changed_references(changed, changes_text) == []


def test_tessera_report_distinguishes_diff_and_not_executed() -> None:
    """T-0.79: report distinguishes diff from not_executed."""
    md = format_tessera_report([
        {"id": "VID-11", "frame": 1, "status": "diff", "details": "1 byte"},
        {"id": "AUD-01", "frame": 1, "status": "not_executed", "details": "crash"},
    ])
    assert "diff" in md
    assert "not_executed" in md


def test_provenance_check_real_repo_and_missing_font(tmp_path: Path) -> None:
    """T-0.80: pass on real repo and fail if font provenance is removed."""
    assert check_provenance(REPO_ROOT) == []

    fake_root = tmp_path / "repo"
    (fake_root / "assets-src" / "provenance").mkdir(parents=True)
    errors = check_provenance(fake_root)
    assert any("font.base" in err for err in errors)


def test_coverage_recognizes_manual_exceptions() -> None:
    """T-0.81, T-0.82: release-checklist manual exceptions are recognized."""
    covered = collect_covered_ids(REPO_ROOT)
    for req in ("CL-05", "CL-17", "CL-28", "CA-01.7", "CA-01.8"):
        assert req in covered
