# Audio design sheet

Everything is synthesised in `build/audio.py` (48 kHz). Run it once and you get
four stems + a master. Stems make re-balancing trivial without re-rendering picture.

```
assets/audio/
  narration.wav   the processed voice (mono→stereo plate)
  music.wav       drone + pad + shimmer + heartbeat + sub pulses (post-duck)
  ambience.wav    rumble, wind, rain, 60 Hz hum, PC fans
  sfx.wav         spot effects + stingers (post-duck)
  mix_stereo.wav  the master: EQ, glue, soft limiter, −14.5 dBFS RMS
```

## 1. Level map (measured, not guessed)

| Stem | Level | Notes |
|---|---|---|
| narration | −17.0 dBFS **active** RMS | anchor of the whole mix |
| music | −31.0 dBFS RMS | then sidechain-ducked 10 dB under speech |
| ambience | −33.0 dBFS RMS | ducked 3 dB under speech |
| sfx | −25.2 dBFS RMS | ducked 5 dB under speech |
| master | −14.5 dBFS RMS, peak 0.96 | phone-safe, no clipping |

Measured separation during speech: **voice sits +24 dB above the bed**.

## 2. Frequency plan

| Band | Owner |
|---|---|
| 25–60 Hz | sub hits, heartbeat, boom transients (sidechained, short) |
| 60–200 Hz | drone root, room rumble (always below voice) |
| 200–600 Hz | voice body, corridor reverb tail |
| 2.2–5.2 kHz | **voice presence — kept clear at all times** |
| 6–10 kHz | de-essed voice, sibilance, rain |
| 10 kHz+ | air, glitch textures |

Nothing in the music or ambience is allowed to build up in 2.2–5.2 kHz. That is
why the voice stays intelligible even under the riser.

## 3. Automation (the emotional arc, in numbers)

```
tension(t):  0.16 (hook) → 0.30 (hall) → 0.55 (list) → 0.34 (breath) →
             0.66 (escape) → 0.88 (build) → 1.00 (pre-scare) → 0 (cut) → 0.42 (aftermath)
heartbeat:   54 BPM → 120 BPM by 39 s → 128 BPM stab at 39.4 → stops at scare
hum flicker: at 2.0, 9.3, 17.4, 21.0, 30.5, 38.4, 41.0 (each 0.5–1.7 s)
```

## 4. Cue sheet (sample-accurate)

| # | In (s) | Cue | Layer | Notes |
|---|---|---|---|---|
| 1 | 0.00 | drone fade-in | music | 36.7 Hz root |
| 2 | 0.45 | VO-1 begins | narr | 0.35 s after first card |
| 3 | 6.40 | join chime down | sfx | 880→660 Hz |
| 4 | 6.40–9.20 | footsteps 86 BPM | sfx | pan ±0.12 |
| 5 | 9.15 | music tension step | music | 0.22→0.30 |
| 6 | 13.30–17.60 | footsteps 100 BPM | sfx | louder, closer |
| 7 | 18.30 | VO-3 over list | narr | |
| 8 | 21.00 | 48 Hz boom | sfx | list hits 0 |
| 9 | 21.30 | VO-4 whisper "zero players" | narr | |
| 10 | 23.40 | VO-5 | narr | |
| 11 | 23.55 | door creak (far) | sfx | pan +0.15 |
| 12 | 25.10 | chat blip | sfx | 1180/1760 Hz |
| 13 | 25.35 | reversed VO whisper | sfx | VO-5 reversed, pitch 0.62 |
| 14 | 27.15 | inhale | sfx | the silence beat |
| 15 | 28.10 | whip whoosh | sfx | pan sweep (implicit) |
| 16 | 31.86 | chat blip + boom + reversed VO-7 | sfx | pitch 0.58 |
| 17 | 34.60 | menu open | sfx | UI tick |
| 18 | 35.55 +0.42n | 10 mouse clicks | sfx | n = 0..9 |
| 19 | 37.15 | error buzz + fail chime | sfx | 96 vs 101 Hz beat |
| 20 | 39.42 | riser 3.35 s | sfx | 80→1500 Hz log sweep |
| 21 | 41.05 | panic breath | sfx | |
| 22 | 42.755 | **STINGER** | sfx | bass 120→28 Hz + saw cluster + slam |
| 23 | 43.38 | **mute all** | master | 0.55 s of true silence |
| 24 | 43.95 | drone returns at 0.30 tension | music | |
| 25 | 47.55 | 36 Hz boom | sfx | "0 players" |
| 26 | 48.20 | reversed VO-10 (very quiet) | sfx | pitch 0.50 |
| 27 | 50.52 | boom + half stinger | sfx | twist card |
| 28 | 52.45 | 1.6 s riser | sfx | loop into replay |
| 29 | 56.50 | tail | master | hard end |

## 5. Re-mix recipe (in any DAW)

1. Import the four stems at 0 dB.
2. Put the narration on a bus with: HPF 80 Hz, +3 dB shelf @ 3 kHz, de-ess 6–10 kHz.
3. Sidechain the music bus to the narration at −10 dB, 40 ms attack, 250 ms release.
   Sidechain SFX at −5 dB, ambience at −3 dB.
4. Put a limiter on the master: ceiling −1.0 dBTP, aim −14 ± 0.5 LUFS.
5. Delete everything between 43.38 and 43.93. Yes, everything.

## 6. Loudness targets per platform

| Platform | LUFS | True peak |
|---|---|---|
| YouTube / Shorts | −14 | −1.0 dBTP |
| Instagram Reels | −14 | −1.0 dBTP |
| TikTok | −14 | −1.0 dBTP |
| Archive / source | −18 | −2.0 dBTP |

The rendered master is already at −14.5 dBFS RMS; a standards-compliant
loudness pass (`ffmpeg -af loudnorm=I=-14:TP=-1`) will not move it much.
