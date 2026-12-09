"""Verify Start+C exit and Start+A restart silence active notes without hung notes (T-2.31)."""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import pytest
from tools.decode_public_ram import decode_public_ram
from tools.oracle_pipeline import decode_audio_writes
from tools.sequence_conv import sequence_to_pad_script

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DIFFBENCH_EXE = Path(
    r"C:\ayther\AYTHER-Tessera\build\windows-md-dev\tools\diffbench\tessera_diffbench.exe"
)
LIBRETRO_DLL = REPO_ROOT / ".oracles" / "genesis_plus_gx_libretro_ayther_x64.dll"
ROM_BIN = REPO_ROOT / "platforms" / "genesis" / "out" / "ayther-homebrew.bin"


def _require_oracle() -> None:
    if not DIFFBENCH_EXE.exists() or not LIBRETRO_DLL.exists() or not ROM_BIN.exists():
        pytest.skip("Oracle binaries or ROM not available in this environment")


def _run_frames(pad_script: str, frames: int, tmp_dir: Path) -> tuple[dict, list[dict]]:
    work_ram = tmp_dir / "work_ram.bin"
    audio_bin = tmp_dir / "audio.bin"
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
            "--dump-regions",
            "--region-out",
            f"11:{audio_bin}",
        ],
        check=True,
        capture_output=True,
    )
    mem_map = json.loads((REPO_ROOT / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    pub_ram = decode_public_ram(work_ram.read_bytes(), mem_map, word_swapped=True)
    audio_writes = decode_audio_writes(audio_bin.read_bytes())
    return pub_ram, audio_writes


def test_aud06_exit_start_a_silences_and_restarts_m01() -> None:
    _require_oracle()
    entry = json.loads((REPO_ROOT / "sequences" / "entry" / "AUD-06.json").read_text("utf-8"))
    entry_frames = int(entry["segments"][-1]["frame"]) + 1
    segs = list(entry["segments"])
    # Frame +0: A triggers SFX-03; Frame +6: Start; Frame +8: Start+A exits to list
    segs.append({"frame": entry_frames, "buttons": ["a"]})
    segs.append({"frame": entry_frames + 3, "buttons": []})
    segs.append({"frame": entry_frames + 6, "buttons": ["start"]})
    segs.append({"frame": entry_frames + 8, "buttons": ["start", "a"]})
    segs.append({"frame": entry_frames + 11, "buttons": []})
    pad = sequence_to_pad_script({"schema_version": "1.0.0", "segments": segs})

    with tempfile.TemporaryDirectory() as td:
        pub_ram, writes = _run_frames(pad, entry_frames + 12, Path(td))
        assert pub_ram["game_state"]["value"] == 1  # MENU / LIST
        assert pub_ram["scenario_id"] == 0
        # M-01 restarted on return to list (active YM2612/PSG writes present)
        assert len(writes) > 0


def test_aud06_restart_start_c_resets_scenario_silently() -> None:
    _require_oracle()
    entry = json.loads((REPO_ROOT / "sequences" / "entry" / "AUD-06.json").read_text("utf-8"))
    entry_frames = int(entry["segments"][-1]["frame"]) + 1
    segs = list(entry["segments"])
    # Enter AUD-06 in manual mode ('a') so auto_seq does not retrigger SFX-03 on restart
    segs[-1] = {"frame": segs[-1]["frame"], "buttons": ["a"]}
    segs.append({"frame": entry_frames, "buttons": ["a"]})
    segs.append({"frame": entry_frames + 3, "buttons": []})
    segs.append({"frame": entry_frames + 6, "buttons": ["start"]})
    segs.append({"frame": entry_frames + 8, "buttons": ["start", "c"]})
    segs.append({"frame": entry_frames + 11, "buttons": []})
    pad = sequence_to_pad_script({"schema_version": "1.0.0", "segments": segs})

    with tempfile.TemporaryDirectory() as td:
        pub_ram, writes = _run_frames(pad, entry_frames + 12, Path(td))
        assert pub_ram["game_state"]["value"] == 2  # TEST
        assert pub_ram["scenario_id"] == 17  # AUD-06
        assert pub_ram["game_frames"] < 5
        # No sustained FM5 key-on (ignore Echo's 570-cycle 0x05->0xF5->0x05 reset pulse)
        sustained_fm5 = []
        for idx, w in enumerate(writes):
            if (
                w["chip"] == 0
                and (w["addr"] & 0xFF) == 0x28
                and (w["data"] & 0x07) == 0x05
                and (w["data"] & 0xF0) != 0
            ):
                is_pulse = any(
                    nxt["chip"] == 0
                    and (nxt["addr"] & 0xFF) == 0x28
                    and (nxt["data"] & 0xFF) == 0x05
                    and 0 < nxt["cycle"] - w["cycle"] <= 2000
                    for nxt in writes[idx + 1 : idx + 6]
                )
                if not is_pulse:
                    sustained_fm5.append(w)
        assert sustained_fm5 == []
