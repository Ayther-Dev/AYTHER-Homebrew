"""Deterministic generator for Playable Demo assets (T-4.02..T-4.05)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.gen_video_assets import draw_rect, make_indexed_image

AUTHOR = "David Lazarte"
DATE = "2026-12-08"
TOOL_NAME = "tools/gen_demo_assets.py (Pillow 11.1.0)"

LEVEL_WIDTH = 1280
LEVEL_HEIGHT = 224


def _save_and_record(
    repo_root: Path,
    img,
    asset_id: str,
    src_rel: str,
    res_name: str,
    rtype: str,
    domain: str,
    size_desc: str,
    used_in: list[str],
    orig: str,
    resources_list: list[dict],
) -> None:
    src_path = repo_root / src_rel
    res_path = repo_root / "platforms" / "genesis" / "res" / res_name
    src_path.parent.mkdir(parents=True, exist_ok=True)
    res_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(src_path, format="PNG")
    img.save(res_path, format="PNG")

    sha = hashlib.sha256(res_path.read_bytes()).hexdigest()
    prov_path = repo_root / "assets-src" / "provenance" / f"{asset_id}.json"
    prov_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "asset": asset_id,
                "author": AUTHOR,
                "date": DATE,
                "tool": TOOL_NAME,
                "license": "CC0-1.0",
                "source": src_rel,
                "originality": orig,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    resources_list.append(
        {
            "id": asset_id,
            "type": rtype,
            "domain": domain,
            "size": size_desc,
            "used_in": used_in,
            "content_hash": sha,
        }
    )


def generate_demo_assets(repo_root: Path) -> None:
    new_resources: list[dict] = []

    # T-4.02: Level tileset (64x16 px = 8x2 tiles: brick, grass-top, pillar, trim)
    tiles_img = make_indexed_image(64, 16, 0)
    for tx in range(8):
        ox = tx * 8
        draw_rect(tiles_img, ox, 0, 8, 8, 9 if tx % 2 == 0 else 8)
        draw_rect(tiles_img, ox + 1, 1, 6, 2, 11)
        draw_rect(tiles_img, ox, 8, 8, 8, 5 if tx % 2 == 0 else 10)
        draw_rect(tiles_img, ox + 1, 9, 6, 6, 1)
    _save_and_record(
        repo_root,
        tiles_img,
        "tile.level",
        "assets-src/tiles/tile_level.png",
        "tile_level.png",
        "tile",
        "tileset",
        "64x16 px (16 tiles)",
        ["DEMO-01", "DEMO-02"],
        "Original 16-tile level tileset generated deterministically under CC0 1.0.",
        new_resources,
    )

    # T-4.03: Far background (BG_B) 1280x224 px (distant mountains, skyline & stars)
    far_img = make_indexed_image(LEVEL_WIDTH, LEVEL_HEIGHT, 0)
    for x in range(0, LEVEL_WIDTH, 16):
        # Stars in upper sky
        if (x // 16) % 3 == 0:
            draw_rect(far_img, x + 4, 24 + ((x * 7) % 40), 2, 2, 15)
        # Distant skyline / mountains
        mh = 48 + ((x * 5) % 48)
        draw_rect(far_img, x, 176 - mh, 16, mh, 1 if (x // 16) % 2 == 0 else 8)
        draw_rect(far_img, x + 4, 176 - mh + 8, 4, 4, 11)
    draw_rect(far_img, 0, 176, LEVEL_WIDTH, 48, 1)
    _save_and_record(
        repo_root,
        far_img,
        "bg.level_far",
        "assets-src/planes/bg_level_far.png",
        "bg_level_far.png",
        "plane",
        "background",
        "1280x224 px (160x28 tiles)",
        ["DEMO-01", "DEMO-02"],
        "Original 1280x224 far parallax backdrop generated deterministically under CC0 1.0.",
        new_resources,
    )

    # T-4.04: Near foreground & floor (BG_A) 1280x224 px (transparent sky, solid ground y>=176)
    near_img = make_indexed_image(LEVEL_WIDTH, LEVEL_HEIGHT, 0)
    # Ground top trim (y = 176..183)
    for x in range(0, LEVEL_WIDTH, 8):
        draw_rect(near_img, x, 176, 8, 8, 9 if (x // 8) % 2 == 0 else 4)
        draw_rect(near_img, x + 1, 177, 6, 2, 11)
    # Sub-ground brick pattern (y = 184..223)
    for x in range(0, LEVEL_WIDTH, 16):
        draw_rect(near_img, x, 184, 15, 19, 5)
        draw_rect(near_img, x + 1, 185, 13, 17, 10)
        draw_rect(near_img, x, 204, 15, 20, 10)
        draw_rect(near_img, x + 1, 205, 13, 18, 5)
    # Landmarks every 256 px so scrolling is unmistakable
    for x in range(128, LEVEL_WIDTH, 256):
        draw_rect(near_img, x, 144, 16, 32, 10)
        draw_rect(near_img, x + 2, 146, 12, 28, 8)
        draw_rect(near_img, x + 4, 150, 8, 6, 14)
    _save_and_record(
        repo_root,
        near_img,
        "bg.level_near",
        "assets-src/planes/bg_level_near.png",
        "bg_level_near.png",
        "plane",
        "background",
        "1280x224 px (160x28 tiles)",
        ["DEMO-01", "DEMO-02"],
        "Original 1280x224 foreground and floor layer generated deterministically under CC0 1.0.",
        new_resources,
    )

    # T-4.05: Collectible gem/orb sprite (16x16 px)
    item_img = make_indexed_image(16, 16, 0)
    draw_rect(item_img, 4, 2, 8, 12, 14)
    draw_rect(item_img, 2, 4, 12, 8, 14)
    draw_rect(item_img, 5, 4, 6, 8, 15)
    draw_rect(item_img, 6, 5, 3, 3, 11)
    _save_and_record(
        repo_root,
        item_img,
        "spr.item",
        "assets-src/sprites/spr_item.png",
        "spr_item.png",
        "sprite",
        "hud",
        "16x16 px (2x2 tiles)",
        ["DEMO-01", "DEMO-02"],
        "Original 16x16 collectible gem sprite generated deterministically under CC0 1.0.",
        new_resources,
    )

    # Update catalog/resources.json
    res_json_path = repo_root / "catalog" / "resources.json"
    res_doc = json.loads(res_json_path.read_text(encoding="utf-8"))
    new_ids = {r["id"] for r in new_resources}
    kept = [r for r in res_doc.get("resources", []) if r["id"] not in new_ids]
    res_doc["resources"] = kept + new_resources
    res_json_path.write_text(json.dumps(res_doc, indent=2) + "\n", encoding="utf-8")

    # Update platforms/genesis/res/resources.res
    res_res_path = repo_root / "platforms" / "genesis" / "res" / "resources.res"
    lines = res_res_path.read_text(encoding="utf-8").splitlines()
    entries = [
        'TILESET ts_level "tile_level.png" NONE NONE',
        'MAP map_level_far "bg_level_far.png" NONE NONE',
        'IMAGE img_level_far "bg_level_far.png" NONE NONE',
        'IMAGE img_level_near "bg_level_near.png" NONE NONE',
        'SPRITE spr_item "spr_item.png" 2 2 NONE 0 NONE NONE 0 NONE',
    ]
    # Remove unused map_level_far if IMAGE already provides tilemap+tileset
    entries = [
        'TILESET ts_level "tile_level.png" NONE NONE',
        'IMAGE img_level_far "bg_level_far.png" NONE NONE',
        'IMAGE img_level_near "bg_level_near.png" NONE NONE',
        'SPRITE spr_item "spr_item.png" 2 2 NONE 0 NONE NONE 0 NONE',
    ]
    existing = set(lines)
    for e in entries:
        if e not in existing:
            lines.append(e)
    res_res_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate_demo_assets(Path(__file__).resolve().parent.parent)
