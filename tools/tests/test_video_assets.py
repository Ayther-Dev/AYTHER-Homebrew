"""Tests for Phase 1 video assets, flip distinctiveness, hero poses, and rescomp flags."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
RES_DIR = REPO_ROOT / "platforms" / "genesis" / "res"


def test_vid04_four_flip_orientations_are_distinct() -> None:
    """T-1.04: all four orientations of spr_vid04.png are pixel-wise distinct."""
    img = Image.open(RES_DIR / "spr_vid04.png").convert("RGB")
    orientations = [
        img.tobytes(),
        ImageOps.mirror(img).tobytes(),
        ImageOps.flip(img).tobytes(),
        ImageOps.flip(ImageOps.mirror(img)).tobytes(),
    ]
    assert len(set(orientations)) == 4


def test_vid06_three_planes_use_distinguishable_colors() -> None:
    """T-1.06: BG_A, BG_B, and WINDOW tiles use distinguishable palette colors."""
    sets = []
    for name in ("tile_vid06_a.png", "tile_vid06_b.png", "tile_vid06_w.png"):
        im = Image.open(RES_DIR / name)
        colors = {c for _, c in im.getcolors()}
        sets.append(colors)
    assert len(sets[0] & sets[1]) == 0
    assert len(sets[1] & sets[2]) == 0
    assert len(sets[0] & sets[2]) == 0


def test_hero_has_12_distinct_poses() -> None:
    """T-1.08..T-1.10: spr_hero.png has 12 distinct 32x48 poses."""
    img = Image.open(RES_DIR / "spr_hero.png")
    assert img.size == (32 * 12, 48)
    poses = [img.crop((i * 32, 0, (i + 1) * 32, 48)).tobytes() for i in range(12)]
    assert len(set(poses)) == 12


def test_rescomp_options_disable_unwanted_dedup() -> None:
    """T-1.12: resources.res disables optimization on test tilesets and sprites."""
    res_text = (RES_DIR / "resources.res").read_text(encoding="utf-8")
    assert 'TILESET ts_vid04 "spr_vid04.png" NONE NONE' in res_text
    assert 'TILESET ts_vid05 "tile_vid05.png" NONE NONE' in res_text
    assert 'SPRITE spr_hero "spr_hero.png" 4 6 NONE 0 NONE NONE 0 NONE' in res_text
