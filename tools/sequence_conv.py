"""Convert between repository sequence JSON and tessera_diffbench --pad-script (T-0.71)."""

from __future__ import annotations

import json
from pathlib import Path

BUTTON_BITS: dict[str, int] = {
    "up": 1 << 0,
    "down": 1 << 1,
    "left": 1 << 2,
    "right": 1 << 3,
    "b": 1 << 4,
    "c": 1 << 5,
    "a": 1 << 6,
    "start": 1 << 7,
}

ORDERED_BUTTONS = ("up", "down", "left", "right", "a", "b", "c", "start")


def buttons_to_mask(buttons: list[str]) -> int:
    """Convert a list of button names to a Mega Drive pad bitmask."""
    mask = 0
    for btn in buttons:
        if btn not in BUTTON_BITS:
            raise ValueError(f"Unknown button name: {btn!r}")
        mask |= BUTTON_BITS[btn]
    return mask


def mask_to_buttons(mask: int) -> list[str]:
    """Convert a Mega Drive pad bitmask back to ordered button names."""
    return [btn for btn in ORDERED_BUTTONS if (mask & BUTTON_BITS[btn]) != 0]


def sequence_to_pad_script(seq_data: dict) -> str:
    """Convert a validated sequence dict to tessera_diffbench --pad-script format."""
    parts: list[str] = []
    for seg in seq_data["segments"]:
        frame = int(seg["frame"])
        mask = buttons_to_mask(seg["buttons"])
        parts.append(f"{frame}:{mask:x}:0")
    return ",".join(parts)


def pad_script_to_sequence(pad_script: str, schema_version: str = "1.0.0") -> dict:
    """Convert a --pad-script string back into a sequence JSON dict."""
    segments: list[dict] = []
    if pad_script.strip():
        for item in pad_script.split(","):
            frame_str, m1_str, _m2_str = item.split(":")
            frame = int(frame_str, 10)
            mask = int(m1_str, 16)
            segments.append({"frame": frame, "buttons": mask_to_buttons(mask)})
    return {"schema_version": schema_version, "segments": segments}


def load_pad_script_from_file(path: Path) -> str:
    """Load a sequence JSON file and convert it to --pad-script."""
    return sequence_to_pad_script(json.loads(path.read_text(encoding="utf-8")))
