"""Verify captured VRAM and SAT sprite table against catalog representation and limits."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

MAX_SPRITES_PER_FRAME = 80
MAX_SPRITES_PER_LINE = 20
SCREEN_HEIGHT = 224


@dataclass(frozen=True)
class SpriteEntry:
    """Decoded tessera_obs_sprite_v1 entry."""

    yr: int
    xr: int
    attr: int
    w: int
    h: int
    sat_idx: int
    chain_pos: int

    @property
    def tile_id(self) -> int:
        return self.attr & 0x07FF

    @property
    def hflip(self) -> int:
        return (self.attr >> 11) & 1

    @property
    def vflip(self) -> int:
        return (self.attr >> 12) & 1

    @property
    def palette(self) -> int:
        return (self.attr >> 13) & 3

    @property
    def priority(self) -> int:
        return (self.attr >> 15) & 1

    @property
    def y(self) -> int:
        return self.yr - 128

    @property
    def x(self) -> int:
        return self.xr - 128


def parse_sat_sprites(sat_bytes: bytes) -> list[SpriteEntry]:
    """Parse PARSED_SPRITES_V1 (10 bytes/entry) into active SpriteEntry list."""
    sprites: list[SpriteEntry] = []
    for off in range(0, len(sat_bytes) - 9, 10):
        yr, xr, attr, w, h, sat_idx, chain_pos = struct.unpack_from("<HHHBBBB", sat_bytes, off)
        if w == 0 or h == 0:
            continue
        sprites.append(SpriteEntry(yr, xr, attr, w, h, sat_idx, chain_pos))
    return sprites


def pack_sat_sprites(sprites: list[SpriteEntry], total_bytes: int = 1280) -> bytes:
    """Pack SpriteEntry list into PARSED_SPRITES_V1 buffer (for synthetic tests)."""
    buf = bytearray(total_bytes)
    for idx, s in enumerate(sprites):
        if idx * 10 + 10 > total_bytes:
            break
        struct.pack_into(
            "<HHHBBBB",
            buf,
            idx * 10,
            s.yr,
            s.xr,
            s.attr,
            s.w,
            s.h,
            s.sat_idx,
            s.chain_pos,
        )
    return bytes(buf)


def check_sprite_limits(sprites: list[SpriteEntry]) -> list[str]:
    """Check 80 sprites/frame and 20 sprites/scanline hardware limits (CA-06.13, RNF-04)."""
    errors: list[str] = []
    if len(sprites) > MAX_SPRITES_PER_FRAME:
        errors.append(
            f"Sprite count {len(sprites)} exceeds {MAX_SPRITES_PER_FRAME} per frame"
        )

    for line in range(SCREEN_HEIGHT):
        on_line = sum(
            1 for s in sprites if s.y <= line < (s.y + s.h * 8)
        )
        if on_line > MAX_SPRITES_PER_LINE:
            errors.append(
                f"Scanline {line} has {on_line} sprites (> {MAX_SPRITES_PER_LINE})"
            )
            break

    return errors


def check_representation(
    scenario_id: str,
    vram_bytes: bytes,
    sat_bytes: bytes,
    expected_rules: dict | None = None,
) -> list[str]:
    """Verify captured VRAM/SAT against limits and optional scenario rules (CA-06.12)."""
    sprites = parse_sat_sprites(sat_bytes)
    errors = check_sprite_limits(sprites)

    if len(vram_bytes) != 65536:
        errors.append(f"{scenario_id}: unexpected VRAM size {len(vram_bytes)}")
    elif not any(vram_bytes):
        errors.append(f"{scenario_id}: VRAM is completely empty")

    if not expected_rules:
        if scenario_id == "VID-11" and len(sprites) != 0:
            errors.append(f"VID-11: expected 0 sprites, got {len(sprites)}")
        return errors

    if "sprite_count" in expected_rules and len(sprites) != expected_rules["sprite_count"]:
        errors.append(
            f"{scenario_id}: expected {expected_rules['sprite_count']} sprites, got {len(sprites)}"
        )

    if "expected_tile_id" in expected_rules:
        expected_tid = expected_rules["expected_tile_id"]
        for s in sprites:
            if s.tile_id != expected_tid:
                errors.append(
                    f"{scenario_id}: sprite sat_idx={s.sat_idx} tile_id={s.tile_id} "
                    f"!= expected {expected_tid}"
                )

    if expected_rules.get("all_16_sizes"):
        sizes = {(s.w, s.h) for s in sprites}
        expected_sizes = {(w, h) for w in range(1, 5) for h in range(1, 5)}
        if sizes != expected_sizes:
            errors.append(f"{scenario_id}: missing sprite sizes {sorted(expected_sizes - sizes)}")

    if expected_rules.get("all_4_palettes"):
        pals = {s.palette for s in sprites}
        if pals != {0, 1, 2, 3}:
            errors.append(f"{scenario_id}: expected palettes {{0,1,2,3}}, got {sorted(pals)}")
        tids = {s.tile_id for s in sprites}
        if len(tids) != 1:
            errors.append(f"{scenario_id}: expected 1 shared tile_id, got {sorted(tids)}")

    if expected_rules.get("all_4_flips"):
        flips = {(s.hflip, s.vflip) for s in sprites}
        if flips != {(0, 0), (1, 0), (0, 1), (1, 1)}:
            errors.append(f"{scenario_id}: expected all 4 flip combinations, got {sorted(flips)}")
        tids = {s.tile_id for s in sprites}
        if len(tids) != 1:
            errors.append(f"{scenario_id}: expected 1 shared tile_id, got {sorted(tids)}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check video representation and sprite limits.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--scenario", help="Check only a single scenario ID")
    args = parser.parse_args(argv)

    catalog = json.loads((args.root / "catalog" / "scenarios.json").read_text(encoding="utf-8"))
    all_errors: list[str] = []

    for scn in catalog["scenarios"]:
        if args.scenario and scn["id"] != args.scenario:
            continue
        rules = None
        if scn["id"] == "VID-01":
            rules = {"sprite_count": 16, "all_16_sizes": True}
        elif scn["id"] == "VID-03":
            rules = {"sprite_count": 4, "all_4_palettes": True}
        elif scn["id"] == "VID-04":
            rules = {"sprite_count": 4, "all_4_flips": True}
        elif scn["id"] == "VID-11":
            rules = {"sprite_count": 0}

        for cf in scn["control_frames"]:
            ref_dir = args.root / "references" / scn["id"] / str(cf)
            if not (ref_dir / "vram.bin").exists():
                continue
            errs = check_representation(
                scn["id"],
                (ref_dir / "vram.bin").read_bytes(),
                (ref_dir / "sat.bin").read_bytes(),
                expected_rules=rules,
            )
            all_errors.extend(errs)

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: video representation and sprite limits verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
