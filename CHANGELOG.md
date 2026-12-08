# Changelog

## [0.1.0] - 2026-12-08

### Added
- Complete Video (`VID-01`..`VID-11`), Audio (`AUD-01`..`AUD-09`), System (`SYS-01`..`SYS-08`), and Playable Demo (`DEMO-01`, `DEMO-02`) suite — **30 scenarios** total.
- Bilingual UI (`EN` / `ES`) and documentation (`README.md`, `README.es.md`, `CONTROLS.md`, `CONTROLES.md`, `docs/`).
- Reproducible double-build CI and release pipeline (`release.yml`) with SHA-256 checksums, Tessera differential report, and blocking requirement coverage.

### Formats & Catalog Versions
- **Public Memory Map:** `1.0.0` (18 variables at `0xFF0000`, 256-byte block)
- **Scenarios Catalog (`catalog/scenarios.json`):** `1.0.0`
- **Resources Catalog (`catalog/resources.json`):** `1.0.0`
- **Sequences (`sequences/{entry,auto}/*.json`):** `1.0.0`
- **Provenance (`assets-src/provenance/*.json`):** `1.0.0` (`CC0-1.0`)
- **Reference Manifests (`references/*/*/manifest.json`):** `1.0.0`
