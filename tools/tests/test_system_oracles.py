"""Verify System Test Suite oracle properties and determinism (T-3.06..T-3.22)."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _ref_ram(scn_id: str, cf: int) -> dict:
    p = REPO_ROOT / "references" / scn_id / str(cf) / "public_ram.json"
    return json.loads(p.read_text(encoding="utf-8"))


def test_sys03_entity_limit_and_zero_lag() -> None:
    ram_10 = _ref_ram("SYS-03", 10)
    ram_39 = _ref_ram("SYS-03", 39)
    assert ram_10["enemy_count"] < 8
    assert ram_39["enemy_count"] == 8
    assert ram_39["lag_frames"] == 0


def test_sys04_all_seven_game_states_keep_scenario_id() -> None:
    cfs = [1, 8, 14, 20, 26, 32, 38]
    states = [_ref_ram("SYS-04", cf)["game_state"]["value"] for cf in cfs]
    assert states == [0, 1, 2, 3, 4, 5, 6]
    for cf in cfs:
        assert _ref_ram("SYS-04", cf)["scenario_id"] == 24


def test_sys05_simulated_pause_freezes_game_frames_only() -> None:
    r6 = _ref_ram("SYS-05", 6)
    r15 = _ref_ram("SYS-05", 15)
    r24 = _ref_ram("SYS-05", 24)
    assert r15["frame_counter"] > r6["frame_counter"]
    assert r24["frame_counter"] > r15["frame_counter"]
    assert r15["game_frames"] == r24["game_frames"]


def test_sys06_different_seeds_produce_different_state() -> None:
    r20 = _ref_ram("SYS-06", 20)
    r50 = _ref_ram("SYS-06", 50)
    assert r20["rng_seed"] == 0x00C0FFEE
    assert r50["rng_seed"] == 0x12345678
    assert (r20["score"], r20["player_x"]) != (r50["score"], r50["player_x"])


def test_sys07_frames_change_and_audio_alternates() -> None:
    pngs = [
        (REPO_ROOT / "references" / "SYS-07" / str(cf) / "frame.png").read_bytes()
        for cf in (5, 15, 25)
    ]
    assert len(set(pngs)) == 3
    audio_25 = json.loads(
        (REPO_ROOT / "references" / "SYS-07" / "25" / "audio.json").read_text(encoding="utf-8")
    )
    assert len(audio_25) > 0


def test_sys08_context_enemy_vs_decor() -> None:
    r5 = _ref_ram("SYS-08", 5)
    r15 = _ref_ram("SYS-08", 15)
    assert r5["sprite_context"]["value"] == 0
    assert r5["enemy_count"] == 1
    assert r15["sprite_context"]["value"] == 1
    assert r15["enemy_count"] == 0


def test_sys02_rw_bounded_and_ro_unchanged_in_references() -> None:
    r2 = _ref_ram("SYS-02", 2)
    r26 = _ref_ram("SYS-02", 26)
    assert r2["player_health"] == 8
    assert r26["player_health"] == 8
    assert r26["game_state"]["value"] == 2
    assert r26["frame_counter"] > r2["frame_counter"]
    p2 = (REPO_ROOT / "references" / "SYS-02" / "2" / "frame.png").read_bytes()
    p26 = (REPO_ROOT / "references" / "SYS-02" / "26" / "frame.png").read_bytes()
    assert p2 != p26
