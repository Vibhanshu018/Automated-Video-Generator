"""
SOUND DESIGN - every sound in this short is synthesised here from scratch
(no sample libraries, no licensed music), then mixed under the narration.

Layers
  narration   : the generated VO takes (EQ, compression, de-ess, ducking)
  music       : dark ambient drone bed + heartbeat + tension automation
  ambience    : room rumble, distant wind, electrical 60Hz hum, rain, PC fans
  sfx         : footsteps, chat blips, mouse clicks, error buzz, door creak,
                connection chime, risers, sub booms, jump-scare stinger,
                reversed-VO whispers (made from this project's own VO)

Outputs (in assets/audio/):
  narration.wav music.wav ambience.wav sfx.wav mix_stereo.wav  (48k / 24-bit-ish float->pcm16)
"""
import math
import os
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

SR = 48000
DUR = 56.6
N = int(SR * DUR)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_D = os.path.join(ROOT, "assets", "vo")
AUD = os.path.join(ROOT, "assets", "audio")
BUILD = os.path.join(ROOT, "build")
os.makedirs(AUD, exist_ok=True)

rng = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def t_axis(n=None):
    return np.arange(n if n is not None else N) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    a_n = max(1, a_n); d_n = max(1, d_n); r_n = max(1, r_n)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, a_n) ** 1.5,
        np.linspace(1, s, d_n),
        np.full(s_n, s),
        np.linspace(s, 0, r_n) ** 1.2,
    ])
    if len(e) < n:
        e = np.pad(e, (0, n - len(e)))
    return e[:n]


def lp(x, f, order=2):
    b, a = signal.butter(order, min(f / (SR / 2), 0.99), "low")
    return signal.lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = signal.butter(order, max(f / (SR / 2), 1e-4), "high")
    return signal.lfilter(b, a, x)


def bp(x, f0, f1, order=2):
    b, a = signal.butter(order, [max(f0 / (SR / 2), 1e-4), min(f1 / (SR / 2), 0.99)], "band")
    return signal.lfilter(b, a, x)


def noise(n):
    return rng.normal(0, 1, n).astype(np.float32)


def fade(x, ms=8):
    n = int(SR * ms / 1000)
    if n * 2 >= len(x):
        return x
    w = np.linspace(0, 1, n) ** 1.5
    x[:n] *= w
    x[-n:] *= w[::-1]
    return x


def place(buf, snd, at, gain=1.0, pan=0.0):
    """add mono/stereo snd into mono or stereo buf at time `at` seconds"""
    mono_buf = (buf.ndim == 1)
    i0 = int(at * SR)
    if i0 >= buf.shape[0] or i0 + len(snd) <= 0:
        return
    if snd.ndim == 1:
        l = snd * math.sqrt(0.5 * (1 - pan))
        r = snd * math.sqrt(0.5 * (1 + pan))
        s2 = np.stack([l, r], 1)
    else:
        s2 = snd
    if mono_buf:
        s2 = s2.mean(1) if s2.ndim == 2 else s2
    j0 = max(0, -i0)
    i0c = max(0, i0)
    n = min(len(s2) - j0, buf.shape[0] - i0c)
    buf[i0c:i0c + n] += s2[j0:j0 + n] * gain


def reverb(x, decay=2.2, mix=0.3, seed=3):
    """cheap convolution reverb with an exponentially decaying noise IR"""
    L = int(SR * decay)
    ir = rng.normal(0, 1, L).astype(np.float32) * np.exp(-np.arange(L) / (SR * decay * 0.35))
    ir = lp(ir, 6000)
    ir /= np.abs(ir).sum() ** 0.5 * 60
    wet = signal.fftconvolve(x, ir, mode="full")[:len(x)]
    return x * (1 - mix) + wet * mix


def stereo_widen(x, amount=0.25):
    """Haas-ish widening: tiny delay on one side"""
    d = int(SR * 0.011 * amount)
    r = np.concatenate([np.zeros(d, np.float32), x[:-d]]) if d else x
    return np.stack([x, r], 1)


# ---------------------------------------------------------------- music bed
def build_music():
    t = t_axis()
    buf = np.zeros((N, 2), np.float32)

    # --- tension automation (0..1) ---
    def tension(tt):
        if tt < 6:      return 0.16
        if tt < 9.2:    return 0.22
        if tt < 13.3:   return 0.30
        if tt < 18.4:   return 0.42
        if tt < 21.0:   return 0.55
        if tt < 23.0:   return 0.34
        if tt < 26.6:   return 0.52
        if tt < 28.1:   return 0.62
        if tt < 31.7:   return 0.55
        if tt < 34.6:   return 0.66
        if tt < 39.4:   return 0.78
        if tt < 41.3:   return 0.88
        if tt < 42.75:  return 1.0
        if tt < 43.95:  return 0.0
        if tt < 47.0:   return 0.30
        if tt < 50.5:   return 0.42
        return 0.5
    ten = np.array([tension(x) for x in t[::512]], np.float32)
    ten = np.interp(t, t[::512], ten).astype(np.float32)

    # --- drone: detuned low sines (D minor-ish) ---
    drone = np.zeros(N, np.float32)
    for f, a, det in ((36.7, 0.55, 0.06), (73.4, 0.34, -0.05), (55.0, 0.26, 0.03),
                      (110.0, 0.13, 0.04), (146.8, 0.07, -0.02)):
        vib = 1.0 + 0.0006 * np.sin(2 * np.pi * 0.13 * t + f)
        drone += a * np.sin(2 * np.pi * (f + det) * t * vib)
    drone = lp(drone, 300, 2)
    drone *= (0.35 + 0.65 * ten)

    # --- breathing pad: filtered noise shimmering, slowly opening filter ---
    n = noise(N)
    pad = bp(n, 180, 900, 2)
    pad = pad * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)) ** 2
    pad *= 0.16 * (0.25 + 0.75 * ten)

    # --- high uneasy shimmer (enters late) ---
    sh = np.zeros(N, np.float32)
    for f in (932.0, 1174.0, 1396.0):
        sh += 0.03 * np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 0.05 * t + f))
    sh_env = np.clip((t - 26.0) / 12.0, 0, 1) * np.clip((43.0 - t) / 2.0, 0, 1)
    sh *= sh_env

    # --- heartbeat (accelerating, gets louder with tension) ---
    hb = np.zeros(N, np.float32)
    tt = 0.0
    while tt < 43.0:
        bpm = 54 + 66 * float(np.clip((tt - 12) / 28, 0, 1))
        if tt > 39.4:
            bpm = 128
        period = 60.0 / bpm
        if tt > 4.0:
            for k, (off, amp) in enumerate(((0.0, 1.0), (0.17, 0.62))):
                L = int(SR * 0.20)
                x = np.linspace(0, 1, L)
                thump = np.sin(2 * np.pi * (58 - 22 * x) * x * 0.9) * np.exp(-x * 9)
                thump = lp(thump.astype(np.float32), 160)
                env = (0.10 + 0.42 * float(ten[min(int(tt * SR), N - 1)])) * amp
                place(hb, thump, tt + off, env)
        tt += period
    hb = lp(hb, 220)

    # --- low tom pulse on cuts (adds rhythm, very subtle) ---
    cut_times = [6.40, 9.15, 13.30, 17.60, 21.00, 23.00, 28.10, 31.70, 34.60, 39.40]
    for i, ct in enumerate(cut_times):
        L = int(SR * 0.5)
        x = np.linspace(0, 1, L)
        boom = np.sin(2 * np.pi * (70 - 40 * x) * x) * np.exp(-x * 6)
        place(hb, boom.astype(np.float32), ct, 0.16 + 0.012 * i)

    buf[:, 0] += drone * 0.9 + pad * 0.9 + sh * 0.8 + hb * 0.9
    buf[:, 1] += drone * 0.9 + pad * 1.1 + sh * 1.0 + hb * 0.9
    # mute music during the scare blackout + final silence pocket
    mask = np.ones(N, np.float32)
    mask[int(43.30 * SR):int(43.95 * SR)] = 0.0
    buf *= mask[:, None]
    buf = reverb(buf[:, 0], 3.0, 0.22)[:, None] * 0.5 + buf * 0.75
    buf = np.stack([buf[:, 0], buf[:, 0]], 1) if buf.shape[1] == 1 else buf
    return buf * 0.9


# ---------------------------------------------------------------- ambience
def build_ambience():
    t = t_axis()
    buf = np.zeros((N, 2), np.float32)

    # room tone: brown-ish rumble
    n = noise(N)
    rumble = lp(n, 90, 2) * 3.2
    # distant wind (slow gusts)
    w = noise(N)
    wind = bp(w, 300, 1800, 2)
    gust = (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.035 * t + 0.7))) ** 2
    gust *= (0.5 + 0.5 * np.sin(2 * np.pi * 0.011 * t)) ** 1.5
    wind = wind * gust * 0.10
    # rain on windows (very distant)
    rain = hp(noise(N), 2500, 2) * 0.022
    rain *= (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * t))
    # electrical hum 60Hz + harmonics (flickering)
    hum = (0.030 * np.sin(2 * np.pi * 60 * t) + 0.016 * np.sin(2 * np.pi * 120 * t)
           + 0.010 * np.sin(2 * np.pi * 180 * t) + 0.006 * np.sin(2 * np.pi * 300 * t))
    flick = np.ones(N, np.float32)
    for (a, b_) in ((2.0, 2.6), (9.3, 9.8), (17.4, 18.2), (21.0, 21.5),
                    (30.5, 31.2), (38.4, 39.2), (41.0, 42.7)):
        i0, i1 = int(a * SR), int(b_ * SR)
        n_ = i1 - i0
        if n_ > 0:
            g = 0.25 + 0.75 * (np.sin(np.arange(n_) * 0.02) > -0.2)
            flick[i0:i1] *= g.astype(np.float32)
    hum = hum * flick * 2.2

    # computer fans in the lobby (bandpassed noise, slight pitch wobble)
    fan = bp(noise(N), 240, 1400, 2) * 0.035
    fan *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t))
    fan_env = np.clip(1.0 - np.abs(t - 7.6) / 3.0, 0, 1)
    fan *= fan_env

    mono = rumble + wind + rain + hum + fan
    # widen: decorrelate a bit
    l = mono
    r = np.roll(mono, int(SR * 0.013)) * 0.85 + mono * 0.15
    buf[:, 0] = l
    buf[:, 1] = r
    return buf * 0.8


# ---------------------------------------------------------------- sfx
def footstep(seed=0):
    r = np.random.default_rng(seed)
    L = int(SR * 0.26)
    x = np.linspace(0, 1, L)
    thud = np.sin(2 * np.pi * (96 - 40 * x) * x * 1.1) * np.exp(-x * 14)
    click = r.normal(0, 1, L) * np.exp(-x * 45) * 0.5
    body = lp(thud.astype(np.float32) + click.astype(np.float32), 2400)
    return fade(body, 6) * 0.9


def chat_blip():
    L = int(SR * 0.30)
    t = np.linspace(0, L / SR, L)
    a = np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 22)
    b = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 34) * 0.5
    return fade(((a + b) * env_adsr(L, 0.002, 0.02, 0.6, 0.08)).astype(np.float32), 4) * 0.55


def mouse_click():
    L = int(SR * 0.09)
    x = np.linspace(0, 1, L)
    c = (rng.normal(0, 1, L) * np.exp(-x * 90) +
         0.6 * np.sin(2 * np.pi * 2100 * x) * np.exp(-x * 70))
    return fade(lp(c.astype(np.float32), 7000), 2) * 0.5


def error_buzz():
    L = int(SR * 0.55)
    t = np.linspace(0, L / SR, L)
    sq = signal.square(2 * np.pi * 96 * t) * 0.35 + signal.square(2 * np.pi * 101 * t) * 0.2
    sq = lp(sq.astype(np.float32), 900)
    e = env_adsr(L, 0.005, 0.05, 0.8, 0.2)
    return fade((sq * e).astype(np.float32), 8) * 0.5


def door_creak():
    L = int(SR * 1.9)
    t = np.linspace(0, L / SR, L)
    base = bp(noise(L), 500, 2600, 2)
    freq = 300 + 220 * np.sin(2 * np.pi * 1.3 * t) + 90 * np.sin(2 * np.pi * 4.7 * t)
    creak = base * (0.4 + 0.6 * np.sin(2 * np.pi * freq * t * 0.01))
    creak *= env_adsr(L, 0.08, 0.3, 0.5, 0.7)
    return fade(lp(creak.astype(np.float32), 3800), 20) * 0.5


def chime_down():
    L = int(SR * 1.2)
    t = np.linspace(0, L / SR, L)
    s = (np.sin(2 * np.pi * 880 * t) * np.exp(-t * 3.5) +
         np.sin(2 * np.pi * 660 * t) * np.exp(-np.maximum(0, t - 0.28) * 3.5) *
         (t > 0.28))
    return fade((s * 0.35).astype(np.float32), 10)


def riser(dur=3.4, f0=90, f1=1400):
    L = int(SR * dur)
    t = np.linspace(0, dur, L)
    u = t / dur
    sweep = signal.chirp(np.arange(L)/SR, f0, dur, f1, method="logarithmic").astype(np.float32) * 0.22
    nz = noise(L).astype(np.float32)
    # time-varying high-pass: crossfade between two static filters
    lo_f = hp(nz, 400, 2)
    hi_f = hp(nz, 4400, 2)
    nz = (lo_f * (1 - u) + hi_f * u) * (u ** 2) * 0.5
    trem = 0.7 + 0.3 * np.sin(2 * np.pi * (4 + 18 * u) * t)
    x = (sweep + nz) * trem * (u ** 1.6)
    return fade(x.astype(np.float32), 12) * 0.85


def sub_boom(amp=1.0, dur=1.6, f=52):
    L = int(SR * dur)
    t = np.linspace(0, dur, L)
    x = np.sin(2 * np.pi * (f * np.exp(-t * 1.7)) * t) * np.exp(-t * 2.2)
    x = lp(x.astype(np.float32), 200)
    return fade((x * amp).astype(np.float32), 6)


def scare_stinger():
    """the hit: distorted bass drop + metallic screech + noise slam"""
    dur = 0.62
    L = int(SR * dur)
    t = np.linspace(0, dur, L)
    # bass drop 120 -> 28 Hz
    bass = np.sin(2 * np.pi * (28 + 92 * np.exp(-t * 22)) * t) * np.exp(-t * 3.2)
    bass = np.tanh(bass * 3.2) * 0.9
    # metallic screech: detuned saw cluster, pitch falling
    met = np.zeros(L, np.float32)
    for f0, a in ((1180, 0.5), (1590, 0.35), (2370, 0.25), (3100, 0.18)):
        ph = 2 * np.pi * (f0 * np.exp(-t * 1.1)) * t
        met += a * signal.sawtooth(ph).astype(np.float32)
    met = bp(met, 700, 6000, 2) * np.exp(-t * 2.4) * 0.5
    # noise slam
    slam = hp(noise(L), 1500, 2) * np.exp(-t * 18) * 0.8
    # sub kick transient
    kick = np.sin(2 * np.pi * 62 * t) * np.exp(-t * 28) * 1.1
    x = bass * 1.0 + met * 0.7 + slam * 0.55 + kick * 0.8
    x = np.tanh(x * 1.5).astype(np.float32)
    return fade(x, 3) * 1.1


def reversed_vo(name, pitch=0.72, gain=0.5):
    """distorted whisper: this project's own VO reversed + pitched down"""
    p = os.path.join(BUILD, "vo_wav", name)
    sr, x = wavfile.read(p)
    x = x.astype(np.float32) / 32768.0
    if x.ndim > 1:
        x = x.mean(1)
    # resample for pitch (read slower)
    idx = np.arange(0, len(x), pitch)
    xp = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    xp = xp[::-1]
    xp = bp(xp, 250, 4200, 2)
    xp = xp * np.linspace(0.2, 1.0, len(xp)) ** 1.2
    return fade(xp, 30) * gain


def build_sfx():
    buf = np.zeros((N, 2), np.float32)

    # ---- footsteps: walking shots (13.3-17.6 & 23.0-26.6 & 6.4-9.2 lobby) ----
    def walk(t0, t1, bpm=104, gain=0.55, seed=1):
        period = 60.0 / bpm
        tt = t0
        k = 0
        while tt < t1:
            place(buf, footstep(seed * 31 + k), tt, gain,
                  pan=0.12 * math.sin(k * 1.7))
            tt += period
            k += 1
    walk(13.3, 17.6, 100, 0.55, 2)
    walk(23.0, 26.6, 92, 0.45, 5)
    walk(6.4, 9.2, 86, 0.4, 8)
    walk(45.4, 50.5, 74, 0.3, 11)

    # ---- chat blips + distortion whispers ----
    place(buf, chat_blip(), 25.10, 0.85, pan=0.1)
    place(buf, reversed_vo("vo05.wav", 0.62, 0.34), 25.35, 1.0, pan=-0.35)
    place(buf, chat_blip(), 31.86, 0.95, pan=0.1)
    place(buf, reversed_vo("vo07.wav", 0.58, 0.40), 32.05, 1.0, pan=-0.3)
    place(buf, sub_boom(0.55, 1.4, 44), 31.86, 1.0)

    # ---- door creak (far end of hall) ----
    place(buf, door_creak(), 23.55, 0.7, pan=0.15)

    # ---- camera/menu clicks ----
    for i in range(10):
        place(buf, mouse_click(), 35.55 + i * 0.42, 0.45, pan=0.05)
    place(buf, error_buzz(), 37.15, 0.8)
    place(buf, chime_down(), 37.55, 0.65, pan=-0.1)

    # ---- alert when the player list hits zero ----
    place(buf, sub_boom(0.8, 1.2, 48), 21.00, 1.0)
    place(buf, chime_down(), 21.05, 0.5)

    # ---- silence beat: single soft breath ----
    br = bp(noise(int(SR * 0.85)), 380, 1500, 2) * env_adsr(int(SR * 0.85), 0.25, 0.2, 0.4, 0.3)
    place(buf, fade(br.astype(np.float32), 30), 27.15, 0.5, pan=0.05)
    br2 = bp(noise(int(SR * 1.0)), 320, 1200, 2) * env_adsr(int(SR * 1.0), 0.3, 0.3, 0.5, 0.35)
    place(buf, fade(br2.astype(np.float32), 40), 41.05, 0.75, pan=-0.05)

    # ---- build-up 39.4 - 42.75 ----
    place(buf, riser(3.35, 80, 1500), 39.42, 1.0)
    place(buf, reversed_vo("vo09.wav", 0.6, 0.28), 41.4, 1.0, pan=0.0)
    # reverse-cymbal-ish swell into the scare
    L = int(SR * 2.0)
    sw = hp(noise(L), 2000, 2) * (np.linspace(0, 1, L) ** 3)
    place(buf, fade(sw.astype(np.float32), 20), 40.75, 0.5)

    # ---- JUMP SCARE ----
    place(buf, scare_stinger(), 42.755, 1.15)
    place(buf, sub_boom(1.0, 2.4, 40), 42.755, 1.0)
    # hard cut to silence: nothing after 43.38 until 43.95

    # ---- aftermath: single deep boom when "0 players" is read ----
    place(buf, sub_boom(0.7, 2.2, 36), 47.55, 1.0)
    place(buf, reversed_vo("vo10.wav", 0.5, 0.22), 48.2, 1.0, pan=0.1)

    # ---- final punch card hit ----
    place(buf, sub_boom(1.0, 2.6, 33), 50.52, 1.0)
    place(buf, scare_stinger() * 0.55, 50.52, 0.7)
    place(buf, riser(1.6, 60, 600) * 0.6, 52.45, 0.8)

    # gentle global reverb tail on sfx bus for space
    return reverb(buf[:, 0], 1.6, 0.18)[:, None].repeat(2, 1) * 0.5 + buf * 0.8


# ---------------------------------------------------------------- narration
def load_vo():
    sr0 = None
    stems = {}
    for i in range(1, 11):
        p = os.path.join(BUILD, "vo_wav", f"vo{i:02d}.wav")
        sr, x = wavfile.read(p)
        sr0 = sr
        x = x.astype(np.float32) / 32768.0
        if x.ndim > 1:
            x = x.mean(1)
        stems[i] = x
    return sr0, stems


VO_START = {1: 0.45, 2: 9.70, 3: 18.30, 4: 21.30, 5: 23.40,
            6: 28.10, 7: 31.70, 8: 34.60, 9: 39.40, 10: 43.95}


def build_narration():
    src_sr, stems = load_vo()
    if src_sr != SR:
        out = {}
        for k, x in stems.items():
            n = int(len(x) * SR / src_sr)
            out[k] = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        stems = out
    mono = np.zeros(N, np.float32)
    for i, x in stems.items():
        # ---- per-line treatment: "narrator in a big empty room" ----
        # trim the encoder's leading ramp so lines don't swell in
        thr = 0.02 * np.abs(x).max()
        nz = np.flatnonzero(np.abs(x) > thr)
        if len(nz) > 10:
            x = x[max(0, nz[0] - int(SR * 0.012)):]
            nz2 = np.flatnonzero(np.abs(x) > thr)
            x = x[:min(len(x), nz2[-1] + int(SR * 0.05))]
        y = hp(x, 75, 2)                       # remove rumble
        y = hp(y, 95, 2)
        # presence lift around 2.5-5k
        y = y + 0.35 * bp(y, 2200, 5200, 2)
        # tame sibilance
        sib = bp(y, 6000, 10000, 2)
        y = y - 0.30 * sib
        # gentle compression (soft-knee via tanh on envelope-normalised signal)
        envl = uniform_filter1d(np.abs(y), int(SR * 0.01)) + 1e-5
        thresh = 0.12
        gain = np.where(envl > thresh, (thresh / envl) ** 0.55, 1.0)
        gain = uniform_filter1d(gain.astype(np.float32), int(SR * 0.02))
        y = y * gain
        # make the scared lines (6-10) tighter/quieter-breathier
        if i >= 6:
            y = y * 1.02
        place(mono, y, VO_START[i], 1.0)
    # ---- de-click: box-smooth over isolated 1-sample transients ------------
    a = np.abs(mono)
    iso = a > 0.55
    if iso.any():
        med = np.copy(mono)
        k = 9
        box = np.convolve(mono, np.ones(k, np.float32) / k, mode="same")
        med[iso] = box[iso]
        mono = med
    mono = np.clip(mono, -0.85, 0.85)
    # narration gets a short plate reverb so it sits in the corridor
    wetn = reverb(mono, 1.1, 0.16)
    mix = mono * 0.9 + wetn * 0.25
    # soft-limit, then normalise by RMS (not peak - one click must not own the gain)
    mix = np.tanh(mix * 1.4) / 1.4
    mix = norm_active_rms(mix, -17.0)
    return np.stack([mix, mix], 1)


# ---------------------------------------------------------------- mix
def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def norm_rms(x, target_db):
    """scale to a target RMS (dBFS)"""
    cur = rms_db(x)
    return x * (10 ** ((target_db - cur) / 20.0))


def active_rms(x, floor_db=-50.0):
    """RMS of the loud part only (skips silence) - better for VO stems"""
    f = x if x.ndim == 1 else x.mean(1)
    hop = int(SR * 0.05)
    n = len(f) // hop
    e = np.array([np.sqrt(np.mean(f[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    thr = 10 ** (floor_db / 20.0)
    sel = e[e > thr]
    return 20 * np.log10(np.sqrt(np.mean(sel ** 2)) + 1e-12) if len(sel) else -90


def norm_active_rms(x, target_db, floor_db=-50.0):
    cur = active_rms(x, floor_db)
    return x * (10 ** ((target_db - cur) / 20.0))


def duck_gain(narr, depth_db=11.0, smooth=0.10):
    """smooth sidechain: 1.0 when VO is silent, 10^(-depth/20) when VO speaks"""
    f = narr if narr.ndim == 1 else narr.mean(1)
    envl = uniform_filter1d(np.abs(f), int(SR * 0.02))
    envl = uniform_filter1d(envl, int(SR * 0.06))
    ref = np.percentile(envl[envl > 0], 92) if np.any(envl > 0) else 1.0
    k = np.clip(envl / max(ref, 1e-9), 0, 1) ** 0.6
    k = uniform_filter1d(k.astype(np.float32), int(SR * smooth))
    g = 10 ** (-depth_db * k / 20.0)
    return g.astype(np.float32)


def eq_and_master(x):
    """bus EQ (clean low end, presence lift) + soft clip + normalise"""
    # high-pass everything below ~34 Hz
    x = hp(x.T, 34, 2).T
    # gentle low-shelf cut to keep phone speakers clean
    b, a = signal.butter(1, 140 / (SR / 2), "low")
    low = signal.lfilter(b, a, x.T).T
    x = x - 0.22 * low
    # presence lift around 2.8 kHz for dialogue clarity
    b2, a2 = signal.butter(2, [1800 / (SR / 2), 4200 / (SR / 2)], "band")
    pres = signal.lfilter(b2, a2, x.T).T
    x = x + 0.30 * pres
    # soft knee limiter / glue
    x = np.tanh(x * 1.25) / 1.25
    return x


def main():
    print("synthesising narration...", flush=True)
    narr = build_narration()
    print("synthesising music...", flush=True)
    music = build_music()
    print("synthesising ambience...", flush=True)
    amb = build_ambience()
    print("synthesising sfx...", flush=True)
    sfx = build_sfx()

    # ---- stem levels (measured, not guessed) --------------------------------
    narr = norm_active_rms(narr, -17.0)                     # dialogue anchor
    music = norm_rms(music, -31.0)                          # bed
    amb = norm_rms(amb, -33.0)                              # room tone
    sfx = norm_rms(sfx, -26.0)                              # spot effects
    # the scare gets its own licence: normalise the stinger region hard
    i0, i1 = int(42.70 * SR), int(43.38 * SR)
    seg = sfx[i0:i1]
    if np.abs(seg).max() > 1e-6:
        sfx[i0:i1] = seg / np.abs(seg).max() * 0.92
    print(f"  stems dBFS  narr={rms_db(narr):.1f} (active {active_rms(narr):.1f})  "
          f"music={rms_db(music):.1f}  amb={rms_db(amb):.1f}  sfx={rms_db(sfx):.1f}")

    # ---- sidechain: music & sfx make room for the voice ---------------------
    g_music = duck_gain(narr, depth_db=10.0, smooth=0.12)
    g_sfx = duck_gain(narr, depth_db=5.0, smooth=0.12)
    g_amb = duck_gain(narr, depth_db=3.0, smooth=0.15)
    # the build-up section should *not* duck as hard (music is the story there)
    for a, b_ in ((39.4, 42.7), (0.0, 5.6), (50.5, 53.0)):
        i0, i1 = int(a * SR), int(b_ * SR)
        g_music[i0:i1] = np.maximum(g_music[i0:i1], 0.62)

    m2 = music * g_music[:, None]
    s2 = sfx * g_sfx[:, None]
    a2 = amb * g_amb[:, None]

    # ---- the one moment of true silence after the scare --------------------
    quiet = np.ones((N, 1), np.float32)
    quiet[int(43.40 * SR):int(43.93 * SR)] = 0.0
    m2 *= quiet
    s2 *= quiet
    a2 *= quiet                    # dead air: no ambience rescue
    hard = np.ones(N, np.float32)
    hard[int(43.40 * SR):int(43.93 * SR)] = 0.0

    mix = (narr + m2 + a2 + s2) * hard[:, None]

    # ---- sanity: is the voice clearly on top? ------------------------------
    n_mono = narr.mean(1)
    rest = (m2.mean(1) + a2.mean(1) + s2.mean(1))
    speech = np.abs(n_mono) > np.percentile(np.abs(n_mono), 85)
    ratio = 20 * np.log10((np.sqrt(np.mean(n_mono[speech] ** 2))) /
                          (np.sqrt(np.mean(rest[speech] ** 2)) + 1e-12))
    print(f"  voice-over-bed during speech: +{ratio:.1f} dB")

    out = eq_and_master(mix)
    # ---- final loudness: peak-normalise so the stylised mix keeps its shape,
    #      then a single loudnorm pass in the encode step lands it at -14 LUFS ----
    out = out * (10 ** ((-8.5 - rms_db(out)) / 20.0))
    # true-peak safety: soft-limit only the top
    tp = np.abs(out).max()
    if tp > 0.86:
        out = np.tanh(out / 0.86) * 0.86
    print(f"  master RMS {rms_db(out):.1f} dBFS  peak {np.abs(out).max():.3f}")

    for name, buf in (("narration", narr), ("music", m2), ("ambience", a2), ("sfx", s2),
                      ("mix_stereo", out)):
        p = os.path.join(AUD, f"{name}.wav")
        wavfile.write(p, SR, (np.clip(buf, -1, 1) * 32767).astype(np.int16))
        print("wrote", p)


if __name__ == "__main__":
    main()
