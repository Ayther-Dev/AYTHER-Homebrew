"""Oracle execution, reference recording, comparison, determinism, and PR evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

from tools.decode_public_ram import decode_public_ram
from tools.sequence_conv import pad_script_to_sequence, sequence_to_pad_script


def sha256_bytes(data: bytes) -> str:
    """Return lowercase hex SHA-256 of bytes."""
    return hashlib.sha256(data).hexdigest().lower()


def raw_frame_to_png(raw_bytes: bytes, out_png: Path) -> None:
    """Convert diffbench raw XRGB8888 frame (12B header + pitch) to 320x224 RGB PNG."""
    w, h, pitch = struct.unpack_from("<III", raw_bytes, 0)
    rgb = bytearray(w * h * 3)
    for y in range(h):
        row_off = 12 + y * pitch
        for x in range(w):
            px_off = row_off + x * 4
            b, g, r = raw_bytes[px_off], raw_bytes[px_off + 1], raw_bytes[px_off + 2]
            dst = (y * w + x) * 3
            rgb[dst] = r
            rgb[dst + 1] = g
            rgb[dst + 2] = b
    img = Image.frombytes("RGB", (w, h), bytes(rgb))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")


def decode_audio_writes(raw_bytes: bytes) -> list[dict]:
    """Decode AUDIO_WRITES region (8-byte records) into JSON-serializable list."""
    entries: list[dict] = []
    for off in range(0, len(raw_bytes) - 7, 8):
        cycle, addr, data, chip = struct.unpack_from("<IHBB", raw_bytes, off)
        if (cycle, addr, data, chip) != (0, 0, 0, 0):
            entries.append({"cycle": cycle, "addr": addr, "data": data, "chip": chip})
    return entries


def build_combined_pad_script(entry_seq: dict, auto_seq: dict, entry_frames: int) -> str:
    """Combine entry sequence + auto sequence into one --pad-script string."""
    combined = list(entry_seq["segments"])
    for seg in auto_seq["segments"]:
        combined.append({"frame": entry_frames + int(seg["frame"]), "buttons": seg["buttons"]})
    return sequence_to_pad_script({"schema_version": "1.0.0", "segments": combined})


def build_manifest(
    scenario_id: str,
    control_frame: int,
    capture_dir: Path,
    oracle_lock: dict,
) -> dict:
    """Build manifest.json dict with SHA-256 of all captured files and oracle version."""
    files: dict[str, str] = {}
    for item in sorted(capture_dir.iterdir()):
        if item.is_file() and item.name != "manifest.json":
            files[item.name] = sha256_bytes(item.read_bytes())

    gpgx = oracle_lock["gpgx"]
    return {
        "schema_version": "1.0.0",
        "scenario_id": scenario_id,
        "frame": control_frame,
        "oracle": {
            "name": "genesis_plus_gx",
            "tag": gpgx["tag"],
            "commit": gpgx["commit"],
        },
        "files": files,
    }


def _run_diffbench(
    diffbench_exe: Path,
    libretro_dll: Path,
    rom_path: Path,
    frames: int,
    pad_script: str,
    extra_args: list[str],
) -> None:
    cmd = [
        str(diffbench_exe),
        "--libretro",
        str(libretro_dll),
        "--rom",
        str(rom_path),
        "--frames",
        str(frames),
        "--pad-script",
        pad_script,
        *extra_args,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    # Note: diffbench --dump-regions may exit 1 if any optional region has size 0,
    # so callers verify the actual output files exist.
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"diffbench failed ({proc.returncode}): {proc.stderr}")


def capture_scenario_frame(
    repo_root: Path,
    diffbench_exe: Path,
    libretro_dll: Path,
    rom_path: Path,
    scenario: dict,
    control_frame: int,
    out_dir: Path,
    prev_control_frame: int = 0,
) -> Path:
    """Run scenario in oracle up to control_frame and write all 4.3 artifacts."""
    out_dir.mkdir(parents=True, exist_ok=True)
    entry_seq = json.loads((repo_root / scenario["entry_sequence"]).read_text(encoding="utf-8"))
    auto_seq = json.loads((repo_root / scenario["auto_sequence"]).read_text(encoding="utf-8"))
    entry_frames = int(entry_seq["segments"][-1]["frame"]) + 1
    total_frames = entry_frames + control_frame

    pad_script = build_combined_pad_script(
        {"segments": entry_seq["segments"]},
        auto_seq,
        entry_frames,
    )
    # Validate round-trip compatibility
    _ = pad_script_to_sequence(pad_script)

    tmp_dir = out_dir / ".tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    raw_frame = tmp_dir / "frame.raw"
    work_ram = tmp_dir / "work_ram.bin"
    vram_bin = out_dir / "vram.bin"
    cram_bin = out_dir / "cram.bin"
    vsram_bin = out_dir / "vsram.bin"
    sat_bin = out_dir / "sat.bin"
    audio_bin = tmp_dir / "audio.bin"

    _run_diffbench(
        diffbench_exe,
        libretro_dll,
        rom_path,
        total_frames,
        pad_script,
        [
            "--dump-regions",
            "--frame-out",
            str(raw_frame),
            "--work-ram-out",
            str(work_ram),
            "--region-out",
            f"1:{vram_bin}",
        ],
    )
    scn_id = str(scenario.get("id", ""))
    is_audio_scenario = scn_id.startswith("AUD-") or scn_id == "SYS-07"
    region_ids = (2, 4, 13) if is_audio_scenario else (2, 4, 13, 11)
    region_targets = {2: cram_bin, 4: vsram_bin, 13: sat_bin, 11: audio_bin}
    for rid in region_ids:
        target = region_targets[rid]
        _run_diffbench(
            diffbench_exe,
            libretro_dll,
            rom_path,
            total_frames,
            pad_script,
            ["--dump-regions", "--region-out", f"{rid}:{target}"],
        )

    raw_frame_to_png(raw_frame.read_bytes(), out_dir / "frame.png")

    memory_map = json.loads((repo_root / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    pub_ram = decode_public_ram(work_ram.read_bytes(), memory_map, word_swapped=True)
    (out_dir / "public_ram.json").write_text(
        json.dumps(pub_ram, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    if is_audio_scenario:
        audio_writes: list[dict] = []
        start_f = max(1, prev_control_frame + 1)
        for f in range(start_f, control_frame + 1):
            _run_diffbench(
                diffbench_exe,
                libretro_dll,
                rom_path,
                entry_frames + f,
                pad_script,
                ["--dump-regions", "--region-out", f"11:{audio_bin}"],
            )
            for entry in decode_audio_writes(audio_bin.read_bytes()):
                entry["frame"] = f
                audio_writes.append(entry)
    else:
        audio_writes = decode_audio_writes(audio_bin.read_bytes())
    (out_dir / "audio.json").write_text(
        json.dumps(audio_writes, indent=2) + "\n",
        encoding="utf-8",
    )

    if scenario.get("vram_delta"):
        stats_file = tmp_dir / "stats.txt"
        stats_file.unlink(missing_ok=True)
        _run_diffbench(
            diffbench_exe,
            libretro_dll,
            rom_path,
            total_frames,
            pad_script,
            ["--stats-script", f"{total_frames - 1}:d", "--stats-out", str(stats_file)],
        )
        (out_dir / "vram_delta.json").write_text(
            json.dumps({"raw": stats_file.read_text(encoding="utf-8").strip()}, indent=2) + "\n",
            encoding="utf-8",
        )

    shutil.rmtree(tmp_dir, ignore_errors=True)

    oracle_lock = json.loads((repo_root / "oracles.lock.json").read_text(encoding="utf-8"))
    manifest = build_manifest(scenario["id"], control_frame, out_dir, oracle_lock)
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return out_dir


def compare_against_reference(
    captured_dir: Path | None,
    ref_dir: Path,
) -> tuple[str, list[str]]:
    """Compare captured_dir against ref_dir. Returns (status, details)."""
    if captured_dir is None or not (captured_dir / "manifest.json").exists():
        return "not_executed", ["Capture did not complete"]

    pub_ram_path = captured_dir / "public_ram.json"
    if pub_ram_path.exists():
        pub_ram = json.loads(pub_ram_path.read_text(encoding="utf-8"))
        if int(pub_ram.get("lag_frames", 0)) > 0:
            return "diff", [f"lag_frames={pub_ram['lag_frames']} > 0"]

    ref_manifest_path = ref_dir / "manifest.json"
    if not ref_manifest_path.exists():
        return "missing_reference", [f"Missing reference manifest: {ref_manifest_path}"]

    cap_manifest = json.loads((captured_dir / "manifest.json").read_text(encoding="utf-8"))
    ref_manifest = json.loads(ref_manifest_path.read_text(encoding="utf-8"))

    diffs: list[str] = []
    all_keys = sorted(set(cap_manifest["files"]) | set(ref_manifest["files"]))
    for fname in all_keys:
        if cap_manifest["files"].get(fname) != ref_manifest["files"].get(fname):
            diffs.append(fname)

    if diffs:
        return "diff", diffs
    return "identical", []


def check_determinism(manifest_a: dict, manifest_b: dict) -> bool:
    """Return True if two runs produced identical manifests."""
    return manifest_a == manifest_b


def generate_pr_evidence(ref_dir: Path, new_dir: Path, out_dir: Path) -> Path:
    """Generate before/after images and Markdown diff summary (T-0.77)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if (ref_dir / "frame.png").exists():
        shutil.copy2(ref_dir / "frame.png", out_dir / "before.png")
    if (new_dir / "frame.png").exists():
        shutil.copy2(new_dir / "frame.png", out_dir / "after.png")

    lines = ["# Reference Evidence Diff", ""]
    for name in ("vram.bin", "cram.bin", "vsram.bin", "sat.bin"):
        ref_b = (ref_dir / name).read_bytes() if (ref_dir / name).exists() else b""
        new_b = (new_dir / name).read_bytes() if (new_dir / name).exists() else b""
        if ref_b != new_b:
            changed = sum(1 for a, b in zip(ref_b, new_b, strict=False) if a != b)
            lines.append(f"- `{name}`: modified ({changed} bytes differ)")

    for jname in ("public_ram.json", "audio.json"):
        ref_t = (ref_dir / jname).read_text(encoding="utf-8") if (ref_dir / jname).exists() else ""
        new_t = (new_dir / jname).read_text(encoding="utf-8") if (new_dir / jname).exists() else ""
        if ref_t != new_t:
            lines.append(f"- `{jname}`: modified")

    diff_md = out_dir / "diff.md"
    diff_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return diff_md


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run oracle capture/compare/record.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--diffbench", type=Path, required=True)
    parser.add_argument("--libretro", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--out", type=Path, default=Path(".oracles/run"))
    args = parser.parse_args(argv)

    catalog = json.loads((args.root / "catalog" / "scenarios.json").read_text(encoding="utf-8"))
    scn = next((s for s in catalog["scenarios"] if s["id"] == args.scenario), None)
    if scn is None:
        print(f"ERROR: Scenario {args.scenario} not found", file=sys.stderr)
        return 1

    prev_cf = 0
    for cf in scn["control_frames"]:
        target_dir = (
            args.root / "references" / scn["id"] / str(cf)
            if args.record
            else args.out / scn["id"] / str(cf)
        )
        capture_scenario_frame(
            args.root,
            args.diffbench,
            args.libretro,
            args.rom,
            scn,
            cf,
            target_dir,
            prev_control_frame=prev_cf,
        )
        prev_cf = cf
        if not args.record:
            status, details = compare_against_reference(
                target_dir,
                args.root / "references" / scn["id"] / str(cf),
            )
            print(f"{scn['id']}/{cf}: {status} {details}")
            if status != "identical":
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
