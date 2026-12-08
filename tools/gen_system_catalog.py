"""Generate catalog/scenarios.json entries and entry/auto sequences for SYS-01..SYS-08."""

from __future__ import annotations

import json
from pathlib import Path

SYSTEM_SCENARIOS = [
    {
        "id": "SYS-01",
        "scenario_id": 21,
        "name_key": "list.sys01",
        "objective": "Display real-time controller 1 state including simultaneous L+R and Start",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "All 8 inputs OFF; exit hint START+A visible",
        "representation": "8 real-time button indicators and exit hint on BG_A",
        "control_frames": [8, 18],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 5, "buttons": ["left", "right"]},
            {"frame": 15, "buttons": ["up", "a", "b"]},
            {"frame": 20, "buttons": []},
        ],
        "covers": ["CA-08.1.1", "CA-08.1.2", "CL-02"],
        "vram_delta": False,
    },
    {
        "id": "SYS-02",
        "scenario_id": 22,
        "name_key": "list.sys02",
        "objective": "Display all 18 public RAM variables and allow bounded RW editing",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "18 public variables listed with RW/RO flags",
        "representation": "Table of 18 variables, permissions, and live decimal values",
        "control_frames": [2, 26],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 2, "buttons": ["down"]},
            {"frame": 4, "buttons": []},
            {"frame": 6, "buttons": ["down"]},
            {"frame": 8, "buttons": []},
            {"frame": 10, "buttons": ["down"]},
            {"frame": 12, "buttons": []},
            {"frame": 14, "buttons": ["down"]},
            {"frame": 16, "buttons": []},
            {"frame": 18, "buttons": ["right"]},
            {"frame": 20, "buttons": []},
            {"frame": 22, "buttons": ["right"]},
            {"frame": 24, "buttons": []},
        ],
        "covers": ["CA-08.2.1", "CA-08.2.2", "CA-09.7", "CL-14", "CL-15", "CL-16"],
        "vram_delta": False,
    },
    {
        "id": "SYS-03",
        "scenario_id": 23,
        "name_key": "list.sys03",
        "objective": "Spawn, move, flip, and delete up to 8 enemy entities, rejecting the 9th",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "0 entities active; spawns 8, moves/flips, rejects 9th",
        "representation": "8 spr.enemy sprites, enemy_count=8, MAX 8 REACHED notice, lag_frames=0",
        "control_frames": [10, 39],
        "auto_segments": [
            {"frame": 0, "buttons": ["a"]},
            {"frame": 2, "buttons": []},
            {"frame": 4, "buttons": ["a"]},
            {"frame": 6, "buttons": []},
            {"frame": 8, "buttons": ["a"]},
            {"frame": 10, "buttons": []},
            {"frame": 12, "buttons": ["a"]},
            {"frame": 14, "buttons": []},
            {"frame": 16, "buttons": ["a"]},
            {"frame": 18, "buttons": []},
            {"frame": 20, "buttons": ["a"]},
            {"frame": 22, "buttons": []},
            {"frame": 24, "buttons": ["a"]},
            {"frame": 26, "buttons": []},
            {"frame": 28, "buttons": ["a"]},
            {"frame": 30, "buttons": []},
            {"frame": 32, "buttons": ["b"]},
            {"frame": 34, "buttons": []},
            {"frame": 36, "buttons": ["a"]},
            {"frame": 38, "buttons": []},
        ],
        "covers": ["CA-08.3.1", "CA-08.3.2", "CA-08.3.3", "CL-13", "RNF-03", "RNF-11"],
        "vram_delta": False,
    },
    {
        "id": "SYS-04",
        "scenario_id": 24,
        "name_key": "list.sys04",
        "objective": (
            "Cycle through all 7 game_state values with distinct name and background color"
        ),
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "game_state=0 (TITLE), cycles through 0..6 while scenario_id=24",
        "representation": "State name on BG_A and distinct backdrop color per state",
        "control_frames": [1, 8, 14, 20, 26, 32, 38],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 6, "buttons": ["a"]},
            {"frame": 8, "buttons": []},
            {"frame": 12, "buttons": ["a"]},
            {"frame": 14, "buttons": []},
            {"frame": 18, "buttons": ["a"]},
            {"frame": 20, "buttons": []},
            {"frame": 24, "buttons": ["a"]},
            {"frame": 26, "buttons": []},
            {"frame": 30, "buttons": ["a"]},
            {"frame": 32, "buttons": []},
            {"frame": 36, "buttons": ["a"]},
            {"frame": 38, "buttons": []},
        ],
        "covers": ["CA-08.4.1", "CA-09.5"],
        "vram_delta": False,
    },
    {
        "id": "SYS-05",
        "scenario_id": 25,
        "name_key": "list.sys05",
        "objective": "Display frame_counter, game_frames, and lag_frames with simulated pause",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Counters active; simulated pause freezes game_frames from 10..26",
        "representation": "Live 8-digit counters for frame_counter, game_frames, and lag_frames",
        "control_frames": [6, 15, 24],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["a"]},
            {"frame": 12, "buttons": []},
            {"frame": 26, "buttons": ["a"]},
            {"frame": 28, "buttons": []},
        ],
        "covers": ["CA-08.5.1", "CA-08.5.2", "CA-08.5.3"],
        "vram_delta": False,
    },
    {
        "id": "SYS-06",
        "scenario_id": 26,
        "name_key": "list.sys06",
        "objective": "Execute deterministic PRNG sequence and display non-global CRC-32 signature",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Runs 16 PRNG steps with 0x00C0FFEE then with 0x12345678",
        "representation": "Hex SEED and CRC32 signature on BG_A",
        "control_frames": [20, 50],
        "auto_segments": [
            {"frame": 0, "buttons": ["a"]},
            {"frame": 3, "buttons": []},
            {"frame": 24, "buttons": ["b"]},
            {"frame": 27, "buttons": []},
            {"frame": 30, "buttons": ["a"]},
            {"frame": 33, "buttons": []},
        ],
        "covers": ["CA-08.6.1", "CA-08.6.2", "CA-05.5"],
        "vram_delta": False,
    },
    {
        "id": "SYS-07",
        "scenario_id": 27,
        "name_key": "list.sys07",
        "objective": "Render per-frame moving sprite, counter, and alternating audio notes",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Sprite moves 4px/frame, counter increments, SFX-02/SFX-03 alternate",
        "representation": "Moving spr.hero, 5-digit counter, and alternating Echo SFX writes",
        "control_frames": [5, 15, 25],
        "auto_segments": [
            {"frame": 0, "buttons": []},
        ],
        "covers": ["CA-08.7.1", "CL-17"],
        "vram_delta": False,
    },
    {
        "id": "SYS-08",
        "scenario_id": 28,
        "name_key": "list.sys08",
        "objective": (
            "Display spr.enemy in enemy (enemy_count=1) and decor (enemy_count=0) contexts"
        ),
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "Starts in enemy context (0), toggles to decor context (1) at frame 10",
        "representation": "spr.enemy sprite, sprite_context label, and enemy_count on BG_A",
        "control_frames": [5, 15],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["a"]},
            {"frame": 13, "buttons": []},
        ],
        "covers": ["CA-08.8.1", "CA-08.8.2", "CA-11.2"],
        "vram_delta": False,
    },
]


def build_entry_sequence(index: int, scn_id: str) -> dict:
    """Build deterministic entry sequence from power-on to System scenario index in auto mode."""
    segments = [
        {"frame": 0, "buttons": [], "comment": "Boot and title screen"},
        {"frame": 40, "buttons": ["start"], "comment": "Enter main menu"},
        {"frame": 45, "buttons": []},
        {"frame": 55, "buttons": ["down"], "comment": "Move to Video Tests"},
        {"frame": 60, "buttons": []},
        {"frame": 65, "buttons": ["down"], "comment": "Move to Audio Tests"},
        {"frame": 70, "buttons": []},
        {"frame": 75, "buttons": ["down"], "comment": "Move to System Tests"},
        {"frame": 80, "buttons": []},
        {"frame": 85, "buttons": ["a"], "comment": "Open System Tests list"},
        {"frame": 90, "buttons": []},
    ]
    frame = 100
    for _ in range(index):
        segments.append({"frame": frame, "buttons": ["down"]})
        segments.append({"frame": frame + 5, "buttons": []})
        frame += 10
    segments.append(
        {"frame": frame + 5, "buttons": ["c"], "comment": f"Open {scn_id} in auto mode"}
    )
    return {
        "schema_version": "1.0.0",
        "description": f"Power-on to {scn_id} in auto mode",
        "segments": segments,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    entry_dir = repo_root / "sequences" / "entry"
    auto_dir = repo_root / "sequences" / "auto"
    entry_dir.mkdir(parents=True, exist_ok=True)
    auto_dir.mkdir(parents=True, exist_ok=True)

    catalog_path = repo_root / "catalog" / "scenarios.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    new_ids = {s["id"] for s in SYSTEM_SCENARIOS}
    kept = [s for s in catalog["scenarios"] if s["id"] not in new_ids]

    for idx, scn in enumerate(SYSTEM_SCENARIOS):
        scn_id = scn["id"]
        entry_rel = f"sequences/entry/{scn_id}.json"
        auto_rel = f"sequences/auto/{scn_id}.json"

        (repo_root / entry_rel).write_text(
            json.dumps(build_entry_sequence(idx, scn_id), indent=2) + "\n",
            encoding="utf-8",
        )
        (repo_root / auto_rel).write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "description": f"Auto sequence for {scn_id}",
                    "segments": scn["auto_segments"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

        kept.append(
            {
                "id": scn_id,
                "scenario_id": scn["scenario_id"],
                "name_key": scn["name_key"],
                "objective": scn["objective"],
                "manual": scn["manual"],
                "seed": scn["seed"],
                "initial_state": scn["initial_state"],
                "representation": scn["representation"],
                "entry_sequence": entry_rel,
                "auto_sequence": auto_rel,
                "control_frames": scn["control_frames"],
                "covers": scn["covers"],
                "vram_delta": scn["vram_delta"],
            }
        )

    catalog["scenarios"] = kept
    catalog_path.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print(f"OK: wrote {len(SYSTEM_SCENARIOS)} system scenarios and sequences.")


if __name__ == "__main__":
    main()
