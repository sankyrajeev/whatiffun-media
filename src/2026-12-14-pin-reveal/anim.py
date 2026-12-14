"""Render the frames of one stage.  python3 anim.py <stage> <outdir> [samples] [pct]"""
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board
from timeline import STAGES, FPS, T_END, SINK, stage_at, spring, ss, camera

k = int(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 14
PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 50
R, a, b, c = STAGES[k]
S = board.build(R, SAMPLES, PCT); sc, me, cam = S["sc"], S["pts_me"], S["cam"]
sc.render.use_persistent_data = True
H, xs, HMAX = S["H"], S["xs"], S["HMAX"]
X = np.tile(xs, R); Y = -np.repeat(xs, R); Hf = H.ravel()
rng = np.random.default_rng(k)
jit = rng.uniform(0, .12, R * R)
delay = (X - X.min()) / (X.max() - X.min()) * 0.55 + jit           # rise sweeps left -> right
dur = b - a
BASE, HIDE = 0.03, -0.05

def heights(t):
    if t > c:                                                         # sinking into the bed
        u = ss((t - c) / SINK); return (BASE + HMAX * Hf) * (1 - u) + HIDE * u
    emerge = ss((t - a) / 0.18)
    z0 = HIDE + (BASE - HIDE) * emerge
    u = (t - a - 0.12 - delay * (dur - 0.5)) / 0.55
    f = np.array([spring(x) for x in u])
    ripple = 0.014 * ss((t - b) / 0.6) * np.sin(2 * math.pi * 0.55 * t - 5.5 * X + 2.0 * Y)   # the board keeps breathing
    return z0 + HMAX * Hf * f + ripple

f0 = max(0, math.ceil(a * FPS)); f1 = min(int(T_END * FPS), math.ceil((STAGES[k + 1][1] if k + 1 < len(STAGES) else T_END) * FPS))
co = np.zeros(R * R * 3)
FR = [int(x) for x in os.environ.get("ONLY", "").split(",") if x] or range(f0, f1)
for f in FR:
    t = f / FPS
    z = heights(t)
    co[0::3], co[1::3], co[2::3] = X, Y, z
    me.vertices.foreach_set("co", co); me.update()
    th, d, az = camera(t); th, az = math.radians(th), math.radians(az)
    cam.location = (d * math.sin(th) * math.sin(az), -d * math.sin(th) * math.cos(az), d * math.cos(th))
    cam.rotation_euler = (th, 0, az); cam.data.dof.focus_distance = d
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", f, flush=True)
