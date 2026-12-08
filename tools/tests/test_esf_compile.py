"""Tests for deterministic ESF compilation (T-0.29)."""

from __future__ import annotations

import hashlib

from tools.esf_compile import compile_esf


def test_four_bar_track_compiles_deterministically() -> None:
    """T-0.29: converting a 4-bar track twice produces identical SHA-256."""
    events = [{"type": "instrument", "channel": "fm1", "index": 0}, {"type": "loop_start"}]
    notes = ["C4", "E4", "G4", "B4"]
    for _bar in range(4):
        for note in notes:
            events.append({"type": "note_on", "channel": "fm1", "note": note})
            events.append({"type": "delay", "ticks": 15})
            events.append({"type": "note_off", "channel": "fm1"})
    events.append({"type": "loop_end"})

    score = {"events": events}
    out1 = compile_esf(score)
    out2 = compile_esf(score)

    assert len(out1) > 0
    assert hashlib.sha256(out1).hexdigest() == hashlib.sha256(out2).hexdigest()
