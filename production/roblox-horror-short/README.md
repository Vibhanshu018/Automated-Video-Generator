# "I Joined a Roblox Server With Only One Player…" — production folder

A complete, original 56.5 s horror short for YouTube Shorts / Instagram Reels,
built end-to-end by the pipeline in this folder.

| File | What it is |
|---|---|
| `out/horror_short_1080x1920.mp4` | **the finished video** (1080×1920, 30 fps, H.264 + AAC) |
| `out/horror_short.srt` | subtitles, 23 cues, keyword emphasis via `<i>` |
| `out/horror_short.ass` | styled captions (Anton, red keywords) for Resolve/Premiere |
| `out/thumbnail.png` | vertical cover frame |
| `PRODUCTION_BIBLE.md` | script, VO direction, audio design, full timeline, publish pack |
| `docs/SHOTLIST.md` | shot-by-shot list with FOV, camera path, lighting, audio cue |
| `docs/AUDIO_DESIGN.md` | level map, cue sheet, re-mix recipe |
| `docs/VOICE_DIRECTION.md` | line-by-line delivery brief + TTS settings + human VO brief |
| `docs/VISUAL_PROMPTS.md` | prompts for AI video of any shot you want to swap |
| `docs/RETENTION_AND_EDIT_GUIDE.md` | why it retains + how to re-edit it |
| `assets/audio/*.wav` | narration / music / ambience / sfx stems + master |
| `assets/vo/` | the 10 narration takes |

## How it's made

```
build/engine.py    original Roblox-style 3D renderer (numpy): blocky R6 avatars,
                   baked materials, point/spot lights, fog, bloom, filmic tonemap
build/scene.py     the "abandoned_hospital_v7" map: corridor, lobby, props, lights
build/ui.py        Roblox-ish diegetic UI: player list, chat, Leave menu, cards
build/director.py  the edit: shot list, camera moves, UI timing, subtitles, FX
build/audio.py     all sound: drone/pad/heartbeat, ambience, SFX, stingers, mix
build/encode.sh    frames + mastered audio -> MP4 + stills
```

Rebuild everything:

```bash
python build/audio.py                         # sound (≈15 s)
python build/director.py all 1.0 2            # 1695 frames (≈35 min on 2 cores)
./build/encode.sh                             # MP4 + thumbnails
```

Fast preview (half resolution):

```bash
python build/director.py all 0.5 2            # then: ./build/encode.sh frames/final
```

## Clearance

No Roblox assets, no stock footage, no licensed music or SFX. Every pixel is an
original render of a procedurally-built set; every sound is synthesised. The
narration was generated for this project. The result is fully clearable for
monetisation — but it is *Roblox-style* gameplay, not a capture of a real server.
See `PRODUCTION_BIBLE.md` §6.6 for how to swap in real Roblox Studio plates if
your channel requires literal in-game footage.
