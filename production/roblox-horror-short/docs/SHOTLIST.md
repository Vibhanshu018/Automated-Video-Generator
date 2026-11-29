# Shot list — "I Joined a Roblox Server With Only One Player…"

Cut 30 fps. All shot boundaries are also in `build/director.py` (`T` dict).
`FOV` is vertical field of view in degrees; the world is in "studs" (1 stud ≈ 0.28 m).

| # | In | Out | Shot | FOV | Camera path | Lighting | Key action | Audio cue |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.30 | Black | — | — | — | title beat | drone in |
| 1 | 0.30 | 6.40 | Hook — corridor wide | 70 | x 0.9→1.1, z 3.2→4.8, micro-shake | flashlight 0.9, panels | avatar far down hall; 4 title cards | heartbeat 54 |
| 2 | 6.40 | 9.15 | Lobby — CRT bank | 72 | yaw 180°, x 0, z −5.2→−4.85 | CRT green + lobby light | join dialog `1/12 players` | join chime, fans |
| 3 | 9.15 | 13.30 | Corridor — list open | 70 | z 12.4→14.4 | flashlight 1.0 | player list shows **1** | footsteps 100 |
| 4 | 13.30 | 17.60 | Long-lens on the still avatar | 46→43 | z 16.6→18.0 | flashlight 1.5 | head tilt 0.02 rad only | drone rise |
| 5 | 17.60 | 21.00 | Player list / avatar | 45 | z 18.0 | flashlight 1.5 | list **1 → 0**, row corrupts | sub drop |
| 6 | 21.00 | 23.00 | **Empty hall** | 58 | z 21.0, +30 % shake | flashlight 1.0 | avatar is gone | 48 Hz boom |
| 7 | 23.00 | 26.60 | Over-shoulder walk | 66 | z 24.6→25.1 | flashlight 0.85 | chat 1 appears | door creak, blip |
| 8 | 26.60 | 28.10 | **Silence hold** | 62→58 | static | flashlight 0.7 | nothing | inhale only |
| 9 | 28.10 | 31.70 | **180° whip pan** | 72 | yaw 0→π in 0.70 s, roll 0.05→0 | flashlight 0.95 | empty behind you | whip whoosh |
| 10 | 31.70 | 34.60 | Chat 2 | 70 | z 25.0→25.6 | flashlight 0.85 | `WHY ARE YOU STILL PLAYING?` | blip + boom |
| 11 | 34.60 | 39.40 | Leave menu | 68 | z 24.4→24.0, yaw wobble | flashlight 0.8 | cursor → Leave, 10 clicks, `CONNECTION LOST` | clicks, buzz |
| 12 | 39.40 | 41.30 | Pan back, light dying | 74 | yaw π→0 fast | flashlight 1.0→0 | riser | riser 3.35 s |
| 13 | 41.30 | 42.75 | Near-black | 58 | shake ×2.6 | **all practicals off** | 2 s of dread | breath, riser top |
| 14 | 42.75 | 43.38 | **JUMP SCARE** | 52 (44 in) | snap, shake 0.04 | cold top + crimson rim, **no flashlight** | void head fills frame | **stinger** |
| 15 | 43.38 | 43.95 | **BLACK** | — | — | — | — | **digital silence** |
| 16 | 43.95 | 50.50 | Aftermath corridor | 70 | z 3.4→3.9 | flashlight 0.85 | list **0**, twist line | 36 Hz boom |
| 17 | 50.50 | 52.40 | Twist card | — | 3 % scale punch | — | "THERE WAS NEVER / ANOTHER PLAYER" | boom + half stinger |
| 18 | 52.40 | 56.50 | End card → fade | — | — | — | title + "0 PLAYERS ONLINE" | riser, tail |

## Continuity rules
1. The avatar is **never** animated except a 0.02 rad head tilt in shot 4.
2. Once shot 6 begins, no avatar may appear again — including the aftermath.
3. The player-list count and the on-screen chat are the only "text" that lies.
4. Flashlight is the only motivated key light; if it's off, the frame should be
   nearly black (except for the practicals' glow).
5. Every hard cut lands on a beat of the heartbeat or a sub hit.

## Coverage alternatives (if a shot doesn't land)
- **Shot 4 too slow?** Cut 1.2 s from the front and keep the head tilt.
- **Scare too early?** Move `T["scare_in"]` to 43.1 and extend shot 13 — but then
  move `T["black_in"]` with it, or the stinger will play over the aftermath.
- **Need a second scare for a series?** Use the "door at the end of the hall is
  now open" variant: same corridor, `far door` rotation 0.35 rad, no monster.
