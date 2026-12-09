# AYTHER Homebrew (`v0.1.0`)

[Versión en español](README.es.md)

**AYTHER Homebrew** is an original, open-source Sega Mega Drive / Genesis test-suite and playable demo ROM designed for deterministic verification across AYTHER Engine, AYTHER Tessera, and reference emulators.

## What is in this ROM?
- **Video Test Suite (`VID-01`..`VID-11`):** Sprite sizes, metasprites, palettes, flips, tiles, planes, parallax scrolling, animations, priority, incremental HUD, and full-screen backdrop.
- **Audio Test Suite (`AUD-01`..`AUD-09`):** Echo Z80 BGM (`M-01`, `M-02`), track switching, mute persistence, PSG/FM5/DAC PCM SFX (`SFX-01`..`SFX-05`), loop counter, and concurrent music + SFX.
- **System Test Suite (`SYS-01`..`SYS-08`):** Real-time input, 18-variable public RAM viewer/editor (`0xFF0000`), entity pool (max 8), 7 `game_state` views, frame/lag counters, PRNG + CRC-32 determinism, save-state probe, and sprite context (`enemy` vs `decor`).
- **Playable Demo (`DEMO-01`, `DEMO-02`):** 1280px 2-layer parallax level, enemy AI, combat, collectible item, fixed `WINDOW` HUD, pause, complete, and defeat flows.

## How to obtain or build the ROM
- **Official Releases:** Download `ayther-homebrew-<tag>.bin` and `SHA256SUMS` exclusively from the [GitHub Releases](https://github.com/Ayther-Dev/AYTHER-Homebrew/releases) of this repository.
- **Reproducible Build (Docker SGDK v2.11):**
  ```bash
  docker run --rm -v "$PWD:/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 make -C platforms/genesis
  ```
  Two consecutive builds from the same commit produce byte-identical `platforms/genesis/out/ayther-homebrew.bin` outputs.

## BYOR Policy Exception
AYTHER follows a strict **Bring Your Own ROM (BYOR)** policy and never redistributes third-party copyrighted ROMs. **AYTHER Homebrew is the sole approved exception to BYOR**, because it is an original ROM authored and owned by AYTHER with 100% CC0-1.0 original assets and an open-source license, created specifically so users and CI pipelines can test and demonstrate AYTHER out of the box.

## Documentation
- [Controls (EN)](CONTROLS.md) / [Controles (ES)](CONTROLES.md)
- [Public Memory Map](docs/memory-map.md)
- [Scenarios Catalog](docs/scenarios.md)
- [Architecture (ES)](docs/architecture.md)
- [Resources & Provenance](docs/resources.md) / [Provenance](docs/provenance.md)
- [Changelog](CHANGELOG.md)
