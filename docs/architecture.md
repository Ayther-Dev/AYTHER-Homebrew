# Arquitectura de AYTHER Homebrew

## 1. Capas (sección 2.1 del plan)

El firmware sigue una arquitectura estrictamente estratificada sin dependencias inversas:

- **`core/` (`platforms/genesis/src/core/`):** Lógica pura en C11 sin dependencias de SGDK ni de registros VDP/Z80. Incluye máquina de estados (`scenario_sm`), entrada (`input`), contadores (`counters`), PRNG (`prng`), CRC-32 (`crc32`), pool de entidades (`entities`), estado de audio (`audio_state`), sanitización de RAM pública (`public_vars`) y reglas de la escena jugable (`demo_rules`). Se compila y prueba de forma nativa en host mediante CMake + Unity (`tests/host/`).
- **`platform/` (`platforms/genesis/src/platform/`):** Adaptadores finos sobre SGDK y el driver Z80 Echo (`platform`, `ui_text`, `audio_service`, `echo_driver`, `font_data`).
- **`public_ram/` (`platforms/genesis/src/public_ram/`):** Bloque fijo de 256 bytes en `0xFF0000` (`.public_ram.*` en `link/md.ld`) con las 18 variables públicas documentadas en [`docs/memory-map.md`](memory-map.md).
- **`app/` (`platforms/genesis/src/app/`):** Navegación de título, menú principal, selector de escenarios, pantalla About, selector de idioma (`EN`/`ES`), HUD incremental (`hud.c`) y tabla de textos (`text_table.c`).
- **`scenarios/` (`platforms/genesis/src/scenarios/`):** Registro de los 30 escenarios organizados por sección (`video/`, `audio/`, `system/`, `demo/`), cada uno con sus hooks `open`, `step`, `draw`, `close` y su secuencia automática.

## 2. Bucle de frame

Cada iteración de `main()` ejecuta:

1. Lectura de entrada del mando 1 (`platform_read_pad1`) o reproducción de la secuencia automática (`platform_auto_seq_mask`).
2. Evaluación de comandos comunes (`Start+A` salir, `Start+C` reiniciar, `Start` pausa en modo manual de `DEMO-*`).
3. Ejecución de `step()` y `draw()` del escenario activo (si no está en pausa).
4. Sanitización de variables públicas (`public_ram_sanitize_rw()`) y actualización de `game_state` / `scenario_id`.
5. Compromiso de peticiones de audio del frame (`audio_service_commit_frame()`, donde gana la última petición del frame).
6. Sincronización de VBlank (`SYS_doVBlankProcess()`), incremento de `frame_counter` en `+1` y conteo de `lag_frames` si se perdió un VBlank.

## 3. RAM pública (`0xFF0000`)

El enlazador fija las 18 variables públicas en direcciones absolutas dentro de los primeros 256 bytes de Work RAM (`0xFF0000`..`0xFF00FF`). Las herramientas externas y los oráculos (`Genesis Plus GX` y `AYTHER Tessera`) leen este bloque para verificar determinismo, cobertura y paridad de estado.
