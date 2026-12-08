# Plan 011 — AYTHER Homebrew: ROM de referencia v0.1.0

**Estado:** borrador para aprobación
**Fecha:** 2026-11-30
**Spec:** [spec.md](spec.md) · **Constitución:** `docs/constitution.md`
**Repositorio:** `Ayther-Dev/AYTHER-Homebrew` (vacío: README, LICENSE MIT y 2 commits)

Este plan define **cómo** se implementa la spec 011: stack, arquitectura, configuraciones, formatos con ejemplos y estrategia de pruebas. No contiene código. Los ejemplos describen datos y configuraciones en tablas.

## 0. Resumen

| Aspecto | Decisión |
| ------- | -------- |
| Kit de desarrollo | SGDK **v2.11** (2025-04-02), fijado por etiqueta y commit |
| Lenguaje de la ROM | C11 (68000) con SGDK; sin ensamblador propio salvo que una medición lo justifique (principio 4) |
| Driver de audio | **Echo** (`sikthehedgehog/Echo`, Zlib), fijado por commit, en lugar de XGM2 (S-1, D-27). Corre todo en el Z80 y bloquea canales FM/PSG para los efectos |
| Entorno de compilación | Imagen de contenedor propia, construida desde el Dockerfile de SGDK v2.11 y fijada por digest |
| Núcleo de reglas | C11 portable, sin dependencias de SGDK, compilado para la ROM y para el anfitrión (RNF-11) |
| Pruebas de anfitrión | CMake + CTest, con el marco de pruebas Unity (MIT) fijado |
| Oráculo normativo | Fork instrumentado de Genesis Plus GX, etiqueta `ayther-abi-1.10-r4` (`7109a7c2`) |
| Oráculo secundario | Tessera, en su última versión publicada y fijada |
| Ejecución de los oráculos | `tessera_diffbench` (Genesis Plus GX vía libretro) y `tessera_md_run` (Tessera), consumidos como artefactos publicados |
| Herramientas del repositorio | Python 3.12 (validadores, comparación, generación de tablas), dependencias fijadas con hashes |
| Formato y análisis | clang-format 18.1.8, cppcheck fijado, avisos del compilador como error; ruff y pytest para Python |
| Formatos de datos | JSON con JSON Schema versionado (catálogos, secuencias, referencias, procedencia, mapa) |
| CI/CD | GitHub Actions en Linux, con el contenedor fijado; release al etiquetar `v*` |
| Assets | Pixel art indexado de 16 colores y música en formato ESF de Echo, compuesta con la cadena que fije S-1b. Todo CC0 y con procedencia |

## 1. Contexto técnico y restricciones

- **Spec aprobada como fuente.** `specs/` es local y no está versionada. En T-001 se copia la spec aprobada a `docs/spec.md` del repositorio, porque la comprobación de cobertura (CA-12.7) lee de ahí los identificadores CA-* y CL-*.
- **Un proyecto por spec.** Todo el trabajo ocurre en AYTHER-Homebrew. Tessera y el fork de Genesis Plus GX solo se **consumen** como artefactos publicados y fijados. No se modifica ningún otro repositorio. Si hiciera falta una capacidad nueva en ellos, se abriría una spec en su repositorio.
- **Independencia (RNF-07).** La ROM no sabe nada de AYTHER. El oráculo instrumentado observa la ROM desde fuera.
- **Idioma (principio 9).** Código, identificadores y comentarios en inglés. Documentación interna en español. Documentación pública en inglés con versión en español.

## 2. Arquitectura

### 2.1 Capas

| Capa | Responsabilidad | Depende de | Pruebas |
| ---- | --------------- | ---------- | ------- |
| **Core** (reglas) | Lógica pura: combinaciones de botones y pausa, ciclo de vida de los escenarios, daño y derrota, finalización y `moves_done`, entidades, ajuste de valores fuera de rango, PRNG, contadores | Nada (C11 estándar) | Unitarias en el anfitrión |
| **Platform** (adaptadores) | Entrada del mando, VDP, sprites, planos, DMA, audio con Echo, detección PAL, interrupción vertical | SGDK | Escenarios en los oráculos |
| **App** | Título, menús, listas, About, Language, despacho de escenarios, localización | Core y Platform | Escenarios en los oráculos |
| **Scenarios** | VID-*, AUD-*, SYS-* y DEMO-*. Cada uno expone las mismas operaciones: abrir, avanzar un frame, dibujar y cerrar | Core, Platform y recursos | Escenarios en los oráculos |
| **Public RAM** | Bloque fijo con las variables de RF-09 | Core (escritura) | Comprobación de símbolos y validación del mapa |

La capa Core recibe el estado del mando como dato y devuelve decisiones, sin efectos de vídeo ni de audio. Así se cumplen el principio 2 y RNF-11: las reglas se prueban en el anfitrión sin presentación.

### 2.2 Bucle de frame

| Paso | Qué ocurre | Requisito |
| ---- | ---------- | --------- |
| 1 | La interrupción vertical incrementa `frame_counter` y un contador interno de interrupciones | CA-08.5.1 |
| 2 | Se lee el mando 1 (en automático se sustituye por la entrada de la secuencia del escenario) | CA-05.3, CL-04 |
| 3 | Core interpreta las combinaciones (Start + A, Start + C, pausa al soltar) y la regla de pulsación nueva | CA-03.2 a CA-03.8, CA-10.1.1 |
| 4 | Se avanza el escenario activo y, si no hay pausa, `game_frames` | CA-08.5.2 |
| 5 | Core evalúa daño, derrota y finalización, en ese orden | CA-10.6.3 |
| 6 | Se reescriben las variables públicas de solo lectura y se ajustan las de lectura y escritura | CA-09.6, CA-09.7 |
| 7 | Se envían las peticiones de audio y se encola la DMA de vídeo | RF-07 |
| 8 | Se espera a la interrupción vertical. Si pasó más de una interrupción desde el último frame lógico, se incrementa `lag_frames` | D-25, RNF-03 |

### 2.3 Bloque de RAM pública

- Bloque de **256 bytes** en `0xFF0000`–`0xFF00FF`, en una sección propia que define un script de enlazado derivado del de SGDK v2.11. Así las direcciones no dependen del orden de compilación (D-11).
- Las variables se colocan en el orden de la tabla de CA-09.1, alineadas a su tamaño. Los huecos quedan reservados para variables futuras (CA-09.4.2).
- El mapa publicado se **genera** desde los símbolos del ELF y se **compara** con el anexo `catalog/memory-map.json`. Si no coinciden, la verificación falla (CA-09.3 y CA-09.4.3).

### 2.4 Estructura del repositorio

```
AYTHER-Homebrew/
├── platforms/genesis/
│   ├── src/
│   │   ├── core/          reglas puras (sin SGDK)
│   │   ├── platform/      adaptadores sobre SGDK
│   │   ├── app/           título, menús, About, idioma
│   │   ├── scenarios/
│   │   │   ├── video/     VID-01 … VID-11
│   │   │   ├── audio/     AUD-01 … AUD-09
│   │   │   ├── system/    SYS-01 … SYS-08
│   │   │   └── demo/      DEMO-01, DEMO-02
│   │   └── public_ram/    bloque de variables públicas
│   ├── res/               recursos para rescomp (sprites, tiles, planos, paletas, música, sfx, fuente)
│   ├── text/              tablas de textos en.tsv y es.tsv
│   ├── link/              script de enlazado derivado de SGDK
│   └── Makefile
├── tests/host/            pruebas unitarias de core (CMake + CTest + Unity)
├── catalog/               anexos: scenarios.json, memory-map.json, resources.json
├── schemas/               JSON Schema versionados de todos los formatos
├── sequences/             secuencias de entradas por escenario
├── references/            resultados de referencia aprobados + CHANGES.md
├── assets-src/            fuentes editables (pixel art, música y efectos) + provenance/
├── tools/                 validadores, comparador, generador de textos y de informes (Python)
├── docker/                Dockerfile de la imagen de compilación
├── docs/                  spec.md, plan.md, arquitectura, compilación, controles, escenarios (ES)
├── docs-public/           README, controles y notas de release (EN + ES)
├── .github/workflows/     ci.yml, release.yml
├── oracles.lock.json      versiones y hashes de los oráculos
├── LICENSE, LICENSE-ASSETS.md, CHANGELOG.md
```

## 3. Configuraciones

### 3.1 Toolchain fijado (principio 6, CA-13.1)

| Herramienta | Versión | Fijada en | Uso |
| ----------- | ------- | --------- | --- |
| SGDK | v2.11 (etiqueta y commit registrados) | `docker/` (argumento de compilación) | Biblioteca, rescomp y script de enlazado base. El driver Z80 de SGDK no se carga |
| Echo | Commit fijado, en `third_party/echo/` con su licencia Zlib | `third_party/echo/VERSION` | Driver de audio (música, efectos FM/PSG con bloqueo de canal y PCM) |
| GCC m68k-elf | El que incluye la imagen de SGDK v2.11 | Digest de la imagen | Compilación de la ROM |
| Java (OpenJDK) | El que incluye la imagen | Digest de la imagen | rescomp |
| Imagen de compilación | `ghcr.io/ayther-dev/homebrew-sgdk@sha256:…` | `.github/workflows/*.yml` y `docs/build.md` | Compilación local y en CI |
| CMake | 3.31.x | Imagen | Pruebas de anfitrión |
| GCC del anfitrión | El de la imagen | Imagen | Pruebas de core |
| Unity (pruebas en C) | Etiqueta fijada | Submódulo o archivo con hash | Pruebas unitarias |
| clang-format | 18.1.8 | Imagen | Formato (misma versión que Engine CI) |
| cppcheck | Versión fijada | Imagen | Análisis estático |
| Python | 3.12.x | Imagen | Herramientas |
| Dependencias de Python | jsonschema, Pillow, pytest, ruff | `tools/requirements.txt` con hashes | Validación, imágenes, pruebas |
| Cadena de composición para ESF | Herramienta y conversor que fije S-1b (candidato: tracker XM + `xm2esf`) | `assets-src/README` | Composición de música y efectos en el formato de Echo |
| Editor de pixel art | LibreSprite o Aseprite (se registra por asset) | Registro de procedencia | Gráficos |

### 3.2 Configuración de compilación de la ROM

| Parámetro | Valor | Requisito |
| --------- | ----- | --------- |
| Modo de vídeo | H40, 320 × 224, NTSC | RNF-01 |
| Regiones de la cabecera | `JUE` | CA-01.4 |
| Nombre en la cabecera | `AYTHER HOMEBREW` (doméstico y extranjero) | CA-01.4 |
| Versión en la cabecera | Campo de serie con `GM AYHB0010-00` para v0.1.0 | CA-01.4 |
| Identificador de compilación | 8 primeros caracteres del hash del commit, inyectados como definición | D-20 |
| Fecha y hora | Prohibidas. La cabecera usa una fecha fija derivada de la versión | CA-13.2 |
| Rutas | Compilación desde una ruta fija dentro del contenedor y, además, rutas mapeadas a esa ruta | CA-13.2 |
| Optimización | `-O2`, avisos como error (`-Wall -Wextra -Werror`) | RNF-14 |
| Mando | Puerto 1 forzado a soporte de 3 botones; puerto 2 sin leer | CL-03, CL-05 |
| TMSS | Gestión estándar de SGDK | CA-01.9 |
| Tamaño máximo | 1 MiB, comprobado tras enlazar | RNF-02 |

### 3.3 Configuración de recursos (rescomp, CA-06.12)

| Tipo de recurso | Optimización | Motivo |
| --------------- | ------------ | ------ |
| Sprites de VID-01, VID-03, VID-04 y VID-09 | Sin optimización; tabla de sprites escrita directamente, sin el motor de sprites | La entrada de la tabla y los patrones deben ser exactamente los declarados |
| Metasprite del personaje y del enemigo (VID-02, SYS-03, SYS-08, demo) | Motor de sprites de SGDK, sin deduplicación por inversión | Inversión horizontal correcta de las piezas (CA-06.2.2) |
| Tiles de VID-05 | Deduplicación solo de duplicados exactos | CA-06.5.2: el tile repetido existe una vez |
| Planos de fondo y título | Deduplicación de duplicados exactos, sin inversión | Representación estable y declarada |
| HUD y fuente | Tiles fijos en posiciones fijas de VRAM | CA-06.10.2 |
| Música | ESF de Echo, incluida como binario, sin usar el canal FM6 | CA-07.12 |
| Efectos FM/PSG | ESF de Echo, con eventos de bloqueo del canal que usan | CA-07.6 |
| Muestra PCM | Formato de muestra de Echo (EWF), 8 bits, mono, a la frecuencia de Echo (~10 kHz, se mide en S-1b), ≤ 2 s | CA-07.5.2 |

La representación esperada de cada escenario (qué tiles, qué entradas de la tabla de sprites, qué paletas) se escribe en `catalog/scenarios.json` y se comprueba contra la VRAM y la tabla de sprites del oráculo.

### 3.4 Asignación de canales de audio

| Canal | Música (M-01, M-02) | Efectos |
| ----- | ------------------- | ------- |
| FM1–FM4 | Sí | No |
| FM5 | Sí | SFX-03 y SFX-04 (lo toma y lo devuelve; CA-07.6) |
| FM6 / DAC | No (CA-07.12) | SFX-05 (PCM) |
| PSG1–PSG2 | Sí | No |
| PSG3 (tono) | Sí | SFX-02 (lo toma y lo devuelve) |
| PSG ruido | No | SFX-01 |

Con Echo, cada efecto bloquea al empezar el canal que usa y lo libera al terminar. Mientras está bloqueado, la música no suena en él. El spike **S-1b** confirma en qué momento vuelve la música al canal (sección 6).

### 3.5 Configuración de CI (GitHub Actions)

Todos los jobs corren en `ubuntu-24.04` dentro de la imagen fijada. Siguiendo la política de coste de CI, se agrupan las comprobaciones en pocos jobs y no se repite el trabajo en `main` cuando ya pasó en el PR, salvo el oráculo, que exige CA-12.3.

| Job | Disparador | Pasos | ¿Bloquea? |
| --- | ---------- | ----- | --------- |
| `check` | PR y push a `main` | Formato (clang-format, ruff), cppcheck, pruebas de anfitrión (CTest), pruebas de herramientas (pytest), validación de esquemas, procedencia de assets, textos (40 columnas y glifos), cobertura CA-12.7 | Sí |
| `build` | PR y push a `main` | Compila la ROM **dos veces** en directorios distintos y compara el SHA-256 (CA-13.2). Comprueba el tamaño, la cabecera y el bloque de RAM pública contra el mapa, y publica el informe de uso de ROM | Sí |
| `oracle-gpgx` | PR y push a `main` | Ejecuta todos los escenarios en Genesis Plus GX r4, compara con `references/`, comprueba `lag_frames` = 0 y distingue «no ejecutado» de «diferencia» | Sí |
| `oracle-tessera` | PR y push a `main` | Ejecuta todos los escenarios en Tessera y genera el informe de diferencias | Solo si no se completa |
| `references-evidence` | PR que toca `references/` | Exige una entrada en `references/CHANGES.md` por cada referencia cambiada y genera la evidencia (antes y después, diferencias, audio) como artefacto | Sí |

**Protección de la rama `main`:**

- Los cinco jobs son obligatorios.
- Hace falta una aprobación, y GitHub no permite aprobar un PR propio (D-15).
- CODEOWNERS sobre `references/`, `catalog/` y `assets-src/provenance/`.

**`release.yml`** se lanza con una etiqueta `v*`. Repite todos los jobs y, si pasan, publica la release con los entregables de CA-13.3.

### 3.6 `oracles.lock.json`

| Campo | Ejemplo |
| ----- | ------- |
| `gpgx.tag` | `ayther-abi-1.10-r4` |
| `gpgx.commit` | `7109a7c2…` |
| `gpgx.artifact` | Nombre del core libretro para Linux publicado por el fork |
| `gpgx.sha256` | Hash del binario |
| `tessera.version` | Última versión publicada en el momento de T-004 |
| `tessera.artifacts` | `tessera_diffbench`, `tessera_md_run` y sus hashes |
| `schema_version` | `1.0.0` |

Cambiar este archivo es un cambio de referencias (CA-12.6). El job `references-evidence` lo trata así.

## 4. Formatos de datos con ejemplos

Todos llevan un campo `schema_version` y su esquema en `schemas/` (RNF-08 y RNF-09). Un cambio de formato incluye un script de migración y una prueba de esa migración (RNF-10).

### 4.1 Catálogo de escenarios (`catalog/scenarios.json`)

Ejemplo de una entrada, VID-04:

| Campo | Valor de ejemplo |
| ----- | ---------------- |
| `id` | `VID-04` |
| `scenario_id` | `14` |
| `name_key` | `scn.vid04.name` (clave de localización) |
| `objective` | Mismo sprite sin inversión, inversión H, V y H+V |
| `manual` | `true` |
| `seed` | `0x00C0FFEE` |
| `initial_state` | Cuatro sprites 2×2 en x = 64, 128, 192 y 256, todos en y = 96; paleta 0 |
| `representation` | Tiles 0x0100–0x0103 una sola vez; 4 entradas de la tabla de sprites con el mismo patrón base y flags H/V = 00, 10, 01, 11 |
| `entry_sequence` | `sequences/entry/VID-04.json` (desde el encendido hasta el escenario abierto en automático) |
| `auto_sequence` | `sequences/auto/VID-04.json` |
| `control_frames` | `[1, 120]` (valores de `game_frames`) |
| `covers` | `CA-06.4.1`, `CA-06.4.2`, `CA-06.12`, `CA-05.7` |
| `vram_delta` | `false` (solo `true` en VID-10) |

### 4.2 Secuencia de entradas (`sequences/…`)

Lista de tramos «desde el frame N, mantener la máscara M», con la máscara en el orden arriba, abajo, izquierda, derecha, A, B, C y Start. Se convierte sin pérdida al formato `--pad-script` de `tessera_diffbench`.

| Tramo | Frame inicial | Máscara | Significado |
| ----- | ------------- | ------- | ----------- |
| 1 | 0 | ninguna | Arranque y título |
| 2 | 150 | Start | Ir al menú |
| 3 | 152 | ninguna | Soltar |
| 4 | 160 | abajo | Bajar a Video Tests |
| 5 | 162 | ninguna | Soltar |
| 6 | 170 | A | Entrar en Video Tests |
| … | … | … | Navegar hasta VID-04 |
| n | 240 | C | Abrir VID-04 en automático |

### 4.3 Resultados de referencia (`references/<id>/<frame>/`)

| Archivo | Contenido |
| ------- | --------- |
| `frame.png` | Imagen de 320 × 224 |
| `vram.bin`, `cram.bin`, `vsram.bin`, `sat.bin` | Memoria de vídeo, paletas, scroll vertical y tabla de sprites |
| `public_ram.json` | Variables públicas decodificadas según el mapa |
| `audio.json` | Escrituras de audio desde el frame de control anterior (chip, registro, valor y frame) |
| `vram_delta.json` | Solo si `vram_delta` es `true`: bloques de 32 bytes y filas de 4 bytes que cambiaron en el frame (`poll_frame_delta`, obtenido con `tessera_diffbench --stats-script`) |
| `manifest.json` | SHA-256 de cada archivo, versión del oráculo y `schema_version` |

Ejemplo de entrada en `references/CHANGES.md`:

| PR | Referencias | Motivo |
| -- | ----------- | ------ |
| #42 | `VID-07/240`, `VID-07/480` | Nuevo modo de scroll por columnas; antes no existía el frame 480 |

### 4.4 Mapa de memoria (`catalog/memory-map.json`)

| Campo | Ejemplo para `player_health` |
| ----- | ---------------------------- |
| `name` | `player_health` |
| `address` | `0xFF0004` |
| `size` | 1 |
| `type` | `uint8` |
| `access` | `rw` |
| `range` | 0–8 |
| `rest` | 8 |
| `meaning` | Vida del personaje |
| `since` | `1.0.0` |

### 4.5 Catálogo de recursos (`catalog/resources.json`)

| Campo | Ejemplo |
| ----- | ------- |
| `id` | `spr.hero` |
| `type` | `metasprite` |
| `domain` | personaje |
| `size` | 32 × 48 píxeles, 12 poses |
| `used_in` | VID-02, VID-10, DEMO-01, DEMO-02 |
| `content_hash` | SHA-256 de los datos convertidos (CA-11.3) |

### 4.6 Registro de procedencia (`assets-src/provenance/<id>.json`)

| Campo | Ejemplo |
| ----- | ------- |
| `asset` | `spr.hero` |
| `author` | Nombre del autor |
| `date` | 2026-12-05 |
| `tool` | LibreSprite 1.1 |
| `license` | `CC0-1.0` |
| `source` | `assets-src/sprites/hero.png` |
| `originality` | Declaración firmada: «creado desde cero, sin copiar, derivar ni imitar obras de terceros» |

### 4.7 Textos (`text/en.tsv`, `text/es.tsv`)

| Clave | Inglés | Español |
| ----- | ------ | ------- |
| `menu.play` | Play Demo | Jugar demo |
| `auto.done` | Sequence complete | Secuencia completada |
| `pal.warning` | PAL not supported: results are not valid | PAL no soportado: los resultados no son válidos |

Una herramienta genera las tablas de la ROM y comprueba que cada clave existe en ambos idiomas, que ningún renglón supera 40 columnas y que todos los caracteres existen en la fuente (CA-04.5 y CA-04.6).

## 5. Estrategia de pruebas

### 5.1 Niveles

| Nivel | Qué prueba | Herramienta | Dónde | Principio |
| ----- | ---------- | ----------- | ----- | --------- |
| 1. Unitarias de core | Cada regla de juego y navegación sin vídeo ni audio | CTest + Unity, en el anfitrión | `check` | 2, 7 |
| 2. Herramientas | Validadores, comparador, generador de textos, conversión de secuencias y migraciones | pytest | `check` | 7, 8 |
| 3. Estáticas de la ROM | Reproducibilidad, tamaño, cabecera, mapa, procedencia, textos, esquemas, cobertura | Herramientas propias | `check`, `build` | 3, 5, 6 |
| 4. Escenarios en el oráculo normativo | Imagen, VRAM, tabla de sprites, paletas, RAM, audio y `lag_frames` en cada frame de control | `tessera_diffbench` + Genesis Plus GX r4 | `oracle-gpgx` | 1, 7 |
| 5. Escenarios en Tessera | Las mismas capturas, solo como informe | `tessera_md_run` | `oracle-tessera` | 5 |
| 6. Manual de release | Recorrido manual EN y ES en el Genesis Plus GX estándar, PAL y TMSS, hardware si lo hay | Lista de comprobación | Antes de etiquetar | — |

### 5.2 Pruebas unitarias de core (ejemplos)

| Prueba | Entrada | Resultado esperado | Requisito |
| ------ | ------- | ------------------ | --------- |
| Salida con Start + A | Start mantenido 3 frames y luego A | Se pide la salida y no se pide la pausa | CA-03.2, CA-10.1.1 |
| Pausa al soltar | Start pulsado y soltado sin A ni C | Alterna la pausa | CA-10.1.1 |
| A antes que Start | A, luego Start, luego soltar Start | Ataque y luego pausa, sin salida | CL-11 |
| Prioridad salida | Start + A y Start + C en el mismo frame | Salida | CA-03.7 |
| Pulsación nueva | Escenario abierto con A ya pulsado | Sin acción hasta soltar y volver a pulsar | CA-03.8, CL-10 |
| Direcciones opuestas | Izquierda y derecha a la vez | Eje horizontal neutro | CL-02 |
| Daño con saturación | Vida 1, dos golpes en el mismo frame | Vida 0 | CA-10.4.1, CL-20 |
| Golpe mutuo | Ataques que alcanzan en el mismo frame | Ambos pierden 1 punto | CA-10.4.2 |
| Orden de evaluación | Último movimiento y vida a 0 en el mismo frame | Derrota | CA-10.6.3 |
| Walk hecho | 31 px caminando y luego 1 px más | Bit 0 de `moves_done` solo tras el píxel 32 | CA-10.6 |
| Jump hecho | Despegue sin aterrizaje | Bit 3 sigue a 0 | CA-10.6 |
| Novena entidad | 8 entidades y petición de crear otra | Se rechaza y `enemy_count` sigue en 8 | CL-13 |
| Ajuste de rango | `player_health` = 200 escrito desde fuera | 8 en el frame siguiente | CA-09.7 |
| Contadores máximos | `game_frames` = 0xFFFFFFFF y un frame más | 0 | CL-18 |
| `lag_frames` saturado | 0xFFFF y otro frame perdido | Sigue en 0xFFFF | CL-18 |
| PRNG | Semilla 0x00C0FFEE y 1000 valores | Secuencia igual a la de referencia | CA-05.5, SYS-06 |
| Firma SYS-06 | Bloque conocido | CRC-32 conocido | CA-08.6.1 |
| Pausa y contadores | 10 frames en pausa | `game_frames` sin cambio y `frame_counter` + 10 | CA-10.8 |

### 5.3 Pruebas de escenario (ejemplos de frames de control)

| Escenario | Frame de control | Qué se compara | Requisito |
| --------- | ---------------- | -------------- | --------- |
| VID-01 | 1 | 16 entradas de la tabla de sprites con los 16 tamaños e imagen | CA-06.1.1, CA-06.1.2 |
| VID-04 | 1 | Mismo patrón base y flags H/V distintos | CA-06.4.2 |
| VID-05 | 60 | El tile repetido aparece una vez en VRAM y el animado cambió de patrón | CA-06.5.1, CA-06.5.2 |
| VID-07 | Un frame por modo + frame de solapamiento | Valores de scroll y continuidad de la imagen | CA-06.7.1 a CA-06.7.3 |
| VID-08 | 8, 16, 24 | Paso de cada cadencia | CA-06.8.2 |
| VID-10 | Antes y después de un cambio de puntuación | Delta de VRAM del frame: solo cambian las entradas de los dígitos que cambian | CA-06.10.2 |
| AUD-06 | Lanzamiento y fin de SFX-03 | Escrituras a FM5: efecto y luego devolución a la música en el frame siguiente | CA-07.6 |
| AUD-09 | Cambio de pista | Liberación de notas y comienzo de la nueva en el frame siguiente | CA-07.9.1 |
| SYS-03 | Tras el noveno intento | `enemy_count` = 8 y aviso en pantalla | CA-08.3.3, CL-13 |
| SYS-05 | Tras pausa simulada | Relación entre los tres contadores | CA-08.5.1 a CA-08.5.3 |
| DEMO-01 | Último frame | `game_state` = DEMO_COMPLETE, `moves_done` = 0x0F, `score` esperado, `game_frames` entre 1800 y 3600 | CA-10.9, D-22 |
| DEMO-02 | Último frame | `game_state` = DEMO_DEFEAT y `player_health` = 0 | CA-10.10 |
| Todos | Todos | `lag_frames` = 0 | RNF-03 |

### 5.4 Pruebas de determinismo y reproducibilidad

| Prueba | Método | Requisito |
| ------ | ------ | --------- |
| Dos ejecuciones iguales | Cada escenario se ejecuta dos veces en el oráculo y los manifiestos deben ser idénticos | CA-05.6 |
| Reinicio a mitad | Secuencia que reinicia con Start + C a mitad: el estado del escenario (sin globales) debe coincidir con el de la ejecución limpia | CL-08 |
| Idioma | Misma secuencia en EN y ES: variables públicas iguales salvo `language` | CA-04.4 |
| ROM idéntica | Dos compilaciones en rutas distintas con el mismo SHA-256 | CA-13.2 |

### 5.5 Cobertura (CA-12.7)

`tools/coverage` lee los identificadores CA-* y CL-* de `docs/spec.md` y los campos `covers` del catálogo y de las pruebas unitarias. Falla si:

- un requisito de RF-02, RF-03, RF-05, RF-07, RF-09, RF-10 o la sección 6 no tiene ninguna prueba;
- una excepción manual no está en la lista de comprobación de la release.

Excepciones manuales previstas: CA-01.7, CA-01.8 y CL-28 (PAL real), CA-01.9 y CL-29 (TMSS y consola japonesa), CL-05 (periféricos) y CL-17 (estados guardados entre versiones).

## 6. Spikes previos (riesgos)

Son la primera tarea de la fase 0. Si alguno falla, se actualiza la spec antes de seguir (principio 1).

| ID | Pregunta | Criterio de éxito | Si falla |
| -- | -------- | ----------------- | -------- |
| S-1 | ¿Permite XGM2, en SGDK v2.11, efectos FM y PSG que tomen un canal de la música y lo devuelvan? | **RESUELTO (spikes.md):** no, XGM2 solo admite efectos PCM. Se cambia a Echo (D-27) | — |
| S-1b | Con Echo dentro de una ROM de SGDK: ¿vuelve la música al canal en el frame siguiente al fin del efecto o en su siguiente nota? ¿Cumple silenciar sin detener (CA-07.8), la transición sin hueco (CA-07.9) y el corte de un efecto por otro (CA-07.13)? ¿Qué cadena de composición produce ESF reproducible? ¿Qué frecuencia de PCM tiene? | ROM de prueba (fase 0, requiere escribir código) medida en el oráculo | Ajustar CA-07.6.2, CA-07.8 o CA-07.9 en la spec antes de implementar || S-2 | ¿Puede `tessera_diffbench` capturar varios frames de control en una ejecución y exponer la tabla de sprites, VSRAM y el flujo de audio con frame? | Capturas de un frame N idénticas a las de una ejecución de N frames | Ejecutar una vez por frame de control (más lento, igual de válido) |
| S-3 | ¿Expone el oráculo el registro de escrituras a VRAM que pide VID-10? | **RESUELTO (spikes.md):** no hay registro de escrituras, pero sí un delta de VRAM por frame. CA-06.10.2 y CA-12.2 se han cambiado para usar el delta | — |
| S-4 | ¿Hay artefactos de Linux publicados del core r4 y de las herramientas de Tessera? | Descarga con hash verificado en CI | Ejecutar los jobs de oráculo en Windows (más coste) o pedir la publicación en sus repositorios, mediante una spec en el repositorio correspondiente |
| S-5 | ¿Es la ROM idéntica byte a byte con la imagen de SGDK v2.11? | Dos compilaciones en rutas distintas con el mismo hash | Corregir rutas, fechas u orden en el script de enlazado o en rescomp |

## 7. Fases y tareas

Cada fase es una rama desde `origin/main` actualizado y **un solo PR** al terminarla, con spec, pruebas y referencias completas (política de PR unificados por coste de CI). Las ramas se empujan a `origin` como respaldo.

### Fase 0 — Foundation (v0.0.1)

| Tarea | Descripción | Hecho cuando |
| ----- | ----------- | ------------ |
| T-001 | Copiar la spec aprobada a `docs/spec.md` y este plan a `docs/plan.md` | Archivos en el repositorio |
| T-002 | Spikes S-1b, S-2, S-4 y S-5 (S-1 y S-3 ya resueltos) y registro de resultados en `docs/spikes.md` | Cada spike resuelto o con cambio de spec aprobado |
| T-003 | Imagen de compilación desde SGDK v2.11, publicada y fijada por digest | `docs/build.md` reproduce la ROM vacía |
| T-004 | `oracles.lock.json` y descarga verificada de los oráculos | Hashes comprobados en CI |
| T-005 | Esquemas JSON v1 de todos los formatos + validadores + pytest | `check` en verde |
| T-006 | Núcleo de reglas: entrada, combinaciones, pausa, ciclo de vida, PRNG, contadores, ajustes | Pruebas unitarias de 5.2 en verde |
| T-007 | Bloque de RAM pública, script de enlazado y comprobación contra el mapa | El job `build` valida las direcciones |
| T-008 | Título, menú principal, listas, About, Language, textos EN/ES y fuente con glifos | Escenarios de navegación en el oráculo |
| T-009 | Detección PAL, `lag_frames`, cabecera, identificador de compilación | Pruebas de cabecera y del bloque público |
| T-010 | Comparador de referencias, `references-evidence`, CODEOWNERS y protección de rama | Un PR de prueba sin evidencia queda bloqueado |
| T-011 | Herramienta de cobertura | Falla con un requisito sin cubrir |

### Fase 1 — Video Test Suite (v0.0.2)

| Tarea | Descripción |
| ----- | ----------- |
| T-101 | Assets de prueba (patrones, tiles, planos, título) con procedencia |
| T-102 | VID-01 a VID-11 con sus secuencias, frames de control y referencias |
| T-103 | Metasprite del personaje (12 poses) para VID-02 |
| T-104 | HUD con actualización de solo los dígitos que cambian (VID-10) |

### Fase 2 — Audio Test Suite (v0.0.3)

| Tarea | Descripción |
| ----- | ----------- |
| T-201 | M-01 y M-02 en ESF sin usar FM6; SFX-01 a SFX-04 con bloqueo de canal; SFX-05 como muestra PCM ≤ 2 s |
| T-202 | Servicio de audio sobre Echo: reproducir, detener, silenciar, reiniciar, prioridad por canal |
| T-203 | AUD-01 a AUD-09 con flujo de escrituras de referencia |

### Fase 3 — System Test Suite (v0.0.4)

| Tarea | Descripción |
| ----- | ----------- |
| T-301 | SYS-01 a SYS-08 |
| T-302 | Enemigo (6 poses) y servicio de entidades (máximo 8) |
| T-303 | Edición de variables con el mando y CRC-32 de SYS-06 |

### Fase 4 — Playable Demo (v0.0.5)

| Tarea | Descripción |
| ----- | ----------- |
| T-401 | Nivel de 1280 px, cámara y límites |
| T-402 | Personaje, enemigos, combate, objeto, puntuación, pausa, fin y derrota |
| T-403 | Secuencias DEMO-01 (30–60 s) y DEMO-02, con referencias |

### Fase 5 — Release v0.1.0

| Tarea | Descripción |
| ----- | ----------- |
| T-501 | Documentación interna (ES) y pública (EN + ES), con la excepción BYOR |
| T-502 | Informe de Tessera y lista de comprobación manual |
| T-503 | Etiqueta `v0.1.0` y release con los entregables de CA-13.3 |

La fase v0.0.6 de la propuesta (pack HD) queda fuera de esta spec (D-1).

## 8. Entregables de la release

| Archivo | Origen |
| ------- | ------ |
| `ayther-homebrew-genesis-v0.1.0.bin` | Job `build` |
| `SHA256SUMS` | Job `build` |
| `ayther-homebrew-genesis-v0.1.0.elf` y `symbols.txt` | Job `build` |
| `memory-map.json` y `memory-map.md` | Generado desde el ELF y comprobado contra el anexo |
| `resources.json`, `scenarios.json` y `sequences/` | `catalog/` y `sequences/` |
| `tessera-report.md` | Job `oracle-tessera` |
| `rom-usage.md` | Job `build` |
| `CONTROLS.md` y `CONTROLES.md`, `README` (EN + ES) con la excepción BYOR | `docs-public/` |

## 9. Cumplimiento de la constitución

| Principio | Cómo se cumple |
| --------- | -------------- |
| 1. Spec y código | Spec en `docs/spec.md`. Los catálogos son anexos. Los spikes que fallen cambian la spec antes de implementar |
| 2. Separación | Capa Core sin SGDK, probada en el anfitrión. Contratos explícitos: mapa de memoria y catálogos con esquema |
| 3. Buenas prácticas | Formato, cppcheck, `-Werror`, revisión obligatoria, ajuste de entradas externas (CA-09.7), sin secretos |
| 4. Optimización | `lag_frames` e informe de uso de ROM como mediciones antes y después de toda optimización |
| 5. Escalabilidad | Límites declarados y probados (8 entidades, 2 enemigos, 80/20 sprites, 1 MiB). Formatos versionados con esquema |
| 6. Stack documentado | Imagen por digest, `oracles.lock.json`, dependencias con hashes, `docs/build.md` |
| 7. Tests | Unitarias, herramientas, escenarios y cobertura. CI bloquea |
| 8. Persistencia | Formatos versionados con migración probada. Las referencias tienen manifiesto con hashes |
| 9. Idioma | Código en inglés, docs internas en español, docs públicas en EN + ES, ROM localizada |

## 10. Desviaciones posibles de la spec

Ninguna está decidida. Se resuelven con los spikes, y si alguna se confirma, la spec se actualiza antes de implementar:

1. **CA-07.6:** XGM2 no lo cumple (S-1). Con Echo se mantiene, salvo que S-1b obligue a cambiar CA-07.6.2 a «desde su siguiente nota».
2. **CA-06.10.2 — RESUELTA (S-3):** se comprueba con el delta de VRAM por frame.
3. **Oráculo normativo — RESUELTA (D-26 de la spec):** se usa el fork propio de AYTHER de Genesis Plus GX (`ayther-abi-1.10-r4`), porque el core estándar no expone el flujo de audio ni la memoria de vídeo que exige CA-12.2. El Genesis Plus GX estándar se usa solo en la lista de comprobación manual, como compatibilidad (RNF-06).
