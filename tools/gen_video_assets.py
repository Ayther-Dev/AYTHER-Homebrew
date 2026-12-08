"""Generate all Phase 1 original CC0 video assets, provenance records, and catalog entries."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
ASSETS_SRC = REPO_ROOT / "assets-src"
RES_DIR = REPO_ROOT / "platforms" / "genesis" / "res"
PROV_DIR = ASSETS_SRC / "provenance"
CATALOG_RES = REPO_ROOT / "catalog" / "resources.json"

# 16-color Genesis-friendly palette
BASE_PALETTE: list[tuple[int, int, int]] = [
    (0, 0, 0),        # 0: Transparent / Black
    (24, 32, 64),     # 1: Dark blue
    (56, 88, 160),    # 2: Medium blue
    (112, 168, 224),  # 3: Light blue
    (224, 232, 248),  # 4: White-blue
    (160, 40, 40),    # 5: Dark red
    (224, 80, 64),    # 6: Bright red
    (248, 168, 96),   # 7: Orange / Skin
    (40, 128, 64),    # 8: Dark green
    (80, 192, 96),    # 9: Bright green
    (176, 128, 32),   # 10: Bronze
    (232, 192, 64),   # 11: Gold
    (96, 56, 128),    # 12: Purple
    (168, 104, 208),  # 13: Lavender
    (128, 128, 144),  # 14: Gray
    (240, 240, 240),  # 15: White
]


def make_indexed_image(w: int, h: int, bg: int = 0) -> Image.Image:
    """Create a P-mode image with the 16-color Genesis palette."""
    img = Image.new("P", (w, h), bg)
    flat: list[int] = []
    for r, g, b in BASE_PALETTE:
        flat.extend([r, g, b])
    flat.extend([0] * (768 - len(flat)))
    img.putpalette(flat)
    return img


def draw_rect(img: Image.Image, x0: int, y0: int, w: int, h: int, col: int) -> None:
    """Fill rectangle [x0, x0+w) x [y0, y0+h) with palette index col."""
    px = img.load()
    iw, ih = img.size
    for y in range(max(0, y0), min(ih, y0 + h)):
        for x in range(max(0, x0), min(iw, x0 + w)):
            px[x, y] = col


def save_asset_png(img: Image.Image, src_rel: str, res_name: str) -> str:
    """Save PNG to assets-src/<src_rel> and platforms/genesis/res/<res_name>; return SHA-256."""
    src_path = ASSETS_SRC / src_rel
    res_path = RES_DIR / res_name
    src_path.parent.mkdir(parents=True, exist_ok=True)
    res_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(src_path, format="PNG")
    img.save(res_path, format="PNG")
    return hashlib.sha256(res_path.read_bytes()).hexdigest().lower()


def write_provenance(asset_id: str, tool: str, source: str, desc: str) -> None:
    """Write a CC0-1.0 provenance JSON record for asset_id."""
    PROV_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "schema_version": "1.0.0",
        "asset": asset_id,
        "author": "David Lazarte",
        "date": "2026-12-08",
        "tool": tool,
        "license": "CC0-1.0",
        "source": source,
        "originality": desc,
    }
    (PROV_DIR / f"{asset_id}.json").write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )


def gen_vid01_sprites(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.02: Generate 16 sprite sizes (1x1..4x4 tiles)."""
    for tw in range(1, 5):
        for th in range(1, 5):
            w, h = tw * 8, th * 8
            img = make_indexed_image(w, h, 0)
            col = 2 + ((tw - 1) * 3 + (th - 1)) % 13
            draw_rect(img, 0, 0, w, h, col)
            draw_rect(img, 1, 1, w - 2, h - 2, 1)
            draw_rect(img, 2, 2, w - 4, h - 4, col)
            draw_rect(img, 2, 2, 2, 2, 15)

            rid = f"spr.vid01_{tw}x{th}"
            fname = f"spr_vid01_{tw}x{th}.png"
            h_sha = save_asset_png(img, f"sprites/{fname}", fname)
            write_provenance(
                rid,
                "tools/gen_video_assets.py (Pillow 11.1.0)",
                f"assets-src/sprites/{fname}",
                f"Original {w}x{h} test sprite for VID-01 created from scratch under CC0 1.0.",
            )
            resources.append({
                "id": rid,
                "type": "sprite",
                "domain": "tileset",
                "size": f"{w}x{h} px ({tw}x{th} tiles)",
                "used_in": ["VID-01"],
                "content_hash": h_sha,
            })
            res_lines.append(f'TILESET ts_vid01_{tw}x{th} "{fname}" NONE NONE')


def gen_vid03_pattern(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.03: Generate 16x16 pattern for VID-03 (4 palettes)."""
    img = make_indexed_image(16, 16, 0)
    draw_rect(img, 0, 0, 16, 16, 1)
    draw_rect(img, 2, 2, 12, 12, 2)
    draw_rect(img, 4, 4, 8, 8, 3)
    draw_rect(img, 6, 6, 4, 4, 4)
    h_sha = save_asset_png(img, "sprites/spr_vid03.png", "spr_vid03.png")
    write_provenance(
        "spr.vid03_pattern",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/sprites/spr_vid03.png",
        "Original 16x16 concentric palette test sprite for VID-03 under CC0 1.0.",
    )
    resources.append({
        "id": "spr.vid03_pattern",
        "type": "sprite",
        "domain": "tileset",
        "size": "16x16 px (2x2 tiles)",
        "used_in": ["VID-03"],
        "content_hash": h_sha,
    })
    res_lines.append('TILESET ts_vid03 "spr_vid03.png" NONE NONE')


def gen_vid04_asymmetric(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.04: Generate asymmetric 16x16 sprite for VID-04."""
    img = make_indexed_image(16, 16, 0)
    # Asymmetric L-crest + top-left arrow + bottom-right jewel
    draw_rect(img, 1, 1, 14, 14, 2)
    draw_rect(img, 2, 2, 5, 11, 11)   # Left vertical bar (gold)
    draw_rect(img, 2, 2, 10, 4, 11)   # Top horizontal bar (gold)
    draw_rect(img, 3, 3, 2, 2, 15)    # Top-left bright corner
    draw_rect(img, 10, 10, 4, 4, 6)   # Bottom-right red square
    h_sha = save_asset_png(img, "sprites/spr_vid04.png", "spr_vid04.png")
    write_provenance(
        "spr.vid04_asym",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/sprites/spr_vid04.png",
        "Original asymmetric 16x16 flip test sprite for VID-04 under CC0 1.0.",
    )
    resources.append({
        "id": "spr.vid04_asym",
        "type": "sprite",
        "domain": "tileset",
        "size": "16x16 px (2x2 tiles)",
        "used_in": ["VID-04"],
        "content_hash": h_sha,
    })
    res_lines.append('TILESET ts_vid04 "spr_vid04.png" NONE NONE')


def gen_vid05_tiles(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.05: Generate VID-05 tiles (4 individual, 1 repeated, 4 animated steps = 9 tiles)."""
    img = make_indexed_image(72, 8, 0)
    # Tiles 0..3: individual patterns
    draw_rect(img, 0, 0, 8, 8, 2)
    draw_rect(img, 2, 2, 4, 4, 4)

    draw_rect(img, 8, 0, 8, 8, 5)
    draw_rect(img, 10, 1, 4, 6, 7)

    draw_rect(img, 16, 0, 8, 8, 8)
    draw_rect(img, 17, 3, 6, 2, 11)

    draw_rect(img, 24, 0, 8, 8, 12)
    draw_rect(img, 26, 2, 4, 4, 15)

    # Tile 4: repeated brick tile
    draw_rect(img, 32, 0, 8, 8, 10)
    draw_rect(img, 32, 0, 8, 1, 11)
    draw_rect(img, 32, 4, 8, 1, 11)
    draw_rect(img, 35, 0, 1, 4, 11)
    draw_rect(img, 39, 4, 1, 4, 11)

    # Tiles 5..8: 4-step rotating bar animation
    for step in range(4):
        tx = 40 + step * 8
        draw_rect(img, tx, 0, 8, 8, 1)
        if step == 0:
            draw_rect(img, tx + 3, 1, 2, 6, 15)
        elif step == 1:
            draw_rect(img, tx + 1, 5, 2, 2, 15)
            draw_rect(img, tx + 3, 3, 2, 2, 15)
            draw_rect(img, tx + 5, 1, 2, 2, 15)
        elif step == 2:
            draw_rect(img, tx + 1, 3, 6, 2, 15)
        else:
            draw_rect(img, tx + 1, 1, 2, 2, 15)
            draw_rect(img, tx + 3, 3, 2, 2, 15)
            draw_rect(img, tx + 5, 5, 2, 2, 15)

    h_sha = save_asset_png(img, "tiles/tile_vid05.png", "tile_vid05.png")
    write_provenance(
        "tile.vid05",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/tiles/tile_vid05.png",
        "Original 9-tile set (individual, repeated, 4-step animated) for VID-05 under CC0 1.0.",
    )
    resources.append({
        "id": "tile.vid05",
        "type": "tile",
        "domain": "tileset",
        "size": "72x8 px (9 tiles)",
        "used_in": ["VID-05"],
        "content_hash": h_sha,
    })
    res_lines.append('TILESET ts_vid05 "tile_vid05.png" NONE NONE')


def gen_vid06_planes(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.06: Generate 3 distinguishable 8x8 tiles for BG_A, BG_B, and WINDOW."""
    specs = [
        ("tile.vid06_b", "tile_vid06_b.png", "ts_vid06_b", 2, 3, "BG_B blue tile"),
        ("tile.vid06_a", "tile_vid06_a.png", "ts_vid06_a", 5, 6, "BG_A red tile"),
        ("tile.vid06_w", "tile_vid06_w.png", "ts_vid06_w", 8, 11, "WINDOW green/gold tile"),
    ]
    for rid, fname, sym, c1, c2, desc in specs:
        img = make_indexed_image(8, 8, c1)
        draw_rect(img, 0, 0, 4, 4, c2)
        draw_rect(img, 4, 4, 4, 4, c2)
        h_sha = save_asset_png(img, f"tiles/{fname}", fname)
        write_provenance(
            rid,
            "tools/gen_video_assets.py (Pillow 11.1.0)",
            f"assets-src/tiles/{fname}",
            f"Original 8x8 {desc} for VID-06 under CC0 1.0.",
        )
        resources.append({
            "id": rid,
            "type": "tile",
            "domain": "background",
            "size": "8x8 px (1 tile)",
            "used_in": ["VID-06"],
            "content_hash": h_sha,
        })
        res_lines.append(f'TILESET {sym} "{fname}" NONE NONE')


def gen_vid07_scroll(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.07: Generate 3-strip parallax plane + overlap grid for VID-07."""
    # Parallax 256x224 plane (32x28 tiles) with 3 distinct horizontal strips
    img_b = make_indexed_image(256, 224, 1)
    # Strip 1 (y=0..71): sky stars/diamonds
    for x in range(0, 256, 32):
        draw_rect(img_b, x + 8, 24, 8, 8, 3)
        draw_rect(img_b, x + 20, 48, 4, 4, 4)
    # Strip 2 (y=72..143): stepped hills
    for x in range(0, 256, 32):
        draw_rect(img_b, x, 96, 32, 48, 8)
        draw_rect(img_b, x + 8, 84, 16, 12, 9)
    # Strip 3 (y=144..223): checkered ground
    for x in range(0, 256, 16):
        draw_rect(img_b, x, 144, 16, 80, 10)
        draw_rect(img_b, x, 152, 8, 8, 11)
        draw_rect(img_b, x + 8, 168, 8, 8, 11)

    h_b = save_asset_png(img_b, "planes/bg_vid07_parallax.png", "bg_vid07_parallax.png")
    write_provenance(
        "bg.vid07_parallax",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/planes/bg_vid07_parallax.png",
        "Original 256x224 3-strip parallax backdrop for VID-07 under CC0 1.0.",
    )
    resources.append({
        "id": "bg.vid07_parallax",
        "type": "plane",
        "domain": "background",
        "size": "256x224 px (32x28 tiles)",
        "used_in": ["VID-07"],
        "content_hash": h_b,
    })
    res_lines.append('IMAGE img_vid07_parallax "bg_vid07_parallax.png" NONE NONE')

    # Foreground column/grid tiles (16x16 repeat tile for BG_A overlap & vertical column scroll)
    img_a = make_indexed_image(16, 16, 0)
    draw_rect(img_a, 2, 0, 4, 16, 6)
    draw_rect(img_a, 10, 0, 4, 16, 13)
    draw_rect(img_a, 0, 6, 16, 2, 15)
    h_a = save_asset_png(img_a, "tiles/tile_vid07_grid.png", "tile_vid07_grid.png")
    write_provenance(
        "tile.vid07_grid",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/tiles/tile_vid07_grid.png",
        "Original 16x16 foreground scroll pattern for VID-07 under CC0 1.0.",
    )
    resources.append({
        "id": "tile.vid07_grid",
        "type": "tile",
        "domain": "background",
        "size": "16x16 px (4 tiles)",
        "used_in": ["VID-07"],
        "content_hash": h_a,
    })
    res_lines.append('TILESET ts_vid07_grid "tile_vid07_grid.png" NONE NONE')


def draw_hero_pose(img: Image.Image, frame_idx: int) -> None:
    """Draw one 32x48 pose at x = frame_idx * 32 on the spr_hero sheet."""
    ox = frame_idx * 32
    # Pose-specific offsets & colors so every action has distinct poses (CA-10.2)
    body_col = 3
    visor_col = 11
    y_bob = 0
    leg_l = 0
    leg_r = 0
    arm_ext = 0

    if frame_idx == 0:  # idle
        pass
    elif frame_idx in (1, 2, 3):  # walk 1..3
        y_bob = -1 if frame_idx == 2 else 0
        leg_l = (frame_idx - 2) * 3
        leg_r = -(frame_idx - 2) * 3
    elif frame_idx in (4, 5):  # run 1..2 (lean forward, wide stride, scarf)
        y_bob = 2
        leg_l = -5 if frame_idx == 4 else 5
        leg_r = 5 if frame_idx == 4 else -5
        draw_rect(img, ox + 2, 16, 6, 3, 6)  # trailing scarf
    elif frame_idx in (6, 7):  # attack 1..2 (sword slash)
        arm_ext = 8 if frame_idx == 6 else 12
        draw_rect(img, ox + 20, 18, arm_ext, 4, 15)
        draw_rect(img, ox + 20 + arm_ext - 2, 17, 2, 6, 11)
    elif frame_idx in (8, 9):  # jump 1..2 (airborne, tucked legs)
        y_bob = -6 if frame_idx == 8 else -4
        visor_col = 4
    elif frame_idx == 10:  # hit (flash red)
        body_col = 6
        visor_col = 15
        y_bob = 1
    elif frame_idx == 11:  # death (horizontal fallen)
        draw_rect(img, ox + 2, 36, 28, 10, 5)
        draw_rect(img, ox + 4, 38, 6, 6, 14)
        return

    # Head
    draw_rect(img, ox + 10, 6 + y_bob, 12, 10, body_col)
    draw_rect(img, ox + 16, 9 + y_bob, 6, 3, visor_col)
    # Torso
    draw_rect(img, ox + 9, 16 + y_bob, 14, 14, body_col)
    draw_rect(img, ox + 12, 18 + y_bob, 8, 6, 2)
    # Legs
    draw_rect(img, ox + 10 + leg_l, 30 + y_bob, 5, 14, 1)
    draw_rect(img, ox + 17 + leg_r, 30 + y_bob, 5, 14, 1)
    # Boots
    draw_rect(img, ox + 10 + leg_l, 42 + y_bob, 6, 4, 10)
    draw_rect(img, ox + 17 + leg_r, 42 + y_bob, 6, 4, 10)


def gen_hero_metasprite(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.08..T-1.10: Generate 12-pose 32x48 hero metasprite sheet."""
    img = make_indexed_image(32 * 12, 48, 0)
    for pose in range(12):
        draw_hero_pose(img, pose)

    h_sha = save_asset_png(img, "sprites/spr_hero.png", "spr_hero.png")
    write_provenance(
        "spr.hero",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/sprites/spr_hero.png",
        (
            "Original 12-pose 32x48 character spritesheet "
            "(idle, walk, run, attack, jump, hit, death) under CC0 1.0."
        ),
    )
    resources.append({
        "id": "spr.hero",
        "type": "metasprite",
        "domain": "character",
        "size": "32x48 px, 12 poses",
        "used_in": ["VID-02", "VID-10"],
        "content_hash": h_sha,
    })
    res_lines.append('SPRITE spr_hero "spr_hero.png" 4 6 NONE 0 NONE NONE 0 NONE')


def gen_hud_assets(resources: list[dict], res_lines: list[str]) -> None:
    """T-1.11: Generate HUD assets (health bar segments + 4 move icons)."""
    # Health segments: 2 tiles (16x8): tile 0 = full heart/bar, tile 1 = empty
    img_hp = make_indexed_image(16, 8, 0)
    draw_rect(img_hp, 1, 1, 6, 6, 6)
    draw_rect(img_hp, 2, 2, 2, 2, 15)
    draw_rect(img_hp, 9, 1, 6, 6, 14)
    draw_rect(img_hp, 10, 2, 4, 4, 1)
    h_hp = save_asset_png(img_hp, "hud/hud_health.png", "hud_health.png")
    write_provenance(
        "hud.health",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/hud/hud_health.png",
        "Original 16x8 HUD health bar tiles (full/empty) under CC0 1.0.",
    )
    resources.append({
        "id": "hud.health",
        "type": "tile",
        "domain": "hud",
        "size": "16x8 px (2 tiles)",
        "used_in": ["VID-10"],
        "content_hash": h_hp,
    })
    res_lines.append('TILESET ts_hud_health "hud_health.png" NONE NONE')

    # Move icons: 2 tiles (16x8): tile 0 = pending box, tile 1 = completed check/fill
    img_ic = make_indexed_image(16, 8, 0)
    draw_rect(img_ic, 1, 1, 6, 6, 14)
    draw_rect(img_ic, 2, 2, 4, 4, 1)
    draw_rect(img_ic, 9, 1, 6, 6, 9)
    draw_rect(img_ic, 10, 2, 4, 4, 11)
    h_ic = save_asset_png(img_ic, "hud/hud_icons.png", "hud_icons.png")
    write_provenance(
        "hud.icons",
        "tools/gen_video_assets.py (Pillow 11.1.0)",
        "assets-src/hud/hud_icons.png",
        "Original 16x8 HUD move status icon tiles under CC0 1.0.",
    )
    resources.append({
        "id": "hud.icons",
        "type": "tile",
        "domain": "hud",
        "size": "16x8 px (2 tiles)",
        "used_in": ["VID-10"],
        "content_hash": h_ic,
    })
    res_lines.append('TILESET ts_hud_icons "hud_icons.png" NONE NONE')


def main() -> int:
    # Preserve img.title from Phase 0
    title_res_path = RES_DIR / "title_screen.png"
    title_hash = hashlib.sha256(title_res_path.read_bytes()).hexdigest().lower()

    resources: list[dict] = [
        {
            "id": "img.title",
            "type": "plane",
            "domain": "title_screen",
            "size": "320x224 px, 16 colors",
            "used_in": ["VID-11"],
            "content_hash": title_hash,
        }
    ]
    res_lines: list[str] = ['IMAGE title_img "title_screen.png" NONE NONE']

    gen_vid01_sprites(resources, res_lines)
    gen_vid03_pattern(resources, res_lines)
    gen_vid04_asymmetric(resources, res_lines)
    gen_vid05_tiles(resources, res_lines)
    gen_vid06_planes(resources, res_lines)
    gen_vid07_scroll(resources, res_lines)
    gen_hero_metasprite(resources, res_lines)
    gen_hud_assets(resources, res_lines)

    CATALOG_RES.write_text(
        json.dumps({"schema_version": "1.0.0", "resources": resources}, indent=2) + "\n",
        encoding="utf-8",
    )
    (RES_DIR / "resources.res").write_text("\n".join(res_lines) + "\n", encoding="utf-8")
    print(f"Generated {len(resources)} catalog resources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
