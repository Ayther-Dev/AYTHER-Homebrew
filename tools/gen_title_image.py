"""Generate original 320x224 16-color indexed title screen PNG (T-0.60)."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

WIDTH = 320
HEIGHT = 224

# 16-color Genesis-friendly palette (each RGB channel is a multiple of 32/36, 3-bit/step)
PALETTE_RGB = [
    (0, 0, 0),        # 0: Black (transparent/bg)
    (16, 20, 48),     # 1: Deep midnight
    (28, 36, 84),     # 2: Dark indigo
    (44, 58, 128),    # 3: Royal blue
    (68, 96, 176),    # 4: Bright blue
    (104, 148, 216),  # 5: Sky blue
    (164, 208, 244),  # 6: Pale ice
    (232, 240, 252),  # 7: Near white
    (180, 120, 32),   # 8: Bronze
    (224, 172, 64),   # 9: Gold
    (248, 224, 128),  # 10: Light gold
    (40, 120, 96),    # 11: Teal
    (80, 176, 144),   # 12: Seafoam
    (128, 40, 64),    # 13: Crimson
    (192, 72, 96),    # 14: Rose
    (240, 240, 240),  # 15: White
]


def build_title_image() -> Image.Image:
    """Create a 320x224 P-mode image with 16 palette entries."""
    img = Image.new("P", (WIDTH, HEIGHT), 1)
    flat_palette: list[int] = []
    for r, g, b in PALETTE_RGB:
        flat_palette.extend([r, g, b])
    flat_palette.extend([0] * (768 - len(flat_palette)))
    img.putpalette(flat_palette)

    px = img.load()
    cx, cy = WIDTH // 2, HEIGHT // 2

    for y in range(HEIGHT):
        # Horizontal gradient bands
        if y < 24 or y >= HEIGHT - 24:
            bg = 1
        elif y < 56 or y >= HEIGHT - 56:
            bg = 2
        elif y < 88 or y >= HEIGHT - 88:
            bg = 3
        else:
            bg = 4

        for x in range(WIDTH):
            color = bg
            # Outer geometric frame (8 px inset)
            if x in (8, 9, WIDTH - 9, WIDTH - 10) or y in (8, 9, HEIGHT - 9, HEIGHT - 10):
                color = 9
            elif x in (12, WIDTH - 13) or y in (12, HEIGHT - 13):
                color = 8

            # Central diamond emblem
            dx = abs(x - cx)
            dy = abs(y - cy)
            dist = dx + dy
            if dist <= 52:
                if dist >= 48:
                    color = 10
                elif dist >= 42:
                    color = 9
                elif dist >= 36:
                    color = 8
                elif dist <= 18:
                    color = 6 if (dx + dy) % 2 == 0 else 5
                else:
                    color = 2

            px[x, y] = color

    return img


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate title_screen.png.")
    parser.add_argument(
        "--src-out",
        type=Path,
        default=Path("assets-src/title/title_screen.png"),
        help="Editable source PNG path",
    )
    parser.add_argument(
        "--res-out",
        type=Path,
        default=Path("platforms/genesis/res/title_screen.png"),
        help="Genesis resource PNG path",
    )
    args = parser.parse_args()

    img = build_title_image()
    for out_path in (args.src_out, args.res_out):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
