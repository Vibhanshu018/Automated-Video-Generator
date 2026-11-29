# Voice direction & generation brief

Two ways to use this document:

1. **Regenerate the narration** with any TTS (ElevenLabs, PlayHT, Fish Audio,
   Kokoro, Coqui) following §2 and §3, then re-run `build/audio.py`.
2. **Hire a human VO** — §4 is a session brief you can send as-is.

---

## 1. Character

| Attribute | Choice |
|---|---|
| Age / gender | male, 26–32 |
| Accent | General American (no regional markers) |
| Register | conversational, the "friend telling you something that happened" voice |
| Placement | 6–10 cm from the capsule, off-axis 15°, pop filter |
| Room | small treated room; we add the corridor reverb later |
| Pace | 140–150 wpm — *slower* than a YouTube narrator, faster than ASMR |
| Breath | audible, but never gasping. Two breaths are kept on purpose (27.1 s, 41.0 s) |
| Emotion | curious → uneasy → nervous → scared → whisper → **hollow** |
| Forbidden | "movie trailer" voice, vocal fry affectation, smiling hard-sell energy, robotic equal pacing |

## 2. Line-by-line direction

| # | Line | Direction | Delivery notes |
|---|---|---|---|
| 1 | "I joined a Roblox server with only one player. Three A.M. Couldn't sleep... so I picked a random horror game." | Curious, amused | Land "only **one**". The "Three A.M." is a beat of its own — pause 0.4 s before it. Trail off on "game". |
| 2 | "It said one player online. Just one. I found him at the end of the hall... standing completely still." | Uneasy | "Just one" is a half-laugh that dies. Slow down 15 % on "completely still". |
| 3 | "So I checked the player list again." | Nervous | Flat, matter-of-fact. The fear is in the *action*, not the voice. |
| 4 | "Zero players." | **Whisper** | Air, no pitch. Almost inaudible consonant attack. Do not act scared; report it. |
| 5 | "Then the chat lit up." | Scared, quiet | A small intake of breath before "chat". |
| 6 | "I turned around. Nobody." | Hushed | "Nobody" drops in pitch and volume. |
| 7 | "Why are you still playing?" | Hushed, reading | Slight upward lilt — he is reading it out loud to himself. |
| 8 | "I hit leave. Nothing. The button wouldn't respond." | Tight, faster | Clipped. Each sentence is shorter than the last. |
| 9 | "Something moved behind me." | **Whisper** | Swallowed, almost a thought. This is the last thing before the scare. |
| 10 | "Then I checked the player list again. And realized something. There had never been another player." | **Hollow** | Zero fear left. Flat, level, final. Slight pause before "There had never been". |

## 3. TTS settings that work well

| Parameter | Value | Why |
|---|---|---|
| Stability | low–medium (0.35–0.5) | keeps natural micro-variation |
| Similarity / clarity | high (0.75+) | intelligibility on phone speakers |
| Style exaggeration | 0.0–0.2 | anything higher sounds like a trailer |
| Speed | 0.94× | gives room for the pauses |
| Seed | lock it per line | so re-takes match texture |
| Output | 24 kHz+ WAV or MP3 | pipeline resamples to 48 kHz |

Paste each numbered line **separately** (as was done here). One long prompt makes
TTS flatten the emotional arc; ten short prompts preserve it, and the timing
becomes editable.

## 4. Human VO session brief (send this)

> **Project:** 57-second horror short for YouTube Shorts / Reels. Roblox-horror
> framing, played completely straight.
>
> **Tone reference:** a person quietly telling a friend what happened last night —
> not a narrator, not a creepypasta channel. Think "confessional", not "performance".
>
> **Performance arc:** first 18 seconds relaxed and curious; 18–26 seconds
> confused and starting to rush; 26–39 seconds scared, quiet, short breaths;
> 39–42 seconds whispered (two lines only); 44–50 seconds completely flat and
> hollow — the fear has gone out of him.
>
> **Do not:** growl, add a "creepy" voice, smile-sell, or read the bracketed notes.
>
> **Deliver:** 10 separate files, 48 kHz / 24-bit WAV, dry (no reverb, no
> compression, no de-esser), names `vo01.wav` … `vo10.wav`. Keep 0.2 s of room
> tone at the head and tail of each file.
>
> **Rate:** 150 wpm target. If a take runs >10 % long, re-take rather than time-stretch.

## 5. Where the files go

```
assets/vo/vo01.mp3 ... vo10.mp3     # source takes (10 lines)
build/vo_wav/vo01.wav ... vo10.wav  # 24 kHz mono working copies (used by audio.py)
assets/audio/narration.wav          # processed stem
```

Placement in the edit is **not** decided by the voice files — it is decided by
`VO_START` in `build/audio.py` and `build/director.py`. If you re-record, update
those two dicts to the new file durations and the picture will re-time around it.

## 6. Alignment check (as rendered)

| Line | Starts | Duration | Ends |
|---|---|---|---|
| 1 | 0.45 | 8.70 | 9.15 |
| 2 | 9.70 | 7.88 | 17.58 |
| 3 | 18.30 | 2.35 | 20.65 |
| 4 | 21.30 | 1.40 | 22.70 |
| 5 | 23.40 | 3.11 | 26.51 |
| 6 | 28.10 | 2.30 | 30.40 |
| 7 | 31.70 | 1.61 | 33.31 |
| 8 | 34.60 | 3.54 | 38.14 |
| 9 | 39.40 | 1.87 | 41.27 |
| 10 | 43.95 | 6.61 | 50.56 |

Every cut in the picture lands **inside** one of these windows, never on top of a
spoken word. That is the difference between "narration over footage" and a film.
