"""Verify that every asset in res/ and catalog/resources.json has valid CC0 provenance (T-0.80)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def check_provenance(repo_root: Path) -> list[str]:
    """Return list of provenance errors; empty list means all assets are covered."""
    errors: list[str] = []
    prov_dir = repo_root / "assets-src" / "provenance"
    resources_path = repo_root / "catalog" / "resources.json"
    res_dir = repo_root / "platforms" / "genesis" / "res"

    prov_by_asset: dict[str, dict] = {}
    if prov_dir.exists():
        for pfile in sorted(prov_dir.glob("*.json")):
            data = json.loads(pfile.read_text(encoding="utf-8"))
            asset_id = data.get("asset")
            if not asset_id:
                errors.append(f"{pfile.name}: missing 'asset' field")
                continue
            if data.get("license") != "CC0-1.0":
                errors.append(f"{pfile.name}: license must be CC0-1.0, got {data.get('license')!r}")
            if not data.get("originality"):
                errors.append(f"{pfile.name}: missing originality declaration")
            prov_by_asset[asset_id] = data

    # Base font is built-in (font.base) and must always have provenance
    if "font.base" not in prov_by_asset:
        errors.append("Missing provenance record for 'font.base'")

    if resources_path.exists():
        res_data = json.loads(resources_path.read_text(encoding="utf-8"))
        for res in res_data.get("resources", []):
            rid = res["id"]
            if rid not in prov_by_asset:
                errors.append(f"Resource {rid!r} in catalog/resources.json has no provenance file")

    if res_dir.exists():
        known_sources = {
            Path(p.get("source", "")).name
            for p in prov_by_asset.values()
        }
        for asset_file in sorted(res_dir.iterdir()):
            if (
                asset_file.name.startswith(".")
                or asset_file.suffix in (".res", ".rs", ".h", ".d")
                or asset_file.name.endswith("_opt.png")
            ):
                continue
            if asset_file.name not in known_sources:
                errors.append(f"Asset file res/{asset_file.name} has no matching provenance source")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check asset provenance and CC0-1.0 licensing.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root")
    args = parser.parse_args(argv)

    errors = check_provenance(args.root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: all assets have valid CC0-1.0 provenance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
