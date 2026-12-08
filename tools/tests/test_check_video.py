"""Tests for video representation and sprite limits checker (T-1.13, T-1.14)."""

from __future__ import annotations

from pathlib import Path

from tools.check_video import (
    SpriteEntry,
    check_representation,
    check_sprite_limits,
    pack_sat_sprites,
    parse_sat_sprites,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_check_representation_vid11_and_mismatch() -> None:
    """T-1.13: pass on VID-11 and fail if a sprite uses a pattern != declared."""
    ref_dir = REPO_ROOT / "references" / "VID-11" / "1"
    vram = (ref_dir / "vram.bin").read_bytes()
    sat = (ref_dir / "sat.bin").read_bytes()
    assert check_representation("VID-11", vram, sat) == []

    # Synthetic sprite using wrong tile_id
    bad_sat = pack_sat_sprites([
        SpriteEntry(yr=200, xr=200, attr=999, w=2, h=2, sat_idx=0, chain_pos=0)
    ])
    errors = check_representation(
        "VID-04",
        vram,
        bad_sat,
        expected_rules={"sprite_count": 1, "expected_tile_id": 256},
    )
    assert any("tile_id=999 != expected 256" in e for e in errors)


def test_check_sprite_limits_fails_on_21_sprites_per_line() -> None:
    """T-1.14: fail on synthetic SAT with 21 sprites on a single scanline."""
    sprites_20 = [
        SpriteEntry(yr=160, xr=128 + i * 8, attr=10, w=1, h=1, sat_idx=i, chain_pos=i)
        for i in range(20)
    ]
    assert check_sprite_limits(parse_sat_sprites(pack_sat_sprites(sprites_20))) == []

    sprites_21 = [
        SpriteEntry(yr=160, xr=128 + i * 8, attr=10, w=1, h=1, sat_idx=i, chain_pos=i)
        for i in range(21)
    ]
    errors = check_sprite_limits(parse_sat_sprites(pack_sat_sprites(sprites_21)))
    assert any("21 sprites" in e for e in errors)
