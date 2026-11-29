"""
Original Roblox-style 3D horror renderer (pure numpy).

Production notes
---------------
* Renders an ORIGINAL procedural Roblox-style scene. No licensed footage used.
* Materials are baked to tileable textures then sampled (fast + detailed).
* Lights: point lights with quadratic-ish falloff + optional spot cone (flashlight).
* Fog, bloom, filmic tonemap.
* Blocky R6 avatars with bevel highlights and face features.
* Axis conventions: x right, y up, z forward.
"""
import math
import numpy as np

F32 = np.float32

# ----------------------------------------------------------------------------
# math helpers
# ----------------------------------------------------------------------------


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=F32)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=F32)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=F32)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def clamp(x, a, b):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------
# fast integer-hash value noise (BEFORE baking; baking happens once)
# ----------------------------------------------------------------------------
def _hash2(ix, iy, seed):
    ix = ix.astype(np.int64); iy = iy.astype(np.int64)
    h = (ix * 374761393 + iy * 668265263 + (int(seed * 1000) & 0x7FFFFFFF) * 2654435761) & 0xFFFFFFFF
    h = h.astype(np.uint32)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h = h ^ (h >> np.uint32(16))
    return (h & np.uint32(0xFFFFFF)).astype(np.float32) / np.float32(0xFFFFFF)


def vnoise(u, v, seed=0.0):
    iu = np.floor(u).astype(np.int32)
    iv = np.floor(v).astype(np.int32)
    fu = (u - iu).astype(np.float32)
    fv = (v - iv).astype(np.float32)
    su = fu * fu * (3 - 2 * fu)
    sv = fv * fv * (3 - 2 * fv)
    a = _hash2(iu, iv, seed)
    b = _hash2(iu + 1, iv, seed)
    c = _hash2(iu, iv + 1, seed)
    d = _hash2(iu + 1, iv + 1, seed)
    return (a * (1 - su) + b * su) * (1 - sv) + (c * (1 - su) + d * su) * sv


def fbm(u, v, seed=0.0, oct=4):
    a, s, f, tot = 0.5, 0.0, 1.0, 0.0
    for i in range(oct):
        s = s + a * vnoise(u * f, v * f, seed + i * 13.1)
        tot += a
        a *= 0.5
        f *= 2.03
    return s / tot


# ----------------------------------------------------------------------------
# Material definition + texture baking
# ----------------------------------------------------------------------------
_MAT_CACHE = {}
_CORNERS = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], F32)


def get_mat(kind, color, **kw):
    """Cached material factory (texture bakes are expensive -> once per variant)."""
    key = (kind, tuple(np.round(np.asarray(color, F32), 4).tolist()), tuple(sorted(kw.items())))
    m = _MAT_CACHE.get(key)
    if m is None:
        m = Mat(kind, color, **kw)
        _MAT_CACHE[key] = m
    return m


class Mat:
    """Material. `kind` selects the baker; `color` base albedo."""

    def __init__(self, kind, color, **kw):
        self.kind = kind
        self.color = np.array(color, dtype=F32)
        self.kw = kw
        self.tex = None      # (alb SxSx3, emi SxSx3, mean 3, period studs, emi period)
        self._bake()

    # -- baking ---------------------------------------------------------
    def _bake(self):
        k = self.kind
        if k == "plain":
            self.tex = ("plain", None)
            return
        if k == "face":
            self.tex = ("face", None)
            return
        if k == "emissive_light":
            self.tex = ("emissive_light", None)
            return
        if k == "screen":
            self.tex = ("screen", None)
            return
        S = 512
        if k == "concrete":
            period = 8.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_concrete(S, period)
        elif k == "tile":
            period = float(self.kw.get("scale", 2.0)) * 4.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_tile(S, period)
        elif k == "ceiling":
            period = 8.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_ceiling(S, period)
        elif k == "metal":
            period = 6.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_metal(S, period)
        elif k == "plastic":
            period = 2.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_plastic(S, period)
        elif k == "sign":
            period = 4.0
            self.kw["__period"] = period
            self.tex = ("tex",) + self._bake_sign(S, period)
        else:
            raise ValueError(k)

    def _grid(self, S, period):
        g = (np.arange(S, dtype=np.float32) + 0.5) / S * period
        U, V = np.meshgrid(g, g)
        return U, V

    def _bake_concrete(self, S, period):
        U, V = self._grid(S, period)
        base = np.repeat(self.color[None, None, :], S, 0).repeat(S, 1).copy()
        mot = fbm(U * 0.6, V * 0.6, 1.0, 4)
        base *= (0.55 + 0.75 * mot)[..., None]
        # vertical drip streaks
        streak = fbm(U * 4.0, V * 0.18, 7.0, 3)
        streak = np.clip((streak - 0.54) * 2.6, 0, 1)
        base *= (1.0 - 0.62 * streak)[..., None]
        # fine grain
        g = vnoise(U * 34.0, V * 34.0, 3.0)
        base *= (0.84 + 0.30 * g)[..., None]
        # panel seams every 4 studs (period 8 -> seams at 0 and 4)
        for p in (0.0, 4.0):
            d = np.abs(((U - p + period / 2) % period) - period / 2)
            seam = smoothstep(0.055, 0.015, d)
            base *= (1.0 - 0.55 * seam)[..., None]
            d2 = np.abs(((V - p + period / 2) % period) - period / 2)
            seam2 = smoothstep(0.045, 0.012, d2)
            base *= (1.0 - 0.45 * seam2)[..., None]
        # stains / mould
        st = fbm(U * 1.4 + 3.0, V * 1.4, 11.0, 4)
        stain = np.clip((st - 0.62) * 4.0, 0, 1)
        mould = np.array([0.10, 0.13, 0.09], F32)
        base = base * (1 - 0.55 * stain[..., None]) + mould * (0.55 * stain[..., None])
        # bottom grime band drifts with V
        low = np.clip(1.0 - (V % period) / 1.6, 0, 1)
        base *= (1.0 - 0.40 * low)[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)

    def _bake_tile(self, S, period):
        U, V = self._grid(S, period)
        s = period / 4.0          # one tile = period/4 studs? keep 2 studs
        s = 2.0
        cu = np.floor(U / s)
        cv = np.floor(V / s)
        chk = (cu + cv) % 2.0
        c0 = self.color
        c1 = self.color * np.array(self.kw.get("alt", [0.62, 0.72, 0.60]), F32)
        base = np.where(chk[..., None] > 0.5, c1, c0).astype(F32)
        # grout
        fu = np.abs(((U / s) % 1.0) - 0.5)
        fv = np.abs(((V / s) % 1.0) - 0.5)
        grout = np.maximum(smoothstep(0.44, 0.5, fu), smoothstep(0.44, 0.5, fv))
        base *= (1.0 - 0.65 * grout)[..., None]
        mott = fbm(U * 1.1, V * 1.1, 2.0, 4)
        base *= (0.42 + 0.95 * mott)[..., None]
        sc = fbm(U * 2.2 + 9.0, V * 2.2, 5.0, 4)
        base *= (1.0 - 0.62 * np.clip((sc - 0.58) * 4.0, 0, 1))[..., None]
        g = vnoise(U * 50.0, V * 50.0, 4.0)
        base *= (0.88 + 0.24 * g)[..., None]
        # tile bevel highlight
        bev = np.minimum(smoothstep(0.30, 0.42, fu), smoothstep(0.30, 0.42, fv))
        base *= (0.88 + 0.22 * bev)[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)

    def _bake_ceiling(self, S, period):
        U, V = self._grid(S, period)
        base = np.repeat(self.color[None, None, :], S, 0).repeat(S, 1).copy()
        for p in (0.0, 4.0):
            d = np.abs(((U - p + period / 2) % period) - period / 2)
            seam = smoothstep(0.05, 0.012, d)
            base *= (1.0 - 0.5 * seam)[..., None]
            d2 = np.abs(((V - p + period / 2) % period) - period / 2)
            seam2 = smoothstep(0.05, 0.012, d2)
            base *= (1.0 - 0.5 * seam2)[..., None]
        m = fbm(U * 0.9, V * 0.9, 0.0, 4)
        base *= (0.55 + 0.85 * m)[..., None]
        st = fbm(U * 1.8, V * 1.8, 6.0, 3)
        base *= (1.0 - 0.5 * np.clip((st - 0.62) * 4, 0, 1))[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)

    def _bake_metal(self, S, period):
        U, V = self._grid(S, period)
        base = np.repeat(self.color[None, None, :], S, 0).repeat(S, 1).copy()
        streak = fbm(U * 7.0, V * 0.5, 3.0, 3)
        base *= (0.70 + 0.55 * streak)[..., None]
        rust = np.clip((fbm(U * 2.0, V * 2.0, 8.0, 4) - 0.56) * 4.0, 0, 1)
        base = base * (1 - 0.7 * rust[..., None]) + np.array([0.20, 0.075, 0.030], F32) * (0.7 * rust[..., None])
        g = vnoise(U * 40, V * 40, 9.0)
        base *= (0.85 + 0.3 * g)[..., None]
        # bolted plate seams
        seam = smoothstep(0.02, 0.0, np.abs(((V % 2.0) - 1.0)))
        base *= (1.0 - 0.4 * seam)[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)

    def _bake_plastic(self, S, period):
        U, V = self._grid(S, period)
        base = np.repeat(self.color[None, None, :], S, 0).repeat(S, 1).copy()
        sp = vnoise(U * 90.0, V * 90.0, 0.5)
        base *= (0.95 + 0.10 * sp)[..., None]
        dirt = fbm(U * 3.0, V * 3.0, 4.0, 3)
        base *= (0.82 + 0.30 * dirt)[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)

    def _bake_sign(self, S, period):
        U, V = self._grid(S, period)
        base = np.repeat(self.color[None, None, :], S, 0).repeat(S, 1).copy()
        # stencil-ish glyph bands
        band = (np.sin(U * 9.0) > 0.15) & (V > 1.3) & (V < 2.6)
        base[band] = np.array([0.78, 0.74, 0.62], F32)
        # border
        edge = np.minimum(np.minimum(U, period - U), np.minimum(V, period - V))
        base *= (0.55 + 0.45 * smoothstep(0.06, 0.35, edge))[..., None]
        dirt = fbm(U * 3.0, V * 3.0, 2.0, 3)
        base *= (0.62 + 0.5 * dirt)[..., None]
        return np.clip(base, 0, 1).astype(F32), np.zeros((S, S, 3), F32), base.reshape(-1, 3).mean(0)


def sample_mat(mat, u, v, seed=0.0):
    """Return albedo (N,3), emissive (N,3) for world uv coords."""
    kind = mat.tex[0]
    n = u.size
    if kind == "plain":
        return (np.repeat(mat.color[None, :], n, 0).astype(F32),
                np.zeros((n, 3), F32))
    if kind == "tex":
        _, alb, emi, mean = mat.tex
        period = mat.kw["__period"]
        S = alb.shape[0]
        uu = np.mod(u, period) / period
        vv = np.mod(v, period) / period
        ix = np.clip((uu * S).astype(np.int32), 0, S - 1)
        iy = np.clip((vv * S).astype(np.int32), 0, S - 1)
        a = alb[iy, ix]
        e = emi[iy, ix]
        return a, e
    if kind == "emissive_light":
        # u,v normalized 0..1 across panel face (handled by caller in local units)
        edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
        e = np.clip(edge * 7.0, 0, 1) ** 0.45
        dirty = 0.72 + 0.28 * vnoise(u * 9.0, v * 9.0, 2.0)
        amp = mat.kw.get("amp", 3.2)
        em = np.repeat(mat.color[None, :], n, 0) * (e * dirty * amp)[:, None]
        return (em * 0.10).astype(F32), em.astype(F32)
    if kind == "screen":
        scan = 0.70 + 0.30 * np.sin(v * 120.0)
        glow = 0.55 + 0.45 * np.sin(u * 5.0 + 1.0)
        amp = mat.kw.get("amp", 1.5)
        em = np.repeat(mat.color[None, :], n, 0) * (scan * glow * amp)[:, None]
        return (em * 0.10).astype(F32), em.astype(F32)
    if kind == "face":
        base = np.repeat(mat.color[None, :], n, 0).astype(F32)
        em = np.zeros((n, 3), F32)
        style = mat.kw.get("style", "normal")
        ey = 0.30
        if style == "normal":
            for ex in (-0.34, 0.34):
                d = np.sqrt((u - ex) ** 2 + ((v - ey) * 1.3) ** 2)
                base[d < 0.105] = np.array([0.02, 0.02, 0.025], F32)
            w = 0.44
            curve = -0.26 + 0.62 * (u / w) ** 2
            m = (np.abs(v - curve) < 0.05) & (np.abs(u) < w)
            base[m] = np.array([0.02, 0.02, 0.025], F32)
        else:
            # ---- the thing: void-black head, sunken crimson eyes, slash grin ----
            base[:] = np.array([0.022, 0.019, 0.021], F32)
            for ex in (-0.30, 0.30):
                d = np.sqrt(((u - ex) * 1.0) ** 2 + ((v - 0.30) * 1.25) ** 2)
                # socket is a pit: darker rim shading
                socket = np.clip(1.0 - d / 0.26, 0, 1) ** 2
                base *= (1.0 - 0.85 * socket)[:, None]
                rim = np.exp(-((d - 0.085) ** 2) / (2 * 0.018 ** 2))
                core = np.exp(-(d ** 2) / (2 * 0.030 ** 2))
                em += (rim * 2.2)[:, None] * np.array([1.0, 0.09, 0.02], F32)
                em += (core * 1.6)[:, None] * np.array([1.0, 0.16, 0.05], F32)
            # grin: wide, thin, uneven - reads as a torn mouth
            wobble = 0.022 * np.sin(u * 17.0) + 0.012 * np.sin(u * 31.0 + 1.7)
            curve = -0.30 + 0.78 * (u / 0.88) ** 2 + wobble
            w = 0.88
            d = np.abs(v - curve)
            gap = 0.022 + 0.020 * np.clip(1.0 - np.abs(u) / w, 0, 1)
            m = (d < gap) & (np.abs(u) < w)
            base[m] = np.array([0.05, 0.002, 0.002], F32)
            em += (m * 0.30)[:, None] * np.array([0.9, 0.03, 0.01], F32)
            for ex in (-0.30, 0.30):
                tear = (np.abs(u - ex) < 0.012) & (v < 0.08) & (v > -0.50)
                base[tear] = np.array([0.04, 0.003, 0.003], F32)
            cor = (vnoise(u * 46.0, v * 46.0, 9.0) > 0.86)
            base[cor] *= 1.9
        dirt = 0.86 + 0.22 * vnoise(u * 7.0 + 2, v * 7.0, 4.0)
        base *= dirt[:, None]
        return base, em
    raise ValueError(kind)


# ----------------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------------
class Patch:
    def __init__(self, origin, e1, e2, b1, b2, normal, mat, seed=0.0, name=""):
        self.o = np.array(origin, dtype=F32)
        self.e1 = np.array(e1, dtype=F32)
        self.e2 = np.array(e2, dtype=F32)
        self.b1 = b1
        self.b2 = b2
        n = np.array(normal, dtype=F32)
        self.n = n / np.linalg.norm(n)
        self.mat = mat
        self.seed = seed
        self.name = name
        self.emissive = mat.kind == "emissive_light"
        self.visible = True
        self.center = self.o + self.e1 * ((b1[0] + b1[1]) / 2) + self.e2 * ((b2[0] + b2[1]) / 2)
        self.radius = 0.5 * (math.hypot(*(self.e1 * (b1[1] - b1[0]))) +
                             math.hypot(*(self.e2 * (b2[1] - b2[0]))))


class Box:
    def __init__(self, center, half, mat, R=None, bevel=0.0, name="",
                 emissive=0.0, face=None):
        self.c = np.array(center, dtype=F32)
        self.h = np.array(half, dtype=F32)
        self.mat = mat
        self.R = np.eye(3, dtype=F32) if R is None else np.array(R, dtype=F32)
        self.bevel = bevel
        self.name = name
        self.emissive = emissive
        self.face = face
        self.Rinv = self.R.T
        self.radius = float(np.linalg.norm(self.h))
        self.visible = True


class Light:
    def __init__(self, pos, color, intensity, radius=20.0, name="",
                 spot_dir=None, spot_cos=(0.86, 0.97), decay=0.10,
                 # alias kept for scene backwards-compat
                 flicker=None):
        self.pos = np.array(pos, dtype=F32)
        self.base = np.array(pos, dtype=F32)
        self.color = np.array(color, dtype=F32)
        self.intensity = float(intensity)
        self.radius = float(radius)
        self.name = name
        self.spot_dir = None if spot_dir is None else np.array(spot_dir, dtype=F32)
        self.spot_cos = spot_cos
        self.decay = decay
        self.flicker = flicker
        self._invr2 = F32(1.0 / (self.radius * self.radius))
        self._ci = F32(spot_cos[0])
        self._invcone = F32(1.0 / max(spot_cos[1] - spot_cos[0], 1e-4))


# ----------------------------------------------------------------------------
# Renderer
# ----------------------------------------------------------------------------
class Renderer:
    def __init__(self, W, H, fov_y=72.0):
        self.W = W
        self.H = H
        self.fov_y = math.radians(fov_y)
        self.patches = []
        self.boxes = []
        self.lights = []
        self.ambient = np.array([0.055, 0.060, 0.080], dtype=F32)
        self.fog_color = np.array([0.020, 0.024, 0.032], dtype=F32)
        self.fog_density = 0.030
        self.exposure = 1.0
        self._fog_k = F32(-self.fog_density)
        self._fog_gain = None
        self._hemi_col = np.array([0.42, 0.52, 0.90], F32)

        ys = (np.arange(H, dtype=F32) + 0.5) / H
        xs = (np.arange(W, dtype=F32) + 0.5) / W
        self.ndc_x = (xs * 2.0 - 1.0)[None, :]
        self.ndc_y = (1.0 - ys * 2.0)[:, None]

        self.zbuf = np.full((H, W), np.inf, dtype=F32)
        self.col = np.zeros((H, W, 3), dtype=F32)
        self.emis = np.zeros((H, W, 3), dtype=F32)
        self.dep = np.full((H, W), np.inf, dtype=F32)

        self.cam_pos = np.zeros(3, dtype=F32)
        self.fwd = np.array([0, 0, 1], dtype=F32)
        self.right = np.array([1, 0, 0], dtype=F32)
        self.up = np.array([0, 1, 0], dtype=F32)
        self.dir = [np.zeros((H, W), F32)] * 3
        self._dir_flat = None
        self._fill = None
        self._fog_gain = (self.fog_color[None, :] * 1.0).astype(F32)
        self.set_camera((0, 5, 0), 0, 0)

    # -- scene ------------------------------------------------------------
    def clear_scene(self):
        self.patches, self.boxes, self.lights = [], [], []

    def add_patch(self, *a, **kw):
        p = Patch(*a, **kw)
        self.patches.append(p)
        return p

    def add_box(self, *a, **kw):
        b = Box(*a, **kw)
        self.boxes.append(b)
        return b

    def add_light(self, *a, **kw):
        L = Light(*a, **kw)
        self.lights.append(L)
        return L

    # -- camera -----------------------------------------------------------
    def set_camera(self, pos, yaw, pitch, fov_y=None, roll=0.0):
        self.cam_pos = np.array(pos, dtype=F32)
        if fov_y is not None:
            self.fov_y = math.radians(fov_y)
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        self.fwd = np.array([sy * cp, sp, cy * cp], dtype=F32)
        self.right = np.array([cy, 0, -sy], dtype=F32)
        self.up = np.cross(self.fwd, self.right).astype(F32)
        if roll:
            cr, sr = math.cos(roll), math.sin(roll)
            r2 = self.right * cr + self.up * sr
            u2 = -self.right * sr + self.up * cr
            self.right, self.up = r2.astype(F32), u2.astype(F32)
        ty = math.tan(self.fov_y * 0.5)
        tx = ty * (self.W / self.H)
        sx = self.ndc_x * tx
        sy_ = self.ndc_y * ty
        dx = self.fwd[0] + sx * self.right[0] + sy_ * self.up[0]
        dy = self.fwd[1] + sx * self.right[1] + sy_ * self.up[1]
        dz = self.fwd[2] + sx * self.right[2] + sy_ * self.up[2]
        ln = np.sqrt(dx * dx + dy * dy + dz * dz)
        self.dir = [(dx / ln).astype(F32), (dy / ln).astype(F32), (dz / ln).astype(F32)]
        self._dir_flat = [d.reshape(-1) for d in self.dir]

    # -- shading ----------------------------------------------------------
    def _shade(self, pos, nrm, alb, mat, uv, t, lights, lgain):
        """Vectorised lighting. Fast path via precomputed world-space light vectors."""
        px = pos[:, 0]; py = pos[:, 1]; pz = pos[:, 2]
        out = alb * self.ambient
        hemi = 0.5 + 0.5 * nrm[:, 1]
        out += alb * (0.05 * hemi)[:, None] * self._hemi_col
        plastic = mat.kind == "plastic"
        for L in lights:
            g = L.intensity * lgain.get(L.name, 1.0)
            if g <= 0.002:
                continue
            lp = L.pos
            lx = lp[0] - px; ly = lp[1] - py; lz = lp[2] - pz
            d2 = lx * lx + ly * ly + lz * lz
            invd = np.reciprocal(np.sqrt(d2 + 1e-6))
            lam = nrm[:, 0] * lx + nrm[:, 1] * ly + nrm[:, 2] * lz
            lam *= invd
            np.clip(lam, 0.0, 1.0, out=lam)
            f = 1.0 - d2 * L._invr2
            np.clip(f, 0.0, 1.0, out=f)
            f *= f
            f *= np.reciprocal(1.0 + d2 * L.decay)
            if L.spot_dir is not None:
                sd = L.spot_dir
                cs = -(lx * sd[0] + ly * sd[1] + lz * sd[2])
                cs *= invd
                cone = (cs - L._ci) * L._invcone
                np.clip(cone, 0.0, 1.0, out=cone)
                f *= cone * cone
            np.multiply(f, lam, out=f)
            f *= g
            lf = f[:, None] * L.color[None, :]
            out += lf * alb
            if plastic:
                lam4 = lam * lam; lam4 *= lam4
                lam8 = lam4 * lam4
                spec = lam8 * lam
                spec *= f
                out += (spec * 0.35)[:, None] * L.color[None, :]
        fog = np.exp(self._fog_k * t)
        out *= fog[:, None]
        out += self._fog_gain * (1.0 - fog)[:, None]
        return out.astype(F32)

    # -- render -----------------------------------------------------------
    def render(self, lgain=None, flashlight=None):
        lgain = lgain or {}
        H, W = self.H, self.W
        self.zbuf.fill(np.inf)
        self.col[:] = self.fog_color
        self.emis[:] = 0.0
        self.dep.fill(np.inf)
        self.colf = self.col.reshape(-1, 3)
        self.emisf = self.emis.reshape(-1, 3)
        near = 0.10

        if flashlight is not None:
            L, gain = flashlight
            L.pos = self.cam_pos + self.fwd * 0.25
            L.spot_dir = self.fwd.copy()
            lgain[L.name] = gain
            # the flashlight must actually participate in shading
            if not any(x is L for x in self.lights):
                self.lights.append(L)
            # subtle player-proximity fill so near geometry never reads flat black
            if self._fill is None:
                self._fill = Light((0, 0, 0), (0.75, 0.82, 1.0), 0.5, 14.0,
                                   name="__fill", decay=0.12)
                self.lights.append(self._fill)
            self._fill.pos = self.cam_pos
            lgain.setdefault("__fill", 1.0)

        dflat = self._dir_flat
        ox, oy, oz = float(self.cam_pos[0]), float(self.cam_pos[1]), float(self.cam_pos[2])

        # ---- patches ----
        for P in self.patches:
            if not P.visible:
                continue
            nx, ny, nz = float(P.n[0]), float(P.n[1]), float(P.n[2])
            denom = nx * dflat[0] + ny * dflat[1] + nz * dflat[2]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = ((P.o[0] - ox) * nx + (P.o[1] - oy) * ny + (P.o[2] - oz) * nz) / denom
            valid = np.isfinite(t) & (t > near)
            if not valid.any():
                continue
            tv = t[valid]
            px = ox + dflat[0][valid] * tv
            py = oy + dflat[1][valid] * tv
            pz = oz + dflat[2][valid] * tv
            qx, qy, qz = px - P.o[0], py - P.o[1], pz - P.o[2]
            u = qx * P.e1[0] + qy * P.e1[1] + qz * P.e1[2]
            v = qx * P.e2[0] + qy * P.e2[1] + qz * P.e2[2]
            inside = (u >= P.b1[0]) & (u <= P.b1[1]) & (v >= P.b2[0]) & (v <= P.b2[1])
            if not inside.any():
                continue
            idx_valid = np.flatnonzero(valid)
            sel = idx_valid[inside]
            ts = t[sel]
            keep = ts < self.zbuf.reshape(-1)[sel]
            if not keep.any():
                continue
            sel = sel[keep]
            ts = ts[keep].astype(F32)
            uu = u[inside][keep]
            vv = v[inside][keep]
            if P.emissive:
                # normalize uv over the panel rect for the light-panel shader
                uu = (uu - P.b1[0]) / (P.b1[1] - P.b1[0])
                vv = (vv - P.b2[0]) / (P.b2[1] - P.b2[0])
            alb, em = sample_mat(P.mat, uu, vv, P.seed)
            pos = np.stack([ox + dflat[0][sel] * ts,
                            oy + dflat[1][sel] * ts,
                            oz + dflat[2][sel] * ts], axis=1)
            nrm = np.repeat(P.n[None, :], sel.size, 0)
            # shade in spatial chunks so each chunk only evaluates nearby lights
            n = sel.size
            colr = np.empty_like(alb)
            CH = 150000
            for a in range(0, n, CH):
                b = min(n, a + CH)
                cpos = pos[a:b]
                # cheap AABB radius (no sqrt/norm over pixels)
                lo = np.minimum(cpos.min(0), cpos.min(0))
                hi = np.maximum(cpos.max(0), cpos.max(0))
                cc = (lo + hi) * 0.5
                cr = float(np.linalg.norm(hi - cc)) + 1.0
                use = [L for L in self.lights
                       if float(np.linalg.norm(L.pos - cc)) < L.radius + cr]
                colr[a:b] = self._shade(cpos, nrm[a:b], alb[a:b], P.mat,
                                        (uu[a:b], vv[a:b]), ts[a:b], use, lgain)
            self.colf[sel] = colr
            self.emisf[sel] = em
            self.zbuf.reshape(-1)[sel] = ts
            self.dep.reshape(-1)[sel] = ts

        # ---- boxes ----
        for B in self.boxes:
            self._render_box(B, lgain, near)

        return self._post()

    def _project_bbox(self, B):
        hs = _CORNERS
        wor = (hs * B.h[None, :]) @ B.R.T + B.c[None, :]
        rel = wor - self.cam_pos[None, :]
        ty = math.tan(self.fov_y * 0.5)
        tx = ty * (self.W / self.H)
        zc = np.maximum(rel @ self.fwd, 0.02)
        xc = rel @ self.right
        yc = rel @ self.up
        px = ((xc / zc) / tx * 0.5 + 0.5) * self.W
        py = (0.5 - (yc / zc) / ty * 0.5) * self.H
        return (int(max(0, math.floor(px.min()) - 1)), int(min(self.W, math.ceil(px.max()) + 1)),
                int(max(0, math.floor(py.min()) - 1)), int(min(self.H, math.ceil(py.max()) + 1)))

    def _render_box(self, B, lgain, near):
        if not B.visible:
            return
        rel = B.c - self.cam_pos
        zf = float(np.dot(rel, self.fwd))
        if zf < -B.radius - 0.5:
            return
        ty = math.tan(self.fov_y * 0.5)
        tx = ty * (self.W / self.H)
        zc = max(zf, 0.05)
        if abs(float(np.dot(rel, self.right))) > tx * zc + B.radius + 0.3:
            return
        if abs(float(np.dot(rel, self.up))) > ty * zc + B.radius + 0.3:
            return
        x0, x1, y0, y1 = self._project_bbox(B)
        if x1 <= x0 or y1 <= y0:
            return
        dx = self.dir[0][y0:y1, x0:x1]
        dy = self.dir[1][y0:y1, x0:x1]
        dz = self.dir[2][y0:y1, x0:x1]
        Rl = B.Rinv
        ro = (self.cam_pos - B.c) @ B.R
        ldx = dx * Rl[0, 0] + dy * Rl[0, 1] + dz * Rl[0, 2]
        ldy = dx * Rl[1, 0] + dy * Rl[1, 1] + dz * Rl[1, 2]
        ldz = dx * Rl[2, 0] + dy * Rl[2, 1] + dz * Rl[2, 2]
        hx, hy, hz = float(B.h[0]), float(B.h[1]), float(B.h[2])
        big = 1e9
        with np.errstate(divide="ignore", invalid="ignore"):
            t1x = (-hx - ro[0]) / ldx; t2x = (hx - ro[0]) / ldx
            t1y = (-hy - ro[1]) / ldy; t2y = (hy - ro[1]) / ldy
            t1z = (-hz - ro[2]) / ldz; t2z = (hz - ro[2]) / ldz
        t1x = np.where(np.abs(ldx) < 1e-9, -big, t1x); t2x = np.where(np.abs(ldx) < 1e-9, big, t2x)
        t1y = np.where(np.abs(ldy) < 1e-9, -big, t1y); t2y = np.where(np.abs(ldy) < 1e-9, big, t2y)
        t1z = np.where(np.abs(ldz) < 1e-9, -big, t1z); t2z = np.where(np.abs(ldz) < 1e-9, big, t2z)
        tminx, tmaxx = np.minimum(t1x, t2x), np.maximum(t1x, t2x)
        tminy, tmaxy = np.minimum(t1y, t2y), np.maximum(t1y, t2y)
        tminz, tmaxz = np.minimum(t1z, t2z), np.maximum(t1z, t2z)
        tmin = np.maximum(np.maximum(tminx, tminy), tminz)
        tmax = np.minimum(np.minimum(tmaxx, tmaxy), tmaxz)
        hit = (tmax > np.maximum(tmin, near)) & (tmin > near)
        if not hit.any():
            return
        sub = self.zbuf[y0:y1, x0:x1]
        keep = hit & (tmin < sub)
        if not keep.any():
            return
        ii, jj = np.nonzero(keep)
        ts = tmin[keep].astype(F32)
        lhx = ro[0] + ldx[keep] * ts
        lhy = ro[1] + ldy[keep] * ts
        lhz = ro[2] + ldz[keep] * ts
        tmx, tmy, tmz = tminx[keep], tminy[keep], tminz[keep]
        mt = np.maximum(np.maximum(tmx, tmy), tmz)
        mx = mt == tmx
        my = (mt == tmy) & ~mx
        mz = ~(mx | my)
        uu = np.where(mx, lhz, lhx)
        vv = np.where(mx, lhy, np.where(my, lhz, lhy))
        ln = np.zeros((ts.size, 3), F32)
        ln[mx, 0] = np.sign(lhx[mx])
        ln[my, 1] = np.sign(lhy[my])
        ln[mz, 2] = np.sign(lhz[mz])
        if B.mat.kind == "face":
            fu = uu / max(hx, 1e-4)
            fv = vv / max(hy, 1e-4)
            # front face only gets the face; sides get plain skin
            front = mz & (ln[:, 2] > 0)
            alb, em = sample_mat(B.mat, np.where(front, fu, 9.0), np.where(front, fv, 9.0), 0.0)
            alb[~front] = B.mat.color * 0.92
            em[~front] = 0.0
        else:
            alb, em = sample_mat(B.mat, uu, vv, 0.0)
            em = np.zeros_like(alb)
        if B.bevel > 0:
            bev = max(B.bevel, 1e-4)
            ex = np.clip((hx - np.abs(lhx)) / bev, 0, 1)
            ey = np.clip((hy - np.abs(lhy)) / bev, 0, 1)
            ez = np.clip((hz - np.abs(lhz)) / bev, 0, 1)
            edge = np.where(mx, np.minimum(ey, ez), np.where(my, np.minimum(ex, ez), np.minimum(ex, ey)))
            alb = alb * (0.55 + 0.45 * np.power(edge, 0.45))[:, None]
        lw = ln @ B.R.T
        pos = self.cam_pos[None, :] + np.stack([dx[keep] * ts, dy[keep] * ts, dz[keep] * ts], axis=1)
        use = [L for L in self.lights if np.linalg.norm(L.pos - B.c) < L.radius + B.radius]
        colr = self._shade(pos, lw, alb, B.mat, (uu, vv), ts, use, lgain)
        if B.emissive > 0:
            colr = colr + alb * B.emissive
        sub[ii, jj] = ts
        self.col[y0:y1, x0:x1][ii, jj] = colr
        self.emis[y0:y1, x0:x1][ii, jj] = em
        self.dep[y0:y1, x0:x1][ii, jj] = ts

    # -- post -------------------------------------------------------------
    def _post(self):
        col = self.col
        if self.emis.max() > 0.01:
            from scipy.ndimage import gaussian_filter, zoom
            e = np.clip(self.emis, 0, 24)
            small = e[::4, ::4]
            acc = np.zeros_like(small)
            for sigma, w in ((1.6, 0.55), (5.0, 0.45), (13.0, 0.30)):
                acc += gaussian_filter(small, sigma=(sigma, sigma, 0)) * w
            up = zoom(acc, (self.H / acc.shape[0], self.W / acc.shape[1], 1), order=1)
            up = up[:self.H, :self.W]
            if up.shape[0] < self.H or up.shape[1] < self.W:
                pad = np.zeros((self.H, self.W, 3), F32)
                pad[:up.shape[0], :up.shape[1]] = up
                up = pad
            col = col + up
        col = col + self.emis * 0.7
        col = col * self.exposure
        # filmic (ACES-ish)
        col = (col * (2.51 * col + 0.03)) / (col * (2.43 * col + 0.59) + 0.14)
        col = np.clip(col, 0, 1)
        return col.astype(F32), self.dep.copy()


# ----------------------------------------------------------------------------
# R6 avatar
# ----------------------------------------------------------------------------
NOOB = {"head": (0.98, 0.82, 0.30), "torso": (0.04, 0.16, 0.52),
        "arm": (0.98, 0.82, 0.30), "leg": (0.10, 0.42, 0.14)}

SHADOW = {"head": (0.055, 0.055, 0.060), "torso": (0.030, 0.030, 0.036),
          "arm": (0.050, 0.050, 0.055), "leg": (0.035, 0.035, 0.040)}


def _bev(half, k):
    return float(min(half) * k + 0.015)


def avatar_boxes(pos, yaw=0.0, palette=None, pose=0.0, scale=1.0, scary=False,
                 face_style="normal", arm_raise=0.0, head_tilt=0.0, head_yaw=0.0,
                 lean=0.0, seed=0.0):
    pal = palette or NOOB
    s = scale
    base = np.array(pos, F32)
    RY = rot_y(yaw)
    RH = rot_y(yaw + head_yaw) @ rot_z(head_tilt)
    RL = rot_y(yaw) @ rot_x(lean)
    out = []
    torso_h = np.array([1.0, 1.0, 0.5], F32) * s
    out.append((base + RY @ (np.array([0.0, 3.0, 0.0], F32) * s), torso_h,
                get_mat("plastic", pal["torso"]), RY, _bev(torso_h, 0.11), "torso", False))
    head_h = np.array([0.78, 0.72, 0.62], F32) * s
    out.append((base + RL @ (np.array([0.0, 4.78, 0.0], F32) * s), head_h,
                get_mat("face", (0.96, 0.82, 0.44) if not scary else (0.045, 0.042, 0.048),
                        style=face_style), RH, _bev(head_h, 0.09), "head", True))
    arm_h = np.array([0.42, 1.0, 0.42], F32) * s
    for side in (-1, 1):
        ang = math.sin(pose) * 0.55 * side + arm_raise
        pivot = np.array([side * 1.4, 3.95, 0.0], F32) * s
        off = np.array([0.0, -0.98, 0.0], F32) * s
        arm_c = pivot + rot_x(ang) @ off
        out.append((base + RY @ arm_c, arm_h, get_mat("plastic", pal["arm"]),
                    RY @ rot_x(ang), _bev(arm_h, 0.08), "arm", False))
    leg_h = np.array([0.45, 1.0, 0.45], F32) * s
    for side in (-1, 1):
        ang = -math.sin(pose) * 0.6 * side
        pivot = np.array([side * 0.5, 1.95, 0.0], F32) * s
        off = np.array([0.0, -0.97, 0.0], F32) * s
        leg_c = pivot + rot_x(ang) @ off
        out.append((base + RY @ leg_c, leg_h, get_mat("plastic", pal["leg"]),
                    RY @ rot_x(ang), _bev(leg_h, 0.08), "leg", False))
    return out


def add_avatar(R, pos, yaw=0.0, seed=0.0, **kw):
    made = []
    for (c, h, mat, Rm, bev, nm, is_face) in avatar_boxes(pos, yaw=yaw, seed=seed, **kw):
        b = R.add_box(c, h, mat, R=Rm, bevel=bev, name=nm,
                      face={"seed": seed} if is_face else None)
        made.append(b)
    return made
