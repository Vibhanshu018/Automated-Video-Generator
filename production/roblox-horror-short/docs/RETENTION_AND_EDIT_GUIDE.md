# Retention plan + post-production guide

## 1. Why people will keep watching (and what each beat is doing)

| Window | Viewer question | Device | Where it's implemented |
|---|---|---|---|
| 0.0–2.0 s | "What is this?" | 4-card kinetic title, no logo, sub-bass hit, **no greeting** | `_overlay_ui` title block |
| 2.0–6.4 s | "Why only one player?" | unanswered premise + a 3 AM timestamp badge | shot 1 |
| 6.4–9.2 s | "What game is this?" | join dialog: `abandoned_hospital_v7 · 1/12 players` | shot 2 |
| 9.2–13.3 s | "Is that him?" | the avatar is *visible* but tiny — pattern recognition reward | shot 3 |
| 13.3–17.6 s | "Why isn't he moving?" | long lens, zero animation, 4.3 s of nothing | shot 4 |
| 17.6–21.3 s | "Wait — the list says **1**?" | list opens on top of the avatar; the number is the text | shot 5 |
| 21.0–23.0 s | "WHERE DID HE GO" | the reveal cut: empty hall, 1.4 s whisper | shot 6 |
| 23.0–26.6 s | "What did the chat say" | diegetic chat bubble appears in-world | shot 7 |
| 26.6–28.1 s | — | **1.5 s of engineered silence.** Retention spike: viewers lean in | shot 8 |
| 28.1–31.7 s | "Is something behind him?" | 180° whip pan, then nothing | shot 9 |
| 31.7–34.6 s | "Why am I still playing?" | chat echoes the viewer's own thought | shot 10 |
| 34.6–39.4 s | "He can't leave" | UI failure — the scariest modern horror idea | shot 11 |
| 39.4–42.7 s | "SOMETHING IS THERE" | light dies, riser, 2 s of near-black | shots 12–13 |
| 42.75 s | — | **the scare** (only one in the whole video — scarcity = impact) | shot 14 |
| 43.4–43.9 s | — | total silence. No sound after the hit. | master mute |
| 44.0–50.5 s | "what did he just say" | the twist line, delivered flat | shot 16 |
| 50.5–52.4 s | "wait, re-read that" | twist card | shot 17 |
| 52.4–56.5 s | — | end card that mirrors the hook, so replays feel intentional | shot 18 |

**Rules this edit follows**
- A new piece of information every 3.5–5.5 s. Never two information beats in one shot.
- Exactly **one** jump scare, at 75 % of the runtime.
- Nothing is explained. The narration only *reports*; the picture supplies the horror.
- Every calm shot is followed by a tighter one (FOV 72 → 70 → 46 → 58 → 72 → 52).
- The last spoken word ("player") has 1.9 s of runway before the card.

## 2. Editing this in Premiere / Resolve / CapCut

The MP4 is already cut. If you want to re-edit:

1. Import `out/horror_short_1080x1920.mp4` **and** keep `assets/audio/*.wav` stems.
2. Set the sequence to 1080×1920, 30 fps, Rec.709.
3. Drop the stems on four tracks (`narration`, `music`, `ambience`, `sfx`) so you can
   re-balance; the reference mix is the first thing you match.
4. Captions: import `out/horror_short.srt`. In Resolve use the ASS version
   (`out/horror_short.ass`) — it already carries the red keyword styling and Anton.
5. Colour: apply a LUT-free grade — lift shadows toward `#0B0E14`, crush below 0.02,
   +6 saturation in reds only, vignette 0.4, grain 1.6 %.
6. If you replace a shot with an AI plate, keep the same cut point and nudge ±2 frames only.

## 3. Platform notes

| Platform | Change |
|---|---|
| YouTube Shorts | upload as-is; first frame already carries the title |
| Instagram Reels | the burned captions clear the UI at y≤1650; no change |
| TikTok | move the burned captions up by 60 px if you re-export (TikTok's caption bar is taller) |
| X / Twitter | add `#roblox #horror` in the post, not the video |
| Discord / Reddit | trim the first 0.3 s black so autoplay shows the corridor, not a black rectangle |

## 4. Series plan (if this performs)

Each episode keeps the format and changes one rule:

1. **Ep. 2** — "The server had two players. I only ever saw one."
2. **Ep. 3** — "I rejoined the same server. My old character was still standing there."
3. **Ep. 4** — "The player list shows *my* username. Twice."
4. **Ep. 5** — "I finally left. It says I'm still online."

Reuse: same map, same stems (re-time `T`/`VO_START`), new VO lines, new chat text.
The engine already supports a second face style and a "door open" variant
(see `docs/SHOTLIST.md` → Coverage alternatives).
