"""Run scenarios on Tessera (tessera_md_run) and produce Markdown diff report (T-0.79)."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from tools.sequence_conv import sequence_to_pad_script


def run_tessera_for_scenario(
    md_run_exe: Path,
    rom_path: Path,
    frames: int,
    pad_script: str,
    work_ram_out: Path,
) -> bool:
    """Execute tessera_md_run and return True if execution completed."""
    work_ram_out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(md_run_exe),
        "--rom",
        str(rom_path),
        "--frames",
        str(frames),
        "--pad-script",
        pad_script,
        "--work-ram-out",
        str(work_ram_out),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return proc.returncode == 0 and work_ram_out.exists()


def format_tessera_report(results: list[dict]) -> str:
    """Format Tessera comparison results into Markdown."""
    lines = [
        "# Tessera Oracle Report",
        "",
        "| Scenario | Frame | Status | Details |",
        "| -------- | ----- | ------ | ------- |",
    ]
    for row in results:
        lines.append(
            f"| {row['id']} | {row['frame']} | {row['status']} | {row['details']} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run scenarios in Tessera and generate report.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--md-run", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--out-report", type=Path, default=Path("tessera-report.md"))
    parser.add_argument("--work-dir", type=Path, default=Path(".oracles/tessera"))
    args = parser.parse_args(argv)

    catalog = json.loads((args.root / "catalog" / "scenarios.json").read_text(encoding="utf-8"))
    results: list[dict] = []
    any_not_executed = False

    for scn in catalog["scenarios"]:
        entry_seq = json.loads((args.root / scn["entry_sequence"]).read_text(encoding="utf-8"))
        auto_seq = json.loads((args.root / scn["auto_sequence"]).read_text(encoding="utf-8"))
        entry_frames = int(entry_seq.get("entry_frames", entry_seq["segments"][-1]["frame"] + 5))
        pad_script = sequence_to_pad_script({
            "schema_version": "1.0.0",
            "segments": list(entry_seq["segments"]) + [
                {"frame": entry_frames + int(s["frame"]), "buttons": s["buttons"]}
                for s in auto_seq["segments"]
            ],
        })

        for cf in scn["control_frames"]:
            ram_out = args.work_dir / scn["id"] / f"ram_{cf}.bin"
            ok = run_tessera_for_scenario(
                args.md_run,
                args.rom,
                entry_frames + cf,
                pad_script,
                ram_out,
            )
            if not ok:
                any_not_executed = True
                results.append({
                    "id": scn["id"],
                    "frame": cf,
                    "status": "not_executed",
                    "details": "tessera_md_run failed to complete",
                })
            else:
                results.append({
                    "id": scn["id"],
                    "frame": cf,
                    "status": "executed",
                    "details": f"work_ram={ram_out.stat().st_size}B",
                })

    args.out_report.parent.mkdir(parents=True, exist_ok=True)
    args.out_report.write_text(format_tessera_report(results), encoding="utf-8")
    return 1 if any_not_executed else 0


if __name__ == "__main__":
    raise SystemExit(main())
