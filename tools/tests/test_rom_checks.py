"""Tests for ROM header and size verification tools (T-0.53, T-0.55)."""

from __future__ import annotations

from pathlib import Path

import pytest
from tools.check_rom_header import check_rom_header
from tools.check_rom_size import check_rom_size

REPO_ROOT = Path(__file__).resolve().parents[2]
ROM_PATH = REPO_ROOT / "platforms" / "genesis" / "out" / "ayther-homebrew.bin"
SYMBOLS_PATH = REPO_ROOT / "platforms" / "genesis" / "out" / "symbol.txt"


def test_rom_header_valid_and_detects_tamper() -> None:
    """T-0.53: pass on compiled ROM and fail when header is altered."""
    rom_bytes = bytearray(ROM_PATH.read_bytes())
    assert check_rom_header(bytes(rom_bytes)) == []

    tampered = bytearray(rom_bytes)
    tampered[0x120] = ord("X")
    errors = check_rom_header(bytes(tampered))
    assert len(errors) >= 1


def test_rom_size_check_and_report(tmp_path: Path) -> None:
    """T-0.55: generate rom-usage.md and fail if max_bytes < ROM size."""
    report = tmp_path / "rom-usage.md"
    size = check_rom_size(ROM_PATH, symbols_path=SYMBOLS_PATH, report_out=report)
    assert size > 0
    assert report.exists()
    assert "ROM Usage Report" in report.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="exceeds limit"):
        check_rom_size(ROM_PATH, max_bytes=1024)
