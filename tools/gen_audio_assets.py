"""Deterministic generator for AYTHER Homebrew audio assets, provenance, and catalog."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

from esf_compile import compile_esf

AUTHOR = "David Lazarte"
DATE = "2026-12-08"
TOOL_NAME = "tools/gen_audio_assets.py"

PCM_SAMPLE_RATE = 10250
PCM_MAX_BYTES = 65536
PCM_MAX_SECONDS = 2.0


def build_eif_fm0() -> bytes:
    """29-byte YM2612 EIF patch: bright electric-piano / lead (Algorithm 4)."""
    # Byte 0: (FB=3 << 3) | ALG=4 = 0x1C
    # Ops: 1, 3, 2, 4 in Echo/YM2612 EIF order
    return bytes(
        [
            0x1C,  # FB/ALG
            0x71, 0x01, 0x32, 0x01,  # DT/MUL
            0x20, 0x0A, 0x1E, 0x08,  # TL (carriers op2/op4 loud)
            0x1F, 0x1F, 0x1F, 0x1F,  # RS/AR
            0x08, 0x06, 0x08, 0x05,  # AM/D1R
            0x02, 0x02, 0x03, 0x02,  # D2R
            0x2F, 0x1F, 0x2F, 0x1F,  # D1L/RR
            0x00, 0x00, 0x00, 0x00,  # SSG-EG
        ]
    )


def build_eif_fm1() -> bytes:
    """29-byte YM2612 EIF patch: warm synth-brass / bass (Algorithm 2)."""
    # Byte 0: (FB=5 << 3) | ALG=2 = 0x2A
    return bytes(
        [
            0x2A,  # FB/ALG
            0x31, 0x11, 0x21, 0x01,  # DT/MUL
            0x24, 0x1C, 0x1A, 0x06,  # TL
            0x1C, 0x1E, 0x1D, 0x1F,  # RS/AR
            0x06, 0x07, 0x05, 0x04,  # AM/D1R
            0x01, 0x02, 0x02, 0x01,  # D2R
            0x1A, 0x2A, 0x1A, 0x1E,  # D1L/RR
            0x00, 0x00, 0x00, 0x00,  # SSG-EG
        ]
    )


def build_eef_psg0() -> bytes:
    """PSG tone volume envelope (attenuation 0..F, 0xFE loop, 0xFF end)."""
    return bytes([0x00, 0x01, 0x02, 0x03, 0x05, 0x07, 0xFE, 0x09, 0x0C, 0xFF])


def build_eef_psg1() -> bytes:
    """PSG percussive/noise volume envelope."""
    return bytes([0x00, 0x02, 0x04, 0x07, 0x0B, 0x0F, 0xFF])


def build_ewf_pcm0() -> bytes:
    """Original synthesized 8-bit unsigned mono PCM @ 10250 Hz (<= 2 s, <= 64 KiB)."""
    num_samples = 4096  # ~0.400 s @ 10250 Hz
    out = bytearray()
    for i in range(num_samples):
        t = i / PCM_SAMPLE_RATE
        env = math.exp(-t * 8.5)
        freq = 220.0 + 440.0 * math.exp(-t * 14.0)
        val = 0.65 * math.sin(2.0 * math.pi * freq * t) + 0.35 * math.sin(
            4.0 * math.pi * freq * t
        )
        sample = int(round(128.0 + 110.0 * env * val))
        # Clamp to 0x00..0xFE because 0xFF is the EWF end-of-stream marker
        sample = max(0, min(0xFE, sample))
        out.append(sample)
    out.append(0xFF)
    return bytes(out)


def score_m01() -> dict:
    """M-01: Menu/Title BGM (2 sections + loop point, no FM6)."""
    return {
        "schema_version": "1.0.0",
        "id": "mus.m01",
        "events": [
            {"type": "instrument", "channel": "fm1", "index": 0},
            {"type": "instrument", "channel": "fm2", "index": 0},
            {"type": "instrument", "channel": "fm5", "index": 1},
            {"type": "instrument", "channel": "psg1", "index": 2},
            {"type": "instrument", "channel": "psg3", "index": 2},
            {"type": "volume", "channel": "fm1", "value": 8},
            {"type": "volume", "channel": "fm2", "value": 12},
            {"type": "volume", "channel": "fm5", "value": 10},
            {"type": "volume", "channel": "psg1", "value": 2},
            {"type": "volume", "channel": "psg3", "value": 2},
            # Section 1: Intro (48 ticks)
            {"type": "note_on", "channel": "fm1", "note": "C4"},
            {"type": "note_on", "channel": "psg1", "note": "C5"},
            {"type": "delay", "ticks": 12},
            {"type": "note_on", "channel": "fm1", "note": "E4"},
            {"type": "delay", "ticks": 12},
            {"type": "note_on", "channel": "fm1", "note": "G4"},
            {"type": "note_on", "channel": "psg1", "note": "G5"},
            {"type": "delay", "ticks": 12},
            {"type": "note_on", "channel": "fm1", "note": "B4"},
            {"type": "delay", "ticks": 12},
            {"type": "note_off", "channel": "psg1"},
            # Section 2: Main loop (96 ticks)
            {"type": "loop_start"},
            {"type": "note_on", "channel": "fm1", "note": "C4"},
            {"type": "note_on", "channel": "fm2", "note": "E3"},
            {"type": "note_on", "channel": "fm5", "note": "C3"},
            {"type": "note_on", "channel": "psg3", "note": "C5"},
            {"type": "delay", "ticks": 24},
            {"type": "note_on", "channel": "fm1", "note": "G4"},
            {"type": "note_on", "channel": "fm2", "note": "B3"},
            {"type": "note_on", "channel": "fm5", "note": "G2"},
            {"type": "note_on", "channel": "psg3", "note": "G4"},
            {"type": "delay", "ticks": 24},
            {"type": "note_on", "channel": "fm1", "note": "A4"},
            {"type": "note_on", "channel": "fm2", "note": "C4"},
            {"type": "note_on", "channel": "fm5", "note": "A2"},
            {"type": "note_on", "channel": "psg3", "note": "E5"},
            {"type": "delay", "ticks": 24},
            {"type": "note_on", "channel": "fm1", "note": "F4"},
            {"type": "note_on", "channel": "fm2", "note": "A3"},
            {"type": "note_on", "channel": "fm5", "note": "F2"},
            {"type": "note_on", "channel": "psg3", "note": "C5"},
            {"type": "delay", "ticks": 24},
            {"type": "loop_end"},
        ],
    }


def score_m02() -> dict:
    """M-02: Gameplay BGM (2 sections + loop point, distinct timbre/tempo, no FM6)."""
    return {
        "schema_version": "1.0.0",
        "id": "mus.m02",
        "events": [
            {"type": "instrument", "channel": "fm1", "index": 1},
            {"type": "instrument", "channel": "fm3", "index": 0},
            {"type": "instrument", "channel": "fm4", "index": 1},
            {"type": "instrument", "channel": "psg2", "index": 2},
            {"type": "volume", "channel": "fm1", "value": 8},
            {"type": "volume", "channel": "fm3", "value": 12},
            {"type": "volume", "channel": "fm4", "value": 10},
            {"type": "volume", "channel": "psg2", "value": 2},
            # Section 1: Intro (36 ticks)
            {"type": "note_on", "channel": "fm1", "note": "D4"},
            {"type": "note_on", "channel": "psg2", "note": "D5"},
            {"type": "delay", "ticks": 12},
            {"type": "note_on", "channel": "fm1", "note": "F4"},
            {"type": "delay", "ticks": 12},
            {"type": "note_on", "channel": "fm1", "note": "A4"},
            {"type": "note_on", "channel": "psg2", "note": "A4"},
            {"type": "delay", "ticks": 12},
            # Section 2: Main loop (72 ticks)
            {"type": "loop_start"},
            {"type": "note_on", "channel": "fm1", "note": "D4"},
            {"type": "note_on", "channel": "fm3", "note": "A3"},
            {"type": "note_on", "channel": "fm4", "note": "D3"},
            {"type": "note_on", "channel": "psg2", "note": "D5"},
            {"type": "delay", "ticks": 18},
            {"type": "note_on", "channel": "fm1", "note": "A4"},
            {"type": "note_on", "channel": "fm3", "note": "C4"},
            {"type": "note_on", "channel": "fm4", "note": "F3"},
            {"type": "note_on", "channel": "psg2", "note": "F5"},
            {"type": "delay", "ticks": 18},
            {"type": "note_on", "channel": "fm1", "note": "G4"},
            {"type": "note_on", "channel": "fm3", "note": "Bb3"},
            {"type": "note_on", "channel": "fm4", "note": "G3"},
            {"type": "note_on", "channel": "psg2", "note": "E5"},
            {"type": "delay", "ticks": 18},
            {"type": "note_on", "channel": "fm1", "note": "F4"},
            {"type": "note_on", "channel": "fm3", "note": "A3"},
            {"type": "note_on", "channel": "fm4", "note": "A3"},
            {"type": "note_on", "channel": "psg2", "note": "D5"},
            {"type": "delay", "ticks": 18},
            {"type": "loop_end"},
        ],
    }


def score_sfx01() -> dict:
    """SFX-01: PSG noise hit (locks psg4)."""
    return {
        "schema_version": "1.0.0",
        "id": "sfx.01",
        "events": [
            {"type": "lock", "channel": "psg4"},
            {"type": "instrument", "channel": "psg4", "index": 3},
            {"type": "volume", "channel": "psg4", "value": 0},
            {"type": "note_on", "channel": "psg4", "raw": 0x04},
            {"type": "delay", "ticks": 16},
            {"type": "note_off", "channel": "psg4"},
            {"type": "stop"},
        ],
    }


def score_sfx02() -> dict:
    """SFX-02: PSG tone pickup (locks psg3)."""
    return {
        "schema_version": "1.0.0",
        "id": "sfx.02",
        "events": [
            {"type": "lock", "channel": "psg3"},
            {"type": "instrument", "channel": "psg3", "index": 2},
            {"type": "volume", "channel": "psg3", "value": 0},
            {"type": "note_on", "channel": "psg3", "note": "E5"},
            {"type": "delay", "ticks": 8},
            {"type": "note_on", "channel": "psg3", "note": "A5"},
            {"type": "delay", "ticks": 12},
            {"type": "note_off", "channel": "psg3"},
            {"type": "stop"},
        ],
    }


def score_sfx03() -> dict:
    """SFX-03: FM5 chime A (same channel & 24-tick duration as SFX-04)."""
    return {
        "schema_version": "1.0.0",
        "id": "sfx.03",
        "events": [
            {"type": "lock", "channel": "fm5"},
            {"type": "instrument", "channel": "fm5", "index": 0},
            {"type": "volume", "channel": "fm5", "value": 8},
            {"type": "note_on", "channel": "fm5", "note": "C5"},
            {"type": "delay", "ticks": 24},
            {"type": "note_off", "channel": "fm5"},
            {"type": "stop"},
        ],
    }


def score_sfx04() -> dict:
    """SFX-04: FM5 chime B (same channel & 24-tick duration as SFX-03)."""
    return {
        "schema_version": "1.0.0",
        "id": "sfx.04",
        "events": [
            {"type": "lock", "channel": "fm5"},
            {"type": "instrument", "channel": "fm5", "index": 1},
            {"type": "volume", "channel": "fm5", "value": 8},
            {"type": "note_on", "channel": "fm5", "note": "G4"},
            {"type": "delay", "ticks": 24},
            {"type": "note_off", "channel": "fm5"},
            {"type": "stop"},
        ],
    }


def score_sfx05() -> dict:
    """SFX-05: PCM sample playback on FM6/DAC (locks pcm)."""
    return {
        "schema_version": "1.0.0",
        "id": "sfx.05",
        "events": [
            {"type": "lock", "channel": "pcm"},
            {"type": "note_on", "channel": "pcm", "instrument": 4},
            {"type": "delay", "ticks": 24},
            {"type": "note_off", "channel": "pcm"},
            {"type": "stop"},
        ],
    }


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_provenance(
    prov_dir: Path,
    asset_id: str,
    source_rel: str,
    originality: str,
) -> None:
    prov_path = prov_dir / f"{asset_id}.json"
    record = {
        "schema_version": "1.0.0",
        "asset": asset_id,
        "author": AUTHOR,
        "date": DATE,
        "tool": TOOL_NAME,
        "license": "CC0-1.0",
        "source": source_rel,
        "originality": originality,
    }
    prov_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def generate_all(repo_root: Path) -> None:
    audio_src = repo_root / "assets-src" / "audio"
    inst_src = audio_src / "instruments"
    res_dir = repo_root / "platforms" / "genesis" / "res"
    prov_dir = repo_root / "assets-src" / "provenance"

    audio_src.mkdir(parents=True, exist_ok=True)
    inst_src.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)
    prov_dir.mkdir(parents=True, exist_ok=True)

    instruments = [
        (
            "inst.fm0", "inst_fm0.eif", build_eif_fm0(), "sample", "music",
            ["AUD-01", "AUD-06", "AUD-09"],
            "Original 29-byte YM2612 EIF lead instrument generated mathematically under CC0 1.0.",
        ),
        (
            "inst.fm1", "inst_fm1.eif", build_eif_fm1(), "sample", "music",
            ["AUD-02", "AUD-06"],
            "Original 29-byte YM2612 EIF bass/brass instrument generated mathematically "
            "under CC0 1.0.",
        ),
        (
            "inst.psg0", "inst_psg0.eef", build_eef_psg0(), "sample", "sfx",
            ["AUD-01", "AUD-05"],
            "Original PSG tone envelope (EEF) generated deterministically under CC0 1.0.",
        ),
        (
            "inst.psg1", "inst_psg1.eef", build_eef_psg1(), "sample", "sfx",
            ["AUD-05"],
            "Original PSG noise envelope (EEF) generated deterministically under CC0 1.0.",
        ),
        (
            "inst.pcm0", "inst_pcm0.ewf", build_ewf_pcm0(), "sample", "sfx",
            ["AUD-08"],
            "Original synthesized 8-bit unsigned mono PCM sample (10250 Hz, 4096 samples) "
            "under CC0 1.0.",
        ),
    ]

    catalog_entries: list[dict] = []

    for asset_id, fname, data, rtype, domain, used_in, orig in instruments:
        (inst_src / fname).write_bytes(data)
        (res_dir / fname).write_bytes(data)
        write_provenance(prov_dir, asset_id, f"assets-src/audio/instruments/{fname}", orig)
        catalog_entries.append(
            {
                "id": asset_id,
                "type": rtype,
                "domain": domain,
                "size": f"{len(data)} bytes",
                "used_in": used_in,
                "content_hash": sha256_hex(data),
            }
        )

    scores = [
        (
            "mus.m01", "m01", score_m01(), "music", "music",
            ["AUD-01", "AUD-03", "AUD-04", "AUD-07", "AUD-09"],
            "Original 2-section looping Echo ESF music track M-01 (no FM6) under CC0 1.0.",
        ),
        ("mus.m02", "m02", score_m02(), "music", "music", ["AUD-02", "AUD-03", "AUD-04"],
         "Original 2-section looping Echo ESF music track M-02 (no FM6) under CC0 1.0."),
        ("sfx.01", "sfx01", score_sfx01(), "sfx", "sfx", ["AUD-05"],
         "Original Echo ESF PSG noise SFX-01 under CC0 1.0."),
        ("sfx.02", "sfx02", score_sfx02(), "sfx", "sfx", ["AUD-05"],
         "Original Echo ESF PSG tone SFX-02 under CC0 1.0."),
        ("sfx.03", "sfx03", score_sfx03(), "sfx", "sfx", ["AUD-06"],
         "Original Echo ESF FM5 SFX-03 under CC0 1.0."),
        ("sfx.04", "sfx04", score_sfx04(), "sfx", "sfx", ["AUD-06"],
         "Original Echo ESF FM5 SFX-04 under CC0 1.0."),
        ("sfx.05", "sfx05", score_sfx05(), "sfx", "sfx", ["AUD-08"],
         "Original Echo ESF PCM SFX-05 under CC0 1.0."),
    ]

    for asset_id, stem, score_obj, rtype, domain, used_in, orig in scores:
        json_path = audio_src / f"{stem}.json"
        json_path.write_text(json.dumps(score_obj, indent=2) + "\n", encoding="utf-8")
        esf_bytes = compile_esf(score_obj)
        esf_name = f"{stem}.esf"
        (res_dir / esf_name).write_bytes(esf_bytes)
        write_provenance(prov_dir, asset_id, f"assets-src/audio/{esf_name}", orig)
        catalog_entries.append(
            {
                "id": asset_id,
                "type": rtype,
                "domain": domain,
                "size": f"{len(esf_bytes)} bytes",
                "used_in": used_in,
                "content_hash": sha256_hex(esf_bytes),
            }
        )

    # Update catalog/resources.json idempotently
    res_json_path = repo_root / "catalog" / "resources.json"
    res_doc = json.loads(res_json_path.read_text(encoding="utf-8"))
    new_ids = {e["id"] for e in catalog_entries}
    kept = [r for r in res_doc.get("resources", []) if r["id"] not in new_ids]
    res_doc["resources"] = kept + catalog_entries
    res_json_path.write_text(json.dumps(res_doc, indent=2) + "\n", encoding="utf-8")

    # Update platforms/genesis/res/resources.res idempotently
    res_res_path = res_dir / "resources.res"
    existing_lines = res_res_path.read_text(encoding="utf-8").splitlines()
    bin_lines = [
        'BIN inst_fm0_eif "inst_fm0.eif" 2 2 0 NONE',
        'BIN inst_fm1_eif "inst_fm1.eif" 2 2 0 NONE',
        'BIN inst_psg0_eef "inst_psg0.eef" 2 2 0 NONE',
        'BIN inst_psg1_eef "inst_psg1.eef" 2 2 0 NONE',
        'BIN inst_pcm0_ewf "inst_pcm0.ewf" 2 2 0 NONE',
        'BIN m01_esf "m01.esf" 2 2 0 NONE',
        'BIN m02_esf "m02.esf" 2 2 0 NONE',
        'BIN sfx01_esf "sfx01.esf" 2 2 0 NONE',
        'BIN sfx02_esf "sfx02.esf" 2 2 0 NONE',
        'BIN sfx03_esf "sfx03.esf" 2 2 0 NONE',
        'BIN sfx04_esf "sfx04.esf" 2 2 0 NONE',
        'BIN sfx05_esf "sfx05.esf" 2 2 0 NONE',
    ]
    existing_set = set(existing_lines)
    for line in bin_lines:
        if line not in existing_set:
            existing_lines.append(line)
    res_res_path.write_text("\n".join(existing_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent.parent)
