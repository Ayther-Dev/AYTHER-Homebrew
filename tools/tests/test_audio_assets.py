"""Tests for deterministic audio assets, SFX-03/04 parity, and SFX-05 PCM (T-2.12, T-2.13).

Covers: CA-07.2.1, CA-07.2.2, CA-07.3.1, CA-07.4.1, CA-07.5.1, CA-07.5.2,
CA-07.7.1, CA-07.7.2, CA-07.8.1, CA-07.9.1, CL-07.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from esf_compile import compile_esf
from gen_audio_assets import (
    PCM_MAX_BYTES,
    PCM_MAX_SECONDS,
    PCM_SAMPLE_RATE,
    build_ewf_pcm0,
    score_m01,
    score_m02,
    score_sfx03,
    score_sfx04,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _total_delay_ticks(score: dict) -> int:
    return sum(int(ev["ticks"]) for ev in score["events"] if ev["type"] == "delay")


def _locked_channels(score: dict) -> list[str]:
    return [ev["channel"] for ev in score["events"] if ev["type"] == "lock"]


def test_sfx03_and_sfx04_same_channel_same_duration_different_note_or_inst() -> None:
    s3 = score_sfx03()
    s4 = score_sfx04()

    assert _locked_channels(s3) == ["fm5"]
    assert _locked_channels(s4) == ["fm5"]
    assert _total_delay_ticks(s3) == _total_delay_ticks(s4) == 24

    note3 = next(ev["note"] for ev in s3["events"] if ev["type"] == "note_on")
    note4 = next(ev["note"] for ev in s4["events"] if ev["type"] == "note_on")
    inst3 = next(ev["index"] for ev in s3["events"] if ev["type"] == "instrument")
    inst4 = next(ev["index"] for ev in s4["events"] if ev["type"] == "instrument")
    assert (note3 != note4) or (inst3 != inst4)


def test_sfx05_pcm_size_duration_and_terminator() -> None:
    ewf = build_ewf_pcm0()
    assert len(ewf) <= PCM_MAX_BYTES
    assert ewf[-1] == 0xFF
    assert 0xFF not in ewf[:-1]
    sample_count = len(ewf) - 1
    duration_sec = sample_count / PCM_SAMPLE_RATE
    assert duration_sec <= PCM_MAX_SECONDS


def test_music_tracks_do_not_use_fm6_and_have_loop() -> None:
    for score in (score_m01(), score_m02()):
        channels = {ev.get("channel") for ev in score["events"]}
        assert "fm6" not in channels
        types = [ev["type"] for ev in score["events"]]
        assert "loop_start" in types
        assert "loop_end" in types


def test_esf_compilation_matches_checked_in_res() -> None:
    audio_src = REPO_ROOT / "assets-src" / "audio"
    res_dir = REPO_ROOT / "platforms" / "genesis" / "res"
    for stem in ("m01", "m02", "sfx01", "sfx02", "sfx03", "sfx04", "sfx05"):
        score = json.loads((audio_src / f"{stem}.json").read_text(encoding="utf-8"))
        assert compile_esf(score) == (res_dir / f"{stem}.esf").read_bytes()
