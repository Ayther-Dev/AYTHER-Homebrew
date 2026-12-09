"""Check ROM size budget (<= 1 MiB) and generate rom-usage.md report (T-0.55)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

DEFAULT_MAX_BYTES = 1048576  # 1 MiB (RNF-02)


def measure_rom_categories(symbol_text: str, rom_size: int) -> dict[str, int]:
    """Estimate ROM byte usage by category from nm -n symbol addresses."""
    rom_syms: list[tuple[int, str]] = []
    for line in symbol_text.splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            addr = int(parts[0], 16)
        except ValueError:
            continue
        if 0 <= addr < rom_size:
            rom_syms.append((addr, parts[2]))

    rom_syms.sort(key=lambda item: item[0])

    buckets = {
        "code": 0,
        "graphics": 0,
        "audio": 0,
        "other": 0,
    }

    for idx, (addr, name) in enumerate(rom_syms):
        next_addr = rom_syms[idx + 1][0] if idx + 1 < len(rom_syms) else addr
        span = max(0, next_addr - addr)
        low = name.lower()
        if any(k in low for k in ("echo", "bgm", "sfx", "pcm", "ewf", "esf", "eif")):
            buckets["audio"] += span
        elif any(k in low for k in ("font", "gfx", "tile", "spr", "pal", "img", "title")):
            buckets["graphics"] += span
        elif addr < 0x200 or any(k in low for k in ("core_", "platform_", "main", "vdp", "sys")):
            buckets["code"] += span
        else:
            buckets["other"] += span

    return buckets


def format_usage_report(rom_size: int, max_bytes: int, buckets: dict[str, int]) -> str:
    """Format Markdown ROM usage report."""
    free_bytes = max(0, max_bytes - rom_size)
    pct = (rom_size / max_bytes) * 100.0 if max_bytes > 0 else 100.0
    lines = [
        "# ROM Usage Report",
        "",
        f"- **ROM size:** {rom_size} bytes ({rom_size / 1024:.1f} KiB)",
        f"- **Budget limit:** {max_bytes} bytes ({max_bytes / 1024:.1f} KiB)",
        f"- **Used:** {pct:.2f}%",
        f"- **Free:** {free_bytes} bytes ({free_bytes / 1024:.1f} KiB)",
        "",
        "## Breakdown by category (from ELF symbols)",
        "",
        "| Category | Bytes |",
        "| -------- | ----- |",
        f"| Code & Boot | {buckets['code']} |",
        f"| Graphics & Font | {buckets['graphics']} |",
        f"| Audio (Echo & Assets) | {buckets['audio']} |",
        f"| Other / Padding | {buckets['other']} |",
        "",
    ]
    return "\n".join(lines)


def check_rom_size(
    rom_path: Path,
    symbols_path: Path | None = None,
    report_out: Path | None = None,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> int:
    """Validate ROM size <= max_bytes and optionally write rom-usage.md."""
    rom_size = rom_path.stat().st_size
    symbol_text = symbols_path.read_text(encoding="utf-8") if symbols_path else ""
    buckets = measure_rom_categories(symbol_text, rom_size)

    if report_out is not None:
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text(
            format_usage_report(rom_size, max_bytes, buckets),
            encoding="utf-8",
        )

    if rom_size > max_bytes:
        raise ValueError(f"ROM size {rom_size} exceeds limit {max_bytes} bytes")
    return rom_size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check ROM size and generate usage report.")
    parser.add_argument(
        "--rom",
        type=Path,
        default=Path("platforms/genesis/out/ayther-homebrew.bin"),
        help="Path to ROM binary",
    )
    parser.add_argument(
        "--symbols",
        type=Path,
        default=Path("platforms/genesis/out/symbol.txt"),
        help="Path to nm symbol.txt",
    )
    parser.add_argument(
        "--report-out",
        type=Path,
        default=Path("platforms/genesis/out/rom-usage.md"),
        help="Output path for Markdown usage report",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=DEFAULT_MAX_BYTES,
        help="Maximum allowed ROM size in bytes",
    )
    args = parser.parse_args(argv)

    try:
        size = check_rom_size(
            args.rom,
            symbols_path=args.symbols if args.symbols.exists() else None,
            report_out=args.report_out,
            max_bytes=args.max_bytes,
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: ROM size {size} bytes <= {args.max_bytes} bytes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
