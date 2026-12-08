"""Tests for Playable Demo assets (T-4.02..T-4.05)."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_demo_backgrounds_are_1280_wide() -> None:
    for fname in ("bg_level_far.png", "bg_level_near.png"):
        p = REPO_ROOT / "platforms" / "genesis" / "res" / fname
        assert p.exists()
        img = Image.open(p)
        assert img.size == (1280, 224)


def test_demo_tiles_and_item_exist() -> None:
    assert (REPO_ROOT / "platforms" / "genesis" / "res" / "tile_level.png").exists()
    item = Image.open(REPO_ROOT / "platforms" / "genesis" / "res" / "spr_item.png")
    assert item.size == (16, 16)
