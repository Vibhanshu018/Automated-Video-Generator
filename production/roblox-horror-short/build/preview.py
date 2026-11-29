"""Quick lighting/composition preview of the corridor set."""
import sys, math, time
import numpy as np
from PIL import Image
sys.path.insert(0, "/home/user/Automated-Video-Generator/production/roblox-horror-short/build")

from engine import Renderer, add_avatar, Light
from scene import build_world

W, H = 540, 960
R = Renderer(W, H, fov_y=68)
build_world(R)

fl = Light((0,0,0),(1.0,0.94,0.80), 2.2, 26.0, name="flash", decay=0.05, spot_cos=(0.80,0.95))

def shot(name, campos, yaw, pitch, fl_gain=1.0, extra=None, fov=68):
    R.set_camera(campos, yaw, pitch, fov_y=fov)
    if extra: extra()
    gain = {f"panel{i}": (1.0 if i%2==0 else 0.75) for i in range(9)}
    t0=time.time()
    col, depth = R.render(lgain=gain, flashlight=(fl, fl_gain) if fl_gain>0 else None)
    print(f"{name} render {time.time()-t0:.2f}s")
    Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).save(f"/home/user/Automated-Video-Generator/production/roblox-horror-short/frames/{name}.png")

# shot 0: title corridor, avatar far away
add_avatar(R, (-0.3, 0.0, 30.0), yaw=0.0, seed=3.0)
shot("s_corridor", (0.8, 5.0, 4.0), 0.03, -0.01, fl_gain=0.9, fov=72)

# shot: avatar face close (scare)
R.clear_scene(); build_world(R)
add_avatar(R, (0.0, 0.0, 26.0), yaw=math.pi, seed=7.0, scary=True, face_style="dark")
shot("s_scare", (0.25, 5.1, 23.4), 0.0, 0.02, fl_gain=1.4, fov=62)

# shot: lobby with CRT bank
shot("s_lobby", (0.0, 5.0, -4.0), math.pi, 0.0, fl_gain=1.1, fov=70)
