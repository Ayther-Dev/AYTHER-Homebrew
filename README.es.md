# AYTHER Homebrew (`v0.1.0`)

[English version](README.md)

**AYTHER Homebrew** es una ROM original y de código abierto para Sega Mega Drive / Genesis con una suite de pruebas deterministas y una escena jugable, diseñada para validar AYTHER Engine, AYTHER Tessera y emuladores de referencia.

## ¿Qué incluye esta ROM?
- **Video Test Suite (`VID-01`..`VID-11`):** Tamaños de sprite, metasprites, paletas, inversiones, tiles, planos, scroll parallax, animaciones, prioridad, HUD incremental y fondo de pantalla completa.
- **Audio Test Suite (`AUD-01`..`AUD-09`):** Música Echo Z80 (`M-01`, `M-02`), cambio de pista, persistencia de silencio, efectos PSG/FM5/DAC PCM (`SFX-01`..`SFX-05`), contador de bucles y superposición música + SFX.
- **System Test Suite (`SYS-01`..`SYS-08`):** Entrada en tiempo real, visor/editor de las 18 variables de RAM pública (`0xFF0000`), pool de entidades (máx. 8), los 7 valores de `game_state`, contadores de frames, determinismo PRNG + CRC-32, prueba de save-state y contexto de sprite (`enemy` vs `decor`).
- **Playable Demo (`DEMO-01`, `DEMO-02`):** Nivel de 1280 px con dos planos parallax, IA enemiga, combate, objeto coleccionable, HUD fijo en `WINDOW`, pausa, fin y derrota.

## Cómo obtener o compilar la ROM
- **Releases oficiales:** Descarga `ayther-homebrew-<tag>.bin` y `SHA256SUMS` únicamente desde las [Releases de GitHub](https://github.com/Ayther-Dev/AYTHER-Homebrew/releases) de este repositorio.
- **Compilación reproducible (Docker SGDK v2.11):**
  ```bash
  docker run --rm -v "$PWD:/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 make -C platforms/genesis
  ```
  Dos compilaciones consecutivas sobre el mismo commit producen exactamente el mismo `platforms/genesis/out/ayther-homebrew.bin` byte a byte.

## Excepción a la política BYOR
AYTHER sigue una política estricta **Bring Your Own ROM (BYOR)** y nunca redistribuye ROMs comerciales con derechos de autor. **AYTHER Homebrew es la única excepción aprobada a BYOR**, ya que es una ROM propia creada por AYTHER con assets 100 % originales bajo licencia CC0-1.0 y código abierto, pensada para que cualquier usuario o pipeline de CI pueda probar y demostrar AYTHER de forma inmediata.

## Documentación
- [Controles (ES)](CONTROLES.md) / [Controls (EN)](CONTROLS.md)
- [Mapa de memoria pública](docs/memory-map.md)
- [Catálogo de escenarios](docs/scenarios.md)
- [Arquitectura](docs/architecture.md)
- [Recursos](docs/resources.md) y [Procedencia](docs/provenance.md)
- [Registro de cambios](CHANGELOG.md)
