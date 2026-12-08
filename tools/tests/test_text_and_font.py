"""Tests for font glyphs and text table generator (T-0.56..T-0.58)."""

from __future__ import annotations

from pathlib import Path

import pytest
from tools.gen_font import CHAR_TO_INDEX, FONT_GLYPHS
from tools.gen_text import TextValidationError, build_text_sources, parse_tsv

REPO_ROOT = Path(__file__).resolve().parents[2]
EN_TSV = REPO_ROOT / "platforms" / "genesis" / "text" / "en.tsv"
ES_TSV = REPO_ROOT / "platforms" / "genesis" / "text" / "es.tsv"


def test_font_contains_ascii_and_spanish_glyphs() -> None:
    """T-0.56: 95 printable ASCII chars and Spanish CA-04.6 glyphs exist."""
    for code in range(0x20, 0x7F):
        ch = chr(code)
        assert ch in FONT_GLYPHS
        assert ch in CHAR_TO_INDEX

    for ch in "áéíóúüñ¿¡ÁÉÍÓÚÜÑ":
        assert ch in FONT_GLYPHS
        assert ch in CHAR_TO_INDEX


def test_tsv_tables_have_matching_keys() -> None:
    """T-0.57: en.tsv and es.tsv have identical keys."""
    en_keys = {k for k, _ in parse_tsv(EN_TSV)}
    es_keys = {k for k, _ in parse_tsv(ES_TSV)}
    assert en_keys == es_keys
    assert "menu.play" in en_keys
    assert "pal.warning" in en_keys
    assert "auto.done" in en_keys


def test_gen_text_deterministic_and_rejects_invalid(tmp_path: Path) -> None:
    """T-0.58: fail on >40 cols or missing glyph; identical output on two runs."""
    h1, s1 = build_text_sources(EN_TSV, ES_TSV)
    h2, s2 = build_text_sources(EN_TSV, ES_TSV)
    assert h1 == h2
    assert s1 == s2

    # 41-column failure
    bad_41 = tmp_path / "en_41.tsv"
    bad_41.write_text("k.long\t" + ("A" * 41) + "\n", encoding="utf-8")
    good_es = tmp_path / "es_ok.tsv"
    good_es.write_text("k.long\tOK\n", encoding="utf-8")
    with pytest.raises(TextValidationError, match="40 columns"):
        build_text_sources(bad_41, good_es)

    # Missing glyph failure
    bad_glyph = tmp_path / "en_glyph.tsv"
    bad_glyph.write_text("k.sym\tPrice: 5€\n", encoding="utf-8")
    good_es.write_text("k.sym\tPrecio\n", encoding="utf-8")
    with pytest.raises(TextValidationError, match="missing from font"):
        build_text_sources(bad_glyph, good_es)
