# "I Joined a Roblox Server With Only One Player..." 
### Complete production bible — horror short for YouTube Shorts / Instagram Reels

**Runtime** 56.5 s · **Canvas** 1080 × 1920 (9:16) · **Frame rate** 30 fps
**Genre** Roblox horror / psychological thriller · **Language** English (US)
**Deliverables** MP4, SRT, ASS, WAV stems, this document, shot list, visual prompt pack

---

## 0. What was actually produced (and how)

| Element | Status | Notes |
|---|---|---|
| Original horror script | ✅ Section 2 | written for this brief |
| Narration (voice) | ✅ rendered | 10 VO takes + 2 whisper variants, deep male, en-US |
| Voice direction brief | ✅ Section 3 | copy-paste ready for any TTS or human VO |
| Music + SFX design | ✅ rendered | 100% synthesised (no sample libraries), 4 stems + master |
| Timestamped timeline | ✅ Section 6 | second-by-second, locked to the rendered VO |
| SRT subtitles | ✅ `out/horror_short.srt` | + styled `out/horror_short.ass` |
| Visual prompts for missing scenes | ✅ Section 7 | for Runway/Kling/Pika/Sora or stock shoot |
| **Final MP4** | ✅ `out/horror_short_1080x1920.mp4` | rendered by the pipeline in this folder |
| 3D gameplay footage | ✅ generated | original Roblox-style engine, `build/engine.py` |

**No Roblox assets, no copyrighted footage and no third-party music were used.**
Every frame is an original render of a procedurally built "abandoned clinic" map
with blocky R6-style characters, and every sound is synthesised by `build/audio.py`.
That matters for monetisation: the video is fully clearable.

> ⚠️ One honest limitation: this is *Roblox-style* gameplay rendered from scratch,
> not a capture from a real Roblox server. If your channel needs literal in-game
> capture, record the shot list in Section 6.5 inside Roblox Studio and drop the
> plates into the same edit — the timing and audio already fit.

---

## 1. Video specifications (as delivered)

| Spec | Value |
|---|---|
| Duration | 56.5 s (target 55–60 s ✅) |
| Aspect ratio | 9:16 ✅ |
| Resolution | 1080 × 1920 ✅ |
| Frame rate | 30 fps |
| Video codec | H.264 High, yuv420p, CRF 17, faststart |
| Audio | AAC 192 kbps, 48 kHz stereo, −14 LUFS |
| Safe zones | subtitles @ y≈1550 (above IG/TikTok UI), title @ y≈300 |
| Colour | cool shadows `+(-.014,-.004,+.032)`, crushed toe, warm practicals |
| Captions | Anton, uppercase, keyword words in `#FF3426` |

---

## 2. The script (final, as narrated)

**Logline** — A kid joins an empty Roblox horror server at 3 AM to find out who
the one other player is. By the time the server admits there is nobody there,
it is already too late.

**Cold open / hook (0.0 – 2.0 s)** — black screen, one line of white text, a
sub-bass swell. No logo, no "hey guys".

> **NARRATION (VO-1, 0.45 – 9.15 s)**
> I joined a Roblox server with only one player.
> Three A.M. Couldn't sleep... so I picked a random horror game.

> **NARRATION (VO-2, 9.70 – 17.58 s)**
> It said one player online. Just one.
> I found him at the end of the hall... standing completely still.

> **NARRATION (VO-3, 18.30 – 20.65 s)**
> So I checked the player list again.

> **NARRATION (VO-4, 21.30 – 22.70 s)** — *whispered*
> Zero players.

> **NARRATION (VO-5, 23.40 – 26.51 s)**
> Then the chat lit up.
> **"STOP LOOKING AT ME."** *(on-screen chat message, not spoken as a sound effect)*

> **NARRATION (VO-6, 28.10 – 30.40 s)** — *hushed*
> I turned around. Nobody.

> **NARRATION (VO-7, 31.70 – 33.31 s)** — *hushed*
> Why are you still playing? *(reads the new chat line out of fear)*

> **NARRATION (VO-8, 34.60 – 38.14 s)** — *tight*
> I hit leave. Nothing. The button wouldn't respond.

> **NARRATION (VO-9, 39.40 – 41.27 s)** — *whisper, almost swallowed*
> Something moved behind me.

> *(2.0 s of near-silence. Flashlight dies. Then the scare.)*

> **NARRATION (VO-10, 43.95 – 50.56 s)** — *flat, cold, final*
> Then I checked the player list again. And realized something.
> There had never been another player.

**The twist** is not that something was behind him. It is that the thing was never
a *player* — it was the server. That is why the player list always said one:
the one player was **you**, and something else was already inside the session.

### Why this structure retains
| Time | Retention device |
|---|---|
| 0–2 s | Title + sub-bass hit, no preamble. "Only one player" is an unsolved equation. |
| 2–9 s | Stakes + texture (3 AM, horror game). First micro-mystery: who is the one player? |
| 9–18 s | Pay-off of the hook: you *see* him, motionless. New question: why isn't he moving? |
| 18–23 s | Information flip: the list says **0**. The world contradicts itself. |
| 23–31 s | Chat horror + physical turn-around. Silence before the reveal. |
| 31–39 s | Escape attempt fails — the classic "no exit" beat. Rising panic. |
| 39–43 s | **Deliberate 2 s dead-air**, then the jump scare at 42.75 s. |
| 43–50 s | Cold aftermath + the real twist in the last spoken line. |
| 50–56.5 s | Card, then the loop-card (identical to the hook) so the video re-plays cleanly. |

---

## 3. Professional voice generation instructions

### 3.1 Direction (what was asked of the voice)
- **Type** deep male, late 20s, American English, natural conversational register
  (not "announcer", not "creepy movie trailer").
- **Placement** close mic, 6–10 cm, slight proximity warmth, audible breath.
- **Delivery arc**
  1. *Curious* (0–18 s): relaxed, half-smiling, telling a friend.
  2. *Confused* (18–26 s): shorter phrases, rising pitch on questions.
  3. *Scared* (26–39 s): quieter, faster, clipped, breaths between clauses.
  4. *Whisper* (39–42 s and the "zero players" line): air, not voice.
  5. *Cold/dead* (44–50 s): flat affect, no fear left — this is the twist voice.
- **Never** read stage directions. **Never** over-act the scare.
- **Silence** is part of the performance: leave 0.6 s before the scare.

### 3.2 Copy-paste TTS / VO prompt
```
Voice: deep male, 28–32, American English, intimate close-mic narration.
Tone: curious → nervous → terrified → hollow. Natural, unpolished, slight breathiness.
Pace: 140–150 wpm, with real pauses. Whisper the lines marked (whisper).
Do not read anything in brackets. Do not sound like a movie trailer.

1  (curious)  I joined a Roblox server with only one player. Three A.M.
              Couldn't sleep... so I picked a random horror game.
2  (uneasy)   It said one player online. Just one.
              I found him at the end of the hall... standing completely still.
3  (nervous)  So I checked the player list again.
4  (whisper)  Zero players.
5  (scared)   Then the chat lit up.
6  (hushed)   I turned around. Nobody.
7  (hushed)   Why are you still playing?
8  (tight)    I hit leave. Nothing. The button wouldn't respond.
9  (whisper)  Something moved behind me.
10 (cold)     Then I checked the player list again. And realized something.
              There had never been another player.
```

### 3.3 Post-chain used on the render (`build/audio.py → build_narration`)
1. High-pass 75 Hz + 95 Hz (remove rumble, keep chest).
2. Presence lift `+3.5 dB @ 2.2–5.2 kHz` for phone-speaker intelligibility.
3. De-ess `−3 dB @ 6–10 kHz`.
4. Envelope compression, ~4:1 soft knee, 20 ms attack / 200 ms release.
5. Short corridor plate reverb (1.1 s, 16 % wet) so it sits in the map.
6. Stem normalised to **−17 dBFS active RMS**, then sidechain-ducked into music.

---

## 4. Music & sound-effect requirements (and what was built)

All audio is synthesised by `build/audio.py` → `assets/audio/*.wav`
(stems are included so you can re-balance without re-rendering).

### 4.1 Music bed
| Element | Spec | Implementation |
|---|---|---|
| Drone | 36.7 Hz + 73.4 Hz detuned sines, low-passed 300 Hz | `build_music()` |
| Pad | filtered noise, 180–900 Hz, slow 0.07 Hz breathing | `build_music()` |
| Tension automation | 0.16 → 1.00 across the cut, drops to 0 at the scare | `tension()` |
| Heartbeat | 54 → 120 BPM accelerating, low-passed 220 Hz, ducks under VO | `build_music()` |
| Shimmer | 932/1174/1396 Hz, enters at 26 s, exits at 43 s | `build_music()` |

**Rule used:** music sits **−14 dB under the voice** whenever the narrator speaks,
and is only allowed to lead during (a) the hook, (b) the 39.4–42.7 s build, and
(c) the final card.

### 4.2 Ambience
Room rumble (LP 90 Hz), distant wind gusts, rain on glass, 60 Hz mains hum with
flicker automation, and PC-fan noise in the lobby (ducked out by 10.6 s).

### 4.3 Spot effects (cue sheet)
| Time | Effect | Why |
|---|---|---|
| 6.40 | join chime down + glitch | server handshake |
| 6.40–9.20 | footsteps, 86 BPM | you are walking into the lobby |
| 13.30–17.60 | footsteps, 100 BPM + cloth | approach shot |
| 21.00 | sub boom 48 Hz | the list flips to 0 |
| 23.55 | door creak, far end | space opens up |
| 25.10 | chat blip + **reversed/pitched VO whisper** | "STOP LOOKING AT ME" |
| 27.15 | single inhale | the silence beat |
| 31.86 | chat blip + sub boom + reversed whisper | "WHY ARE YOU STILL PLAYING?" |
| 35.55 ×10 | mouse clicks | the failing Leave button |
| 37.15 | error buzz + failure chime | the UI lies to you |
| 39.42 | 3.35 s riser (80 → 1500 Hz) | build |
| 41.05 | panic breath | pre-scare |
| **42.755** | **stinger**: 120→28 Hz bass drop, distorted saw cluster, noise slam | jump scare |
| 43.38–43.95 | **absolute silence** | the cut |
| 47.55 | 36 Hz boom | "0 players" lands |
| 50.52 | boom + half stinger | twist card |
| 52.45 | 1.6 s riser | loop point |

### 4.4 Mix rules baked in
- Narration ≥ **+20 dB above the bed** during speech (measured: +24.1 dB).
- Scare is the only element allowed to clip the limiter.
- 0.55 s of true digital silence after the scare — never fill it.
- Master: −14.5 dBFS RMS, peak 0.96, HPF 34 Hz, presence lift @ 2.8 kHz.

---

## 5. Visual direction (as delivered)

- **Set** original "abandoned clinic" Roblox-style map: 12-stud-wide corridor,
  tiled floor with grout + mould, concrete panels with drip streaks, ceiling
  light panels (alternating cold + sodium warm), lockers, gurney, wheelchair,
  pipes, blood-graffiti arrow, far door with a green exit screen.
- **Camera** first-person, ~5 studs eye height, hand-held micro-shake, deliberate
  push-ins on reveals, a 180° whip-pan on "I turned around".
- **Light** flashlight spot (54° core), practicals, volumetric-ish fog
  (`exp(-0.030 · d)`), bloom from emissive panels.
- **Grade** filmic ACES-ish curve, cool shadows, vignette, 1.6 % film grain.
- **UI** diegetic Roblox-style overlays: 3:00 AM badge, player list (1 → 0),
  chat lines, Leave menu with cursor, CONNECTION LOST strip.
- **Editing** 30 hard cuts, 14 glitch transitions (max 0.12 s), flash frame on the
  scare, cut to black, letterbox 26 px top/bottom.

---

## 6. Timestamped editing timeline

Legend — `CAM` camera · `LIGHT` lighting · `AUDIO` music/sfx · `TXT` subtitle
`TR` transition. All times in seconds.

### 6.1 Hook + join (0.00 – 9.15)
| Time | Visual | Narration | Audio | Cam / motion | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 0.00–0.30 | Black | — | drone fades in, sub swell | — | — | — |
| 0.30 | Glitch-in to corridor, flash frame | — | impact | — | — | glitch (0.10 s) |
| 0.55 | Title card 1 | "I joined a Roblox server…" | heartbeat starts 54 BPM | slow push 0.9→1.1 studs | **I JOINED A** | — |
| 1.05 | Title card 2 | | | | **ROBLOX SERVER** | — |
| 1.70 | Title card 3 | | | | WITH ONLY | — |
| 2.35 | Title card 4 (red) | "…with only one player." | | | **ONE PLAYER** | — |
| 5.15–5.60 | Title fades | "Three A.M." | hum flickers | | THREE A.M. | — |
| 6.40 | Cut: lobby, CRT bank | "Couldn't sleep…" | join chime, footsteps 86 BPM | yaw to face monitors | COULDN'T SLEEP… | glitch |
| 6.65 | Join dialog appears: `abandoned_hospital_v7 / Server: 1/12 players` | | PC fans | static | | — |
| 9.15 | Cut to corridor | | | | | glitch |

### 6.2 He is standing at the end of the hall (9.15 – 18.00)
| Time | Visual | Narration | Audio | Cam / motion | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 9.15 | Corridor, avatar silhouette at z=30 | "It said one player online." | footsteps stop, wind | push 12.4→14.4 | IT SAID ONE PLAYER ONLINE. | glitch |
| 9.40 | Player list slides in: **1** — Guest_4471 | | | static | | — |
| 11.81 | | "Just one." | | | JUST ONE. | — |
| 12.05 | List fades | | heartbeat 62 BPM | | | — |
| 13.30 | **Cut: closer**, 46 mm long lens, avatar at z=33.5 | "I found him at the end of the hall…" | footsteps 100 BPM | push 16.6→18.0 | I FOUND HIM AT THE END OF THE HALL… | glitch |
| 15.37 | Subject static, head tilt 0.02 rad | "…standing completely still." | sub drone rises | slow zoom, FOV 46→43 | STANDING COMPLETELY STILL. | — |
| 18.00 | Cut | "So I checked the player list again." | list blip | | SO I CHECKED THE PLAYER LIST AGAIN. | glitch |

### 6.3 The list says zero (18.00 – 23.00)
| Time | Visual | Narration | Audio | Cam / motion | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 18.00 | Player list opens: **1** | | | static, 60 mm | | — |
| 20.05 | Row corrupts → **0** + blank name, flickers | | sub drop | shake +30 % | | — |
| 21.00 | **Cut: avatar is GONE**, empty corridor | *(whisper)* "Zero players." | 48 Hz boom, heartbeat 70 | push-in, FOV 58 | **ZERO PLAYERS.** | glitch |
| 22.90 | Cut | "Then the chat lit up." | | | THEN THE CHAT LIT UP. | — |

### 6.4 Chat, turn, escape, scare (23.00 – 43.40)
| Time | Visual | Narration | Audio | Cam / motion | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 23.00 | Over-shoulder POV down hall | | door creak, footsteps 92 | walk 24.6→25.1 | | glitch |
| 25.10 | Chat box: `xX_D3AD_Xx: STOP LOOKING AT ME.` | | chat blip + reversed whisper | static | **STOP LOOKING AT ME.** | — |
| 26.60 | **Silence beat** — hold on empty hall | — | inhale only, drone pulls back | FOV 62→58 | | — |
| 28.10 | **180° whip pan** | "I turned around." | whip whoosh | 0.70 s, roll 0.05 rad | I TURNED AROUND. | — |
| 29.60 | Empty hall behind you | "Nobody." | | settle | **NOBODY.** | — |
| 31.70 | Chat: `WHY ARE YOU STILL PLAYING?` | "Why are you still playing?" | chat blip + boom + reversed | push 25.0→25.6 | **WHY ARE YOU STILL PLAYING?** | glitch |
| 34.60 | Pause menu opens, cursor moves to Leave | "I hit leave." | 10 mouse clicks | slow drift, 68 mm | I HIT LEAVE. | glitch |
| 36.05 | Click… nothing | "Nothing." | click, no transition | cursor jitter | **NOTHING.** | — |
| 37.10 | `CONNECTION LOST` strip | "The button wouldn't respond." | error buzz + fail chime | shake +40 % | THE BUTTON WOULDN'T RESPOND. | — |
| 39.40 | Pan back to hall, flashlight dims | "Something moved behind me." | riser 3.35 s | whip back, FOV 74 | **SOMETHING MOVED** | glitch |
| 41.30 | **Near black**, only fog visible | — | breath, riser top | FOV 58, heavy shake | | — |
| 42.75 | **JUMP SCARE** — void head fills frame, crimson eyes, torn grin | — | **stinger + 40 Hz boom** | snap to 52 mm, shake 0.04 | | flash frame, 3-frame glitch |
| 43.38 | **CUT TO BLACK** | — | **digital silence** | — | | hard cut |

### 6.5 Aftermath, twist, loop (43.95 – 56.50)
| Time | Visual | Narration | Audio | Cam / motion | Subtitle | Transition |
|---|---|---|---|---|---|---|
| 43.95 | Black → empty corridor (no avatar, ever) | "Then I checked the player list again." | drone returns quietly | static, 70 mm | THEN I CHECKED THE PLAYER LIST AGAIN. | glitch |
| 45.40 | Player list: **0**, corrupted row | | | slow push | | — |
| 47.55 | | "And realized something." | 36 Hz boom | | AND **REALIZED** SOMETHING. | — |
| 49.20 | Hall visibly empty — the implication lands | "There had never been another player." | music thins out | static | THERE HAD **NEVER** BEEN ANOTHER **PLAYER.** | — |
| 50.50 | **Card:** "THERE WAS NEVER / ANOTHER PLAYER" | — | boom + half stinger | 3 % scale punch | — | — |
| 52.40 | **End card** — title + "0 PLAYERS ONLINE" | — | riser | — | — | — |
| 55.80–56.50 | Fade to black | — | tail | — | — | loop |

### 6.6 Shot list for real Roblox capture (if you re-shoot)
1. `Roblox Studio → Baseplate → build/import` a 12×44 stud corridor, 11-stud ceiling.
2. Add 9 ceiling light panels; alternate `Color3(157,194,255)` / `(255,158,71)`.
3. Place an R6 dummy (no animations) at `z=33.5` facing the camera, **Anchored**.
4. Camera: `CameraType = Scriptable`, height 5.0 studs, FOV 46 for shot 4, 72 for shot 1.
5. Record at 1080×1920 / 60 fps in Studio's video recorder, then conform to 30 fps.
6. Capture the player list, chat and Leave menu as **real UI** (or use `ui.py` art).
7. **Never** animate the dummy. Its stillness is the scare.

---

## 7. Visual prompts for the missing scenes

Use these for Runway / Kling / Pika / Sora image-to-video, or as a shoot brief.
Keep the same look: 9:16, flashlight-led, fog, plastic materials, no HUD.

**P1 — Establishing corridor (hook)**
```
Vertical 9:16 cinematic frame, first-person view inside an abandoned hospital
corridor built from blocky plastic Roblox-style geometry. Long perspective, tiled
floor with grout and mould, concrete wall panels with water streaks, 9 ceiling
light panels receding, one warm sodium light among cold blue ones. Thick haze,
heavy vignette, film grain. A small blocky avatar silhouette stands motionless at
the far end. Extremely dark, flashlight rim on nearby geometry. No text, no logo.
```

**P2 — The avatar, long lens**
```
Vertical 9:16. A classic Roblox-style blocky R6 character (yellow head, blue
torso, green legs, simple smiley face) standing perfectly still at the end of a
dark corridor, lit only by a flashlight and a distant ceiling panel. 46mm
equivalent compression, shallow haze, cold shadows, warm practical behind. Horror
composure, no gore, no monsters. Photoreal render of blocky plastic.
```

**P3 — Empty hall (the reveal)**
```
Vertical 9:16. The same corridor, now completely empty. Flashlight beam
trembling slightly, dust in the air, wet floor reflections, blood-red arrow
graffiti on the left wall pointing away. Nothing else in frame. Ominous negative
space, 58mm, deep blacks.
```

**P4 — The thing (jump scare plate)**
```
Vertical 9:16 extreme close-up of a pitch-black blocky Roblox-style head filling a
third of the frame, no reflection, two thin burning crimson eye-rims and a wide
torn grin drawn in dim red light. Cold top light, crimson rim from behind, dense
fog. Photoreal plastic material, heavy grain, motion blur on the edges.
Not gory — uncanny and void-like.
```

**P5 — Lobby / CRT bank**
```
Vertical 9:16. Dark reception lobby of an abandoned clinic, four old CRT monitors
on a desk glowing sickly green, scanlines visible, PC fan dust, blocky plastic
props, ceiling panel flickering. Roblox-style low-poly aesthetic rendered
photoreal, heavy atmosphere, symmetrical composition.
```

**P6 — Leave menu beat (UI plate, optional)**
```
Vertical 9:16 gameplay screenshot: blurred dark corridor background, a simple dark
grey rounded pause menu with one red "Leave Game" button, mouse cursor hovering,
subtle UI glow. Roblox-like UI language, no real Roblox logo.
```

---

## 8. How to rebuild / re-edit this video

```bash
# 1. voices (already rendered into assets/vo)
#    or regenerate with your own TTS using the prompt in §3.2

# 2. sound design  → 4 stems + master in assets/audio/
python build/audio.py

# 3. frames (1080x1920, ~35 min on 2 cores; use 0.5 for a preview)
python build/director.py all 1.0 2

# 4. encode
ffmpeg -framerate 30 -i frames/final/%05d.jpg -i assets/audio/mix_stereo.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart out/horror_short_1080x1920.mp4
```

**Re-timing note** — the timeline lives in `build/director.py`:
`T{...}` for scene boundaries, `VO_START` / `VO_DUR` for narration placement,
`VO_TEXT` for phrases. Change those three dicts and everything (picture, burned
captions, SRT) re-derives.

---

## 9. Publish pack

**Titles (pick one)**
1. I Joined a Roblox Server With Only One Player…
2. The Server Said 1 Player. Then It Said 0.
3. Nobody Was Playing. Something Was.
4. 3 AM Roblox: One Player Online (DO NOT JOIN)
5. I Shouldn't Have Checked the Player List

**Description**
```
3 AM. One player online. I should have left when the player list said zero.

Original horror short. All gameplay footage and audio are original and
procedurally generated for this video.

#roblox #horror #robloxhorror #creepy #shorts #3am #gaming #scarystories
```

**Thumbnail / cover frame** — use `out/thumbnail.png` (t=1.15 s): corridor +
title block, crimson "ONE PLAYER".

**Upload settings**
- YouTube Shorts: 9:16, <60 s, title ≤ 70 chars, first frame = hook.
- Reels: add the SRT via captions (already burned, but SRT helps reach).
- Post time for the target demo (teens/young adults, IN): 21:00–23:30 local.
- Loop trick: the end card matches the hook card, so replays feel intentional.

**Do not** put "Part 1" in the title — the ending should feel self-contained and
then re-readable as a lie.
