"""Deterministic generator for enemy spritesheet (spr.enemy, 6 poses) and provenance."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.gen_video_assets import draw_rect, make_indexed_image

AUTHOR = "David Lazarte"
DATE = "2026-12-08"
TOOL_NAME = "tools/gen_system_assets.py (Pillow 11.1.0)"


def draw_enemy_pose(img: Image.Image, pose_idx: int) -> None:
    """Draw one 32x32 enemy pose at x = pose_idx * 32.

    Poses:
      0, 1: walk (2 poses)
      2, 3: attack (2 poses)
      4:    hit (1 pose)
      5:    death (1 pose)
    """
    ox = pose_idx * 32
    shell_col = 6  # red/crimson armor
    core_col = 5   # dark body
    eye_col = 14   # bright yellow eye
    claw_col = 15  # white claw/flash

    if pose_idx == 5:  # death: collapsed flat
        draw_rect(img, ox + 4, 22, 24, 8, core_col)
        draw_rect(img, ox + 6, 24, 8, 4, shell_col)
        draw_rect(img, ox + 20, 25, 4, 2, 10)
        return

    y_bob = -1 if pose_idx == 1 else 0
    leg_l = -2 if pose_idx == 0 else (2 if pose_idx == 1 else 0)
    leg_r = 2 if pose_idx == 0 else (-2 if pose_idx == 1 else 0)

    if pose_idx == 4:  # hit: flash bright
        shell_col = 15
        core_col = 6
        eye_col = 4
        y_bob = 1

    # Armored carapace + body
    draw_rect(img, ox + 7, 6 + y_bob, 18, 12, shell_col)
    draw_rect(img, ox + 9, 10 + y_bob, 14, 10, core_col)
    # Glowing eyes
    draw_rect(img, ox + 17, 11 + y_bob, 4, 3, eye_col)
    # Horns / spikes
    draw_rect(img, ox + 8, 4 + y_bob, 3, 3, 14)
    draw_rect(img, ox + 19, 4 + y_bob, 3, 3, 14)
    # Legs
    draw_rect(img, ox + 9 + leg_l, 20 + y_bob, 4, 8, shell_col)
    draw_rect(img, ox + 19 + leg_r, 20 + y_bob, 4, 8, shell_col)

    if pose_idx in (2, 3):  # attack: extended claw
        reach = 6 if pose_idx == 2 else 9
        draw_rect(img, ox + 22, 13 + y_bob, reach, 4, claw_col)
        draw_rect(img, ox + 22 + reach - 2, 11 + y_bob, 2, 8, eye_col)


def generate_enemy_assets(repo_root: Path) -> None:
    img = make_indexed_image(32 * 6, 32, 0)
    for pose in range(6):
        draw_enemy_pose(img, pose)

    src_path = repo_root / "assets-src" / "sprites" / "spr_enemy.png"
    res_path = repo_root / "platforms" / "genesis" / "res" / "spr_enemy.png"
    src_path.parent.mkdir(parents=True, exist_ok=True)
    res_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(src_path, format="PNG")
    img.save(res_path, format="PNG")

    sha = hashlib.sha256(res_path.read_bytes()).hexdigest()

    prov_path = repo_root / "assets-src" / "provenance" / "spr.enemy.json"
    prov_record = {
        "schema_version": "1.0.0",
        "asset": "spr.enemy",
        "author": AUTHOR,
        "date": DATE,
        "tool": TOOL_NAME,
        "license": "CC0-1.0",
        "source": "assets-src/sprites/spr_enemy.png",
        "originality": (
            "Original 6-pose 32x32 enemy spritesheet "
            "(walk x2, attack x2, hit, death) under CC0 1.0."
        ),
    }
    prov_path.write_text(json.dumps(prov_record, indent=2) + "\n", encoding="utf-8")

    res_json_path = repo_root / "catalog" / "resources.json"
    res_doc = json.loads(res_json_path.read_text(encoding="utf-8"))
    kept = [r for r in res_doc.get("resources", []) if r["id"] != "spr.enemy"]
    kept.append(
        {
            "id": "spr.enemy",
            "type": "metasprite",
            "domain": "enemy",
            "size": "32x32 px, 6 poses",
            "used_in": ["SYS-03", "SYS-08"],
            "content_hash": sha,
        }
    )
    res_doc["resources"] = kept
    res_json_path.write_text(json.dumps(res_doc, indent=2) + "\n", encoding="utf-8")

    res_res_path = repo_root / "platforms" / "genesis" / "res" / "resources.res"
    lines = res_res_path.read_text(encoding="utf-8").splitlines()
    entry = 'SPRITE spr_enemy "spr_enemy.png" 4 4 NONE 0 NONE NONE 0 NONE'
    if entry not in lines:
        lines.append(entry)
        res_res_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate_enemy_assets(Path(__file__).resolve().parent.parent)
