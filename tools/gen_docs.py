"""Generate docs/memory-map.md, docs/scenarios.md, docs/resources.md, and docs/provenance.md."""

from __future__ import annotations

import json
from pathlib import Path


def render_memory_map(mem_map: dict) -> str:
    lines = [
        "# Mapa de memoria pública (v" + mem_map["map_version"] + ")",
        "",
        f"- Bloque base: `{mem_map['block_start']}` ({mem_map['block_size']} bytes)",
        f"- Versión de esquema: `{mem_map['schema_version']}`",
        "",
        (
            "| Nombre | Dirección | Tamaño | Tipo | Acceso | Rango | Reposo | "
            "Valores enumerados | Significado |"
        ),
        (
            "| ------ | --------- | ------ | ---- | ------ | ----- | ------ | "
            "------------------ | ----------- |"
        ),
    ]
    for v in mem_map["variables"]:
        rng = f"`{v['range']['min']}..{v['range']['max']}`"
        enums = (
            ", ".join(f"`{k}={val}`" for k, val in v["enum_values"].items())
            if v.get("enum_values")
            else "-"
        )
        lines.append(
            f"| `{v['name']}` | `{v['address']}` | {v['size']} B | `{v['type']}` | "
            f"`{v['access']}` | {rng} | `{v['rest']}` | {enums} | {v['meaning']} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_scenarios(catalog: dict) -> str:
    lines = [
        "# Catálogo de escenarios",
        "",
        f"Total de escenarios: **{len(catalog['scenarios'])}**",
        "",
        "| ID | Num | Objetivo | Modo | Frames de control | Cobertura |",
        "| -- | --- | -------- | ---- | ----------------- | --------- |",
    ]
    for s in catalog["scenarios"]:
        mode = "Manual + Automático" if s.get("manual") else "Solo automático"
        cfs = ", ".join(str(c) for c in s.get("control_frames", []))
        cov = ", ".join(f"`{c}`" for c in s.get("covers", []))
        lines.append(
            f"| `{s['id']}` | {s['scenario_id']} | {s['objective']} | {mode} | `{cfs}` | {cov} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_resources(res_doc: dict) -> str:
    lines = [
        "# Catálogo de recursos",
        "",
        f"Total de recursos: **{len(res_doc['resources'])}**",
        "",
        "| ID | Tipo | Dominio | Tamaño | Usado en | SHA-256 |",
        "| -- | ---- | ------- | ------ | -------- | ------- |",
    ]
    for r in res_doc["resources"]:
        used = ", ".join(f"`{u}`" for u in r.get("used_in", []))
        lines.append(
            f"| `{r['id']}` | `{r['type']}` | `{r['domain']}` | {r['size']} | "
            f"{used} | `{r['content_hash'][:12]}...` |"
        )
    lines.append("")
    return "\n".join(lines)


def render_provenance(prov_dir: Path) -> str:
    lines = [
        "# Registro de procedencia de assets (CC0-1.0)",
        "",
        "| Asset | Autor | Fecha | Licencia | Herramienta | Fuente | Originalidad |",
        "| ----- | ----- | ----- | -------- | ----------- | ------ | ------------ |",
    ]
    for pfile in sorted(prov_dir.glob("*.json")):
        d = json.loads(pfile.read_text(encoding="utf-8"))
        lines.append(
            f"| `{d['asset']}` | {d['author']} | {d['date']} | `{d['license']}` | "
            f"`{d['tool']}` | `{d['source']}` | {d['originality']} |"
        )
    lines.append("")
    return "\n".join(lines)


def generate_docs(repo_root: Path) -> None:
    docs_dir = repo_root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    mem_map = json.loads((repo_root / "catalog" / "memory-map.json").read_text(encoding="utf-8"))
    scenarios = json.loads((repo_root / "catalog" / "scenarios.json").read_text(encoding="utf-8"))
    resources = json.loads((repo_root / "catalog" / "resources.json").read_text(encoding="utf-8"))

    (docs_dir / "memory-map.md").write_text(render_memory_map(mem_map), encoding="utf-8")
    (docs_dir / "scenarios.md").write_text(render_scenarios(scenarios), encoding="utf-8")
    (docs_dir / "resources.md").write_text(render_resources(resources), encoding="utf-8")
    (docs_dir / "provenance.md").write_text(
        render_provenance(repo_root / "assets-src" / "provenance"), encoding="utf-8"
    )


if __name__ == "__main__":
    generate_docs(Path(__file__).resolve().parent.parent)
    print("OK: generated memory-map.md, scenarios.md, resources.md, provenance.md")
