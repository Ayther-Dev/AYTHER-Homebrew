"""Deterministic compiler from declarative JSON score to Echo Stream Format (ESF)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Note names to semitone index (0..11)
SEMITONES = {
    "C": 0,
    "C#": 1,
    "Db": 1,
    "D": 2,
    "D#": 3,
    "Eb": 3,
    "E": 4,
    "F": 5,
    "F#": 6,
    "Gb": 6,
    "G": 7,
    "G#": 8,
    "Ab": 8,
    "A": 9,
    "A#": 10,
    "Bb": 10,
    "B": 11,
}

FM_CHANNEL_CODES = {
    "fm1": 0x00,
    "fm2": 0x01,
    "fm3": 0x02,
    "fm4": 0x04,
    "fm5": 0x05,
    "fm6": 0x06,
}

PSG_CHANNEL_CODES = {
    "psg1": 0x08,
    "psg2": 0x09,
    "psg3": 0x0A,
    "psg4": 0x0B,
}

PCM_CHANNEL_CODE = 0x0C


def encode_fm_note(note: str) -> int:
    """Encode a note like 'C4' or 'F#3' into Echo FM note byte (32*oct + 2*semi + 1)."""
    name = note[:-1]
    octave = int(note[-1])
    if name not in SEMITONES or not (0 <= octave <= 7):
        raise ValueError(f"Invalid FM note: {note}")
    return 32 * octave + 2 * SEMITONES[name] + 1


def encode_psg_note(note: str) -> int:
    """Encode a note like 'C4' into Echo PSG note byte (24*oct + 2*semi)."""
    name = note[:-1]
    octave = int(note[-1])
    if name not in SEMITONES or not (0 <= octave <= 5):
        raise ValueError(f"Invalid PSG note: {note}")
    return 24 * octave + 2 * SEMITONES[name]


def encode_delay(ticks: int) -> bytes:
    """Encode a frame delay (1..255+ ticks) into Echo ESF delay bytes."""
    out = bytearray()
    while ticks > 0:
        if ticks <= 16:
            out.append(0xD0 | ((ticks - 1) & 0x0F))
            ticks = 0
        else:
            step = min(ticks, 255)
            out.extend([0xFE, step & 0xFF])
            ticks -= step
    return bytes(out)


def compile_esf(score: dict) -> bytes:
    """Compile a declarative JSON score dict into deterministic ESF bytes."""
    out = bytearray()
    for ev in score.get("events", []):
        kind = ev["type"]
        if kind == "lock":
            ch = ev["channel"]
            if ch == "pcm":
                code = PCM_CHANNEL_CODE
            else:
                code = FM_CHANNEL_CODES.get(ch, PSG_CHANNEL_CODES.get(ch))
            if code is None:
                raise ValueError(f"Unknown channel: {ch}")
            out.append(0xE0 | code)
        elif kind == "instrument":
            ch = ev["channel"]
            code = FM_CHANNEL_CODES.get(ch, PSG_CHANNEL_CODES.get(ch))
            if code is None:
                raise ValueError(f"Unknown channel: {ch}")
            out.extend([0x40 | code, int(ev["index"]) & 0xFF])
        elif kind == "volume":
            ch = ev["channel"]
            code = FM_CHANNEL_CODES.get(ch, PSG_CHANNEL_CODES.get(ch))
            if code is None:
                raise ValueError(f"Unknown channel: {ch}")
            out.extend([0x20 | code, int(ev["value"]) & 0xFF])
        elif kind == "note_on":
            ch = ev["channel"]
            if ch in FM_CHANNEL_CODES:
                note_byte = (
                    int(ev["raw"])
                    if "raw" in ev
                    else encode_fm_note(ev["note"])
                )
                out.extend([0x00 | FM_CHANNEL_CODES[ch], note_byte & 0xFF])
            elif ch in PSG_CHANNEL_CODES:
                note_byte = (
                    int(ev["raw"])
                    if "raw" in ev
                    else encode_psg_note(ev["note"])
                )
                out.extend([0x00 | PSG_CHANNEL_CODES[ch], note_byte & 0xFF])
            elif ch == "pcm":
                inst_byte = (
                    int(ev["raw"])
                    if "raw" in ev
                    else int(ev["instrument"])
                )
                out.extend([0x00 | PCM_CHANNEL_CODE, inst_byte & 0xFF])
            else:
                raise ValueError(f"Unknown channel: {ch}")
        elif kind == "note_off":
            ch = ev["channel"]
            if ch == "pcm":
                code = PCM_CHANNEL_CODE
            else:
                code = FM_CHANNEL_CODES.get(ch, PSG_CHANNEL_CODES.get(ch))
            if code is None:
                raise ValueError(f"Unknown channel: {ch}")
            out.append(0x10 | code)
        elif kind == "delay":
            out.extend(encode_delay(int(ev["ticks"])))
        elif kind == "loop_start":
            out.append(0xFD)
        elif kind == "loop_end":
            out.append(0xFC)
        elif kind == "stop":
            out.append(0xFF)
        else:
            raise ValueError(f"Unknown event type: {kind}")

    if not out or out[-1] not in (0xFC, 0xFF):
        out.append(0xFF)
    return bytes(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile JSON score to Echo ESF.")
    parser.add_argument("input", type=Path, help="Input JSON score")
    parser.add_argument("output", type=Path, help="Output ESF binary")
    args = parser.parse_args(argv)

    score = json.loads(args.input.read_text(encoding="utf-8"))
    data = compile_esf(score)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
