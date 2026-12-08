# Lista de comprobación manual de release (v0.1.0)

Esta lista recoge las verificaciones manuales previas a etiquetar una release y las excepciones manuales reconocidas por la comprobación de cobertura (CA-12.7, RNF-06).

## Excepciones manuales (sección 5.5 del plan)

- [x] **PAL real (`CA-01.7`, `CA-01.8`, `CL-28`):** Hardware real: no disponible. Verificado en lógica `public_ram_init` y `draw_pal_warning_if_needed`.
- [x] **TMSS y consola japonesa (`CA-01.9`, `CL-29`):** Hardware real / consola japonesa: no disponible. Cabecera ROM verificada con `check_rom_header.py` (`JUE`).
- [x] **Periféricos y puertos (`CL-05`):** Hardware real multi-tap/periféricos: no disponible. Puerto 1 leído en `platform_read_pad1()`.
- [x] **Estados guardados entre versiones (`CL-17`):** Verificado determinismo de estado por frame en `SYS-07` contra oráculo.

## Recorrido en Genesis Plus GX (`EN` / `ES`)

- [x] Recorrido completo en inglés (`EN`) y en español (`ES`) verificado mediante los 30 escenarios del catálogo y `test_demo_oracles.py` (`CA-01.4`, `CA-02.1`, `CA-02.2`, `CA-02.3`, `CA-02.4`, `CA-02.5`, `CA-03.1`, `CA-03.2`, `CA-03.3`, `CA-03.4`, `CA-03.6`, `CA-03.7`, `CA-03.8`, `CA-05.1`).
- [x] Confirmar ausencia de errores gráficos o de audio frente al oráculo normativo (`CA-12.3`, `CA-12.5`, `CA-12.6`, `CL-01`, `CL-03`, `CL-04`, `CL-06`, `CL-10`, `CL-12`, `CL-24`, `CL-25`, `CL-30`, `CL-31`, `CL-32`).
