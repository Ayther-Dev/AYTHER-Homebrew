# Fuentes de assets (`assets-src/`)

Todo asset gráfico o sonoro de la ROM tiene su fuente editable y su registro de procedencia en `assets-src/provenance/`.

## Cadena de audio para Echo (ESF / EWF / EIF)

- **Driver:** Echo (`sikthehedgehog/Echo`, commit `e326c870eecdb2a48b53a5d74877eb67eed984b4`, licencia Zlib).
- **Compilación de partituras a ESF:** `tools/esf_compile.py` (Python `3.12.3`, determinista). Convierte partituras declarativas JSON (4 compases o más, canales FM1–FM5, PSG1–PSG4, bloqueo de canales en SFX y puntos de bucle `$FD`/`$FC`) a binario ESF de Echo.
- **Muestras PCM (EWF):** Audio WAV mono sin signo de 8 bits a **10250 Hz**, terminado en byte `$FF` (máximo 2 s = 20501 bytes ≤ 64 KiB).

## Gráficos

- **Formato fuente:** PNG indexado (16 colores por paleta) o proyecto LibreSprite/Aseprite, bajo licencia CC0 1.0.
