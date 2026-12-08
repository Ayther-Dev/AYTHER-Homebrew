"""Compare ELF/symbol.txt addresses against catalog/memory-map.json (T-0.47)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def parse_nm_symbols(symbol_text: str) -> dict[str, int]:
    """Parse nm -n -l output into {symbol_name: 24bit_address}."""
    symbols: dict[str, int] = {}
    for line in symbol_text.splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            addr = int(parts[0], 16) & 0xFFFFFF
        except ValueError:
            continue
        name = parts[2]
        symbols[name] = addr
    return symbols


def verify_memory_map(symbol_text: str, memory_map: dict) -> list[str]:
    """Return list of error strings; empty list means all symbols match."""
    symbols = parse_nm_symbols(symbol_text)
    block_start = int(memory_map["block_start"], 16)
    block_end = block_start + int(memory_map["block_size"])
    errors: list[str] = []

    for var in memory_map["variables"]:
        name = var["name"]
        expected_addr = int(var["address"], 16)
        size = int(var["size"])

        if name not in symbols:
            errors.append(f"Missing symbol in ELF: {name}")
            continue

        actual_addr = symbols[name]
        if actual_addr != expected_addr:
            errors.append(
                f"{name}: address mismatch (map=0x{expected_addr:06X}, elf=0x{actual_addr:06X})"
            )

        if not (block_start <= actual_addr and actual_addr + size <= block_end):
            errors.append(
                f"{name}: 0x{actual_addr:06X}..0x{actual_addr + size:06X} outside "
                f"0x{block_start:06X}..0x{block_end:06X}"
            )

        if actual_addr % size != 0:
            errors.append(f"{name}: address 0x{actual_addr:06X} is not aligned to {size} bytes")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify ELF symbols against memory-map.json.")
    parser.add_argument(
        "--symbols",
        type=Path,
        default=Path("platforms/genesis/out/symbol.txt"),
        help="Path to nm symbol.txt",
    )
    parser.add_argument(
        "--map",
        type=Path,
        default=Path("catalog/memory-map.json"),
        help="Path to catalog/memory-map.json",
    )
    args = parser.parse_args(argv)

    symbol_text = args.symbols.read_text(encoding="utf-8")
    memory_map = json.loads(args.map.read_text(encoding="utf-8"))
    errors = verify_memory_map(symbol_text, memory_map)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: verified {len(memory_map['variables'])} public RAM variables.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
