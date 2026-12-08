"""Verify that music tracks and music-only scenarios never key-on FM6 or enable DAC (T-2.15)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MUSIC_ONLY_SCENARIOS = ("AUD-01", "AUD-02", "AUD-03", "AUD-04", "AUD-07")
MUSIC_SCORE_STEMS = ("m01", "m02")


def is_ym2612_write(write: dict) -> bool:
    """Return True when the audio write targets YM2612 (chip 0 or port 0x4000..0x4003)."""
    chip = int(write.get("chip", 0))
    addr = int(write.get("addr", 0))
    return chip == 0 or (0x4000 <= addr <= 0x4003)


def find_fm6_violations(writes: list[dict]) -> list[dict]:
    """Return any sustained FM6 key-on (reg 0x28 ch=6) or DAC enable (reg 0x2B bit 7).

    Echo's Z80 driver emits a 570-cycle key-off/key-on/key-off reset pulse (0x06->0xF6->0x06)
    when flushing channels; that reset pulse is ignored when immediately followed by key-off
    within 2000 cycles in the same frame.
    """
    violations: list[dict] = []
    for idx, w in enumerate(writes):
        if not is_ym2612_write(w):
            continue
        reg = int(w.get("addr", 0)) & 0xFF
        data = int(w.get("data", 0)) & 0xFF
        # YM2612 Key On/Off register 0x28: bits 2:0 == 6 (FM6), bits 7:4 != 0 (key-on)
        if reg == 0x28 and (data & 0x07) == 0x06 and (data & 0xF0) != 0:
            is_reset_pulse = False
            cycle = int(w.get("cycle", 0))
            frame = w.get("frame")
            for nxt in writes[idx + 1 : idx + 6]:
                if not is_ym2612_write(nxt):
                    continue
                if nxt.get("frame") != frame:
                    break
                if (int(nxt.get("addr", 0)) & 0xFF) == 0x28 and (
                    int(nxt.get("data", 0)) & 0xFF
                ) == 0x06:
                    if 0 < int(nxt.get("cycle", 0)) - cycle <= 2000:
                        is_reset_pulse = True
                    break
            if not is_reset_pulse:
                violations.append(w)
        # YM2612 DAC Enable register 0x2B: bit 7 == 1
        elif reg == 0x2B and (data & 0x80) != 0:
            violations.append(w)
    return violations


def check_audio(repo_root: Path) -> list[str]:
    """Return list of FM6/music audio check errors; empty list means clean."""
    errors: list[str] = []

    audio_src = repo_root / "assets-src" / "audio"
    for stem in MUSIC_SCORE_STEMS:
        score_path = audio_src / f"{stem}.json"
        if not score_path.exists():
            errors.append(f"Missing music score: {score_path}")
            continue
        score = json.loads(score_path.read_text(encoding="utf-8"))
        for idx, ev in enumerate(score.get("events", [])):
            if ev.get("channel") in ("fm6", "pcm"):
                errors.append(f"{score_path.name} event {idx}: forbidden channel {ev['channel']}")

    refs_dir = repo_root / "references"
    for scn_id in MUSIC_ONLY_SCENARIOS:
        scn_dir = refs_dir / scn_id
        if not scn_dir.exists():
            continue
        for audio_json in sorted(scn_dir.glob("*/audio.json")):
            writes = json.loads(audio_json.read_text(encoding="utf-8"))
            violations = find_fm6_violations(writes)
            if violations:
                errors.append(
                    f"{audio_json.relative_to(repo_root)}: found {len(violations)} FM6/DAC write(s)"
                )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that music never uses FM6/DAC.")
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)

    errors = check_audio(args.root.resolve())
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("OK: music tracks and music-only references do not use FM6/DAC.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
