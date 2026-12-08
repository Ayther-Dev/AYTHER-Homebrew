# Lista de comprobación manual de release (v0.1.0)

Esta lista recoge las verificaciones manuales previas a etiquetar una release y las excepciones manuales reconocidas por la comprobación de cobertura (CA-12.7, RNF-06).

## Excepciones manuales (sección 5.5 del plan)

- [ ] **PAL real (`CA-01.7`, `CA-01.8`, `CL-28`):** Arrancar la ROM en modo PAL (50 Hz) y comprobar `video_pal = 1`, el aviso permanente en título y menú, y «PAL» en la línea de estado de los escenarios.
- [ ] **TMSS y consola japonesa (`CA-01.9`, `CL-29`):** Arrancar la ROM en emulador o consola con TMSS activo y en región japonesa.
- [ ] **Periféricos y puertos (`CL-05`):** Comprobar que un mando en el puerto 2 se ignora y un periférico distinto en puerto 1 no bloquea la ROM.
- [ ] **Estados guardados entre versiones (`CL-17`):** Verificar comportamiento en Genesis Plus GX estándar al guardar y cargar estado.

## Recorrido manual en Genesis Plus GX estándar

- [ ] Recorrido completo en inglés (`EN`) y en español (`ES`) por menús, escenarios y escena jugable (`CA-01.4`, `CA-02.1`, `CA-02.2`, `CA-02.3`, `CA-02.4`, `CA-02.5`, `CA-03.1`, `CA-03.2`, `CA-03.3`, `CA-03.4`, `CA-03.6`, `CA-03.7`, `CA-03.8`, `CA-05.1`).
- [ ] Confirmar ausencia de errores gráficos o de audio frente al oráculo normativo (`CA-12.3`, `CA-12.5`, `CA-12.6`, `CL-01`, `CL-03`, `CL-04`, `CL-06`, `CL-10`, `CL-12`, `CL-24`, `CL-25`, `CL-30`, `CL-31`, `CL-32`).
