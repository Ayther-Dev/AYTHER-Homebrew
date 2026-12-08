# Mapa de memoria pública (v1.0.0)

- Bloque base: `0xFF0000` (256 bytes)
- Versión de esquema: `1.0.0`

| Nombre | Dirección | Tamaño | Tipo | Acceso | Rango | Reposo | Valores enumerados | Significado |
| ------ | --------- | ------ | ---- | ------ | ----- | ------ | ------------------ | ----------- |
| `game_state` | `0xFF0000` | 1 B | `uint8` | `ro` | `0..6` | `1` | `TITLE=0`, `MENU=1`, `TEST=2`, `DEMO_PLAY=3`, `DEMO_PAUSE=4`, `DEMO_COMPLETE=5`, `DEMO_DEFEAT=6` | Global ROM state |
| `scenario_id` | `0xFF0001` | 1 B | `uint8` | `ro` | `0..255` | `0` | - | Active scenario ID from catalog (0 = none) |
| `player_x` | `0xFF0002` | 2 B | `int16` | `rw` | `-32768..32767` | `0` | - | Player horizontal position in pixels relative to level origin |
| `player_y` | `0xFF0004` | 2 B | `int16` | `rw` | `-32768..32767` | `0` | - | Player vertical position in pixels relative to level origin |
| `player_health` | `0xFF0006` | 1 B | `uint8` | `rw` | `0..8` | `8` | - | Player health points (0..8) |
| `player_action` | `0xFF0007` | 1 B | `uint8` | `ro` | `0..6` | `0` | `IDLE=0`, `WALK=1`, `RUN=2`, `ATTACK=3`, `JUMP=4`, `HIT=5`, `DEATH=6` | Player action state |
| `player_direction` | `0xFF0008` | 1 B | `uint8` | `ro` | `0..1` | `0` | `RIGHT=0`, `LEFT=1` | Player facing direction (0 = right, 1 = left) |
| `animation_frame` | `0xFF0009` | 1 B | `uint8` | `ro` | `0..255` | `0` | - | Current pose index in player animation |
| `enemy_count` | `0xFF000A` | 1 B | `uint8` | `ro` | `0..8` | `0` | - | Number of active enemy entities |
| `score` | `0xFF000C` | 4 B | `uint32` | `rw` | `0..99999999` | `0` | - | Player score |
| `rng_seed` | `0xFF0010` | 4 B | `uint32` | `rw` | `0..4294967295` | `0` | - | PRNG state |
| `frame_counter` | `0xFF0014` | 4 B | `uint32` | `ro` | `0..4294967295` | `None` | - | Total frames displayed since power-on (global) |
| `game_frames` | `0xFF0018` | 4 B | `uint32` | `ro` | `0..4294967295` | `0` | - | Active scenario frames excluding pause |
| `lag_frames` | `0xFF001C` | 2 B | `uint16` | `ro` | `0..65535` | `0` | - | Dropped frames in active scenario |
| `moves_done` | `0xFF001E` | 1 B | `uint8` | `ro` | `0..15` | `0` | - | Completed demo moves bitmask (bit0=walk, bit1=run, bit2=attack, bit3=jump) |
| `sprite_context` | `0xFF001F` | 1 B | `uint8` | `ro` | `0..2` | `0` | `NONE=0`, `ENEMY=1`, `DECORATION=2` | SYS-08 resource context (0=none, 1=enemy, 2=decoration) |
| `video_pal` | `0xFF0020` | 1 B | `uint8` | `ro` | `0..1` | `None` | - | 1 if console reports 50 Hz PAL video (global) |
| `language` | `0xFF0021` | 1 B | `uint8` | `ro` | `0..1` | `None` | `EN=0`, `ES=1` | Active language: 0=English, 1=Spanish (global) |
