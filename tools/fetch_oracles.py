"""Download and verify pinned oracle binaries from oracles.lock.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from collections.abc import Callable
from pathlib import Path


def sha256_file(path: Path) -> str:
    """Compute lowercase hexadecimal SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest().lower()


def verify_sha256(path: Path, expected_sha256: str) -> None:
    """Raise ValueError if path's SHA-256 does not match expected_sha256."""
    actual = sha256_file(path)
    expected = expected_sha256.lower()
    if actual != expected:
        raise ValueError(
            f"SHA-256 mismatch for {path.name}: expected {expected}, got {actual}"
        )


def download_file(url: str, dest: Path) -> None:
    """Download a file from url to dest."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url) as response, dest.open("wb") as out_file:
        while True:
            chunk = response.read(65536)
            if not chunk:
                break
            out_file.write(chunk)


def iter_lock_entries(lock_data: dict) -> list[tuple[str, str, str]]:
    """Return list of (artifact_filename, url, sha256) for published artifacts."""
    entries: list[tuple[str, str, str]] = []
    gpgx = lock_data.get("gpgx", {})
    if gpgx.get("url"):
        entries.append((gpgx["artifact"], gpgx["url"], gpgx["sha256"]))

    tessera = lock_data.get("tessera", {})
    for item in tessera.get("artifacts", []):
        if item.get("published", True) and item.get("url"):
            entries.append((item["artifact"], item["url"], item["sha256"]))

    return entries


def fetch_oracles(
    lock_path: Path,
    dest_dir: Path,
    downloader: Callable[[str, Path], None] = download_file,
) -> list[Path]:
    """Download and verify all published oracle artifacts defined in lock_path."""
    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    dest_dir.mkdir(parents=True, exist_ok=True)
    verified_paths: list[Path] = []

    for artifact, url, expected_hash in iter_lock_entries(lock_data):
        target = dest_dir / artifact
        if not target.exists():
            downloader(url, target)
        verify_sha256(target, expected_hash)
        verified_paths.append(target)

    return verified_paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch and verify oracle binaries.")
    parser.add_argument(
        "--lock",
        type=Path,
        default=Path("oracles.lock.json"),
        help="Path to oracles.lock.json",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=Path(".oracles"),
        help="Destination directory for downloaded artifacts",
    )
    args = parser.parse_args(argv)

    try:
        paths = fetch_oracles(args.lock, args.dest)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for p in paths:
        print(f"OK: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
