"""
THE DIRECTOR - builds the finished 1080x1920 frames for this short.

Everything is procedural:
  * 3D "gameplay" from the numpy Roblox-style renderer (engine.py)
  * diegetic Roblox UI (ui.py): player list, chat, leave menu, cursor, join box
  * subtitles burned per frame (Anton, keyword highlights, auto-built from VO)
  * editing FX: hand-held shake, push-ins, glitch cuts, letterbox, grain,
    vignette, chromatic split, flash frame, cut-to-black

The cut is locked to the narration that was generated for this exact edit
(see TIMELINE below / TIMELINE.md).
"""
import math
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import Renderer, Light, Mat, add_avatar, get_mat, rot_y, rot_x
import scene as SC
import ui
from scene import build_world

W, H = 1080, 1920
FPS = 30
UNIT = 1.0
GAIN_DEFAULT = {f"panel{i}": (2.3 if i % 2 == 0 else 1.35) for i in range(9)}
OUT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ============================================================================
# TIMELINE (seconds). Locked to the generated VO.
# ============================================================================
T = {
    "hook_black_end": 0.30,
    "lobby_in": 6.40,
    "lobby_out": 9.15,
    "shot3_in": 9.15,
    "shot3_out": 13.30,
    "approach_out": 17.60,
    "list_open": 18.00,
    "list_zero": 20.05,
    "zero_in": 21.00,
    "zero_out": 22.90,
    "chat_in": 23.00,
    "chat1_t": 25.10,
    "silence_in": 26.60,
    "turn_in": 28.10,
    "turn_out": 31.70,
    "chat2_in": 31.70,
    "chat2_out": 34.60,
    "menu_in": 34.60,
    "menu_out": 39.40,
    "moved_in": 39.40,
    "quiet_in": 41.30,
    "scare_in": 42.75,
    "black_in": 43.38,
    "after_in": 43.95,
    "after_out": 50.50,
    "card_in": 50.50,
    "end_in": 52.40,
    "end": 56.50,
}

# ---- narration placement (measured from the generated files) --------------
VO_START = {
    1: 0.45, 2: 9.70, 3: 18.30, 4: 21.30, 5: 23.40,
    6: 28.10, 7: 31.70, 8: 34.60, 9: 39.40, 10: 43.95,
}
VO_DUR = {1: 8.70, 2: 7.88, 3: 2.35, 4: 1.40, 5: 3.11,
          6: 2.30, 7: 1.61, 8: 3.54, 9: 1.87, 10: 6.61}

# phrase text for subtitles; UPPERCASE words are highlighted
VO_TEXT = {
    1: "I JOINED a ROBLOX server | with ONLY ONE PLAYER. | Three A.M. | "
       "Couldn't sleep... so I picked a random horror game.",
    2: "It said ONE PLAYER ONLINE. | Just one. | I found him at the END of the HALL... | "
       "STANDING completely STILL.",
    3: "So I CHECKED the player list AGAIN.",
    4: "ZERO PLAYERS.",
    5: "Then the chat LIT UP. | STOP LOOKING AT ME.",
    6: "I TURNED AROUND. | NOBODY.",
    7: "WHY ARE YOU STILL PLAYING?",
    8: "I hit LEAVE. | NOTHING. | The button wouldn't RESPOND.",
    9: "Something MOVED | BEHIND me.",
    10: "Then I CHECKED the player list AGAIN. | And REALIZED something. | "
        "There had NEVER been another PLAYER.",
}


def build_subs():
    """Split each VO chunk into phrase-timed subtitle blocks."""
    subs = []
    for k in sorted(VO_TEXT):
        t0 = VO_START[k]
        dur = VO_DUR[k]
        phrases = [p.strip() for p in VO_TEXT[k].split("|")]
        weights = [max(6, len(p)) for p in phrases]
        tot = sum(weights)
        # skip the leading mic-lead silence
        cur = t0 + 0.10
        span = dur - 0.30
        for p, w in zip(phrases, weights):
            d = span * w / tot
            words = []
            for wd in p.split():
                core = "".join(c for c in wd if c.isalnum())
                key = bool(core) and core.isupper() and len(core) > 2 and core not in ("A", "I")
                words.append((wd, 1 if key else 0))
            if words:
                subs.append((cur, cur + d, words))
            cur += d
    return subs


SUBS = build_subs()
HOT_FROM = 21.20      # everything after this reads as 'cold / frightened'


# ---------------------------------------------------------------------------
def kf(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def shake(t, amp=1.0, speed=1.0, seed=0.0):
    a = math.sin(t * 31.0 * speed + seed) * math.sin(t * 17.3 * speed + 1.7 + seed)
    b = math.sin(t * 23.7 * speed + 2.3 + seed) * math.sin(t * 41.1 * speed + seed)
    return a * amp, b * amp


def breath(t, period=4.0):
    return 0.5 + 0.5 * math.sin(t * 2 * math.pi / period)


class Director:
    def __init__(self, unit=UNIT):
        self.unit = unit
        self.W, self.H = W, H
        self.rw, self.rh = int(W * unit), int(H * unit)
        self.R = Renderer(self.rw, self.rh, fov_y=68)
        build_world(self.R)
        self.fl = Light((0, 0, 0), (1.0, 0.93, 0.80), 4.2, 34.0, name="flash",
                        decay=0.035, spot_cos=(0.74, 0.96))
        self.avatar = None
        self._sc = None
        self._ui = {}
        self._subs = {}
        self.prepare()

    # -- cached overlays --------------------------------------------------
    def prepare(self):
        U = self._ui
        U["pl1"] = ui.player_list(["Guest_4471"], w=640, width_scale=1.0)
        U["pl0"] = ui.player_list([""], w=640, width_scale=1.0, blank_row=True, count=0)
        U["chat1"] = ui.chat_line("xX_D3AD_Xx", "STOP LOOKING AT ME.", size=46,
                                  name_color=(255, 86, 70))
        U["chat2"] = ui.chat_line("xX_D3AD_Xx", "WHY ARE YOU STILL PLAYING?", size=46,
                                  name_color=(255, 86, 70))
        U["menu"] = ui.leave_menu(scale=1.0)
        U["menu_hi"] = ui.leave_menu(scale=1.0, leave_hover=True)
        U["cursor"] = ui.cursor_img(scale=1.0)
        U["badge"] = ui.time_badge("3:00 AM", scale=1.0)
        U["join"] = ui.join_screen(scale=1.0)
        U["warn"] = ui.warning_strip("CONNECTION LOST", scale=1.0)
        U["t1a"] = ui.title_card(["I JOINED A"], scale=0.92)
        U["t1b"] = ui.title_card(["ROBLOX SERVER"], scale=0.92)
        U["t1c"] = ui.title_card(["WITH ONLY"], scale=0.92,
                                 colors=[(228, 228, 232, 255)])
        U["t1d"] = ui.title_card(["ONE PLAYER"], scale=0.98,
                                 colors=[(255, 52, 44, 255)])
        U["c_zero"] = ui.title_card(["ZERO"], scale=1.25, colors=[(255, 45, 38, 255)])
        U["c_pl"] = ui.title_card(["PLAYERS"], scale=1.25, colors=[(255, 45, 38, 255)])
        U["c_line1"] = ui.title_card(["THERE WAS NEVER"], scale=0.62)
        U["c_line2"] = ui.title_card(["ANOTHER PLAYER"], scale=0.72,
                                     colors=[(255, 52, 44, 255)])
        U["end"] = ui.end_card(scale=1.0)
        for (t0, t1, words) in SUBS:
            self._subs[(round(t0, 3), round(t1, 3))] = ui.subtitles_block(
                words, size=84, scale=1.0, hot=True)

    # -- compositing helpers ---------------------------------------------
    def _blit(self, canvas, img, center=None, xy=None, alpha=1.0, scale=1.0):
        if scale != 1.0:
            img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))),
                             Image.LANCZOS)
        if alpha < 1.0:
            a = img.split()[3].point(lambda v: int(v * alpha))
            img = img.copy()
            img.putalpha(a)
        if center is not None:
            xy = (int(center[0] - img.width / 2), int(center[1] - img.height / 2))
        x, y = xy
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(canvas.width, x + img.width), min(canvas.height, y + img.height)
        if x1 <= x0 or y1 <= y0:
            return
        canvas.alpha_composite(img.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

    def _subtitle(self, canvas, t):
        for (t0, t1, words) in SUBS:
            if t0 <= t <= t1:
                img = self._subs[(round(t0, 3), round(t1, 3))]
                a = 1.0
                if t - t0 < 0.09:
                    a = (t - t0) / 0.09
                if t1 - t < 0.09:
                    a = (t1 - t) / 0.09
                self._blit(canvas, img, xy=(int((self.W - img.width) / 2), int(self.H * 0.805)),
                           alpha=max(0.0, min(1.0, a)))

    # -- avatar management ------------------------------------------------
    def _avatar_at(self, pos, yaw=0.0, seed=0.0, palette=None, **kw):
        scale = kw.pop("scale", 1.0)
        self._avatars_off()
        if hasattr(self.R, "patches") and getattr(self, "_world_n", None) is None:
            self._world_n = len(self.R.boxes)
        self.avatar = add_avatar(self.R, pos, yaw=yaw, seed=seed, scale=scale,
                                 palette=palette, **kw)

    def _avatars_off(self):
        if self.avatar:
            for b in self.avatar:
                b.visible = False
        self.avatar = None

    # ==================================================================
    # FRAME
    # ==================================================================
    def frame(self, t):
        lf = self._local_state(t)
        if lf == "black":
            return np.zeros((self.H, self.W, 3), np.uint8)

        gain = dict(GAIN_DEFAULT)
        fl_gain, fov, flash, roll = 1.0, 68.0, 0.0, 0.0

        # ---------- 0. hook, title over corridor ----------------------
        if t < T["lobby_in"]:
            u = (t - T["hook_black_end"]) / (T["lobby_in"] - T["hook_black_end"])
            sx, sy = shake(t, 0.010, 1.4)
            self._cam((0.9 + 0.20 * u + sx, 5.05 + sy, 3.2 + 1.6 * u),
                      0.02 + 0.010 * math.sin(t * 0.9), -0.005, 70)
            self._avatar_at((-0.4, 0.0, 30.0), yaw=0.35, seed=3.0)
            fl_gain = 0.9
        # ---------- 1. lobby / join screen ----------------------------
        elif t < T["lobby_out"]:
            u = (t - T["lobby_in"]) / (T["lobby_out"] - T["lobby_in"])
            sx, sy = shake(t, 0.008, 1.0)
            self._cam((0.0 + sx, 5.0 + sy, -5.2 + 0.35 * u), math.pi, 0.0, 72)
            self._avatar_at((-0.4, 0.0, 30.0), yaw=0.35, seed=3.0)
            fl_gain = 1.0
        # ---------- 2. "one player online. just one." -----------------
        elif t < T["shot3_out"]:
            u = (t - T["shot3_in"]) / (T["shot3_out"] - T["shot3_in"])
            sx, sy = shake(t, 0.010, 1.2)
            self._cam((0.4 + sx, 5.02 + sy, 12.4 + 2.0 * u), 0.0, -0.01, 70)
            self._avatar_at((-0.5, 0.0, 30.0), yaw=0.30, seed=3.0)
            fl_gain = 1.0
        # ---------- 3. approach: he's standing still ------------------
        elif t < T["approach_out"]:
            u = (t - T["shot3_out"]) / (T["approach_out"] - T["shot3_out"])
            sx, sy = shake(t, 0.012, 0.9)
            self._cam((0.18 + sx, 5.0 + sy, 16.6 + 1.4 * u), 0.0, 0.02, 46 - 3 * u)
            self._avatar_at((-0.4, 0.0, 33.5), yaw=math.pi, seed=3.0,
                            head_tilt=0.02 * math.sin(t * 2))
            fl_gain = 1.5
        # ---------- 4. player list re-open ---------------------------
        elif t < T["zero_in"]:
            sx, sy = shake(t, 0.010, 1.0)
            self._cam((0.18 + sx, 5.0 + sy, 18.0), 0.0, 0.015, 45)
            self._avatar_at((-0.4, 0.0, 33.5), yaw=math.pi, seed=3.0)
            fl_gain = 1.5
        # ---------- 5. ZERO PLAYERS - he is gone ---------------------
        elif t < T["zero_out"]:
            self._avatars_off()
            sx, sy = shake(t, 0.016, 1.7)
            self._cam((0.18 + sx, 5.03 + sy, 21.0), 0.0, 0.015, 58)
            fl_gain = 1.0
        # ---------- 6. chat appears ----------------------------------
        elif t < T["silence_in"]:
            u = (t - T["zero_out"]) / (T["silence_in"] - T["zero_out"])
            sx, sy = shake(t, 0.009, 0.9)
            self._cam((0.0 + sx, 5.0 + sy, 24.6 + 0.5 * u), 0.0, 0.0, 66)
            fl_gain = 0.85
        # ---------- 7. silence beat ----------------------------------
        elif t < T["turn_in"]:
            u = (t - T["silence_in"]) / (T["turn_in"] - T["silence_in"])
            sx, sy = shake(t, 0.010 + 0.012 * u, 1.6)
            self._cam((0.0 + sx, 5.0 + sy, 25.1), 0.0, 0.0, 62 - 4 * u)
            fl_gain = 0.7
        # ---------- 8. whip pan 180 ----------------------------------
        elif t < T["turn_out"]:
            u = min(1.0, (t - T["turn_in"]) / 0.70)
            uu = u * u * (3 - 2 * u)
            sx, sy = shake(t, 0.026 * (1 - u) + 0.006, 2.2)
            self._cam((sx, 5.0 + sy, 25.0), math.pi * uu, -0.01 * (1 - u), 72)
            roll = 0.05 * (1 - u)
            fl_gain = 0.95
        # ---------- 9. chat 2 ----------------------------------------
        elif t < T["chat2_out"]:
            u = (t - T["chat2_in"]) / (T["chat2_out"] - T["chat2_in"])
            sx, sy = shake(t, 0.010, 1.1)
            self._cam((0.0 + sx, 5.0 + sy, 25.0 + 0.6 * u), math.pi, 0.0, 70)
            fl_gain = 0.85
        # ---------- 10. leave menu -----------------------------------
        elif t < T["menu_out"]:
            u = (t - T["menu_in"]) / (T["menu_out"] - T["menu_in"])
            sx, sy = shake(t, 0.012 + 0.01 * u, 1.4 + u)
            self._cam((0.25 + sx, 5.0 + sy, 24.4 - 0.4 * u),
                      math.pi + 0.035 * math.sin(t * 1.7), 0.0, 68)
            fl_gain = 0.8
        # ---------- 11. something moved behind me --------------------
        elif t < T["quiet_in"]:
            u = (t - T["moved_in"]) / (T["quiet_in"] - T["moved_in"])
            sx, sy = shake(t, 0.014 + 0.02 * u, 1.9)
            yaw = math.pi * (1 - min(1.0, u * 2.2))
            self._cam((sx, 5.0 + sy, 25.0), yaw, 0.0, 74)
            fl_gain = 1.0
        # ---------- 12. dead quiet: flashlight dies ------------------
        elif t < T["scare_in"]:
            u = (t - T["quiet_in"]) / (T["scare_in"] - T["quiet_in"])
            sx, sy = shake(t, 0.020 + 0.02 * u, 2.6)
            self._cam((sx * 1.5, 5.0 + sy, 25.2), 0.05 * math.sin(t * 7), 0.0, 58)
            fl_gain = max(0.0, 1.0 - u * 1.4)
            gain = {k: v * max(0.0, 0.55 - u * 0.9) for k, v in gain.items()}
        # ---------- 13. JUMP SCARE ----------------------------------
        elif t < T["black_in"]:
            u = (t - T["scare_in"]) / (T["black_in"] - T["scare_in"])
            sx = math.sin(t * 110) * 0.040
            sy = math.sin(t * 87) * 0.030
            self._cam((0.0 + sx, 5.20 + sy, 23.2 - 0.18 * u), 0.0, 0.0, 47)
            self._avatar_at((0.0, 0.0, 28.3), yaw=math.pi, seed=11.0, scary=True,
                            face_style="dark", arm_raise=1.25, scale=1.34,
                            palette={"head": (0.020, 0.019, 0.022),
                                     "torso": (0.014, 0.013, 0.016),
                                     "arm": (0.020, 0.019, 0.022),
                                     "leg": (0.014, 0.013, 0.016)})
            # dedicated scare lighting: cold top light + crimson rim behind
            self._scare_lights()
            fl_gain = 0.0
            gain = {k: 0.0 for k in gain}
            flash = 0.10
            roll = 0.05 * math.sin(t * 60)
        # ---------- 14. aftermath -----------------------------------
        elif t < T["card_in"]:
            self._avatars_off()
            u = (t - T["after_in"]) / (T["card_in"] - T["after_in"])
            sx, sy = shake(t, 0.007, 0.5)
            self._cam((0.30 + sx, 5.02 + sy, 3.4 + 0.5 * u), 0.02, -0.01, 70)
            fl_gain = 0.85
        # ---------- 15. punch card ---------------------------------
        else:
            return self._card_frames(t)

        img = self._finish(t, gain, fl_gain, fov, flash, roll)
        return img

    def _scare_lights(self):
        if self._sc is None:
            self._sc = [
                Light((2.6, 9.0, 27.0), (0.55, 0.66, 1.0), 2.6, 14.0, name="sc_top"),
                Light((-0.1, 5.4, 31.5), (1.0, 0.18, 0.10), 3.4, 12.0, name="sc_rim"),
                Light((0.4, 4.0, 25.6), (1.0, 0.55, 0.45), 0.55, 9.0, name="sc_fill"),
            ]
            for L in self._sc:
                self.R.lights.append(L)
        for L in self._sc:
            if not L.visible if hasattr(L, "visible") else False:
                pass

    def _cam(self, pos, yaw, pitch, fov, roll=0.0):
        self.R.set_camera(pos, yaw, pitch, fov_y=fov, roll=roll)

    def _local_state(self, t):
        if t < T["hook_black_end"]:
            return "black"
        if T["black_in"] <= t < T["after_in"]:
            return "black"
        return "shot"

    # ------------------------------------------------------------------
    def _finish(self, t, gain, fl_gain, fov, flash=0.0, roll=0.0):
        if roll:
            self._cam((self.R.cam_pos[0], self.R.cam_pos[1], self.R.cam_pos[2]),
                      math.atan2(self.R.fwd[0], self.R.fwd[2]), 0.0, fov, roll=roll)
        img, depth = self.R.render(lgain=gain,
                                   flashlight=(self.fl, fl_gain) if fl_gain > 0.001 else None)
        img = np.clip(img, 0, 1)
        if self.unit != 1.0:
            im = Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
            img = np.array(im, np.float32) / 255.0
        img = np.clip(img * 1.18, 0, 1)
        lum = img.mean(axis=2, keepdims=True)
        shadow = np.clip(1.0 - lum * 3.0, 0, 1)
        img = np.clip(img + shadow * np.array([-0.014, -0.004, 0.032], np.float32), 0, 1)
        img = img ** 0.94
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        r = np.sqrt(((xx - self.W * 0.5) / (self.W * 0.62)) ** 2 +
                    ((yy - self.H * 0.48) / (self.H * 0.62)) ** 2)
        vig = np.clip(1.0 - 0.42 * np.clip(r - 0.48, 0, 2) ** 1.5, 0, 1)[..., None]
        img = img * vig
        g = np.random.default_rng(int(t * FPS) + 7).normal(0, 0.016, (self.H, self.W, 1)).astype(np.float32)
        img = np.clip(img + g * (0.55 + 0.5 * (1 - lum)), 0, 1)
        if flash > 0:
            img = np.clip(img + 0.52 * flash, 0, 1)
        frame = Image.fromarray((img * 255).astype(np.uint8)).convert("RGBA")
        self._overlay_ui(frame, t)
        self._post_fx(frame, t)
        return np.array(frame.convert("RGB"))

    # -- UI overlay -----------------------------------------------------
    def _overlay_ui(self, frame, t):
        U = self._ui
        self._blit(frame, U["badge"], xy=(760, 96), alpha=0.82)

        if T["lobby_in"] + 0.25 <= t < T["lobby_out"] - 0.5:      # join box
            k = min(1.0, (t - T["lobby_in"] - 0.25) / 0.2)
            self._blit(frame, U["join"], center=(540, 720), alpha=k * 0.96)
        if T["shot3_in"] + 0.25 <= t < T["shot3_in"] + 2.9:      # player list
            k = min(1.0, (t - T["shot3_in"] - 0.25) / 0.2)
            self._blit(frame, U["pl1"], xy=(int(540 - 320), 300), alpha=k)
        if T["list_open"] <= t < 21.30:                          # list -> corrupted
            k = min(1.0, (t - T["list_open"]) / 0.2)
            if t < T["list_zero"]:
                self._blit(frame, U["pl1"], xy=(int(540 - 320), 300), alpha=k)
            else:
                flick = 1.0 if (int((t - T["list_zero"]) * 30) % 3) != 0 else 0.3
                self._blit(frame, U["pl0"], xy=(int(540 - 320), 300), alpha=flick)
        if T["chat1_t"] <= t < T["silence_in"]:                   # chat 1
            self._blit(frame, U["chat1"], xy=(60, 1290), alpha=1.0)
        if T["chat2_in"] + 0.15 <= t < T["chat2_out"]:            # chat 2
            k = min(1.0, (t - T["chat2_in"] - 0.15) / 0.2)
            self._blit(frame, U["chat2"], xy=(60, 1290), alpha=k)
        if T["menu_in"] <= t < T["menu_out"]:                     # leave menu
            k = min(1.0, (t - T["menu_in"]) / 0.18)
            mi = U["menu_hi"] if (t * 6) % 2 < 1 else U["menu"]
            self._blit(frame, mi, center=(540, 880), alpha=k)
            cu = U["cursor"]
            if t < 35.9:
                u = min(1.0, (t - T["menu_in"]) / 1.25)
                cx = kf(u, [(0, 400), (1, 540)]); cy = kf(u, [(0, 1210), (1, 745)])
            else:
                phase = (t - 35.9) % 0.42
                press = math.sin(min(1.0, phase / 0.42) * math.pi)
                cx = 540 + 4 * math.sin(t * 40); cy = 745 + press * 9
            self._blit(frame, cu, center=(cx, cy), alpha=k)
            if t > 37.1:
                self._blit(frame, U["warn"], center=(540, 292),
                           alpha=min(1.0, (t - 37.1) / 0.3) * 0.95)

        if T["after_in"] <= t < T["after_out"] and t > T["after_in"] + 1.0:
            a = min(1.0, (t - T["after_in"] - 1.0) / 0.35)
            self._blit(frame, U["pl0"], xy=(int(540 - 320), 300), alpha=a)

        # ---- HOOK title (over the first line) ----
        if 0.55 <= t < 5.6:
            lines = [(U["t1a"], 300, 0.55), (U["t1b"], 452, 1.05),
                     (U["t1c"], 604, 1.70), (U["t1d"], 762, 2.35)]
            for card, y, t_on in lines:
                a = min(1.0, max(0.0, (t - t_on) / 0.12))
                if t > 5.15:
                    a *= max(0.0, 1.0 - (t - 5.15) / 0.45)
                if a > 0.01:
                    self._blit(frame, card, center=(540, y), alpha=a)
        # ---- punch card (50.5 - 52.4) ----
        if T["card_in"] <= t < T["end_in"]:
            self._blit(frame, U["c_line1"], center=(540, 780), alpha=min(1.0, (t - T["card_in"]) / 0.15))
            self._blit(frame, U["c_line2"], center=(540, 900), alpha=min(1.0, (t - T["card_in"] - 0.12) / 0.15))

        if 0.55 <= t < T["card_in"] - 0.05:
            self._subtitle(frame, t)

    # -- post FX --------------------------------------------------------
    GLITCH = [(0.30, 0.40), (6.40, 6.52), (9.15, 9.27), (13.30, 13.42),
              (17.60, 17.72), (21.00, 21.12), (23.00, 23.12), (28.10, 28.20),
              (31.70, 31.82), (34.60, 34.72), (39.40, 39.52), (42.75, 42.88),
              (43.38, 43.46), (43.95, 44.07)]

    def _post_fx(self, frame, t):
        d = ImageDraw.Draw(frame)
        bar = 26
        d.rectangle((0, 0, self.W, bar), fill=(4, 4, 5, 255))
        d.rectangle((0, self.H - bar, self.W, self.H), fill=(4, 4, 5, 255))
        for (g0, g1) in self.GLITCH:
            if g0 <= t < g1:
                a = np.array(frame.convert("RGB"))
                k = 1.0 - (t - g0) / max(g1 - g0, 1e-3)
                rows = 30
                rng = np.random.default_rng(int(t * 1000))
                for i in range(rows):
                    y0 = int(i * self.H / rows); y1 = int((i + 1) * self.H / rows)
                    s = int(rng.integers(-70, 70) * k)
                    if s:
                        a[y0:y1] = np.roll(a[y0:y1], s, axis=1)
                a[..., 0] = np.roll(a[..., 0], int(12 * k), axis=1)
                a[..., 2] = np.roll(a[..., 2], int(-12 * k), axis=1)
                frame.paste(Image.fromarray(a), (0, 0))
                break

    def _card_frames(self, t):
        img = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 255))
        U = self._ui
        if t < T["end_in"]:
            sweep = (t - T["card_in"]) / (T["end_in"] - T["card_in"])
            self._blit(img, U["c_line1"], center=(540, 850),
                       alpha=min(1.0, sweep * 6))
            self._blit(img, U["c_line2"], center=(540, 975),
                       alpha=min(1.0, max(0.0, (sweep - 0.18) * 5)),
                       scale=1.0 + 0.03 * min(1.0, sweep))
        else:
            a = min(1.0, (t - T["end_in"]) / 0.35)
            self._blit(img, U["end"], center=(540, 960), alpha=a)
            if t > T["end"] - 0.7:
                fade = 1.0 - (t - (T["end"] - 0.7)) / 0.7
                arr = np.array(img.convert("RGB")).astype(np.float32) * max(0.0, fade)
                return arr.astype(np.uint8)
        return np.array(img.convert("RGB"))


# ---------------------------------------------------------------- runner
def render_range(t0, t1, out_dir, unit=UNIT):
    os.makedirs(out_dir, exist_ok=True)
    D = Director(unit=unit)
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for f in range(f0, f1):
        path = os.path.join(out_dir, f"{f:05d}.jpg")
        if os.path.exists(path):
            continue
        t = f / FPS
        tt = time.time()
        arr = D.frame(t)
        Image.fromarray(arr).save(path, quality=93, subsampling=0)
        if f % 45 == 0:
            print(f"  [{f:05d}] t={t:6.2f}s  {time.time()-tt:.2f}s/frame", flush=True)


def _worker(args):
    t0, t1, out, unit = args
    render_range(t0, t1, out, unit=unit)
    return (t0, t1)


if __name__ == "__main__":
    import multiprocessing as mp
    if len(sys.argv) > 1 and sys.argv[1] == "all":
        out = os.path.join(OUT_ROOT, "frames", "final")
        unit = float(sys.argv[2]) if len(sys.argv) > 2 else UNIT
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        total = T["end"]
        # shot boundaries so workers don't split mid-shot (keeps culling warm)
        bounds = [0.0, 9.15, 17.60, 23.00, 34.60, 43.95, T["end"]]
        jobs = []
        for i in range(len(bounds) - 1):
            a, b = bounds[i], bounds[i + 1]
            # split long segments into ~6s chunks
            L = b - a
            k = max(1, int(round(L / 6.0)))
            for j in range(k):
                jobs.append((a + L * j / k, a + L * (j + 1) / k, out, unit))
        jobs.sort(key=lambda x: -x[1])
        print(f"{len(jobs)} jobs, {n} workers, {unit} unit scale", flush=True)
        with mp.Pool(n) as pool:
            for r in pool.imap_unordered(_worker, jobs):
                print("done", [round(x, 2) for x in r[:2]], flush=True)
        print("RENDER COMPLETE", flush=True)
    else:
        a0 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
        a1 = float(sys.argv[2]) if len(sys.argv) > 2 else 2.2
        unit = float(sys.argv[3]) if len(sys.argv) > 3 else UNIT
        out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(OUT_ROOT, "frames", "test")
        render_range(a0, a1, out, unit=unit)
