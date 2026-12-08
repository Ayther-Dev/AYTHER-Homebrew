"""Generate deterministic Genesis text tables from en.tsv / es.tsv (T-0.58)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tools.gen_font import CHAR_TO_INDEX

MAX_COLUMNS = 40
END_MARKER = 0xFF


class TextValidationError(Exception):
    """Raised when TSV text tables fail key, width, or glyph checks."""


def parse_tsv(path: Path) -> list[tuple[str, str]]:
    """Parse a 2-column TSV file into an ordered list of (key, text) pairs."""
    entries: list[tuple[str, str]] = []
    seen: set[str] = set()
    for lineno, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw_line.strip():
            continue
        parts = raw_line.split("\t")
        if len(parts) != 2:
            raise TextValidationError(f"{path}:{lineno}: expected 2 tab-separated columns")
        key, text = parts[0].strip(), parts[1]
        if key in seen:
            raise TextValidationError(f"{path}:{lineno}: duplicate key {key!r}")
        seen.add(key)
        entries.append((key, text))
    return entries


def encode_text(text: str, key: str, lang: str) -> list[int]:
    """Validate width <= 40 and encode UTF-8 text into font glyph indices."""
    if len(text) > MAX_COLUMNS:
        raise TextValidationError(
            f"[{lang}] {key!r}: length {len(text)} exceeds {MAX_COLUMNS} columns"
        )
    indices: list[int] = []
    for ch in text:
        if ch not in CHAR_TO_INDEX:
            raise TextValidationError(
                f"[{lang}] {key!r}: character {ch!r} is missing from font"
            )
        indices.append(CHAR_TO_INDEX[ch])
    indices.append(END_MARKER)
    return indices


def build_text_sources(
    en_path: Path,
    es_path: Path,
) -> tuple[str, str]:
    """Validate en.tsv / es.tsv and return deterministic (header_text, source_text)."""
    en_entries = parse_tsv(en_path)
    es_entries = parse_tsv(es_path)

    en_map = dict(en_entries)
    es_map = dict(es_entries)

    if set(en_map.keys()) != set(es_map.keys()):
        missing_es = sorted(set(en_map.keys()) - set(es_map.keys()))
        missing_en = sorted(set(es_map.keys()) - set(en_map.keys()))
        raise TextValidationError(
            f"Key mismatch between en.tsv and es.tsv: "
            f"missing_in_es={missing_es}, missing_in_en={missing_en}"
        )

    ordered_keys = [k for k, _ in en_entries]

    enum_lines = []
    en_arrays = []
    es_arrays = []
    en_ptrs = []
    es_ptrs = []

    for idx, key in enumerate(ordered_keys):
        enum_id = "TXT_" + key.upper().replace(".", "_")
        enum_lines.append(f"    {enum_id} = {idx},")

        en_bytes = encode_text(en_map[key], key, "en")
        es_bytes = encode_text(es_map[key], key, "es")

        en_hex = ", ".join(f"0x{b:02X}u" for b in en_bytes)
        es_hex = ", ".join(f"0x{b:02X}u" for b in es_bytes)

        en_arrays.append(f"static const u8 txt_en_{idx}[] = {{ {en_hex} }};")
        es_arrays.append(f"static const u8 txt_es_{idx}[] = {{ {es_hex} }};")
        en_ptrs.append(f"    txt_en_{idx},")
        es_ptrs.append(f"    txt_es_{idx},")

    header = "\n".join([
        "#ifndef AYTHER_TEXT_TABLE_H",
        "#define AYTHER_TEXT_TABLE_H",
        "",
        "#include <types.h>",
        "",
        "#define TEXT_END_MARKER 0xFFu",
        "",
        "typedef enum {",
        *enum_lines,
        f"    TXT_COUNT = {len(ordered_keys)}",
        "} TextId;",
        "",
        "const u8 *text_get(TextId id, u8 lang);",
        "",
        "#endif",
        "",
    ])

    source = "\n".join([
        '#include "text_table.h"',
        "",
        *en_arrays,
        "",
        *es_arrays,
        "",
        "static const u8 *const txt_table_en[TXT_COUNT] = {",
        *en_ptrs,
        "};",
        "",
        "static const u8 *const txt_table_es[TXT_COUNT] = {",
        *es_ptrs,
        "};",
        "",
        "const u8 *text_get(TextId id, u8 lang)",
        "{",
        "    if ((u16)id >= (u16)TXT_COUNT)",
        "    {",
        "        return txt_en_0;",
        "    }",
        "    return (lang != 0u) ? txt_table_es[id] : txt_table_en[id];",
        "}",
        "",
    ])

    return header, source


def generate_text_files(en_path: Path, es_path: Path, out_dir: Path) -> None:
    """Write text_table.h and text_table.c to out_dir."""
    header, source = build_text_sources(en_path, es_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "text_table.h").write_text(header, encoding="utf-8")
    (out_dir / "text_table.c").write_text(source, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate ROM text tables from TSV.")
    parser.add_argument(
        "--en",
        type=Path,
        default=Path("platforms/genesis/text/en.tsv"),
        help="Path to en.tsv",
    )
    parser.add_argument(
        "--es",
        type=Path,
        default=Path("platforms/genesis/text/es.tsv"),
        help="Path to es.tsv",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("platforms/genesis/src/app"),
        help="Output directory for text_table.h/.c",
    )
    args = parser.parse_args(argv)

    try:
        generate_text_files(args.en, args.es, args.out_dir)
    except (OSError, TextValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("OK: generated text_table.h/.c")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
