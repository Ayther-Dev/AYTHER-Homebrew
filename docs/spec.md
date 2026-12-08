# Spec 011 — AYTHER Homebrew: ROM de referencia v0.1.0

**Estado:** borrador para aprobación (revisado tras QA)
**Fecha:** 2026-11-30
**Repositorio propietario:** AYTHER-Homebrew
**Origen:** [approach.md](approach.md)

## Decisiones

### Tomadas en la clarificación

| # | Tema | Decisión |
| - | ---- | -------- |
| D-1 | Alcance | Esta spec cubre solo la ROM v0.1.0 (menú, Video, Audio y System Tests y escena jugable). El pack HD de referencia y la validación en Engine, Runtime, Play CE, SDK y Lab irán en specs posteriores de sus repositorios. Aquí solo se exige que la ROM entregue lo que esas specs necesitarán. |
| D-2 | Oráculo | Cada escenario automático tiene una secuencia de entradas fija y resultados de referencia aprobados. Las pruebas automáticas comparan contra ellos y una diferencia bloquea el cambio. |
| D-3 | Emulador de referencia | El fork propio de AYTHER de Genesis Plus GX, instrumentado para observar el estado del sistema, es la referencia normativa y su comprobación bloquea. En esta spec, «Genesis Plus GX» se refiere a ese fork (ver Glosario). Tessera se ejecuta siempre, pero sus diferencias generan un informe y no bloquean. |
| D-4 | Assets | v0.1.0 usa assets placeholder propios, sencillos, CC0 y con procedencia registrada. La dirección artística medieval fantástica es un objetivo, no bloquea la release. |
| D-5 | Idioma | La ROM arranca en inglés y permite elegir español. Las referencias se obtienen en inglés, que es el idioma tras el encendido. *(Revisado en QA: el modo automático ya no obliga al inglés.)* |
| D-6 | Distribución | La ROM se publica solo como release pública del repositorio propietario. Ningún otro producto la incluye. |
| D-7 | Escena jugable | Se mantiene el alcance de la propuesta, con placeholders y las poses mínimas de D-13. Incluye dos partidas automáticas: una que completa la escena y otra que termina en derrota. |
| D-8 | Excepción BYOR | Se aprueba AYTHER Homebrew como única excepción a BYOR, por ser un producto de AYTHER. Ninguna otra ROM puede acogerse a ella. |
| D-9 | Fin de la escena jugable | La escena termina cuando el jugador ha hecho cada uno de los movimientos controlables al menos una vez. |
| D-10 | Contadores de frames | `frame_counter` cuenta frames mostrados y no se detiene nunca. `game_frames` cuenta frames de escenario, empieza en 0 en cada escenario y se congela durante la pausa. |
| D-11 | Estabilidad del mapa de memoria | Las variables públicas quedan congeladas desde v0.1.0. Solo se pueden añadir variables nuevas. Cualquier cambio incompatible exige una versión mayor del mapa y una migración documentada. |
| D-12 | Botones comunes | Start mantenido + A sale al menú y Start mantenido + C reinicia el escenario. En la escena jugable, soltar Start sin haber pulsado A ni C activa la pausa. |
| D-13 | Poses mínimas | Personaje: 12 poses (idle 1, walk 3, run 2, attack 2, jump 2, hit 1, death 1). Enemigo: 6 poses (walk 2, attack 2, hit 1, death 1). |
| D-14 | PAL | La ROM arranca con un aviso visible y funciona sin garantías. Los resultados en PAL no valen como referencia. |
| D-15 | Aprobación de referencias | Las aprueba, en el PR que las crea o cambia, una persona distinta de su autor, con la evidencia que exige CA-12.4. |
| D-16 | Muestra PCM | Dura como máximo 2 s y ocupa como máximo 64 KiB. |

### Tomadas en la revisión QA (pendientes de aprobación con la spec)

| # | Tema | Decisión |
| - | ---- | -------- |
| D-17 | Todo escenario es automatizable | Todos los escenarios tienen modo automático, para que ninguna regla quede sin prueba (principio 7). |
| D-18 | Elección de modo | En cualquier lista de escenarios, A entra en modo manual, C en modo automático y B vuelve. Si un escenario solo es automático, A y C lo ejecutan en automático. |
| D-19 | Pantalla de título | La ROM arranca en una pantalla de título con la música del título. Start lleva al menú principal. VID-11 reutiliza esa imagen. |
| D-20 | Identificador de compilación | Son los 8 primeros caracteres del hash del commit. Solo aparece, junto con la versión, en el menú principal y en About, y nunca en un frame de control. |
| D-21 | Parámetros de la escena jugable | Son los valores de la tabla de RF-10. Cambiarlos exige actualizar esta spec. |
| D-22 | Duración de la escena | Los 30 a 60 segundos se exigen a la partida automática de finalización (DEMO-01). Una partida manual puede completarse antes, porque D-9 no exige combate ni objeto. |
| D-23 | Catálogos como anexos | El catálogo de escenarios y el mapa de memoria son anexos de esta spec. Sus cambios de comportamiento siguen el principio 1. |
| D-24 | Música en pausa | Durante la pausa la música se silencia sin detenerse, y al reanudar vuelve a oírse. |
| D-25 | Frames perdidos | La ROM cuenta sus propios frames perdidos en una variable pública. La verificación exige que valga 0. |
| D-26 | Fork como oráculo | Se confirma el fork propio de AYTHER de Genesis Plus GX como oráculo normativo. El Genesis Plus GX estándar queda como comprobación de compatibilidad. |
| D-27 | Efectos FM y PSG (S-1) | Se mantienen los efectos FM y PSG y la toma de canal de CA-07.6. El driver de audio debe admitirlos; el plan elige uno que lo hace. CA-07.6.2 queda pendiente de confirmación empírica (S-1b). |
| D-28 | Delta de VRAM (S-3) | CA-06.10.2 se comprueba por los cambios en VRAM de cada frame, no por las escrituras. Las reescrituras de un valor idéntico no son observables. |

## Glosario

| Término | Definición |
| ------- | ---------- |
| Genesis Plus GX (oráculo) | Fork propio de AYTHER de Genesis Plus GX, en una etiqueta fijada (CA-12.6). Expone imagen, memoria de vídeo, tabla de sprites, paletas, RAM y flujo de escrituras de audio, cosa que el Genesis Plus GX estándar no hace. |
| Genesis Plus GX estándar | El core sin modificar que usan los jugadores. Solo se usa para comprobar la compatibilidad (RNF-06). |
| Escenario | Cada prueba (VID, AUD o SYS) y cada modalidad de la escena jugable (DEMO), con un identificador estable. |
| Estado del escenario | Todo el estado de la ROM salvo `frame_counter`, `language` y `video_pal`, que son globales. |
| Secuencia de entradas | Lista de estados del mando, uno por frame, que se aplica desde el encendido de la consola. |
| Secuencia automática | Acciones que ejecuta el modo automático de un escenario. Se describen como una secuencia de entradas aplicada al escenario. |
| Frame de control | Frame de un escenario cuyo contenido se compara con la referencia. Se identifica por el valor de `game_frames`. Cada escenario automático declara al menos uno, y el último frame de su secuencia automática siempre lo es. |
| Frame perdido | Frame en el que la lógica de la ROM no termina antes del siguiente borrado vertical. |
| Flujo de escrituras de audio | Lista ordenada de escrituras a los chips de sonido (FM, PSG y DAC), con el frame en que ocurre cada una. |
| Estado final estable | Estado en el que los elementos que ejercita el escenario ya no cambian. Pueden seguir cambiando los contadores globales y la música en bucle, si el escenario los ejercita. |

## 1. Contexto y objetivo

AYTHER sustituye en tiempo real los gráficos y el audio de juegos retro por assets HD sin modificar la ROM. Para probar, enseñar y demostrar esa capacidad hoy dependemos de juegos comerciales (Golden Axe y otros). Eso tiene tres problemas:

- **No se pueden redistribuir.** Por la política BYOR no hay ROM que acompañe a tutoriales, ejemplos del SDK ni pruebas públicas de regresión.
- **No están controlados.** El comportamiento de un juego comercial no se diseñó para probar nada. Aislar un caso (un flip, una prioridad, un canal PSG) obliga a buscar el momento exacto dentro del juego.
- **No se conoce su estado interno.** El mapa de RAM hay que deducirlo por ingeniería inversa, lo que complica perfiles de juego, Lua y grabaciones deterministas.

**Objetivo:** producir una ROM original de Mega Drive / Genesis, redistribuible y reproducible desde el código fuente, que ofrezca:

1. Escenarios aislados y deterministas que ejercitan cada capacidad audiovisual y de sistema que AYTHER detecta o sustituye.
2. Una escena jugable breve que combina esas capacidades en un contexto realista.
3. Un mapa de memoria público y un catálogo de recursos que sirvan de base al pack HD de referencia, a los tutoriales y a las pruebas de regresión del resto del ecosistema.

La ROM debe funcionar sin AYTHER, en cualquier emulador compatible y, si es posible, en hardware original.

## 2. Usuarios

| Usuario | Necesidad principal |
| ------- | ------------------- |
| Desarrollador del Engine o Runtime | Escenarios aislados y reproducibles para pruebas funcionales y de regresión de detección y sustitución. |
| Desarrollador de Tessera | Una ROM con resultados de referencia conocidos para medir la paridad con el emulador de referencia. |
| Autor de packs (usuario de Lab o SDK) | Una ROM legal y conocida con la que seguir tutoriales y aprender a capturar, identificar y sustituir recursos. |
| Autor de perfiles de juego o scripts Lua | Variables de RAM documentadas y estables para escribir condiciones y entidades. |
| Responsable de producto o marketing | Una escena que muestre el paso de 16 bits a HD sin problemas de derechos. |
| Mantenedor de AYTHER-Homebrew | Compilación reproducible, CI que bloquea regresiones y procedencia de cada asset. |

## 3. Historias de usuario

- **HU-01.** Como desarrollador del Engine, quiero abrir un escenario concreto (por ejemplo, flips de sprite) y verlo siempre igual, para comprobar que la detección de identidades no ha retrocedido.
- **HU-02.** Como desarrollador del Engine, quiero ejecutar un escenario en modo automático y obtener resultados idénticos en cada ejecución, para integrarlo en pruebas de regresión.
- **HU-03.** Como autor de packs, quiero descargar una ROM legal y seguir un tutorial sobre ella, para aprender AYTHER sin conseguir un juego comercial.
- **HU-04.** Como autor de packs, quiero saber qué recursos gráficos y sonoros usa la ROM y dónde aparece cada uno, para planificar su sustitución.
- **HU-05.** Como autor de perfiles, quiero un mapa de memoria con nombre, tipo, dirección y significado de cada variable, para escribir condiciones sin ingeniería inversa.
- **HU-06.** Como desarrollador de audio, quiero lanzar, detener y combinar música y efectos de forma controlada, para validar la superposición de audio HD y que AYTHER silencie de forma selectiva el audio original. Ese silenciamiento selectivo lo hace AYTHER, no la ROM.
- **HU-07.** Como responsable de producto, quiero una escena jugable de 30 a 60 segundos que se pueda completar, para demostrar la remasterización en un contexto de juego.
- **HU-08.** Como mantenedor, quiero que CI compile la ROM desde un checkout limpio y la compare con los resultados de referencia, para que ningún cambio rompa los escenarios sin que lo sepamos.
- **HU-09.** Como jugador hispanohablante, quiero cambiar el idioma de la ROM a español, para entender menús y descripciones.

## 4. Requisitos funcionales

Los criterios de aceptación usan la notación EARS:

- *Ubicuo:* «La ROM deberá…»
- *Por evento:* «Cuando…, la ROM deberá…»
- *Por estado:* «Mientras…, la ROM deberá…»
- *No deseado:* «Si…, entonces la ROM deberá…»
- *Opcional:* «Donde…, la ROM deberá…»

### RF-01 — Arranque e identificación

- **CA-01.1** Cuando la consola se enciende o se reinicia, la ROM deberá mostrar la pantalla de título y reproducir la música del título (M-01) sin intervención del usuario.
- **CA-01.2** Mientras se muestra la pantalla de título, cuando el usuario pulsa Start, la ROM deberá mostrar el menú principal.
- **CA-01.3** La ROM deberá mostrar su versión y su identificador de compilación (los 8 primeros caracteres del hash del commit) solo en el menú principal y en About.
- **CA-01.4** La ROM deberá declarar en su cabecera el mismo nombre y la misma versión que muestra en pantalla. Como regiones compatibles declarará Japón, América y Europa, para que ningún emulador ni consola bloquee el arranque por región.
- **CA-01.5** La ROM deberá inicializar todo su estado al arrancar, sin depender del contenido previo de la memoria.
- **CA-01.6** La ROM deberá funcionar sin AYTHER ni ningún componente del ecosistema.
- **CA-01.7** Si la consola informa de vídeo a 50 Hz (PAL), entonces la ROM deberá poner `video_pal` a 1 y mostrar en la pantalla de título y en el menú principal un aviso permanente: «PAL no soportado: los resultados no son válidos». Después seguirá funcionando sin garantías.
- **CA-01.8** Mientras `video_pal` vale 1, la ROM deberá mostrar «PAL» en la línea de estado de cada escenario.
- **CA-01.9** Mientras la ROM se ejecuta en una consola con TMSS, deberá superar la comprobación de licencia de esa consola.

### RF-02 — Menú principal y navegación

- **CA-02.1** La ROM deberá ofrecer en el menú principal las entradas Play Demo, Video Tests, Audio Tests, System Tests, About y Language, traducidas al idioma activo.
- **CA-02.2** La ROM deberá poder navegarse por completo con un mando de tres botones (cruceta, A, B, C y Start).
- **CA-02.3** Cuando la ROM lee una pulsación de la cruceta en un menú, deberá mostrar la nueva entrada resaltada en el primer frame que muestre después de esa lectura.
- **CA-02.4** En todos los menús y listas, A deberá confirmar y B volver al nivel anterior. En el menú principal, B no tendrá efecto.
- **CA-02.5** Cuando el usuario entra en una sección, la ROM deberá listar sus escenarios con su identificador (por ejemplo, VID-04) y un nombre corto. Al pie de la lista indicará: A manual, C automático, B volver, Start + A salir y Start + C reiniciar.
- **CA-02.6** En una lista de escenarios, cuando el usuario pulsa A, la ROM deberá abrir el escenario en modo manual. Cuando pulsa C, deberá abrirlo en modo automático. Si el escenario solo es automático, A y C lo abrirán en automático.
- **CA-02.7** La sección Play Demo deberá listar DEMO-01 *Full run*, jugable a mano o en automático, y DEMO-02 *Defeat run*, solo automático.

### RF-03 — Ciclo de vida de los escenarios

- **CA-03.1** Cuando el usuario abre un escenario, la ROM deberá ponerlo en el estado inicial que declara el catálogo de escenarios y poner `game_frames` y `lag_frames` a 0.
- **CA-03.2** Mientras un escenario está activo, cuando el usuario mantiene Start y después pulsa A, la ROM deberá volver a la lista de escenarios de la que se abrió.
- **CA-03.3** Mientras un escenario está activo, cuando el usuario mantiene Start y después pulsa C, la ROM deberá reiniciar el escenario en su modo actual (manual o automático), sin reiniciar la consola.
- **CA-03.4** La ROM deberá aceptar las combinaciones de CA-03.2 y CA-03.3 en todos los escenarios, incluidas las pantallas de pausa, derrota y fin de la escena jugable. Las recordará en las listas de escenarios (CA-02.5) y en la pantalla de pausa.
- **CA-03.5** Cuando un escenario se reinicia, la ROM deberá llevar su estado al mismo valor que al abrirlo desde la lista, y el audio quedará detenido.
- **CA-03.6** Cuando el usuario sale de un escenario, la ROM deberá:
  - detener todo el audio;
  - vaciar sprites y planos y restaurar las paletas del menú;
  - devolver todas las variables públicas, salvo las globales, a su valor de reposo;
  - volver a reproducir M-01 desde el principio.
- **CA-03.7** Si se piden la salida y el reinicio en el mismo frame, entonces la ROM deberá priorizar la salida.
- **CA-03.8** Cuando un escenario se abre o se reinicia, la ROM deberá ignorar los botones que ya estaban pulsados hasta que se suelten. Toda acción del escenario exigirá una pulsación nueva.

### RF-04 — Idioma

- **CA-04.1** La ROM deberá arrancar en inglés.
- **CA-04.2** Cuando el usuario elige español en Language, la ROM deberá mostrar en español todo el texto en pantalla (menús, instrucciones y explicaciones de los escenarios, pausa, fin, derrota y About). Hay tres excepciones: los identificadores de escenario, el nombre de la ROM y los nombres propios de los créditos.
- **CA-04.3** La ROM deberá mantener el idioma elegido, también en modo automático, hasta que se apague o reinicie la consola. No habrá persistencia entre sesiones.
- **CA-04.4** El idioma deberá cambiar solo el texto. La lógica, los recursos que no son texto, las secuencias automáticas y las variables públicas, salvo `language`, deberán ser los mismos en ambos idiomas.
- **CA-04.5** Todo texto, en ambos idiomas, deberá caber en su zona de pantalla sin cortarse. Ningún renglón superará 40 columnas.
- **CA-04.6** La fuente deberá incluir todos los caracteres que usen los textos en español: á, é, í, ó, ú, ü, ñ, ¿ y ¡, en mayúscula y minúscula cuando la tengan.
- **CA-04.7** Las referencias de CA-12.2 deberán obtenerse en inglés.

### RF-05 — Modo automático y determinismo

- **CA-05.1** La ROM deberá ofrecer modo automático en todos los escenarios.
- **CA-05.2** La secuencia automática de cada escenario deberá ejercitar todas sus interacciones: cada cambio de modo, cada activación y desactivación y cada acción que el escenario admita en modo manual.
- **CA-05.3** Mientras un escenario está en modo automático, la ROM deberá ignorar el mando, salvo las combinaciones de CA-03.2 y CA-03.3.
- **CA-05.4** La ROM deberá permitir llegar a cualquier escenario en modo automático desde el encendido, con la secuencia de entradas que publica el catálogo de escenarios.
- **CA-05.5** La ROM deberá obtener toda la aleatoriedad de un generador pseudoaleatorio. Al abrir o reiniciar un escenario, inicializará `rng_seed` con la semilla que el catálogo declara para él, tanto en modo manual como en automático.
- **CA-05.6** Cuando se aplica dos veces la misma secuencia de entradas desde el encendido en el emulador de referencia, sin escrituras externas en memoria, la ROM deberá producir en cada frame:
  - la misma imagen;
  - el mismo contenido de memoria de vídeo, tabla de sprites, paletas y RAM;
  - el mismo flujo de escrituras de audio.
- **CA-05.7** Cuando termina la secuencia automática de un escenario, la ROM deberá mostrar «Sequence complete» (o su traducción) y dejar el escenario en un estado final estable.
- **CA-05.8** Mientras se muestra el fin de secuencia, cuando el usuario pulsa A, la ROM deberá repetir la secuencia automática desde el principio, como en CA-03.3.

### RF-06 — Video Tests

Es el módulo prioritario. Cada escenario muestra en pantalla su identificador y una línea que explica lo que ejercita. La representación esperada (qué patrones, entradas de la tabla de sprites, paletas y planos usa) se declara en el catálogo de escenarios.

| ID | Escenario | Criterios de aceptación |
| -- | --------- | ----------------------- |
| VID-01 | Sprites | **CA-06.1.1** La ROM deberá mostrar a la vez un sprite de hardware de cada uno de los 16 tamaños que admite la consola (de 1×1 a 4×4 tiles). **CA-06.1.2** Cada sprite deberá ocupar exactamente una entrada de la tabla de sprites, con el tamaño declarado. |
| VID-02 | Metasprites | **CA-06.2.1** La ROM deberá mostrar el personaje de la escena jugable formado por varios sprites de hardware que se mueven como una unidad. **CA-06.2.2** Cuando el personaje cambia de orientación horizontal, la ROM deberá colocar cada pieza en la posición simétrica respecto al eje vertical del personaje y activar en ella la inversión horizontal, sin cambiar sus datos de patrón. |
| VID-03 | Palettes | **CA-06.3.1** La ROM deberá mostrar el mismo patrón gráfico cuatro veces, una con cada paleta. **CA-06.3.2** Las cuatro copias deberán compartir los mismos datos de patrón en memoria de vídeo y diferir solo en la paleta. |
| VID-04 | Flips | **CA-06.4.1** La ROM deberá mostrar el mismo sprite sin inversión, invertido en horizontal, en vertical y en ambos ejes. **CA-06.4.2** Las cuatro variantes deberán usar los mismos datos de patrón y distinguirse solo por los indicadores de inversión. |
| VID-05 | Tiles | **CA-06.5.1** La ROM deberá mostrar tiles individuales, un tile repetido en varias posiciones de un plano y un tile animado por cambio de patrón. **CA-06.5.2** El tile repetido deberá estar en memoria de vídeo una sola vez. |
| VID-06 | Backgrounds | **CA-06.6.1** La ROM deberá mostrar contenido diferenciable en el plano A, el plano B y la ventana. **CA-06.6.2** Cuando el usuario activa o desactiva un plano, la ROM deberá mostrar u ocultar solo ese plano. **CA-06.6.3** Mientras los tres planos están ocultos, la ROM deberá mostrar solo el color de fondo. |
| VID-07 | Scrolling | **CA-06.7.1** La ROM deberá ofrecer, en modos seleccionables: scroll horizontal de pantalla completa, por franjas de 8 líneas y por línea, y scroll vertical de pantalla completa y por columnas de 16 píxeles. El modo por franjas mostrará parallax con al menos tres velocidades. **CA-06.7.2** El desplazamiento por frame de cada modo deberá ser constante y estar declarado en el catálogo. **CA-06.7.3** Cuando el desplazamiento supera el tamaño del plano, la imagen deberá repetirse de forma continua, sin saltos. |
| VID-08 | Animation | **CA-06.8.1** La ROM deberá reproducir a la vez una misma secuencia de animación a 1, 4 y 8 frames por paso. **CA-06.8.2** Cada animación deberá avanzar de paso exactamente cuando `game_frames` sea múltiplo de su cadencia. |
| VID-09 | Priority | **CA-06.9.1** La ROM deberá mostrar las 8 combinaciones de prioridad (alta o baja) de sprite, plano A y plano B, una por zona de la pantalla y rotuladas. **CA-06.9.2** La ROM deberá mostrar también sprites solapados entre sí, para que se vea el orden de dibujado de la tabla de sprites. |
| VID-10 | HUD | **CA-06.10.1** La ROM deberá mostrar el HUD de la escena jugable con los mismos recursos y posiciones: texto, puntuación, barra de vida, iconos y lista de movimientos. **CA-06.10.2** Cuando un valor numérico cambia, en ese frame solo deberán cambiar en memoria de vídeo las entradas de los dígitos que cambian. La ROM no deberá usar relleno ni copia de VRAM para actualizar el HUD. La referencia de este escenario incluye el delta de memoria de vídeo de sus frames de control (S-3). |
| VID-11 | Full Screen | **CA-06.11.1** La ROM deberá mostrar la imagen de la pantalla de título ocupando toda el área visible, sin texto añadido. |

- **CA-06.12** La ROM deberá mantener en memoria de vídeo y en la tabla de sprites la representación que el catálogo declara para cada escenario. Si un proceso de preparación de recursos deduplica, reordena o invierte patrones de una forma que cambia esa representación, entonces el escenario deberá considerarse fallido.
- **CA-06.13** La ROM no deberá superar en ningún escenario los límites del hardware en modo de 40 columnas: 80 sprites por frame y 20 sprites por línea.

### RF-07 — Audio Tests

Cada escenario muestra en pantalla qué suena y en qué estado está: reproduciendo, detenido o silenciado. Los resultados de referencia de audio son el flujo de escrituras de audio, no la forma de onda.

**Términos de control:**

- **Detener:** para el sonido y libera sus canales.
- **Silenciar:** mantiene el sonido avanzando sin salida audible. Al quitar el silencio se oye desde la posición en que va.
- **Reiniciar:** vuelve a empezar el sonido desde el principio.

Silenciar afecta a toda la salida de audio de la ROM.

**Recursos de audio:**

| ID | Recurso | Uso |
| -- | ------- | --- |
| M-01 | Música del título | Pantalla de título, menús y pantalla de fin |
| M-02 | Música de la escena | Escena jugable |
| SFX-01 | Ataque | Al atacar (canal de ruido PSG) |
| SFX-02 | Salto | Al saltar (canal de tono PSG) |
| SFX-03 | Golpe a enemigo | Cuando un ataque alcanza a un enemigo (canal FM) |
| SFX-04 | Golpe al personaje | Cuando el personaje recibe daño o muere (canal FM) |
| SFX-05 | Coleccionable | Al recoger el objeto (muestra PCM por el DAC) |

| ID | Escenario | Criterios de aceptación |
| -- | --------- | ----------------------- |
| AUD-01 | Music Playback | **CA-07.1.1** La ROM deberá reproducir a elección M-01 o M-02. |
| AUD-02 | Sound Effects | **CA-07.2.1** La ROM deberá reproducir a demanda SFX-01 a SFX-05. **CA-07.2.2** SFX-03 y SFX-04 deberán usar el mismo tipo de canal y durar lo mismo, y diferir solo en la nota o en el instrumento. Así se prueba la distinción de eventos similares. |
| AUD-03 | FM Audio | **CA-07.3.1** La ROM deberá reproducir tonos aislados en cada canal FM, de uno en uno, con indicación en pantalla del canal activo. |
| AUD-04 | PSG Audio | **CA-07.4.1** La ROM deberá reproducir tonos en cada canal de tono PSG y ruido en el canal de ruido, de uno en uno. |
| AUD-05 | PCM Audio | **CA-07.5.1** La ROM deberá reproducir SFX-05, una muestra digital original, por el DAC. **CA-07.5.2** La muestra deberá durar como máximo 2 s y ocupar como máximo 64 KiB en la ROM. |
| AUD-06 | Audio Mixing | **CA-07.6.1** Mientras suena la música, cuando se lanza un efecto, la ROM deberá reproducir ambos. El efecto ocupará un solo canal de su tipo y la música seguirá en los demás. **CA-07.6.2** Cuando el efecto termina, la ROM deberá devolver ese canal a la música desde su siguiente nota (tras restaurar los registros del canal en el frame siguiente; S-1b). |
| AUD-07 | Music Loop | **CA-07.7.1** La ROM deberá repetir M-02 sin intervención del usuario. **CA-07.7.2** El punto de bucle deberá estar declarado en el catálogo, en frames desde el inicio de la pista. El contador de repeticiones se mostrará en pantalla con tres dígitos y se quedará en 999. |
| AUD-08 | Audio Control | **CA-07.8.1** Cuando el usuario elige iniciar, detener, silenciar, quitar el silencio o reiniciar, la ROM deberá aplicar la acción en el flujo de escrituras de audio del frame siguiente a la lectura de la pulsación. |
| AUD-09 | Music Transition | **CA-07.9.1** Mientras suena una pista, cuando el usuario elige la otra, la ROM deberá liberar todas las notas de la anterior y empezar la nueva en el frame siguiente, sin frames de silencio entre ambas y sin notas de la anterior sonando. |

- **CA-07.10** La ROM deberá producir el mismo flujo de escrituras de audio de cada música y efecto en ejecuciones con la misma secuencia de entradas.
- **CA-07.11** La ROM deberá usar en Audio Tests exactamente las mismas músicas y efectos que en la escena jugable.
- **CA-07.12** La música no deberá usar el canal FM que comparte salida con el DAC, para que SFX-05 nunca le quite un canal.
- **CA-07.13** Cuando se lanza un efecto mientras otro suena en el mismo canal, incluido el mismo efecto, la ROM deberá cortar el anterior y empezar el nuevo desde el principio.
- **CA-07.14** Mientras el audio está silenciado, cuando se cambia de pista, la ROM deberá empezar la nueva pista también silenciada. Si en un mismo frame se piden varios cambios de pista, se aplicará el último.

### RF-08 — System Tests

| ID | Escenario | Criterios de aceptación |
| -- | --------- | ----------------------- |
| SYS-01 | Input Test | **CA-08.1.1** Mientras el escenario está activo, la ROM deberá mostrar en tiempo real el estado de cada botón y dirección del mando 1, incluido Start. **CA-08.1.2** La combinación de salida deberá seguir funcionando y estar indicada en pantalla. |
| SYS-02 | Memory Test | **CA-08.2.1** La ROM deberá mostrar el valor de todas las variables públicas y permitir modificar con el mando solo las de lectura y escritura (RF-09), dentro de su rango. **CA-08.2.2** Cuando una herramienta externa escribe una variable de lectura y escritura, la ROM deberá mostrar el nuevo valor en el frame siguiente. |
| SYS-03 | Entity Test | **CA-08.3.1** La ROM deberá permitir crear, mover, girar, cambiar la vida y eliminar entidades enemigas (instancias del enemigo de la escena jugable), hasta un máximo de 8. **CA-08.3.2** La ROM deberá mantener `enemy_count` igual al número de entidades enemigas activas. **CA-08.3.3** La secuencia automática deberá llegar a 8 entidades e intentar crear una novena. |
| SYS-04 | Game State | **CA-08.4.1** La ROM deberá recorrer, a petición del usuario, todos los valores de `game_state` (RF-09) y mostrar en cada uno su nombre y un color de fondo distinto. `scenario_id` seguirá indicando SYS-04. |
| SYS-05 | Frame Counter | **CA-08.5.1** La ROM deberá incrementar `frame_counter` exactamente en uno por frame mostrado, también durante la pausa y los cambios de escenario. **CA-08.5.2** La ROM deberá incrementar `game_frames` en uno por frame de escenario que no esté en pausa. **CA-08.5.3** La ROM deberá mostrar a la vez `frame_counter`, `game_frames` y `lag_frames`. |
| SYS-06 | Determinism | **CA-08.6.1** La ROM deberá permitir elegir con el mando la semilla antes de empezar, ejecutar una secuencia fija de acciones pseudoaleatorias y mostrar al final la firma del estado: el CRC-32 del bloque de variables públicas, sin contar las globales. **CA-08.6.2** Con la misma semilla, la firma deberá ser idéntica en todas las ejecuciones. |
| SYS-07 | Save State | **CA-08.7.1** La ROM deberá mostrar un estado visible que cambie en cada frame (posición de un sprite, contador y una nota que suena por turnos) para comprobar a simple vista que el emulador restaura un estado guardado. La ROM no implementa guardado propio. |
| SYS-08 | Context Test | **CA-08.8.1** La ROM deberá mostrar el mismo recurso gráfico del enemigo en dos contextos lógicos: como enemigo y como decoración. `sprite_context` indicará el contexto activo. **CA-08.8.2** El enemigo en contexto de decoración no deberá contar en `enemy_count`. |

### RF-09 — Mapa de memoria público

- **CA-09.1** La ROM deberá exponer en RAM, como mínimo, estas variables:

| Variable | Tipo | Acceso | Significado | Valor de reposo |
| -------- | ---- | ------ | ----------- | --------------- |
| `game_state` | `uint8` | Lectura | Estado global: TITLE, MENU, TEST, DEMO_PLAY, DEMO_PAUSE, DEMO_COMPLETE, DEMO_DEFEAT, codificados como 0 a 6 en ese orden | MENU |
| `scenario_id` | `uint8` | Lectura | Escenario activo, según el catálogo (0 = ninguno) | 0 |
| `player_x` | `int16` | Lectura y escritura | Posición horizontal del personaje en píxeles, relativa al origen del nivel | 0 |
| `player_y` | `int16` | Lectura y escritura | Posición vertical del personaje en píxeles, relativa al origen del nivel | 0 |
| `player_health` | `uint8` | Lectura y escritura | Vida del personaje, de 0 a 8 | 8 |
| `player_action` | `uint8` | Lectura | Acción del personaje: IDLE, WALK, RUN, ATTACK, JUMP, HIT, DEATH, codificadas como 0 a 6 | IDLE |
| `player_direction` | `uint8` | Lectura | Orientación: 0 derecha, 1 izquierda | 0 |
| `animation_frame` | `uint8` | Lectura | Pose actual dentro de la animación del personaje | 0 |
| `enemy_count` | `uint8` | Lectura | Entidades enemigas activas | 0 |
| `score` | `uint32` | Lectura y escritura | Puntuación | 0 |
| `rng_seed` | `uint32` | Lectura y escritura | Estado del generador pseudoaleatorio | Semilla del escenario |
| `frame_counter` | `uint32` | Lectura | Frames mostrados desde el encendido (global) | No se repone |
| `game_frames` | `uint32` | Lectura | Frames del escenario activo sin contar la pausa | 0 |
| `lag_frames` | `uint16` | Lectura | Frames perdidos en el escenario activo | 0 |
| `moves_done` | `uint8` | Lectura | Movimientos hechos en la escena jugable: bit 0 walk, bit 1 run, bit 2 attack, bit 3 jump | 0 |
| `sprite_context` | `uint8` | Lectura | Contexto del recurso de SYS-08: 0 ninguno, 1 enemigo, 2 decoración | 0 |
| `video_pal` | `uint8` | Lectura | 1 si la consola informa de vídeo a 50 Hz (global) | No se repone |
| `language` | `uint8` | Lectura | Idioma activo: 0 inglés, 1 español (global) | No se repone |

- **CA-09.2** Cada release deberá publicar el mapa de memoria con nombre, dirección, tamaño, tipo, acceso, rango válido, significado, valores enumerados y valor de reposo de cada variable.
- **CA-09.3** Las direcciones publicadas deberán coincidir con las de la ROM de esa release. Si difieren, entonces la verificación deberá fallar.
- **CA-09.4** El mapa de memoria deberá llevar versión semántica propia, independiente de la de la ROM. Empezará en 1.0.0 con la ROM v0.1.0.
- **CA-09.4.1** Desde la versión 1.0.0 del mapa, la ROM deberá mantener el nombre, la dirección, el tamaño, el tipo, el acceso, el rango, los valores enumerados y el significado de cada variable publicada.
- **CA-09.4.2** Cuando una release añade variables públicas, deberá colocarlas en direcciones que no se solapen con las ya publicadas y subir la versión menor del mapa.
- **CA-09.4.3** Si un cambio modifica o elimina una variable publicada, entonces deberá subir la versión mayor del mapa e incluir una tabla de migración. La verificación deberá fallar si cambian el nombre, la dirección, el tamaño, el tipo, el acceso, el rango o los valores enumerados sin esa subida. Un cambio de significado se revisa en el PR, porque modifica un anexo de esta spec (D-23).
- **CA-09.5** Cada variable pública deberá tener el mismo significado en todos los escenarios. Donde un escenario no la use, valdrá su valor de reposo. SYS-04 es la única excepción documentada para `game_state` (CA-08.4.1).
- **CA-09.6** La ROM no deberá leer las variables de solo lectura para tomar decisiones, y deberá reescribirlas en cada frame. Una escritura externa en ellas no tendrá efecto más allá de ese frame.
- **CA-09.7** Si una herramienta externa escribe en una variable de lectura y escritura un valor fuera de su rango, entonces la ROM deberá ajustarlo al límite más cercano en el frame siguiente, sin bloquearse.

### RF-10 — Escena jugable (Play Demo)

| Característica | Valor |
| -------------- | ----- |
| Personaje jugable | 1, con 8 puntos de vida |
| Tipo de enemigo | 1, con 3 puntos de vida; cada golpe del enemigo resta 1 punto al personaje |
| Enemigos | 3 en total, como máximo 2 a la vez en pantalla, sin reaparición |
| Distancia de ataque del enemigo | 24 píxeles en horizontal y a la misma altura |
| Nivel | 1, de 1280 píxeles de ancho (4 pantallas), con scroll horizontal en ambos sentidos |
| Planos | 2 de fondo + HUD |
| Música | M-02 durante el juego; M-01 en la pantalla de fin |
| Efectos | SFX-01 a SFX-05 (RF-07) |
| Objeto coleccionable | 1 en el nivel, +100 puntos |
| Enemigo derrotado | +50 puntos |
| Duración de DEMO-01 en automático | De 1800 a 3600 frames de `game_frames` (30 a 60 s) |

- **CA-10.1** La ROM deberá permitir controlar al personaje así: cruceta para moverse, A para atacar, B para saltar y C mantenido para correr.
- **CA-10.1.1** Cuando el usuario suelta Start sin haber pulsado A ni C mientras lo mantenía, la ROM deberá activar o desactivar la pausa. Si se pulsa A antes que Start, A ataca y no hay salida al menú.
- **CA-10.2** La ROM deberá mostrar al personaje en estas acciones, cada una con una animación distinguible: idle, walk, run, attack, jump, hit y death. Cada acción deberá tener al menos una pose o una secuencia de poses que ninguna otra acción use.
- **CA-10.2.1** El personaje deberá tener como mínimo 12 poses: idle 1, walk 3, run 2 (puede reutilizar poses de walk), attack 2, jump 2, hit 1 y death 1.
- **CA-10.2.2** El enemigo deberá tener como mínimo 6 poses: walk 2, attack 2, hit 1 y death 1.
- **CA-10.3** Cuando un enemigo está a distancia de ataque, la ROM deberá hacer que ataque al personaje. Mientras no lo está, deberá hacer que camine hacia él.
- **CA-10.4** Cuando un ataque alcanza a una entidad, la ROM deberá restarle 1 punto de vida, mostrar la animación de golpe y reproducir el efecto de RF-07 que corresponda (SFX-03 o SFX-04).
- **CA-10.4.1** La vida no deberá bajar de 0. Si en un mismo frame una entidad recibe más daño del que le queda, se quedará en 0.
- **CA-10.4.2** Si el personaje y un enemigo se golpean en el mismo frame, entonces ambos deberán recibir el daño.
- **CA-10.5** Cuando el personaje recoge el objeto coleccionable o derrota a un enemigo, la ROM deberá sumar a `score` los puntos de la tabla y actualizar el HUD.
- **CA-10.6** La ROM deberá marcar un movimiento como hecho en `moves_done` en estos casos:
  - walk: el personaje recorre 32 píxeles en esa acción;
  - run: recorre 32 píxeles en esa acción;
  - jump: despega y vuelve a tocar el suelo;
  - attack: completa una animación de ataque.
- **CA-10.6.1** Cuando los cuatro movimientos están hechos, la ROM deberá dar la escena por completada y mostrar la pantalla de fin con la puntuación y M-01. Con A volverá a la lista. Hit y death no cuentan, porque no los decide el jugador.
- **CA-10.6.2** Mientras la escena está en curso, la ROM deberá mostrar en el HUD qué movimientos se han hecho ya y cuáles faltan.
- **CA-10.6.3** La ROM deberá evaluar cada frame en este orden: daño, derrota y finalización. Si la vida del personaje llega a 0 en el mismo frame en que se completa el último movimiento, la escena termina en derrota.
- **CA-10.7** Si la vida del personaje llega a 0, entonces la ROM deberá reproducir la animación de muerte y SFX-04, y mostrar la pantalla de derrota. En esa pantalla, A reinicia la escena y B vuelve a la lista.
- **CA-10.8** Mientras la escena está en pausa, la ROM deberá:
  - congelar la lógica de juego y `game_frames`;
  - seguir incrementando `frame_counter`;
  - silenciar la música (D-24) y detener los efectos.

  Al reanudar, la animación en curso continuará desde la misma pose.
- **CA-10.8.1** Mientras se muestran las pantallas de fin o de derrota, la ROM deberá ignorar la pausa.
- **CA-10.9** DEMO-01 en automático deberá completar la escena en el rango de duración de la tabla. Pasará por idle, walk, run, attack, jump y hit, derrotará a los 3 enemigos y recogerá el objeto.
- **CA-10.10** DEMO-02 en automático deberá recibir daño hasta la derrota y pasar por hit y death.
- **CA-10.11** DEMO-01 y DEMO-02 deberán aplicar su secuencia automática como entradas del mando, frame a frame, y publicarla en el catálogo de escenarios.
- **CA-10.12** La ROM deberá impedir que el personaje y los enemigos salgan de los límites del nivel. Los enemigos no empujarán al personaje, y la cámara se detendrá en los extremos del nivel.

### RF-11 — Catálogo de recursos sustituibles

- **CA-11.1** Cada release deberá publicar un catálogo de recursos gráficos y sonoros. Para cada recurso incluirá:
  - un identificador que no cambia entre releases mientras el recurso exista;
  - su tipo: sprite, metasprite, tile, plano, paleta, música, efecto o muestra;
  - su dominio: personaje, enemigo, fondo, HUD, conjunto de tiles, pantalla de título, música o efecto;
  - sus dimensiones o su duración;
  - la lista de escenarios donde aparece.
- **CA-11.2** Si dos escenarios muestran el mismo personaje, enemigo, fondo, HUD, música o efecto, entonces la ROM deberá usar en ambos el mismo recurso del catálogo.
- **CA-11.3** Cuando un recurso cambia de contenido entre releases, el catálogo deberá indicarlo, para que se puedan revisar los packs y los vectores de prueba que dependen de él.

### RF-12 — Resultados de referencia y verificación automática

- **CA-12.1** El repositorio deberá mantener un catálogo de escenarios, anexo de esta spec (D-23). Para cada escenario indicará:
  - identificador y `scenario_id`;
  - objetivo;
  - estado inicial y semilla;
  - representación esperada;
  - si tiene modo manual;
  - secuencia de entradas desde el encendido;
  - secuencia automática;
  - frames de control;
  - reglas de esta spec que ejercita.
- **CA-12.2** Cada escenario deberá tener resultados de referencia aprobados, obtenidos en la versión fijada de Genesis Plus GX, en NTSC y en inglés. Para cada frame de control incluirán:
  - imagen;
  - memoria de vídeo, tabla de sprites y paletas;
  - variables públicas;
  - flujo de escrituras de audio desde el frame de control anterior;
  - en los escenarios que lo declaren, el delta de memoria de vídeo del frame: qué bloques y filas de 4 bytes cambiaron respecto al frame anterior.
- **CA-12.3** Cuando se abre o actualiza un PR, y de nuevo tras fusionarlo en la rama principal, la verificación automática deberá ejecutar todos los escenarios en Genesis Plus GX. Bloqueará la fusión si:
  - algún resultado difiere de la referencia;
  - algún escenario no tiene referencia;
  - `lag_frames` es distinto de 0;
  - la ejecución no se completa.
- **CA-12.4** Las referencias solo deberán crearse o cambiar en un PR aprobado por una persona distinta de su autor. El PR deberá incluir:
  - la imagen antes y después de cada frame de control afectado;
  - las diferencias de memoria de vídeo, RAM y flujo de audio;
  - una grabación escuchable si cambia el audio;
  - la justificación del cambio.
- **CA-12.4.1** Si un PR cambia referencias sin incluir los archivos de evidencia de cada referencia cambiada, entonces la verificación automática deberá bloquearlo. La validez del contenido la juzga quien aprueba.
- **CA-12.5** La verificación deberá ejecutar también todos los escenarios en la versión fijada de Tessera y publicar las diferencias con Genesis Plus GX como informe. Las diferencias no bloquean, pero que la ejecución en Tessera no se complete sí bloquea.
- **CA-12.6** Las versiones de Genesis Plus GX y de Tessera usadas como oráculo deberán estar fijadas y registradas junto a las referencias. Cambiar cualquiera de ellas es un cambio de referencias y sigue CA-12.4.
- **CA-12.7** Cada regla de comportamiento de RF-02, RF-03, RF-05, RF-07, RF-09 y RF-10, y cada caso límite de la sección 6, deberá estar cubierto en el catálogo por al menos una secuencia automática. Las excepciones serán solo los casos que dependen del hardware o de la región, marcados como verificación manual en la lista de comprobación de la release.

### RF-13 — Compilación reproducible y release

- **CA-13.1** La ROM deberá poder compilarse desde un checkout limpio con comandos documentados y todas las herramientas y dependencias fijadas en versión.
- **CA-13.2** Cuando se compila dos veces el mismo commit con el entorno fijado, el resultado deberá ser una ROM idéntica byte a byte. La verificación automática lo comprobará en cada PR.
- **CA-13.3** Cada release deberá incluir:
  - la ROM y sus sumas SHA-256;
  - los símbolos de depuración;
  - el mapa de memoria;
  - el catálogo de recursos y el de escenarios, con sus secuencias;
  - el informe de diferencias de Tessera;
  - el informe de uso de la ROM por categoría (RNF-02);
  - la documentación de controles.
- **CA-13.4** La release solo deberá publicarse si pasan la compilación, las comprobaciones de formato y análisis estático, la reproducibilidad, la verificación contra las referencias y la comprobación de procedencia de los assets.
- **CA-13.5** La ROM deberá distribuirse solo como release del repositorio propietario.
- **CA-13.6** La documentación pública de la release deberá indicar que AYTHER Homebrew es la única excepción aprobada a BYOR y explicar por qué: es una ROM propia de AYTHER con licencia abierta.

### RF-14 — Procedencia y licencia de los assets

- **CA-14.1** Cada asset de la ROM, incluida la fuente de texto, deberá tener un registro de procedencia con:
  - autor y fecha;
  - herramienta o método de creación;
  - licencia;
  - archivo fuente editable, si existe;
  - una declaración de originalidad firmada por el autor.
- **CA-14.2** Los assets propios deberán publicarse bajo CC0 1.0 y el código propio bajo MIT.
- **CA-14.3** Si un asset carece de registro de procedencia, de declaración de originalidad o tiene una licencia distinta de las permitidas, entonces la verificación automática deberá fallar.
- **CA-14.4** Ningún asset deberá copiar, derivar de ni imitar personajes, escenarios, música o estilo distintivo de juegos comerciales, incluidos Golden Axe y las referencias visuales de la propuesta. Lo verifica quien aprueba el PR que añade o cambia el asset, contrastándolo con la declaración de originalidad.

### RF-15 — About

- **CA-15.1** La ROM deberá mostrar en About la versión, el identificador de compilación, los créditos, las licencias del código y de los assets y la dirección pública de la documentación.
- **CA-15.2** La ROM deberá indicar en About que es una ROM de referencia del ecosistema AYTHER y que funciona de forma independiente.

## 5. Requisitos no funcionales

| ID | Requisito |
| -- | --------- |
| RNF-01 | **Plataforma.** Mega Drive / Genesis NTSC a 60 Hz, resolución de 320 × 224 (modo de 40 columnas), mando de tres botones en el puerto 1. Este modo es obligatorio porque la detección de sprites de AYTHER lo asume. |
| RNF-02 | **Presupuesto de ROM.** La ROM no deberá superar 1 MiB, y la muestra PCM no superará 64 KiB. Cada release publicará cuánto ocupan código, gráficos, música, efectos y muestra, y cuánto queda libre. |
| RNF-03 | **Presupuesto de tiempo.** `lag_frames` deberá valer 0 en todos los escenarios, también con la carga máxima declarada (8 entidades en SYS-03 y 2 enemigos en la escena jugable). |
| RNF-04 | **Presupuesto de vídeo.** Como máximo 80 sprites por frame y 20 por línea (CA-06.13). |
| RNF-05 | **Arranque.** La pantalla de título deberá aparecer como máximo 2 s después del encendido en el emulador de referencia, sin contar la pantalla de licencia de las consolas con TMSS. |
| RNF-06 | **Compatibilidad.** Genesis Plus GX (el fork) es obligatorio y bloqueante. La ROM deberá funcionar también en el Genesis Plus GX estándar, comprobado en la lista manual de la release. Tessera se ejecuta siempre: la ejecución debe completarse, pero sus diferencias solo se informan (CA-12.5). El hardware original y otros emuladores son deseables, pero no bloquean. |
| RNF-07 | **Independencia.** La ROM no deberá contener código, marcas ni comportamientos que dependan de que la ejecute AYTHER. |
| RNF-08 | **Versionado.** La ROM sigue versionado semántico. Llevan versión semántica propia, porque los consumen otros repositorios (principio 5): <br>• el mapa de memoria (CA-09.4); <br>• el catálogo de recursos; <br>• el catálogo de escenarios; <br>• el formato de las secuencias de entradas; <br>• el formato de los resultados de referencia. |
| RNF-09 | **Formatos verificables.** Cada formato de RNF-08 deberá tener una definición publicada, y la verificación automática comprobará que los archivos de cada release la cumplen. La verificación entre consumidores corresponde a las specs de cada consumidor (D-1). |
| RNF-10 | **Datos duraderos del repositorio.** Las referencias, los catálogos y las secuencias son datos duraderos (principio 8). Cuando cambie su formato, el cambio deberá incluir la migración de los datos existentes y una prueba de esa migración. La ROM no guarda datos entre sesiones. |
| RNF-11 | **Separación verificable.** Las reglas de juego y de navegación (daño, derrota, finalización, límites, entidades, pausa, combinaciones de botones) deberán poder verificarse sin generar vídeo ni audio, además de con la ROM completa (principio 2). |
| RNF-12 | **Medir las optimizaciones.** Toda optimización deberá acompañarse de mediciones reproducibles antes y después, sobre `lag_frames` o sobre el uso de ROM (principio 4). |
| RNF-13 | **Idioma.** Código, identificadores y comentarios en inglés. Documentación interna (specs y planes) en español. Documentación pública de la release en inglés, con versión en español. Textos de la ROM en inglés por defecto, con español disponible (principio 9). |
| RNF-14 | **Calidad.** El repositorio exige formato, análisis estático, compilación y revisión. CI bloquea si falla cualquier comprobación obligatoria (principios 3 y 7). |
| RNF-15 | **Documentación del stack.** El repositorio documenta herramientas, versiones (emuladores de oráculo incluidos) y comandos reproducibles de instalación, compilación, pruebas y release (principio 6). |
| RNF-16 | **Legibilidad.** El texto usa una fuente de 8 × 8 píxeles, en un color de primer plano y otro de fondo con al menos 3 niveles de diferencia de brillo en cada componente, y sin solaparse con sprites. |

## 6. Casos límite

| # | Situación | Comportamiento esperado |
| - | --------- | ----------------------- |
| CL-01 | Botones pulsados durante el arranque | Se ignoran hasta que se sueltan (CA-03.8). |
| CL-02 | Direcciones opuestas pulsadas a la vez | Se anulan entre sí: el eje cuenta como no pulsado. SYS-01 muestra ambas pulsadas. |
| CL-03 | Mando de seis botones conectado | La ROM funciona como con uno de tres botones. X, Y, Z y Mode no tienen efecto. |
| CL-04 | Ningún mando conectado, o mando desconectado a mitad de un escenario | Se trata como si no hubiera ningún botón pulsado y no queda ninguna acción enganchada. Al reconectar, el mando vuelve a funcionar. |
| CL-05 | Mando solo en el puerto 2, o periférico que no es un mando en el puerto 1 | El puerto 2 se ignora. Con otro periférico, la entrada no está definida, pero la ROM no se bloquea. |
| CL-06 | Botón de reset de la consola | Se reinicia limpiamente en la pantalla de título, en inglés y sin restos de la sesión anterior. |
| CL-07 | Salir de un escenario mientras suena música o un efecto | Se aplica CA-03.6, sin notas colgadas. |
| CL-08 | Reiniciar un escenario a mitad de su secuencia automática | La secuencia vuelve a empezar. El estado del escenario, a lo largo de toda la secuencia, es idéntico al de una ejecución abierta desde la lista. |
| CL-09 | Reiniciar con la escena jugable en pausa | La escena se reinicia sin pausa. |
| CL-10 | Entrar en un escenario con Start mantenido, o con el botón de confirmar aún pulsado | Se ignoran hasta que se sueltan (CA-03.8): no hay salida, ataque ni pausa. |
| CL-11 | A pulsado antes que Start en la escena jugable | A ataca. Al soltar Start se activa la pausa y no hay salida (CA-10.1.1). |
| CL-12 | Start + A o Start + C en un menú o lista | No tienen efecto. Se vuelve con B (CA-02.4). |
| CL-13 | Crear una novena entidad en SYS-03 | Se rechaza, se indica en pantalla y el estado no cambia. |
| CL-14 | Una herramienta externa escribe un valor fuera de rango | Se ajusta al límite más cercano (CA-09.7). |
| CL-15 | Escritura externa en una variable de solo lectura (por ejemplo, `game_state` en un valor incoherente) | La ROM la ignora y la reescribe en el frame siguiente (CA-09.6). |
| CL-16 | Escritura externa durante el modo automático | El determinismo de CA-05.6 deja de estar garantizado para esa ejecución. La ROM no se bloquea. |
| CL-17 | Restaurar un estado guardado de otro escenario, durante una secuencia automática o de otra versión de la ROM | La ROM sigue desde el estado restaurado. Es responsabilidad del emulador y no se considera defecto de la ROM. |
| CL-18 | Contadores en su valor máximo | `frame_counter` y `game_frames` vuelven a 0 sin fallo. `lag_frames` y el contador de repeticiones de AUD-07 se quedan en su máximo. `animation_frame` recorre las poses de forma cíclica. |
| CL-19 | Golpe mutuo en el mismo frame, o derrota en el mismo frame que el último movimiento | Se aplican CA-10.4.2 y CA-10.6.3. |
| CL-20 | Daño superior a la vida restante | La vida se queda en 0 (CA-10.4.1). |
| CL-21 | Todos los enemigos derrotados, o el objeto recogido, antes de completar los movimientos | La escena sigue en curso. Ningún movimiento necesita un enemigo, así que siempre se puede completar. |
| CL-22 | Personaje contra un límite del nivel | No lo atraviesa ni lo empujan, y la cámara se detiene en el extremo (CA-10.12). |
| CL-23 | Start durante la pausa, en las pantallas de fin o derrota, o en modo automático | Pausa y reanuda; se ignora en fin y derrota (CA-10.8.1) y en modo automático (CA-05.3). |
| CL-24 | Un efecto lanzado en cada frame, o mientras otro suena en el mismo canal | Se corta y vuelve a empezar (CA-07.13). |
| CL-25 | Cambio de pista durante un efecto, con el audio silenciado o varias veces en el mismo frame | El efecto sigue sonando. La pista nueva empieza silenciada si el audio lo estaba, y gana la última petición (CA-07.14). |
| CL-26 | Scroll más allá del tamaño del plano en VID-07 | La imagen se repite sin saltos (CA-06.7.3). |
| CL-27 | Los tres planos ocultos en VID-06 | Solo se ve el color de fondo (CA-06.6.3). |
| CL-28 | La ROM se ejecuta en una consola o emulador PAL | Aplica CA-01.7 y CA-01.8. La verificación automática configura el emulador en NTSC de forma explícita. |
| CL-29 | Consola con TMSS o de región japonesa | Arranca, porque la cabecera supera la comprobación de licencia y declara todas las regiones (CA-01.4 y CA-01.9). |
| CL-30 | La verificación no llega a ejecutarse (fallo de infraestructura) | Se informa como «no ejecutado», distinto de «diferencia», y bloquea igualmente (CA-12.3 y CA-12.5). |
| CL-31 | Escenario nuevo sin referencia | La verificación bloquea hasta que exista una referencia aprobada (CA-12.3). |
| CL-32 | Cambio de versión del emulador de referencia | Es un cambio de referencias (CA-12.6). |

## 7. Fuera de alcance

- El pack HD de referencia (`.ay`) y sus fuentes. Irá en una spec del SDK.
- La validación de la ROM en Engine, Runtime, Play CE, SDK y Lab, la verificación de los formatos publicados por parte de esos consumidores y los tutoriales de esos productos. Cada uno tendrá su spec en su repositorio.
- El registro y la corrección de los defectos de Tessera que muestre el informe de CA-12.5. Se gestionan en el repositorio de Tessera.
- Los vectores de prueba de identidades AYTHER y las pruebas de regresión del Engine que usen la ROM.
- La inclusión de la ROM en instaladores o bibliotecas de otros productos.
- El arte y la música finales con la dirección artística medieval fantástica.
- El modo multijugador o cooperativo, la selección de personaje, los jefes, varios niveles, el inventario y la progresión.
- La IA avanzada, las cinemáticas y el editor de niveles.
- La persistencia mediante SRAM.
- La compatibilidad PAL certificada, Sega CD, 32X y otros sistemas.
- Las funciones propias del mando de seis botones (X, Y, Z y Mode) y el segundo mando.
- Las pruebas de saturación del hardware y los escenarios que superan sus límites a propósito.
- La validación en hardware original como requisito bloqueante.

## 8. Criterios de finalización

La ROM v0.1.0 se considera terminada cuando:

1. Se cumplen todos los criterios de aceptación de RF-01 a RF-15 y todos los casos límite de la sección 6.
2. Los 11 escenarios de vídeo, los 9 de audio, los 8 de sistema y los 2 de la escena jugable están en el catálogo con su secuencia automática y sus resultados de referencia aprobados.
3. La matriz de cobertura de CA-12.7 no tiene reglas sin secuencia, salvo las excepciones manuales listadas.
4. DEMO-01 completa la escena dentro del rango de duración y DEMO-02 termina en derrota, y ambas coinciden con su referencia.
5. La verificación automática pasa en verde en la rama principal: compilación, formato, análisis estático, reproducibilidad, referencias en Genesis Plus GX, ejecución completa en Tessera, procedencia de assets, formatos publicados y `lag_frames` a 0.
6. La release pública contiene todos los entregables de CA-13.3, incluido el informe de Tessera.
7. La documentación interna está en español y la documentación pública de la release en inglés con versión en español. Juntas cubren compilación, controles, escenarios, mapa de memoria, catálogo de recursos, procedencia de assets y la excepción a BYOR (D-8).
8. La lista de comprobación manual de la release está completa en el Genesis Plus GX estándar, en inglés y en español: recorrido de todos los escenarios en modo manual, la escena jugable y los casos que dependen del hardware o la región.

## 9. Dudas abiertas

No quedan dudas abiertas. Las decisiones D-17 a D-25 se tomaron durante la revisión QA y se aprueban junto con la spec.

### Historial

- **DA-01 a DA-11:** resueltas en la clarificación (D-8 a D-16, D-5 y renombrado de la carpeta).
- **Revisión QA del 2026-11-30:** se resolvieron los 59 hallazgos:
  - **Ambigüedades:** glosario, decisiones D-17 a D-25, tabla de RF-09, tabla de RF-10, términos de control de audio y CA-12.6.
  - **Contradicciones:** CA-01.3, CA-03.4, CA-04.3, CA-05.3, CA-05.7, CA-10.9, CA-10.10, CA-08.5 y la revisión de D-5, D-12 y RNF-06.
  - **Casos límite:** CL-04 a CL-32.
  - **Constitución:** CA-12.7, RNF-02 a RNF-04 y RNF-08 a RNF-16.
