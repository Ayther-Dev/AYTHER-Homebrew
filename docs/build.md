# Compilación y pruebas de AYTHER-Homebrew

Este documento describe cómo preparar el entorno reproducible, compilar la ROM de Mega Drive / Genesis y ejecutar las pruebas del repositorio.

## 1. Requisitos

- **Docker** (Docker Engine o Docker Desktop) para ejecutar el entorno fijado con SGDK v2.11 (`ef9292c03fe33a2f8af3a2589ab856a53dcef35c`), `m68k-elf-gcc` 13.2.0, `clang-format` 18.1.8, `cppcheck` 2.13.0, `cmake` 3.31.7, `gcc` 13.3.0 y `python` 3.12.3.
- **Git** para obtener el repositorio y registrar el identificador de compilación (8 primeros caracteres del hash del commit).

## 2. Imagen de compilación

### Opción A: Descargar la imagen publicada por digest

> **Nota:** El digest definitivo se registra tras completar la tarea T-0.07 en `ghcr.io/ayther-dev/homebrew-sgdk`.

```bash
docker pull ghcr.io/ayther-dev/homebrew-sgdk@sha256:<DIGEST>
```

### Opción B: Construir la imagen en local

Desde la raíz del repositorio:

```bash
docker build -t ayther-homebrew-sgdk:v2.11 docker/
```

## 3. Compilar la ROM

Para garantizar la reproducibilidad byte a byte (CA-13.2), el repositorio se monta en una ruta fija dentro del contenedor (`/workspace`):

```bash
docker run --rm -v "$(pwd):/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 \
  make -C platforms/genesis
```

En PowerShell (Windows):

```powershell
docker run --rm -v "${PWD}:/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 `
  make -C platforms/genesis
```

La ROM generada queda en `platforms/genesis/out/rom.bin`.

Para limpiar los artefactos de compilación:

```bash
docker run --rm -v "$(pwd):/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 \
  make -C platforms/genesis clean
```

## 4. Ejecutar pruebas

### 4.1 Pruebas unitarias del núcleo en el anfitrión (`tests/host`)

```bash
docker run --rm -v "$(pwd):/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 bash -c \
  "cmake -S tests/host -B build/host && cmake --build build/host && ctest --test-dir build/host --output-on-failure"
```

### 4.2 Pruebas y validadores de herramientas en Python (`tools/`)

```bash
docker run --rm -v "$(pwd):/workspace" -w /workspace ayther-homebrew-sgdk:v2.11 bash -c \
  "python3 -m venv /tmp/venv && /tmp/venv/bin/pip install --require-hashes -r tools/requirements.txt && /tmp/venv/bin/ruff check tools && /tmp/venv/bin/pytest tools"
```
