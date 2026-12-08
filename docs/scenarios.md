# Catálogo de escenarios

Total de escenarios: **30**

| ID | Num | Objetivo | Modo | Frames de control | Cobertura |
| -- | --- | -------- | ---- | ----------------- | --------- |
| `VID-01` | 1 | Display all 16 hardware sprite sizes (1x1 to 4x4 tiles) | Manual + Automático | `1` | `CA-06.1.1`, `CA-06.1.2`, `CA-06.12`, `CA-06.13` |
| `VID-02` | 2 | Hero metasprite movement and symmetric H-flip orientation | Manual + Automático | `1, 45` | `CA-06.2.1`, `CA-06.2.2`, `CA-05.2` |
| `VID-03` | 3 | Same 2x2 sprite pattern rendered with all 4 palettes | Manual + Automático | `1` | `CA-06.3.1`, `CA-06.3.2`, `CA-06.12` |
| `VID-04` | 4 | Same asymmetric sprite without flip, H flip, V flip, and H+V flip | Manual + Automático | `1` | `CA-06.4.1`, `CA-06.4.2`, `CA-06.12` |
| `VID-05` | 5 | Individual tiles, single repeated tile in VRAM, and 4-step animated tile | Manual + Automático | `1, 20` | `CA-06.5.1`, `CA-06.5.2` |
| `VID-06` | 6 | Independent toggle of BG_A, BG_B, WINDOW, and background-only view | Manual + Automático | `1, 45` | `CA-06.6.1`, `CA-06.6.2`, `CA-06.6.3`, `CL-27`, `CA-05.2` |
| `VID-07` | 7 | H-scroll (plane, 3-speed strip, line), V-scroll (plane, 16px col), wrap | Manual + Automático | `1, 20, 150` | `CA-06.7.1`, `CA-06.7.2`, `CA-06.7.3`, `CL-26`, `CA-05.2` |
| `VID-08` | 8 | Same animation played simultaneously at 1, 4, and 8 frames per step | Manual + Automático | `8, 16, 24` | `CA-06.8.1`, `CA-06.8.2` |
| `VID-09` | 9 | All 8 priority combinations (sprite/BG_A/BG_B) and overlapping SAT order | Manual + Automático | `1` | `CA-06.9.1`, `CA-06.9.2` |
| `VID-10` | 10 | Shared HUD layout with per-digit VRAM delta on score/health/move updates | Manual + Automático | `1, 11` | `CA-06.10.1`, `CA-06.10.2` |
| `VID-11` | 11 | Full-screen title backdrop without added text | Manual + Automático | `1` | `CA-06.11.1`, `CA-06.12`, `CA-05.4`, `CA-05.6` |
| `AUD-01` | 12 | Play and stop music track M-01 via Echo | Manual + Automático | `12, 36` | `CA-07.1.1`, `CA-07.2`, `CA-07.7` |
| `AUD-02` | 13 | Play and stop music track M-02 via Echo | Manual + Automático | `12, 36` | `CA-07.1.2`, `CA-07.2`, `CA-07.7` |
| `AUD-03` | 14 | Switch directly between M-01 and M-02 without glitches | Manual + Automático | `8, 20` | `CA-07.9`, `CA-07.10` |
| `AUD-04` | 15 | Verify mute persists across track switch while BGM advances silently | Manual + Automático | `6, 14, 21, 30` | `CA-07.8`, `CA-07.9` |
| `AUD-05` | 16 | Play PSG noise SFX-01 and PSG tone SFX-02 | Manual + Automático | `10, 24` | `CA-07.3`, `CA-07.4` |
| `AUD-06` | 17 | Play FM5 SFX-03 and SFX-04 with interruption and cut | Manual + Automático | `8, 17, 25` | `CA-07.5`, `CA-07.6.1`, `CA-07.6.2`, `CA-07.11` |
| `AUD-07` | 18 | Verify M-01 loop counter increments on loop boundary | Manual + Automático | `10, 146` | `CA-07.12` |
| `AUD-08` | 19 | Play and stop 8-bit PCM sample SFX-05 on FM6/DAC | Manual + Automático | `10, 25` | `CA-07.13` |
| `AUD-09` | 20 | Overlap M-01 BGM with PSG, FM5, and PCM SFX concurrently | Manual + Automático | `6, 14, 24, 34` | `CA-07.14` |
| `SYS-01` | 21 | Display real-time controller 1 state including simultaneous L+R and Start | Manual + Automático | `8, 18` | `CA-08.1.1`, `CA-08.1.2`, `CL-02` |
| `SYS-02` | 22 | Display all 18 public RAM variables and allow bounded RW editing | Manual + Automático | `2, 26` | `CA-08.2.1`, `CA-08.2.2`, `CA-09.7`, `CL-14`, `CL-15`, `CL-16` |
| `SYS-03` | 23 | Spawn, move, flip, and delete up to 8 enemy entities, rejecting the 9th | Manual + Automático | `10, 39` | `CA-08.3.1`, `CA-08.3.2`, `CA-08.3.3`, `CL-13` |
| `SYS-04` | 24 | Cycle through all 7 game_state values with distinct name and background color | Manual + Automático | `1, 8, 14, 20, 26, 32, 38` | `CA-08.4.1`, `CA-09.5` |
| `SYS-05` | 25 | Display frame_counter, game_frames, and lag_frames with simulated pause | Manual + Automático | `6, 15, 24` | `CA-08.5.1`, `CA-08.5.2`, `CA-08.5.3` |
| `SYS-06` | 26 | Execute deterministic PRNG sequence and display non-global CRC-32 signature | Manual + Automático | `20, 50` | `CA-08.6.1`, `CA-08.6.2`, `CA-05.5` |
| `SYS-07` | 27 | Render per-frame moving sprite, counter, and alternating audio notes | Manual + Automático | `5, 15, 25` | `CA-08.7.1`, `CL-17` |
| `SYS-08` | 28 | Display spr.enemy in enemy (enemy_count=1) and decor (enemy_count=0) contexts | Manual + Automático | `5, 15` | `CA-08.8.1`, `CA-08.8.2`, `CA-11.2` |
| `DEMO-01` | 29 | Full playable demo run defeating 3 enemies, collecting item, and completing all 4 moves | Manual + Automático | `30, 200, 425, 1200, 1840` | `CA-10.1`, `CA-10.2`, `CA-10.2.1`, `CA-10.2.2`, `CA-10.3`, `CA-10.4`, `CA-10.5`, `CA-10.6`, `CA-10.6.1`, `CA-10.6.2`, `CA-10.9`, `CA-10.11`, `CA-10.12` |
| `DEMO-02` | 30 | Auto-only defeat run taking hits until player_health reaches 0 (DEMO_DEFEAT) | Solo automático | `50, 420` | `CA-02.6`, `CA-02.7`, `CA-10.7`, `CA-10.10`, `CA-10.11` |
