"""Tests for tools/fetch_oracles.py (T-0.17)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from tools.fetch_oracles import fetch_oracles


def test_fetch_oracles_verifies_hash_and_fails_on_tamper(tmp_path: Path) -> None:
    """T-0.17: fetch_oracles passes on matching hash and fails when hash is altered."""
    payload = b"dummy-oracle-binary"
    good_hash = hashlib.sha256(payload).hexdigest()

    lock_path = tmp_path / "oracles.lock.json"
    lock_data = {
        "schema_version": "1.0.0",
        "gpgx": {
            "tag": "ayther-abi-1.10-r4",
            "commit": "7109a7c2",
            "artifact": "gpgx.dll",
            "url": "https://example.invalid/gpgx.dll",
            "sha256": good_hash,
        },
        "tessera": {
            "version": "v0.2.0-rc.12",
            "artifacts": [],
        },
    }
    lock_path.write_text(json.dumps(lock_data), encoding="utf-8")

    def fake_download(_url: str, dest: Path) -> None:
        dest.write_bytes(payload)

    dest_dir = tmp_path / "out"
    paths = fetch_oracles(lock_path, dest_dir, downloader=fake_download)
    assert paths == [dest_dir / "gpgx.dll"]

    # Alter hash and verify failure
    lock_data["gpgx"]["sha256"] = "0" * 64
    lock_path.write_text(json.dumps(lock_data), encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        fetch_oracles(lock_path, dest_dir, downloader=fake_download)
