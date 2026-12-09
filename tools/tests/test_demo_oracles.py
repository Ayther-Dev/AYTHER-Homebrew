"""Verify Playable Demo oracle checkpoints, mid-run restart, and ES language parity.

Covers: CA-03.5, CA-05.3, CA-05.8, CA-09.1, CA-09.2, CA-09.3, CA-09.4, CA-09.4.1,
CA-09.4.2, CA-09.4.3, CA-09.6, CA-10.1.1, CA-10.8, CA-10.8.1, CL-08, CL-09, CL-23.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import pytest
from tools.decode_public_ram import decode_public_ram
from tools.sequence_conv import sequence_to_pad_script

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DIFFBENCH_EXE = Path(
    r"C:\ayther\AYTHER-Tessera\build\windows-md-dev\tools\diffbench\tessera_diffbench.exe"
)
LIBRETRO_DLL = REPO_ROOT / ".oracles" / "genesis_plus_gx_libretro_ayther_x64.dll"
ROM_BIN = REPO_ROOT / "platforms" / "genesis" / "out" / "ayther-homebrew.bin"

GLOBAL_VARS = {"frame_counter", "game_frames", "lag_frames", "video_pal", "language"}


def _require_oracle() -> None:
    if not DIFFBENCH_EXE.exists() or not LIBRETRO_DLL.exists() or not ROM_BIN.exists():
        pytest.skip("Oracle binaries or ROM not available in this environment")


def _ref_ram(scn_id: str, cf: int) -> dict:
    p = REPO_ROOT / "references" / scn_id / str(cf) / "public_ram.json"
    return json.loads(p.read_text(encoding="utf-8"))


def _run_work_ram(pad_script: str, frames: int) -> dict:
    mem_map = json.loads((REPO_ROOT / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as td:
        work_ram = Path(td) / "work_ram.bin"
        subprocess.run(
            [
                str(DIFFBENCH_EXE),
                "--libretro",
                str(LIBRETRO_DLL),
                "--rom",
                str(ROM_BIN),
                "--frames",
                str(frames),
                "--pad-script",
                pad_script,
                "--work-ram-out",
                str(work_ram),
            ],
            check=True,
            capture_output=True,
        )
        return decode_public_ram(work_ram.read_bytes(), mem_map, word_swapped=True)


def test_demo01_tramos_and_completion_in_range() -> None:
    r200 = _ref_ram("DEMO-01", 200)
    assert r200["moves_done"] & 0x09 == 0x09  # walk + jump
    assert r200["lag_frames"] == 0

    r425 = _ref_ram("DEMO-01", 425)
    assert r425["player_health"] < 8
    assert r425["score"] >= 50
    assert r425["moves_done"] & 0x04 == 0x04  # attack

    r1840 = _ref_ram("DEMO-01", 1840)
    assert r1840["game_state"]["value"] == 5  # DEMO_COMPLETE
    assert 1800 <= r1840["game_frames"] <= 3600
    assert r1840["moves_done"] == 0x0F
    assert r1840["score"] == 250
    assert r1840["lag_frames"] == 0


def test_demo02_defeat_and_auto_only_a_and_c() -> None:
    r420 = _ref_ram("DEMO-02", 420)
    assert r420["game_state"]["value"] == 6  # DEMO_DEFEAT
    assert r420["player_health"] == 0
    assert r420["animation_frame"] == 11

    _require_oracle()
    entry = json.loads((REPO_ROOT / "sequences" / "entry" / "DEMO-02.json").read_text("utf-8"))
    segs_a = list(entry["segments"])
    segs_a[-1] = {"frame": segs_a[-1]["frame"], "buttons": ["a"]}
    total = int(segs_a[-1]["frame"]) + 10
    ram_a = _run_work_ram(
        sequence_to_pad_script({"schema_version": "1.0.0", "segments": segs_a}), total
    )
    assert ram_a["scenario_id"] == 30
    assert ram_a["game_state"]["value"] == 3  # DEMO_PLAY (opened in auto mode via A)


def test_demo01_mid_run_restart_matches_clean_run() -> None:
    _require_oracle()
    entry = json.loads((REPO_ROOT / "sequences" / "entry" / "DEMO-01.json").read_text("utf-8"))
    auto = json.loads((REPO_ROOT / "sequences" / "auto" / "DEMO-01.json").read_text("utf-8"))
    entry_frames = int(entry["segments"][-1]["frame"]) + 1

    # Run 100 frames, then Start+C restart, then run 195 frames to match clean frame 200
    segs = list(entry["segments"])
    for seg in auto["segments"]:
        if int(seg["frame"]) < 90:
            segs.append({"frame": entry_frames + int(seg["frame"]), "buttons": seg["buttons"]})
    restart_at = entry_frames + 100
    segs.append({"frame": restart_at, "buttons": ["start"]})
    segs.append({"frame": restart_at + 2, "buttons": ["start", "c"]})
    segs.append({"frame": restart_at + 5, "buttons": []})
    base_after_restart = restart_at + 6
    for seg in auto["segments"]:
        if int(seg["frame"]) <= 195:
            segs.append(
                {"frame": base_after_restart + int(seg["frame"]), "buttons": seg["buttons"]}
            )

    restarted = _run_work_ram(
        sequence_to_pad_script({"schema_version": "1.0.0", "segments": segs}),
        base_after_restart + 195,
    )
    clean = _ref_ram("DEMO-01", 200)
    for k, val in clean.items():
        if k not in GLOBAL_VARS:
            assert restarted[k] == val, f"Mismatch on {k}: {restarted[k]} != {val}"


def test_demo01_spanish_matches_english_except_language() -> None:
    _require_oracle()
    # Boot -> Start (40) -> 5x Down (Language, cursor=5) -> A (open Language) -> Down (ES) -> A
    # -> B (back to menu) -> A (Play Demo) -> C (DEMO-01 auto)
    segs = [
        {"frame": 0, "buttons": []},
        {"frame": 40, "buttons": ["start"]},
        {"frame": 45, "buttons": []},
        {"frame": 50, "buttons": ["down"]},
        {"frame": 55, "buttons": []},
        {"frame": 60, "buttons": ["down"]},
        {"frame": 65, "buttons": []},
        {"frame": 70, "buttons": ["down"]},
        {"frame": 75, "buttons": []},
        {"frame": 80, "buttons": ["down"]},
        {"frame": 85, "buttons": []},
        {"frame": 90, "buttons": ["down"]},
        {"frame": 95, "buttons": []},
        {"frame": 100, "buttons": ["a"]},
        {"frame": 105, "buttons": []},
        {"frame": 110, "buttons": ["down"]},
        {"frame": 115, "buttons": []},
        {"frame": 120, "buttons": ["a"]},
        {"frame": 125, "buttons": []},
        {"frame": 130, "buttons": ["b"]},
        {"frame": 135, "buttons": []},
        {"frame": 140, "buttons": ["up"]},
        {"frame": 145, "buttons": []},
        {"frame": 150, "buttons": ["up"]},
        {"frame": 155, "buttons": []},
        {"frame": 160, "buttons": ["up"]},
        {"frame": 165, "buttons": []},
        {"frame": 170, "buttons": ["up"]},
        {"frame": 175, "buttons": []},
        {"frame": 180, "buttons": ["up"]},
        {"frame": 185, "buttons": []},
        {"frame": 190, "buttons": ["a"]},
        {"frame": 195, "buttons": []},
        {"frame": 205, "buttons": ["c"]},
    ]
    es_base = 206
    auto = json.loads((REPO_ROOT / "sequences" / "auto" / "DEMO-01.json").read_text("utf-8"))
    for seg in auto["segments"]:
        if int(seg["frame"]) <= 195:
            segs.append({"frame": es_base + int(seg["frame"]), "buttons": seg["buttons"]})

    es_ram = _run_work_ram(
        sequence_to_pad_script({"schema_version": "1.0.0", "segments": segs}), es_base + 195
    )
    en_ram = _ref_ram("DEMO-01", 200)
    assert es_ram["language"]["value"] == 1
    assert en_ram["language"]["value"] == 0
    for k, val in en_ram.items():
        if k not in GLOBAL_VARS:
            assert es_ram[k] == val, f"Mismatch on {k}: {es_ram[k]} != {val}"
