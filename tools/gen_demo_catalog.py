"""Generate catalog/scenarios.json entries and entry/auto sequences for DEMO-01 and DEMO-02."""

from __future__ import annotations

import json
from pathlib import Path

DEMO01_SEGMENTS = [
    {"frame": 0, "buttons": []},
    {"frame": 60, "buttons": ["right"]},
    {"frame": 90, "buttons": []},
    {"frame": 120, "buttons": ["right", "c"]},
    {"frame": 128, "buttons": []},
    {"frame": 160, "buttons": ["b"]},
    {"frame": 164, "buttons": []},
    {"frame": 260, "buttons": ["right"]},
    {"frame": 290, "buttons": []},
    {"frame": 335, "buttons": ["a"]},
    {"frame": 339, "buttons": []},
    {"frame": 355, "buttons": ["a"]},
    {"frame": 359, "buttons": []},
    {"frame": 380, "buttons": ["right"]},
    {"frame": 570, "buttons": []},
    {"frame": 580, "buttons": ["a"]},
    {"frame": 584, "buttons": []},
    {"frame": 600, "buttons": ["a"]},
    {"frame": 604, "buttons": []},
    {"frame": 620, "buttons": ["right"]},
    {"frame": 760, "buttons": []},
    {"frame": 770, "buttons": ["a"]},
    {"frame": 774, "buttons": []},
    {"frame": 790, "buttons": ["a"]},
    {"frame": 794, "buttons": []},
    {"frame": 820, "buttons": ["right"]},
    {"frame": 940, "buttons": []},
    {"frame": 1820, "buttons": ["right", "c"]},
    {"frame": 1835, "buttons": []},
]

DEMO02_SEGMENTS = [
    {"frame": 0, "buttons": ["right"]},
    {"frame": 110, "buttons": []},
]


def build_entry_sequence(index: int, scn_id: str) -> dict:
    """Build deterministic entry sequence from power-on to Demo scenario index in auto mode."""
    segments = [
        {"frame": 0, "buttons": [], "comment": "Boot and title screen"},
        {"frame": 40, "buttons": ["start"], "comment": "Enter main menu"},
        {"frame": 45, "buttons": []},
        {"frame": 55, "buttons": ["a"], "comment": "Open Play Demo list (cursor 0)"},
        {"frame": 60, "buttons": []},
    ]
    frame = 70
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

    demos = [
        {
            "id": "DEMO-01",
            "scenario_id": 29,
            "name_key": "list.demo01",
            "objective": (
                "Full playable demo run defeating 3 enemies, collecting item, "
                "and completing all 4 moves"
            ),
            "manual": True,
            "seed": "0x00C0FFEE",
            "initial_state": "Hero at x=48, 8 HP, 0 score, 3 enemies ahead, item at x=1080",
            "representation": (
                "2-layer parallax level, hero/enemy/item sprites, fixed WINDOW HUD, M-02/M-01+SFX"
            ),
            "control_frames": [30, 200, 425, 1200, 1840],
            "auto_segments": DEMO01_SEGMENTS,
            "covers": [
                "CA-10.1", "CA-10.2", "CA-10.2.1", "CA-10.2.2", "CA-10.3",
                "CA-10.4", "CA-10.5", "CA-10.6", "CA-10.6.1", "CA-10.6.2",
                "CA-10.9", "CA-10.11", "CA-10.12",
            ],
            "vram_delta": False,
        },
        {
            "id": "DEMO-02",
            "scenario_id": 30,
            "name_key": "list.demo02",
            "objective": (
                "Auto-only defeat run taking hits until player_health reaches 0 (DEMO_DEFEAT)"
            ),
            "manual": False,
            "seed": "0x00C0FFEE",
            "initial_state": "Hero advances into enemy 1 and takes damage until HP=0",
            "representation": "Hero hit/death pose, SFX-04, and defeat screen with DEMO_DEFEAT",
            "control_frames": [50, 420],
            "auto_segments": DEMO02_SEGMENTS,
            "covers": ["CA-02.6", "CA-02.7", "CA-10.7", "CA-10.10", "CA-10.11"],
            "vram_delta": False,
        },
    ]

    catalog_path = repo_root / "catalog" / "scenarios.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    new_ids = {d["id"] for d in demos}
    kept = [s for s in catalog["scenarios"] if s["id"] not in new_ids]

    for idx, d in enumerate(demos):
        scn_id = d["id"]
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
                    "segments": d["auto_segments"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        kept.append(
            {
                "id": scn_id,
                "scenario_id": d["scenario_id"],
                "name_key": d["name_key"],
                "objective": d["objective"],
                "manual": d["manual"],
                "seed": d["seed"],
                "initial_state": d["initial_state"],
                "representation": d["representation"],
                "entry_sequence": entry_rel,
                "auto_sequence": auto_rel,
                "control_frames": d["control_frames"],
                "covers": d["covers"],
                "vram_delta": d["vram_delta"],
            }
        )

    catalog["scenarios"] = kept
    catalog_path.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print("OK: wrote DEMO-01 and DEMO-02 catalog and sequences.")


if __name__ == "__main__":
    main()
