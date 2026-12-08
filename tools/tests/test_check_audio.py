"""Tests for tools/check_audio.py (T-2.15)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from check_audio import find_fm6_violations


def test_clean_fm1_to_fm5_writes_pass() -> None:
    writes = [
        {"cycle": 100, "addr": 0x28, "data": 0xF0, "chip": 0},  # FM1 key-on
        {"cycle": 200, "addr": 0x28, "data": 0xF4, "chip": 0},  # FM4 key-on
        {"cycle": 300, "addr": 0x28, "data": 0xF5, "chip": 0},  # FM5 key-on
        {"cycle": 400, "addr": 0x28, "data": 0x06, "chip": 0},  # FM6 key-off only
    ]
    assert find_fm6_violations(writes) == []


def test_synthetic_fm6_keyon_fails() -> None:
    writes = [
        {"cycle": 100, "addr": 0x28, "data": 0xF6, "chip": 0},  # FM6 key-on!
    ]
    violations = find_fm6_violations(writes)
    assert len(violations) == 1


def test_synthetic_dac_enable_fails() -> None:
    writes = [
        {"cycle": 100, "addr": 0x2B, "data": 0x80, "chip": 0},  # DAC enable!
    ]
    violations = find_fm6_violations(writes)
    assert len(violations) == 1
