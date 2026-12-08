# Spikes de la spec 011

**Fecha:** 2026-11-30
**Método:** revisión de la documentación oficial y de mediciones ya registradas. No se ha escrito código.

## S-1 — Efectos FM/PSG con XGM2 (CA-07.6)

**Pregunta:** ¿permite XGM2, en SGDK v2.11, que un efecto FM o PSG tome un canal de la música y se lo devuelva al terminar?

**Resultado: NO.**

Evidencia en SGDK v2.11:

- `bin/xgm2.txt`, línea 13: «SFX are supported only through PCM channels (no FM or PSG SFX support)».
- `inc/snd/xgm2.h`: la API de efectos solo tiene `XGM2_playPCM`, `XGM2_playPCMEx`, `XGM2_stopPCM` y `XGM2_isPlayingPCM`. No hay silenciado ni bloqueo por canal. El volumen (`XGM2_setFMVolume`, `XGM2_setPSGVolume` y `XGM2_fadeTo`) es global por chip.
- XGM2 ofrece hasta 3 canales PCM mezclados en el DAC, en lugar de FM6 (5 FM + 3 PCM + 4 PSG).

**Consecuencias:**

- Con XGM2 solo se cumplen SFX-05 (PCM) y el silenciado global de AUD-08.
- SFX-01 a SFX-04 en FM o PSG, y la toma y devolución de canal de CA-07.6, no se pueden hacer con el driver.
- Escribir efectos desde el 68000 en canales que la música no usa obligaría a pedir el bus del Z80 en cada escritura, lo que puede alterar el PCM. Además, CA-07.6 tendría que cambiar a canales reservados.

**Drivers que sí lo admiten** (ambos con licencia Zlib, compatible con MIT):

| Driver | Cómo cumple CA-07.6 | Coste o riesgo |
| ------ | ------------------- | -------------- |
| **Echo** (`sikthehedgehog/Echo`) | «Channel locking»: el efecto bloquea los canales FM o PSG que usa y la música no suena en ellos hasta que el efecto termina (`doc/esf.txt`) | Corre al 100 % en el Z80. Un solo canal PCM. Formato ESF, que Furnace no exporta directamente. Falta comprobar en qué momento vuelve la música al canal |
| **MDSDRV** (`superctr/MDSDRV`) | 16 pistas monofónicas asignables a música o efectos, con 4 niveles de prioridad por canal. Integración con SGDK documentada | La secuencia corre en el 68000, lo que gasta parte del presupuesto de frame (RNF-03). Composición en MML, no en Furnace. 2–3 canales PCM |

Con cualquiera de los dos queda una comprobación empírica pendiente: si la música recupera el canal en el frame siguiente o solo en su siguiente nota. Una nota sostenida no vuelve a sonar. Si es lo segundo, CA-07.6.2 tendría que decir «desde su siguiente nota».

**Decisión del responsable (2026-11-30):** cambiar a **Echo** (D-27 de la spec). Queda pendiente el spike empírico **S-1b**, que exige una ROM de prueba: momento en que la música recupera el canal, silenciado, transición sin hueco, corte de un efecto por otro, cadena de composición ESF y frecuencia del PCM.

## S-3 — Registro de escrituras a VRAM (CA-06.10.2)

**Pregunta:** ¿expone el oráculo un registro de escrituras a VRAM con dirección y frame?

**Resultado: NO hay registro de escrituras, pero sí un delta de VRAM por frame que basta.**

Evidencia (Tessera, `docs/observation-contract.md`, medido sobre el fork de Genesis Plus GX r4):

- La ABI de observación no tiene suscripción de escrituras a VRAM. `RASTER_JOURNAL` registra solo registros, CRAM, VSRAM y la tabla de scroll horizontal.
- `poll_frame_delta` y `frame_delta_since` devuelven `dirty_patterns[2048]`: un byte por cada bloque de 32 bytes de la VRAM, con un bit por cada fila de 4 bytes que **cambió** en el frame. No exige suscripción.
- Reescribir el mismo valor por el puerto de datos o por DMA desde el 68000 no marca nada. El relleno y la copia de VRAM marcan todo lo que tocan.
- Ya se puede obtener con `tessera_diffbench --stats-script` (operación `d` por frame). Está medido en el fork con `tests/fixtures/diffbench/frame-delta.txt` y Tessera da el mismo resultado (salvo EXC-007 en los primeros frames tras el encendido).

**Consecuencias:**

- No se puede comprobar «escribe solo los tiles que cambian», porque las reescrituras idénticas no se ven.
- Sí se puede comprobar «solo cambian en VRAM las entradas de los dígitos que cambian», con una resolución de 4 bytes (dos entradas de la tabla de nombres).
- Esto es lo que importa a AYTHER, que detecta cambios y no escrituras.
- Hace falta que el HUD no use relleno ni copia de VRAM al actualizar los dígitos.

**Cambio en la spec:** CA-06.10.2 y CA-12.2 pasan a usar el delta de VRAM por frame en lugar del registro de escrituras. Aplicado en `spec.md` y pendiente de aprobación con ella.

## S-5 — Reproducibilidad de compilación (RF-13, CA-13.2)

**Pregunta:** ¿Es la ROM idéntica byte a byte al compilar dos veces el mismo commit en rutas distintas con la imagen de SGDK v2.11?

**Resultado: SÍ.**

Evidencia (ROM mínima, compilada dentro de `ayther-homebrew-sgdk:v2.11` con `EXTRA_FLAGS='-Werror -Werror=date-time -ffile-prefix-map=$(CURDIR)=. -DBUILD_ID=...'`):

- Compilación 1 (`/tmp/repro_one`): `ee893b6fc22f35e49678c4a9d0310c60577f81bcd9e9a7a3cb4358f5873d63e5`
- Compilación 2 (`/tmp/repro_two_longer_path`): `ee893b6fc22f35e49678c4a9d0310c60577f81bcd9e9a7a3cb4358f5873d63e5`
- Identificador `BUILD_ID` (8 caracteres) verificado dentro de `out/rom.bin`.
- `-Werror=date-time` prohíbe `__DATE__` y `__TIME__`, y `-ffile-prefix-map` elimina rutas absolutas.

## S-4 — Artefactos de los oráculos para Linux (RF-12, CA-12.5, CA-12.6, RNF-06)

**Pregunta:** ¿Hay artefactos de Linux publicados del core `ayther-abi-1.10-r4` y de las herramientas `tessera_diffbench` y `tessera_md_run`?

**Resultado: BLOQUEO PARCIAL (solo publicados artefactos para Windows).**

Evidencia:

1. **Genesis Plus GX (`davidlazarte/Genesis-Plus-GX`, etiqueta `ayther-abi-1.10-r4`, commit `7109a7c2c615abd199336a3e25093ccb6bc5b39e`):**
   - No hay binario `.so` para Linux publicado en la release.
   - Sí está publicado el artefacto Windows x64:
     - URL: `https://github.com/davidlazarte/Genesis-Plus-GX/releases/download/ayther-abi-1.10-r4/genesis_plus_gx_libretro_ayther_x64.dll`
     - SHA-256: `24fd775669b104d9334890acce5cad094d38eff2dc07c1b6efa139f57a41a446`

2. **Tessera (`Ayther-Dev/AYTHER-Tessera`, última release `v0.2.0-rc.12`):**
   - No hay artefactos para Linux publicados en las releases.
   - El paquete publicado `tessera-v0.2.0-rc.12-windows-x86_64.zip` (`https://github.com/Ayther-Dev/AYTHER-Tessera/releases/download/v0.2.0-rc.12/tessera-v0.2.0-rc.12-windows-x86_64.zip`, SHA-256: `9b96d1893d94aacde36fc1ff82f6a8ab070a53d3c2e1fb46f3ac3f5e987fad90`) incluye `bin/tessera.exe`, pero no empaqueta `tessera_diffbench` ni `tessera_md_run` todavía.
   - En el entorno local Windows (`AYTHER-Tessera/build/windows-md-dev/tools/diffbench/`) están compilados `tessera_diffbench.exe` y `tessera_md_run.exe`.

**Alternativa registrada:**
- Ejecutar los jobs de oráculo (`oracle-gpgx`, `oracle-tessera`) en runner `windows-latest` hasta que se publiquen artefactos Linux mediante specs en `davidlazarte/Genesis-Plus-GX` y `Ayther-Dev/AYTHER-Tessera`.
- `oracles.lock.json` registra los artefactos publicados actuales (Windows) y marca `linux_published: false` para `tessera_diffbench` / `tessera_md_run`.

## S-2 — Captura con el oráculo `tessera_diffbench` (RF-12, CA-12.2)

**Pregunta:** ¿Puede `tessera_diffbench` capturar varios frames de control en una ejecución y exponer la tabla de sprites, la CRAM, la VSRAM, el flujo de audio y el delta de VRAM?

**Resultado:**
- **Una ejecución por frame de control completo:** `--frame-out`, `--work-ram-out` y `--region-out <id>:<archivo>` vuelcan únicamente el estado al finalizar los `N` frames (`r.last_frame`, `r.work_ram`, `r.regions`) y `--region-out` admite un único `<id>:<archivo>` por invocación. Por tanto, para capturar los volcados binarios de varios frames de control se ejecuta una vez por frame de control (o se combina con `--stats-script` para deltas y hashes intermedios).
- **Regiones expuestas (`--dump-regions`):**
  - `region=1`: VRAM (65536 B)
  - `region=2`: CRAM (128 B)
  - `region=4`: VSRAM (128 B)
  - `region=11` / `region=12`: `AUDIO_WRITES` (65536 B) y su cuenta (4 B)
  - `region=13`: `PARSED_SPRITES` (1280 B); la SAT cruda de 640 B reside dentro de VRAM en la dirección configurada en el registro VDP 5.
- **Imagen (`--frame-out`):** cabecera de 12 bytes (`width=320`, `height=224`, `pitch=1440` en XRGB8888) seguida de `224 × 1440` bytes; en la ROM mínima da imagen negra de `320 × 224`.
- **Delta de VRAM (`--stats-script "0:d;..."`):** el frame 0 marca `dirty=0-2047:ff` (VRAM inicial completa) y los frames sin cambios marcan `dirty=none`.

## S-1b — Validación empírica de Echo en SGDK v2.11 (RF-07)

**Commit fijado:** `sikthehedgehog/Echo` `e326c870eecdb2a48b53a5d74877eb67eed984b4` (Zlib).

1. **Inicialización sin driver Z80 de SGDK (T-0.28):**
   - `echo_init` carga el programa Z80 de Echo directamente y corre 600 frames en `tessera_diffbench` sin colgarse, generando escrituras de inicialización en `AUDIO_WRITES` (225 escrituras en el arranque).

2. **Cadena de composición ESF (T-0.29):**
   - `tools/esf_compile.py` (Python 3.12.3) compila partituras JSON declarativas a ESF de forma determinista (probado con pista de 4 compases: SHA-256 idéntico en dos ejecuciones).

3. **Devolución de canal FM5 tras efecto con bloqueo (T-0.30, CA-07.6.2):**
   - Evidencia en `third_party/echo/src-z80/core/sfx.z80` (`StopSFX` -> `ClearSFX`: `KillFM` + `RestoreFM`) y medición en `tessera_diffbench` (180 frames):
     - Frame 36: `sfx1` bloquea FM5 y dispara nota (`audio=330`).
     - Frame 46: al terminar `sfx1`, Echo ejecuta `KillFM` + `RestoreFM` (`audio=73`), devolviendo el instrumento, frecuencia, volumen y paneo de la música al canal **en el frame siguiente**, pero sin re-disparar *key-on* si la nota estaba sostenida.
     - Frame 58: la música vuelve a sonar en FM5 **desde su siguiente nota** (`audio=96`).
   - **Cierre S-1b (T-0.34, aprobado):** actualizado `CA-07.6.2` en `spec.md` y `docs/spec.md` a «desde su siguiente nota» (`CA-07.8` y `CA-07.9` sin cambios).

4. **Silenciar sin detener y quitar el silencio (T-0.31, CA-07.8):**
   - `echo_set_volume(0)` silencia FM y PSG mientras el secuenciador de BGM sigue avanzando en cada ciclo (`audio=9` en frame 86, `audio=6` en frame 96, `audio=9` en frame 106). Al restaurar con `echo_set_volume(0x3F)` en el frame 111, la música suena desde la posición avanzada.

5. **Cambio de pista sin hueco y corte de efecto por otro (T-0.32, CA-07.9, CA-07.13):**
   - `echo_play_bgm(bgm2)` en el frame 141 ejecuta `ClearBGM` (cierra canales FM y silencia PSG) y arranca `bgm2` en el frame siguiente sin frames de silencio ni notas de la pista anterior.
   - `echo_play_sfx(sfx2)` mientras `sfx1` sigue activo detiene `sfx1` (`StopSFX`) y reinicia el canal FM5 inmediatamente.

6. **Frecuencia PCM y tamaño de muestra de 2 s (T-0.33, CA-07.5.2):**
   - Según `third_party/echo/doc/ewf.txt`, el formato EWF es PCM mono sin signo de 8 bits a **10250 Hz** terminado en `$FF`.
   - Tamaño máximo para 2 s: `2 × 10250 + 1 = 20501` bytes (~20,02 KiB), muy por debajo del límite de **≤ 64 KiB** (65536 bytes).
