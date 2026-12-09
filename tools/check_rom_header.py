"""Verify Sega Mega Drive / Genesis ROM header and checksum (T-0.53)."""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path


def compute_md_checksum(rom_bytes: bytes) -> int:
    """Compute standard 16-bit big-endian sum over bytes 0x200..EOF."""
    if len(rom_bytes) < 0x200:
        raise ValueError("ROM smaller than 512 bytes")
    total = 0
    for offset in range(0x200, len(rom_bytes) - 1, 2):
        (word,) = struct.unpack_from(">H", rom_bytes, offset)
        total = (total + word) & 0xFFFF
    return total


def check_rom_header(
    rom_bytes: bytes,
    expected_name: str = "AYTHER HOMEBREW",
    expected_serial: str = "GM AYHB0010-00",
    expected_regions: str = "JUE",
) -> list[str]:
    """Validate ROM header fields and checksum. Return list of error strings."""
    if len(rom_bytes) < 0x200:
        return ["ROM is smaller than 512 bytes"]

    errors: list[str] = []
    console = rom_bytes[0x100:0x110].decode("ascii", errors="replace").strip()
    domestic = rom_bytes[0x120:0x150].decode("ascii", errors="replace").strip()
    overseas = rom_bytes[0x150:0x180].decode("ascii", errors="replace").strip()
    serial = rom_bytes[0x180:0x18E].decode("ascii", errors="replace").strip()
    (stored_checksum,) = struct.unpack_from(">H", rom_bytes, 0x18E)
    regions = rom_bytes[0x1F0:0x200].decode("ascii", errors="replace").strip()

    if not console.startswith("SEGA"):
        errors.append(f"Invalid console string: {console!r}")
    if domestic != expected_name:
        errors.append(f"Domestic name {domestic!r} != {expected_name!r}")
    if overseas != expected_name:
        errors.append(f"Overseas name {overseas!r} != {expected_name!r}")
    if serial != expected_serial:
        errors.append(f"Serial {serial!r} != {expected_serial!r}")
    if regions != expected_regions:
        errors.append(f"Regions {regions!r} != {expected_regions!r}")

    calc_checksum = compute_md_checksum(rom_bytes)
    if stored_checksum != calc_checksum:
        errors.append(
            f"Checksum mismatch: header=0x{stored_checksum:04X}, actual=0x{calc_checksum:04X}"
        )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Mega Drive ROM header.")
    parser.add_argument(
        "--rom",
        type=Path,
        default=Path("platforms/genesis/out/ayther-homebrew.bin"),
        help="Path to ROM binary",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Write standard 16-bit Mega Drive checksum into header (0x18E)",
    )
    args = parser.parse_args(argv)

    if args.fix:
        data = bytearray(args.rom.read_bytes())
        checksum = compute_md_checksum(bytes(data))
        struct.pack_into(">H", data, 0x18E, checksum)
        args.rom.write_bytes(bytes(data))

    rom_bytes = args.rom.read_bytes()
    errors = check_rom_header(rom_bytes)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: ROM header valid ({args.rom}, {len(rom_bytes)} bytes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
