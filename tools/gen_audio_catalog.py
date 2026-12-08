"""Generate catalog/scenarios.json entries and entry/auto sequences for AUD-01..AUD-09."""

from __future__ import annotations

import json
from pathlib import Path

AUDIO_SCENARIOS = [
    {
        "id": "AUD-01",
        "scenario_id": 12,
        "name_key": "list.aud01",
        "objective": "Play and stop music track M-01 via Echo",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-01 playing on FM1/2/5 + PSG1/3 (no FM6)",
        "representation": "Localized audio status line and M-01 playback",
        "control_frames": [12, 36],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 30, "buttons": ["c"]},
            {"frame": 33, "buttons": []},
        ],
        "covers": ["CA-07.1.1", "CA-07.2", "CA-07.7"],
        "vram_delta": False,
    },
    {
        "id": "AUD-02",
        "scenario_id": 13,
        "name_key": "list.aud02",
        "objective": "Play and stop music track M-02 via Echo",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-02 playing on FM1/3/4 + PSG2 (no FM6)",
        "representation": "Localized audio status line and M-02 playback",
        "control_frames": [12, 36],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 30, "buttons": ["c"]},
            {"frame": 33, "buttons": []},
        ],
        "covers": ["CA-07.1.2", "CA-07.2", "CA-07.7"],
        "vram_delta": False,
    },
    {
        "id": "AUD-03",
        "scenario_id": 14,
        "name_key": "list.aud03",
        "objective": "Switch directly between M-01 and M-02 without glitches",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-01 playing, switches to M-02 at frame 10",
        "representation": "Status line transitions PLAYING: M-01 -> PLAYING: M-02",
        "control_frames": [8, 20],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 10, "buttons": ["b"]},
            {"frame": 13, "buttons": []},
        ],
        "covers": ["CA-07.9", "CA-07.10"],
        "vram_delta": False,
    },
    {
        "id": "AUD-04",
        "scenario_id": 15,
        "name_key": "list.aud04",
        "objective": "Verify mute persists across track switch while BGM advances silently",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-01 playing unmuted, muted at 8, switched to M-02 at 16, unmuted at 24",
        "representation": (
            "Status line transitions PLAYING -> MUTED M-01 -> MUTED M-02 -> PLAYING M-02"
        ),
        "control_frames": [6, 14, 21, 30],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 8, "buttons": ["c"]},
            {"frame": 11, "buttons": []},
            {"frame": 16, "buttons": ["b"]},
            {"frame": 19, "buttons": []},
            {"frame": 24, "buttons": ["c"]},
            {"frame": 27, "buttons": []},
        ],
        "covers": ["CA-07.8", "CA-07.9"],
        "vram_delta": False,
    },
    {
        "id": "AUD-05",
        "scenario_id": 16,
        "name_key": "list.aud05",
        "objective": "Play PSG noise SFX-01 and PSG tone SFX-02",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "BGM stopped; triggers SFX-01 at 0 and SFX-02 at 14",
        "representation": "PSG4 noise and PSG3 tone writes without FM interference",
        "control_frames": [10, 24],
        "auto_segments": [
            {"frame": 0, "buttons": ["a"]},
            {"frame": 3, "buttons": []},
            {"frame": 14, "buttons": ["b"]},
            {"frame": 17, "buttons": []},
        ],
        "covers": ["CA-07.3", "CA-07.4"],
        "vram_delta": False,
    },
    {
        "id": "AUD-06",
        "scenario_id": 17,
        "name_key": "list.aud06",
        "objective": "Play FM5 SFX-03 and SFX-04 with interruption and cut",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "SFX-03 at 0, interrupted by SFX-04 at 12, cut at 20",
        "representation": "FM5 channel lock, replacement, and clean silence on cut",
        "control_frames": [8, 17, 25],
        "auto_segments": [
            {"frame": 0, "buttons": ["a"]},
            {"frame": 3, "buttons": []},
            {"frame": 12, "buttons": ["b"]},
            {"frame": 15, "buttons": []},
            {"frame": 20, "buttons": ["c"]},
            {"frame": 23, "buttons": []},
        ],
        "covers": ["CA-07.5", "CA-07.6.1", "CA-07.6.2", "CA-07.11"],
        "vram_delta": False,
    },
    {
        "id": "AUD-07",
        "scenario_id": 18,
        "name_key": "list.aud07",
        "objective": "Verify M-01 loop counter increments on loop boundary",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-01 playing; loop counter starts at 000 and increments at frame 144",
        "representation": "Numeric 3-digit loop counter (000..999) + audio status line",
        "control_frames": [10, 146],
        "auto_segments": [
            {"frame": 0, "buttons": []},
        ],
        "covers": ["CA-07.12"],
        "vram_delta": False,
    },
    {
        "id": "AUD-08",
        "scenario_id": 19,
        "name_key": "list.aud08",
        "objective": "Play and stop 8-bit PCM sample SFX-05 on FM6/DAC",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "SFX-05 PCM playback triggered at 0 and stopped at 20",
        "representation": "YM2612 DAC enable/data writes for SFX-05",
        "control_frames": [10, 25],
        "auto_segments": [
            {"frame": 0, "buttons": ["a"]},
            {"frame": 3, "buttons": []},
            {"frame": 20, "buttons": ["c"]},
            {"frame": 23, "buttons": []},
        ],
        "covers": ["CA-07.13"],
        "vram_delta": False,
    },
    {
        "id": "AUD-09",
        "scenario_id": 20,
        "name_key": "list.aud09",
        "objective": "Overlap M-01 BGM with PSG, FM5, and PCM SFX concurrently",
        "manual": True,
        "seed": "0x00C0FFEE",
        "initial_state": "M-01 playing while SFX-01 (PSG4), SFX-03 (FM5), SFX-05 (PCM) trigger",
        "representation": "Concurrent FM1-4 music + FM5/PSG4/DAC SFX without channel loss",
        "control_frames": [6, 14, 24, 34],
        "auto_segments": [
            {"frame": 0, "buttons": []},
            {"frame": 8, "buttons": ["a"]},
            {"frame": 11, "buttons": []},
            {"frame": 18, "buttons": ["b"]},
            {"frame": 21, "buttons": []},
            {"frame": 28, "buttons": ["c"]},
            {"frame": 31, "buttons": []},
        ],
        "covers": ["CA-07.14"],
        "vram_delta": False,
    },
]


def build_entry_sequence(index: int, scn_id: str) -> dict:
    """Build deterministic entry sequence from power-on to Audio scenario index in auto mode."""
    segments = [
        {"frame": 0, "buttons": [], "comment": "Boot and title screen"},
        {"frame": 40, "buttons": ["start"], "comment": "Enter main menu"},
        {"frame": 45, "buttons": []},
        {"frame": 55, "buttons": ["down"], "comment": "Move to Video Tests"},
        {"frame": 60, "buttons": []},
        {"frame": 65, "buttons": ["down"], "comment": "Move to Audio Tests"},
        {"frame": 70, "buttons": []},
        {"frame": 75, "buttons": ["a"], "comment": "Open Audio Tests list"},
        {"frame": 80, "buttons": []},
    ]
    frame = 90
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
    new_ids = {s["id"] for s in AUDIO_SCENARIOS}
    kept = [s for s in catalog["scenarios"] if s["id"] not in new_ids]

    for idx, scn in enumerate(AUDIO_SCENARIOS):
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
    print(f"OK: wrote {len(AUDIO_SCENARIOS)} audio scenarios and sequences.")


if __name__ == "__main__":
    main()
