"""
Diegetic Roblox-style UI + subtitles, drawn with PIL.

Everything here is an APPROXIMATION of Roblox's UI language (dark rounded panels,
player list, chat lines, leave dialog) drawn from scratch - no Roblox assets used.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
ANTON = os.path.join(FONT_DIR, "anton-latin-400-normal.ttf")
INTER = os.path.join(FONT_DIR, "inter-latin-wght-normal.ttf")
MONO = os.path.join(FONT_DIR, "jetbrains-mono-latin-400-normal.ttf")

_cache = {}


def font(path, size):
    k = (path, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(path, size)
    return _cache[k]


# Roblox-ish palette
PANEL = (28, 30, 32, 232)
PANEL2 = (38, 41, 44, 235)
STROKE = (70, 74, 78, 255)
TEXT = (235, 237, 240, 255)
MUTED = (150, 156, 162, 255)
GREEN = (37, 196, 100, 255)
RED = (214, 58, 52, 255)
ACCENT = (0, 178, 255, 255)


def rounded(draw, box, r, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def text_w(draw, s, f):
    b = draw.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1]


# ---------------------------------------------------------------------------
# Player list panel
# ---------------------------------------------------------------------------
def player_list(players, title="Players", w=760, x=None, y=250,
                alpha=255, show_count=True, header_pulse=0.0,
                blank_row=False, width_scale=1.0, count=None):
    """Returns RGBA image of a Roblox-style player list."""
    f_title = font(INTER, int(40 * width_scale))
    f_row = font(INTER, int(34 * width_scale))
    f_cnt = font(INTER, int(28 * width_scale))
    row_h = int(84 * width_scale)
    W = int(w * width_scale)
    H = int((112 + row_h * max(1, len(players)) + 26) * width_scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rounded(d, (2, 2, W - 3, H - 3), 18, (PANEL[0], PANEL[1], PANEL[2], int(PANEL[3] * alpha / 255)),
            outline=(STROKE[0], STROKE[1], STROKE[2], int(255 * alpha / 255)), width=3)
    # header bar
    rounded(d, (2, 2, W - 3, int(96 * width_scale)), 18,
            (int(PANEL2[0]), int(PANEL2[1]), int(PANEL2[2]), int(240 * alpha / 255)))
    pulse = int(30 * header_pulse)
    d.text((34 * width_scale, 22 * width_scale), title, font=f_title,
           fill=(TEXT[0], TEXT[1], TEXT[2], int(min(255, 230 + pulse) * alpha / 255)))
    if show_count:
        cnt = str(len(players) if count is None else count)
        tw, _ = text_w(d, cnt, f_cnt)
        d.text((W - 44 * width_scale - tw, 30 * width_scale), cnt, font=f_cnt,
               fill=(GREEN[0], GREEN[1], GREEN[2], int(255 * alpha / 255)))
    yy = int(112 * width_scale)
    for i, p in enumerate(players):
        yc = yy + i * row_h
        if i % 2 == 0:
            d.rectangle((14 * width_scale, yc, W - 14 * width_scale, yc + row_h - 8 * width_scale),
                        fill=(255, 255, 255, int(10 * alpha / 255)))
        # avatar swatch
        r = int(15 * width_scale)
        ax, ay = 46 * width_scale, yc + row_h * 0.46
        d.ellipse((ax - r, ay - r, ax + r, ay + r), fill=(84, 88, 92, int(255 * alpha / 255)))
        if p:
            d.text((80 * width_scale, yc + 14 * width_scale), p, font=f_row,
                   fill=(TEXT[0], TEXT[1], TEXT[2], int(245 * alpha / 255)))
        else:
            # blank / corrupted name
            for k in range(4):
                bx = 80 * width_scale + k * 26 * width_scale
                d.rectangle((bx, yc + 26 * width_scale, bx + 14 * width_scale,
                             yc + 42 * width_scale), fill=(120, 124, 128, int(190 * alpha / 255)))
    return img


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
def chat_line(name, msg, w=None, alpha=255, name_color=(255, 255, 255),
              msg_color=(235, 237, 240), size=40, corrupted=False):
    f = font(INTER, size)
    # measure
    tmp = Image.new("RGBA", (10, 10))
    d = ImageDraw.Draw(tmp)
    full = f"{name}: {msg}" if name else msg
    tw = d.textbbox((0, 0), full, font=f)[2] + 10
    W = tw + 56
    H = int(size * 2.3)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=12,
                        fill=(16, 18, 20, int(150 * alpha / 255)))
    x = 22
    if name:
        d.text((x, H * 0.16), name + ":", font=f, fill=(*name_color, int(255 * alpha / 255)))
        nw = d.textbbox((0, 0), name + " ", font=f)[2]
        x += nw
    d.text((x, H * 0.16), msg, font=f, fill=(*msg_color, int(255 * alpha / 255)))
    if corrupted:
        a = np.array(img)
        for _ in range(3):
            sh = np.roll(a, np.random.randint(-2, 3), axis=1)
            a[..., :3] = np.maximum(a[..., :3], (sh[..., :3] * 0.5).astype(np.uint8))
        img = Image.fromarray(a)
    return img


# ---------------------------------------------------------------------------
# Leave menu (Roblox pause menu)
# ---------------------------------------------------------------------------
def leave_menu(w=700, alpha=255, leave_hover=False, leave_press=0.0, scale=1.0):
    f_t = font(INTER, int(44 * scale))
    f_b = font(INTER, int(40 * scale))
    f_s = font(INTER, int(26 * scale))
    W = int(w * scale)
    H = int(560 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = lambda v: int(v * alpha / 255)
    rounded(d, (0, 0, W - 1, H - 1), int(20 * scale),
            (26, 28, 30, a(238)), outline=(64, 68, 72, a(255)), width=3)
    d.text((int(40 * scale), int(30 * scale)), "Menu", font=f_t, fill=(*TEXT[:3], a(250)))
    d.line((int(30 * scale), int(100 * scale), W - int(30 * scale), int(100 * scale)),
           fill=(70, 74, 78, a(220)), width=2)
    # leave button
    bx0, by0 = int(34 * scale), int(140 * scale)
    bx1, by1 = W - int(34 * scale), int(140 * scale) + int(120 * scale)
    press = int(4 * leave_press)
    base = (176, 46, 42) if not leave_hover else (208, 58, 52)
    if leave_press > 0:
        base = (120, 30, 28)
    rounded(d, (bx0, by0 + press, bx1, by1 + press), int(14 * scale),
            (*base, a(255)), outline=(255, 120, 110, a(190)), width=2)
    label = "Leave Game"
    tw = d.textbbox((0, 0), label, font=f_b)[2]
    d.text(((W - tw) / 2, by0 + press + int(34 * scale)), label, font=f_b,
           fill=(255, 245, 244, a(255)))
    # settings rows
    for i, s in enumerate(("Settings", "Screenshot", "Report")):
        yy = int(300 * scale) + i * int(72 * scale)
        rounded(d, (bx0, yy, bx1, yy + int(58 * scale)), int(10 * scale),
                (44, 47, 50, a(230)))
        d.text((bx0 + int(26 * scale), yy + int(12 * scale)), s, font=f_s,
               fill=(*MUTED[:3], a(240)))
    return img


# ---------------------------------------------------------------------------
# misc widgets
# ---------------------------------------------------------------------------
def time_badge(time_str="3:00 AM", scale=1.0):
    f = font(MONO, int(34 * scale))
    tmp = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(tmp)
    tw = d.textbbox((0, 0), time_str, font=f)[2]
    W, H = tw + int(56 * scale), int(76 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=int(12 * scale), fill=(10, 11, 13, 190),
                        outline=(80, 84, 88, 160), width=2)
    d.text(((W - tw) / 2, int(20 * scale)), time_str, font=f, fill=(230, 232, 236, 240))
    return img


def cursor_img(scale=1.0):
    s = int(36 * scale)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(2, 2), (2, s * 0.78), (s * 0.30, s * 0.60), (s * 0.46, s * 0.96),
           (s * 0.60, s * 0.90), (s * 0.44, s * 0.56), (s * 0.72, s * 0.50)]
    d.polygon(pts, fill=(250, 250, 252, 255), outline=(20, 20, 22, 255))
    return img


def join_screen(server_line="Server: 1/12 players", game="abandoned_hospital_v7",
                scale=1.0, dots=3):
    f_g = font(INTER, int(38 * scale))
    f_s = font(MONO, int(26 * scale))
    W, H = int(900 * scale), int(320 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rounded(d, (0, 0, W - 1, H - 1), int(18 * scale), (12, 13, 15, 214),
            outline=(60, 64, 68, 190), width=3)
    d.text((int(40 * scale), int(36 * scale)), "Joining game" + "." * dots, font=f_g,
           fill=(235, 238, 242, 250))
    d.text((int(42 * scale), int(112 * scale)), game, font=f_s, fill=(140, 200, 255, 235))
    d.text((int(42 * scale), int(170 * scale)), server_line, font=f_s, fill=(170, 176, 182, 235))
    # progress bar
    bx0, by0, bx1, by1 = int(40 * scale), int(250 * scale), W - int(40 * scale), int(250 * scale) + int(16 * scale)
    rounded(d, (bx0, by0, bx1, by1), int(8 * scale), (40, 44, 48, 230))
    return img


def warning_strip(text="CONNECTION LOST", scale=1.0, alpha=255):
    f = font(ANTON, int(52 * scale))
    tmp = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(tmp)
    tw = d.textbbox((0, 0), text, font=f)[2]
    W, H = int(tw + 90 * scale), int(104 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W - 1, H - 1), fill=(120, 12, 10, int(210 * alpha / 255)))
    d.rectangle((0, 0, W - 1, int(6 * scale)), fill=(255, 60, 50, alpha))
    d.rectangle((0, H - int(7 * scale), W - 1, H - 1), fill=(255, 60, 50, alpha))
    d.text(((W - tw) / 2, int(18 * scale)), text, font=f,
           fill=(255, 240, 238, alpha))
    return img


def title_card(lines, scale=1.0, fonts=None, colors=None, shadow=True):
    """Multi-line headline card (Anton), centered. Returns RGBA."""
    fonts = fonts or [font(ANTON, int(150 * scale)) for _ in lines]
    tmp = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(tmp)
    widths, heights = [], []
    for ln, f in zip(lines, fonts):
        b = d.textbbox((0, 0), ln, font=f)
        widths.append(b[2] - b[0]); heights.append(b[3] - b[1] + int(26 * scale))
    W = max(widths) + int(40 * scale)
    H = sum(heights) + int(40 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = int(20 * scale)
    for i, (ln, f) in enumerate(zip(lines, fonts)):
        x = (W - widths[i]) // 2
        col = (colors[i] if colors else (242, 242, 244, 255))
        if shadow:
            for dx, dy in ((-4, 4), (4, 4), (-4, -4), (4, -4)):
                d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), ln, font=f, fill=col)
        y += heights[i]
    return img


def subtitles_block(words, size=64, max_w=980, scale=1.0, highlight=(255, 62, 48, 255),
                    hot=False, keywords=()):
    """words: list of (word, is_key). Renders wrapped subtitle lines with outline."""
    f = font(ANTON, int(size * scale))
    fw = font(ANTON, int(size * scale))
    tmp = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(tmp)
    space = d.textbbox((0, 0), " ", font=f)[2] + int(8 * scale)
    words = [(w.upper(), k) for (w, k) in words]
    lines, cur, cur_w = [], [], 0
    for wd, key in words:
        wlen = d.textbbox((0, 0), wd, font=fw)[2]
        if cur_w + wlen > max_w * scale and cur:
            lines.append((cur, cur_w))
            cur, cur_w = [], 0
        cur.append((wd, key))
        cur_w += wlen + space
    if cur:
        lines.append((cur, cur_w))
    lh = int(size * scale * 1.18)
    W = int(max_w * scale) + int(40 * scale)
    H = lh * len(lines) + int(28 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = int(10 * scale)
    for ln, wlen in lines:
        x = (W - wlen + space) // 2
        for wd, key in ln:
            col = highlight if key else ((255, 255, 255, 255) if not hot else (255, 236, 232, 255))
            for dx, dy in ((-3, 3), (3, 3), (-3, -3), (3, -3), (0, 4), (4, 0), (-4, 0), (0, -4)):
                d.text((x + dx, y + dy), wd, font=f, fill=(0, 0, 0, 225))
            d.text((x, y), wd, font=f, fill=col)
            x += d.textbbox((0, 0), wd, font=f)[2] + space
        y += lh
    return img


def glow(img, radius=18, strength=1.4):
    a = img.split()[3]
    g = a.filter(ImageFilter.GaussianBlur(radius))
    g = g.point(lambda v: min(255, int(v * strength)))
    out = img.copy()
    out.putalpha(Image.composite(g, a, a))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base = Image.alpha_composite(base, Image.new("RGBA", img.size, (255, 255, 255, 0)))
    return out


def end_card(scale=1.0, sub="0 PLAYERS ONLINE", title="I JOINED A ROBLOX SERVER\nWITH ONLY ONE PLAYER", accent=(220, 40, 34, 255)):
    W, H = int(1080 * scale), int(1920 * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    f1 = font(ANTON, int(96 * scale))
    f2 = font(MONO, int(34 * scale))
    lines = ["I JOINED A ROBLOX", "SERVER WITH ONLY", "ONE PLAYER"]
    y = int(700 * scale)
    for i, ln in enumerate(lines):
        b = d.textbbox((0, 0), ln, font=f1)
        tw = b[2] - b[0]
        col = (245, 245, 247, 255)
        d.text(((W - tw) / 2, y), ln, font=f1, fill=col)
        y += int(110 * scale)
    d.text(((W - d.textbbox((0, 0), sub, font=f2)[2]) / 2, y + int(120 * scale)), sub,
           font=f2, fill=(190, 40, 34, 255))
    return img
