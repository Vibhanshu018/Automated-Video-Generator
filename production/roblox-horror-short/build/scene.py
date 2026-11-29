"""
The scene: an original abandoned "Roblox horror map" (derelict clinic corridor),
plus the shot list (camera choreography) that the video is cut from.

Layout (z = down the hall):
  lobby     z in [-9, 0]      ceiling 14 studs
  corridor  z in [0, 44]      ceiling 11 studs, width 12
  stair well / far door at z=44 .. 49
Set dressing: wheelchairs, gurneys, mop bucket, lockers, pipes, flickering
ceiling panels, wall signs, a blood-graffiti arrow, distant window with rain.
"""
import math
import numpy as np
from engine import (Renderer, Mat, Light, add_avatar, rot_y, rot_x, rot_z,
                    smoothstep, clamp, lerp, F32)

STUD = 1.0

CONCRETE = Mat("concrete", (0.52, 0.53, 0.50), panel=4.0)
CONCRETE_DARK = Mat("concrete", (0.36, 0.38, 0.37), panel=5.0)
FLOOR = Mat("tile", (0.62, 0.64, 0.60), scale=2.0, alt=[0.72, 0.80, 0.66])
CEIL = Mat("ceiling", (0.34, 0.35, 0.34))
METAL = Mat("metal", (0.30, 0.32, 0.34))
METAL_D = Mat("metal", (0.16, 0.17, 0.18))
LAMP = Mat("emissive_light", (0.92, 0.96, 1.0), amp=3.4)
LAMP_WARM = Mat("emissive_light", (1.0, 0.86, 0.62), amp=2.6)
SCREEN = Mat("screen", (0.25, 0.95, 0.55), amp=1.4)
SIGN = Mat("sign", (0.62, 0.60, 0.52))


def wall_x(x, z0, z1, y0, y1, mat, seed=0.0, inward=1):
    """A wall plane at constant x, facing +/-x."""
    zc = (z0 + z1) / 2
    yc = (y0 + y1) / 2
    return ((x, yc, zc), (0, 0, 1), (0, 1, 0),
            (z0 - zc, z1 - zc), (y0 - yc, y1 - yc), (inward, 0, 0), mat, seed, "wall_x")


def wall_z(z, x0, x1, y0, y1, mat, seed=0.0, inward=1):
    xc = (x0 + x1) / 2
    yc = (y0 + y1) / 2
    return ((xc, yc, z), (1, 0, 0), (0, 1, 0),
            (x0 - xc, x1 - xc), (y0 - yc, y1 - yc), (0, 0, inward), mat, seed, "wall_z")


def floor_p(x0, x1, z0, z1, mat, y=0.0, seed=0.0):
    xc = (x0 + x1) / 2
    zc = (z0 + z1) / 2
    return ((xc, y, zc), (1, 0, 0), (0, 0, 1),
            (x0 - xc, x1 - xc), (z0 - zc, z1 - zc), (0, 1, 0), mat, seed, "floor")


def ceil_p(x0, x1, z0, z1, mat, y, seed=0.0):
    xc = (x0 + x1) / 2
    zc = (z0 + z1) / 2
    return ((xc, y, zc), (1, 0, 0), (0, 0, 1),
            (x0 - xc, x1 - xc), (z0 - zc, z1 - zc), (0, -1, 0), mat, seed, "ceil")


# ---------------------------------------------------------------------------
def build_world(R):
    R.clear_scene()
    HW = 6.0        # corridor half width
    H = 11.0        # corridor ceiling

    # ---- floors ----
    R.add_patch(*floor_p(-HW, HW, -2, 44, FLOOR, seed=1.3))
    R.add_patch(*floor_p(-16, 16, -16, -2, FLOOR, seed=2.1))       # lobby
    R.add_patch(*ceil_p(-HW, HW, -2, 44, CEIL, H, seed=4.2))
    R.add_patch(*ceil_p(-16, 16, -16, -2, CEIL, 14.0, seed=5.2))

    # ---- corridor walls ----
    R.add_patch(*wall_x(-HW, -2, 44, 0, H, CONCRETE, seed=0.7, inward=+1))
    R.add_patch(*wall_x(+HW, -2, 44, 0, H, CONCRETE, seed=3.4, inward=-1))
    # lobby walls
    R.add_patch(*wall_x(-16, -16, -2, 0, 14, CONCRETE_DARK, seed=6.1, inward=+1))
    R.add_patch(*wall_x(+16, -16, -2, 0, 14, CONCRETE_DARK, seed=7.3, inward=-1))
    R.add_patch(*wall_z(-16, -16, 16, 0, 14, CONCRETE_DARK, seed=8.9, inward=+1))
    # lobby <-> corridor face walls
    R.add_patch(*wall_z(-2, -16, -HW, 0, 14, CONCRETE, seed=9.2, inward=+1))
    R.add_patch(*wall_z(-2, HW, 16, 0, 14, CONCRETE, seed=9.7, inward=+1))
    # corridor end wall + far door frame
    R.add_patch(*wall_z(44, -HW, HW, 0, H, CONCRETE_DARK, seed=10.4, inward=-1))

    # ---- corridor ribs (structural columns) for depth cues ----
    for k, z in enumerate(range(2, 44, 6)):
        for side in (-1, 1):
            R.add_box((side * (HW - 0.35), H / 2, z), (0.35, H / 2, 0.8),
                      METAL_D if k % 2 else METAL, bevel=0.06, name="rib")

    # ---- ceiling light panels ----
    for i, z in enumerate(range(1, 45, 5)):
        R.add_box((0.0, H - 0.09, z), (1.5, 0.09, 1.1), LAMP if i % 2 == 0 else LAMP_WARM,
                  emissive=1.0, name=f"panel{i}")
        _ = z

    # ---- wall dressing: doors, signs, pipes, graffiti ----
    for z in (7.0, 17.0, 31.0):
        for side in (-1, 1):
            R.add_box((side * (HW - 0.06), 3.4, z), (0.12, 3.4, 1.7), METAL_D,
                      bevel=0.04, name="door")
            R.add_box((side * (HW - 0.18), 6.9, z), (0.10, 0.42, 1.9), SIGN,
                      bevel=0.02, name="sign")
    # pipes along the right wall
    for i, y in enumerate((8.6, 9.2, 9.8)):
        R.add_box((HW - 0.5, y, 21.0), (0.16, 0.16, 22.0), METAL, bevel=0.06, name="pipe")
        for z in range(2, 44, 7):
            R.add_box((HW - 0.5, y, z), (0.24, 0.24, 0.10), METAL_D, bevel=0.02, name="clamp")

    # ---- props ----
    # gurney (left, near)
    R.add_box((-4.3, 2.5, 9.0), (1.05, 0.12, 2.1), METAL, bevel=0.04, name="gurney")
    R.add_box((-4.3, 1.35, 9.0), (0.9, 0.9, 1.9), Mat("plastic", (0.55, 0.55, 0.58)),
              bevel=0.10, name="sheet")
    for dx, dz in ((-0.85, -1.8), (0.85, -1.8), (-0.85, 1.8), (0.85, 1.8)):
        R.add_box((-4.3 + dx, 1.25, 9.0 + dz), (0.06, 1.25, 0.06), METAL_D, bevel=0.02, name="leg")
    # wheelchair (right)
    R.add_box((4.4, 1.6, 14.6), (0.8, 0.10, 0.8), METAL_D, R=rot_y(0.5), bevel=0.03, name="seat")
    R.add_box((4.4, 2.7, 14.9), (0.8, 0.9, 0.10), METAL_D, R=rot_y(0.5), bevel=0.03, name="back")
    for s in (-1, 1):
        R.add_box((4.4 + 0.95 * s * math.cos(0.5), 0.7, 14.6 - 0.95 * s * math.sin(0.5)),
                  (0.10, 0.70, 0.70), Mat("plastic", (0.06, 0.06, 0.07)), R=rot_y(0.5),
                  bevel=0.02, name="wheel")
    # mop bucket + puddle
    R.add_box((3.9, 0.55, 25.0), (0.55, 0.55, 0.55), Mat("plastic", (0.55, 0.42, 0.06)),
              bevel=0.12, name="bucket")
    # lockers along left wall
    for i in range(3):
        R.add_box((-HW + 0.55, 3.2, 23.0 + i * 1.15), (0.55, 3.2, 0.55), METAL,
                  bevel=0.04, name="locker")

    # ---- blood graffiti arrow (points down the hall) ----
    # drawn as thin dark-red boxes to keep it readable
    RED = Mat("plastic", (0.26, 0.02, 0.02))
    for i, (yy, zz, ln) in enumerate(((6.2, 34.0, 3.2), (5.2, 34.9, 2.3))):
        R.add_box((-HW + 0.04, yy, zz), (0.02, 0.16, ln), RED, bevel=0.01, name="graf")
    R.add_box((-HW + 0.04, 5.2, 37.6), (0.02, 0.70, 0.16), RED, R=rot_x(0.7), bevel=0.01, name="graf")
    R.add_box((-HW + 0.04, 5.2, 37.6), (0.02, 0.70, 0.16), RED, R=rot_x(-0.7), bevel=0.01, name="graf")

    # ---- far door (the "exit") + server room glow ----
    R.add_box((0, 4.6, 44.1), (2.2, 4.6, 0.25), METAL, bevel=0.05, name="fardoor")
    R.add_box((0, 9.4, 44.0), (1.0, 0.3, 0.15), SCREEN, bevel=0.02, name="exit_screen")
    R.add_light((0, 9.4, 43.4), (0.3, 1.0, 0.6), 0.9, 9.0, name="exitglow")

    # ---- lobby desk + bank of CRT monitors ----
    R.add_box((0, 1.6, -7.5), (5.0, 1.6, 1.0), METAL_D, bevel=0.05, name="desk")
    for i, dx in enumerate((-2.4, -0.8, 0.8, 2.4)):
        R.add_box((dx, 4.2, -7.9), (0.85, 0.75, 0.55), Mat("plastic", (0.10, 0.10, 0.11)),
                  R=rot_y(0.0), bevel=0.05, name="crt")
        R.add_box((dx, 4.2, -7.32), (0.70, 0.60, 0.03), SCREEN, bevel=0.01, name="crtscr")
        R.add_light((dx, 4.2, -6.6), (0.25, 1.0, 0.55), 0.42, 9.0, name=f"crtl{i}")
    # lobby poster / title wall
    R.add_box((0, 9.0, -15.9), (5.5, 2.2, 0.12), SIGN, bevel=0.02, name="poster")
    # broken benches
    for z in (-12.0, -4.5):
        R.add_box((0, 0.9, z + 1.0), (5.5, 0.18, 0.9), Mat("plastic", (0.20, 0.22, 0.20)),
                  bevel=0.04, name="bench")
        for dx in (-4.5, 4.5):
            R.add_box((dx, 0.45, z + 1.0), (0.2, 0.45, 0.7), METAL_D, bevel=0.03, name="benchl")

    # ---- lights ----
    for i, z in enumerate(range(1, 45, 5)):
        name = f"panel{i}"
        base = 1.05 if i % 2 == 0 else 0.75
        R.add_light((0, H - 0.7, z), (0.62, 0.76, 1.0) if i % 2 == 0 else (1.0, 0.62, 0.28),
                    base, 16.0, name=name)
    R.add_light((0, 11.5, -9.0), (0.55, 0.62, 0.85), 1.3, 34.0, name="lobbylight")
    R.add_light((0, 4.5, 20.0), (0.9, 0.95, 1.0), 0.30, 18.0, name="fill")
    return R


# ---------------------------------------------------------------------------
# Flicker patterns: dict name -> f(t)
# ---------------------------------------------------------------------------
def flicker_steady(t):
    return 1.0


def flicker_buzz(seed=0.0):
    def f(t):
        # mains-hum-ish dropouts
        a = math.sin(t * 47.0 + seed) * math.sin(t * 13.7 + seed * 2)
        b = 1.0 if math.sin(t * 3.1 + seed) > -0.85 else 0.12
        return max(0.25, 0.85 + 0.2 * a) * b
    return f


def flicker_dying(seed=1.0):
    def f(t):
        # mostly dead with violent stutters
        s = math.sin(t * 61.0 + seed) + math.sin(t * 23.0 + seed * 3.3)
        on = 0.55 if s > 1.2 else 0.06
        return on
    return f


def flicker_kill(t):
    """blackout ramp for the finale"""
    if t < 0.4:
        return 1.0
    return max(0.0, 1.0 - (t - 0.4) * 22.0)
