"""Generate catalog/scenarios.json and sequences for VID-01..VID-11."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SEQ_ENTRY_DIR = REPO_ROOT / "sequences" / "entry"
SEQ_AUTO_DIR = REPO_ROOT / "sequences" / "auto"
CATALOG_SCENARIOS = REPO_ROOT / "catalog" / "scenarios.json"


def make_entry_sequence(vid_index: int) -> dict:
    """Build entry sequence from power-on to opening VID-XX (1-based index) in auto mode."""
    segments: list[dict] = [
        {"frame": 0, "buttons": [], "comment": "Boot and title screen"},
        {"frame": 40, "buttons": ["start"], "comment": "Enter main menu"},
        {"frame": 45, "buttons": []},
        {"frame": 55, "buttons": ["down"], "comment": "Move to Video Tests"},
        {"frame": 60, "buttons": []},
        {"frame": 70, "buttons": ["a"], "comment": "Open Video Tests list"},
        {"frame": 75, "buttons": []},
    ]
    t = 82
    for _ in range(vid_index - 1):
        segments.append({"frame": t, "buttons": ["down"]})
        segments.append({"frame": t + 3, "buttons": []})
        t += 7
    segments.append({"frame": t + 3, "buttons": ["c"], "comment": "Open scenario in auto mode"})
    return {
        "schema_version": "1.0.0",
        "description": f"Power-on to VID-{vid_index:02d} in auto mode",
        "segments": segments,
    }


SCENARIO_DEFS = [
    {
        "id": "VID-01",
        "scenario_id": 1,
        "name_key": "list.vid01",
        "objective": "Display all 16 hardware sprite sizes (1x1 to 4x4 tiles)",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "16 hardware sprites arranged in a 4x4 grid",
        "representation": "16 SAT entries with sizes (1,1)..(4,4) and distinct tile patterns",
        "control_frames": [1],
        "covers": ["CA-06.1.1", "CA-06.1.2", "CA-06.12", "CA-06.13"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-02",
        "scenario_id": 2,
        "name_key": "list.vid02",
        "objective": "Hero metasprite movement and symmetric H-flip orientation",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Hero metasprite at (144, 96) facing right",
        "representation": "spr_hero metasprite pieces with symmetric H-flip and unchanged patterns",
        "control_frames": [1, 45],
        "covers": ["CA-06.2.1", "CA-06.2.2", "CA-05.2"],
        "vram_delta": False,
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["right"]},
            {"frame": 40, "buttons": ["left"]},
            {"frame": 70, "buttons": []},
        ],
    },
    {
        "id": "VID-03",
        "scenario_id": 3,
        "name_key": "list.vid03",
        "objective": "Same 2x2 sprite pattern rendered with all 4 palettes",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "4 sprites at y=96 using PAL0..PAL3",
        "representation": "4 SAT entries sharing one tile_id with palettes 0, 1, 2, 3",
        "control_frames": [1],
        "covers": ["CA-06.3.1", "CA-06.3.2", "CA-06.12"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-04",
        "scenario_id": 4,
        "name_key": "list.vid04",
        "objective": "Same asymmetric sprite without flip, H flip, V flip, and H+V flip",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "4 2x2 sprites at x=64, 128, 192, 256; y=96",
        "representation": "4 SAT entries sharing one tile_id with H/V flags 00, 10, 01, 11",
        "control_frames": [1],
        "covers": ["CA-06.4.1", "CA-06.4.2", "CA-06.12"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-05",
        "scenario_id": 5,
        "name_key": "list.vid05",
        "objective": "Individual tiles, single repeated tile in VRAM, and 4-step animated tile",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "4 individual tiles, 4x4 repeated tile block, 1 animated tile",
        "representation": (
            "Repeated tile stored once in VRAM; animated slot updates every 15 frames"
        ),
        "control_frames": [1, 20],
        "covers": ["CA-06.5.1", "CA-06.5.2"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-06",
        "scenario_id": 6,
        "name_key": "list.vid06",
        "objective": "Independent toggle of BG_A, BG_B, WINDOW, and background-only view",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "BG_A, BG_B, and WINDOW visible with distinguishable tiles",
        "representation": "3 distinct tile patterns across BG_A, BG_B, and WINDOW",
        "control_frames": [1, 45],
        "covers": ["CA-06.6.1", "CA-06.6.2", "CA-06.6.3", "CL-27", "CA-05.2"],
        "vram_delta": False,
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["a"]},
            {"frame": 12, "buttons": []},
            {"frame": 20, "buttons": ["b"]},
            {"frame": 22, "buttons": []},
            {"frame": 30, "buttons": ["c"]},
            {"frame": 32, "buttons": []},
            {"frame": 40, "buttons": ["a", "b", "c"]},
            {"frame": 42, "buttons": []},
        ],
    },
    {
        "id": "VID-07",
        "scenario_id": 7,
        "name_key": "list.vid07",
        "objective": "H-scroll (plane, 3-speed strip, line), V-scroll (plane, 16px col), wrap",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Parallax BG_B and foreground grid BG_A in H-scroll plane mode",
        "representation": "HSCROLL/VSCROLL modes cycling with A and wrapping cleanly",
        "control_frames": [1, 20, 150],
        "covers": ["CA-06.7.1", "CA-06.7.2", "CA-06.7.3", "CL-26", "CA-05.2"],
        "vram_delta": False,
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 15, "buttons": ["a"]},
            {"frame": 17, "buttons": []},
            {"frame": 30, "buttons": ["a"]},
            {"frame": 32, "buttons": []},
            {"frame": 45, "buttons": ["a"]},
            {"frame": 47, "buttons": []},
            {"frame": 60, "buttons": ["a"]},
            {"frame": 62, "buttons": []},
        ],
    },
    {
        "id": "VID-08",
        "scenario_id": 8,
        "name_key": "list.vid08",
        "objective": "Same animation played simultaneously at 1, 4, and 8 frames per step",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "3 hero sprites at x=56, 144, 232 at frame 0",
        "representation": "Each sprite steps when game_frames is a multiple of 1, 4, or 8",
        "control_frames": [8, 16, 24],
        "covers": ["CA-06.8.1", "CA-06.8.2"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-09",
        "scenario_id": 9,
        "name_key": "list.vid09",
        "objective": "All 8 priority combinations (sprite/BG_A/BG_B) and overlapping SAT order",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "8 labeled priority zones + 2 overlapping sprites",
        "representation": "10 SAT entries and labeled BG_A/BG_B priority tiles",
        "control_frames": [1],
        "covers": ["CA-06.9.1", "CA-06.9.2"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
    {
        "id": "VID-10",
        "scenario_id": 10,
        "name_key": "list.vid10",
        "objective": "Shared HUD layout with per-digit VRAM delta on score/health/move updates",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "HUD initialized with score=0100, health=8, moves=0",
        "representation": "Only changed digit/icon tilemap entries written on update",
        "control_frames": [1, 11],
        "covers": ["CA-06.10.1", "CA-06.10.2"],
        "vram_delta": True,
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["a"]},
            {"frame": 12, "buttons": []},
            {"frame": 20, "buttons": ["b"]},
            {"frame": 22, "buttons": []},
            {"frame": 30, "buttons": ["c"]},
            {"frame": 32, "buttons": []},
        ],
    },
    {
        "id": "VID-11",
        "scenario_id": 11,
        "name_key": "list.vid11",
        "objective": "Full-screen title backdrop without added text",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Title image rendered full-screen on BG_B (320x224, PAL1); BG_A cleared",
        "representation": (
            "Title tileset and tilemap on BG_B with PAL1; no sprites and no text on BG_A"
        ),
        "control_frames": [1],
        "covers": ["CA-06.11.1", "CA-06.12", "CA-05.4", "CA-05.6"],
        "vram_delta": False,
        "auto_segments": [{"frame": 0, "buttons": []}],
    },
]


def main() -> int:
    SEQ_ENTRY_DIR.mkdir(parents=True, exist_ok=True)
    SEQ_AUTO_DIR.mkdir(parents=True, exist_ok=True)
    scenarios_out: list[dict] = []

    for idx, sdef in enumerate(SCENARIO_DEFS, start=1):
        sid = sdef["id"]
        entry_rel = f"sequences/entry/{sid}.json"
        auto_rel = f"sequences/auto/{sid}.json"

        (REPO_ROOT / entry_rel).write_text(
            json.dumps(make_entry_sequence(idx), indent=2) + "\n",
            encoding="utf-8",
        )
        (REPO_ROOT / auto_rel).write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "description": f"{sid} automatic sequence",
                    "segments": sdef["auto_segments"],
                },
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
        scenarios_out.append({
            "id": sid,
            "scenario_id": sdef["scenario_id"],
            "name_key": sdef["name_key"],
            "objective": sdef["objective"],
            "manual": sdef["manual"],
            "seed": sdef["seed"],
            "initial_state": sdef["initial_state"],
            "representation": sdef["representation"],
            "entry_sequence": entry_rel,
            "auto_sequence": auto_rel,
            "control_frames": sdef["control_frames"],
            "covers": sdef["covers"],
            "vram_delta": sdef["vram_delta"],
        })

    CATALOG_SCENARIOS.write_text(
        json.dumps({"schema_version": "1.0.0", "scenarios": scenarios_out}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated catalog and sequences for {len(scenarios_out)} scenarios.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
