"""Tests for enemy sprite asset (T-3.02, T-3.03)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_enemy_spritesheet_has_six_distinct_poses() -> None:
    png_path = REPO_ROOT / "platforms" / "genesis" / "res" / "spr_enemy.png"
    assert png_path.exists()
    img = Image.open(png_path)
    assert img.size == (32 * 6, 32)

    poses = [img.crop((i * 32, 0, (i + 1) * 32, 32)).tobytes() for i in range(6)]
    assert len(set(poses)) == 6
