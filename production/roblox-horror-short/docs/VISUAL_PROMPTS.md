# Visual prompt pack

Use these when you want to swap a rendered shot for AI video (Runway Gen-3,
Kling 1.6/2.0, Pika, Sora, Veo) or brief a real shoot. Every prompt is written for
**9:16, 1080×1920, 30 fps**, and preserves the look: dark plastic Roblox-style
geometry, flashlight-led lighting, haze, film grain.

**Negative prompt (all shots):** `text, watermark, logo, real Roblox UI, gore,
blood splatter, cartoon, anime, bright daylight, clean floor, camera visible,
hands, extra limbs, low contrast, oversaturated`

---

## P1 — Hook corridor (shot 1, 0.30–6.40 s)
```
Vertical 9:16 cinematic frame, first-person view down an abandoned hospital
corridor built from blocky plastic Roblox-style geometry. Twelve-stud-wide hall,
tiled floor with grout lines and dark mould, concrete wall panels with vertical
water streaks, nine ceiling light panels receding into fog, alternating cold blue
and dirty sodium orange. Thick volumetric haze, heavy vignette, 35mm film grain,
flashlight spill on nearby walls. A small blocky avatar silhouette stands
perfectly still at the far end, very small in frame. Extremely dark overall but
readable. No HUD, no text.
```

## P2 — The one player, long lens (shot 4)
```
Vertical 9:16. A classic Roblox-style R6 blocky character — pale yellow head with
a simple smiley face, dark blue torso, yellow arms, green legs — standing perfectly
still in a dark corridor, centred, facing camera. Shot on a 46mm-equivalent long
lens with compressed perspective. Lit only by a trembling flashlight and one
distant ceiling panel. Cold shadows, warm practical behind the subject, dust motes
in the beam. Photoreal render of matte plastic. Horrifying because nothing is
happening. No gore, no monster.
```

## P3 — Gone (shot 6, 21.0–23.0 s)
```
Vertical 9:16. The same corridor, now completely empty. Flashlight beam shakes
slightly. Wet floor reflections, dust, a crude blood-red arrow graffiti on the
left wall pointing deeper in. Nothing else in frame. Deep negative space in the
centre of frame, 58mm, crushed blacks, cold blue shadows.
```

## P4 — The thing (jump scare plate, 42.75 s)
```
Vertical 9:16 extreme close-up of a pitch-black blocky head filling the frame,
matte black plastic that reflects nothing. Two thin burning crimson eye-rims like
embers, and a wide torn grin of dim red light across the face. Cold top light,
crimson rim light from behind, dense haze between camera and subject. Heavy grain,
slight motion blur at the edges, 3-frame camera shake. Not gory — void-like,
uncanny, wrong.
```

## P5 — Lobby CRT bank (shot 2)
```
Vertical 9:16. Dark reception lobby of an abandoned clinic at 3 AM. Four old CRT
monitors on a chunky metal desk, each glowing sickly green with visible scanlines.
Dust in the air, tangled cables, a broken bench, a poster on the back wall with
illegible stencil letters. Roblox-style low-poly geometry rendered photoreal.
Symmetrical composition, one flickering ceiling panel, heavy atmosphere.
```

## P6 — Leave menu beat (shot 11, overlay plate)
```
Vertical 9:16 gameplay screenshot look: a blurred dark corridor in the background,
a simple rounded dark-grey pause menu panel with one prominent red "Leave Game"
button, a white mouse cursor hovering over it, subtle UI glow. Roblox-like UI
language but no real Roblox branding, no logos, no readable product names.
```

## P7 — Twist card background (shot 17, optional)
```
Vertical 9:16 pure black background with very faint drifting fog and a barely
visible tiled floor edge at the bottom. Space left in the centre for a large
condensed white headline and a red second line. Cinematic, empty, final.
```

## P8 — End card background (shot 18, optional)
```
Vertical 9:16 near-black background, subtle vignette, faint film grain, a single
distant corridor light source bleeding in from the top edge. Large empty centre
area for a title and a small red line of text underneath.
```

---

## Using these prompts properly

1. **Generate a still first** (Midjourney / Flux / SDXL), upscale to 1080×1920,
   then animate with image-to-video. Text-to-video alone drifts the style.
2. **Lock the seed** per shot so the corridor stays the same corridor.
3. Ask for **2–4 second clips**, not 10. You only need 2–5 s per shot, and short
   clips drift less.
4. Keep the camera **almost static** — the horror comes from the flashlight and
   the haze, not the movement.
5. Grade every AI plate to match: lift shadows slightly toward blue
   (`#0b0e14`), crush blacks under 0.02, add 1.6 % grain, vignette 0.42.
6. Drop the plates into the same timeline: `build/director.py` already exposes
   shot boundaries in the `T` dict, and the audio stems are cut to those times.
