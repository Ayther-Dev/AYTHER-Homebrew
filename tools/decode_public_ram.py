"""Decode public_ram.json from Work RAM binary using catalog/memory-map.json (T-0.73)."""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


def unswap_16bit_words(raw_ram: bytes) -> bytes:
    """Convert 16-bit word-swapped libretro Work RAM to canonical 68k big-endian."""
    if len(raw_ram) % 2 != 0:
        raise ValueError("Work RAM size must be even")
    out = bytearray(len(raw_ram))
    out[0::2] = raw_ram[1::2]
    out[1::2] = raw_ram[0::2]
    return bytes(out)


def decode_public_ram(
    raw_ram: bytes,
    memory_map: dict,
    word_swapped: bool = True,
) -> dict[str, object]:
    """Decode all variables in memory_map from a 64 KiB Genesis Work RAM dump."""
    ram = unswap_16bit_words(raw_ram) if word_swapped else raw_ram
    block_start = int(memory_map["block_start"], 16)
    fmt_map = {
        "uint8": ">B",
        "int16": ">h",
        "uint16": ">H",
        "uint32": ">I",
    }

    decoded: dict[str, object] = {}
    for var in memory_map["variables"]:
        addr = int(var["address"], 16)
        offset = addr - block_start
        vtype = var["type"]
        (val,) = struct.unpack_from(fmt_map[vtype], ram, offset)

        enum_values = var.get("enum_values")
        if enum_values:
            rev = {v: k for k, v in enum_values.items()}
            decoded[var["name"]] = {"value": val, "label": rev.get(val, f"UNKNOWN({val})")}
        else:
            decoded[var["name"]] = val

    return decoded


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Decode public_ram.json from Work RAM.")
    parser.add_argument("--ram", type=Path, required=True, help="Path to work_ram.bin")
    parser.add_argument(
        "--map",
        type=Path,
        default=Path("catalog/memory-map.json"),
        help="Path to memory-map.json",
    )
    parser.add_argument("--out", type=Path, help="Output JSON path")
    parser.add_argument("--no-swap", action="store_true", help="RAM is already big-endian")
    args = parser.parse_args(argv)

    memory_map = json.loads(args.map.read_text(encoding="utf-8"))
    decoded = decode_public_ram(
        args.ram.read_bytes(),
        memory_map,
        word_swapped=not args.no_swap,
    )
    text = json.dumps(decoded, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
