"""v2 frames: python3 anim2.py <outdir> <samples> <pct> <f0> <f1> [every]"""
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board
from subjects import heightmap, domemap, pins64, colormap, pins64_rgb
from timeline2 import *

OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
SAMPLES, PCT, F0, F1 = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
EVERY = int(sys.argv[6]) if len(sys.argv) > 6 else 1
R = 64
S = board.build(R, SAMPLES, PCT); sc, me, cam = S["sc"], S["pts_me"], S["cam"]
sc.render.use_persistent_data = True
xs, HMAX = S["xs"], S["HMAX"]
X = np.tile(xs, R); Y = -np.repeat(xs, R)
# lighting for v2: no top fill (it washed the flat pins out); the grazing key does the work
L = sorted([o for o in bpy.data.objects if o.type == "LIGHT"], key=lambda o: o.name)
for o in L:
    if abs(o.location.z - 4.2) < 1e-3: o.data.energy = 0
    if o.location.x < -3: o.data.energy = 900
# dark oxide caps on polished brass shafts: from the side, raised pins glow gold, flat ones stay dark
pin_me = bpy.data.meshes["pin"]; oxide = bpy.data.materials.new("oxide"); oxide.use_nodes = True
bb = oxide.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (0.02, 0.017, 0.014, 1)
bb.inputs["Roughness"].default_value = 0.35; bb.inputs["Metallic"].default_value = 0.6
pin_me.materials.append(oxide)
for p in pin_me.polygons:
    if p.center.z > -S["r"] * 0.13: p.material_index = 1
# the caps take the picture's colour, per pin (a point attribute carried onto each instance)
nt = oxide.node_tree; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "col"
nt.links.new(at.outputs["Color"], bb.inputs["Base Color"]); bb.inputs["Metallic"].default_value = 0.0
bb.inputs["Roughness"].default_value = 0.42; bb.inputs["Coat Weight"].default_value = 0.5
col_attr = me.attributes.new("col", "FLOAT_COLOR", "POINT")
# v2 shafts: dark gunmetal, so the coloured caps carry the picture and the sides only give depth
br = bpy.data.materials["brass"].node_tree.nodes["Principled BSDF"]
br.inputs["Base Color"].default_value = (0.05, 0.045, 0.04, 1); br.inputs["Roughness"].default_value = 0.3
TH_OVERRIDE = float(os.environ.get("TH", "0"))   # camera tilt tweak for tests
h = domemap(os.environ.get('SUBJ', SUBJECT))
LV = [pins64(h, s).ravel() for s in LEVELS]
rgbmap = colormap(os.environ.get('SUBJ', SUBJECT))
CV = [pins64_rgb(rgbmap, s).reshape(-1, 3) for s in LEVELS]
rng = np.random.default_rng(5); jit = rng.uniform(0, .10, R * R)
delay = (X - X.min()) / (X.max() - X.min()) * (T_MOVE - 0.55) + jit
BASE = 0.004

def heights(t):
    z = np.zeros(R * R)                                 # start flat
    for i in range(len(LEVELS)):
        u = (t - step_start(i) - delay) / 0.45
        f = np.array([spring(x) for x in u])
        prev = LV[i - 1] if i else 0.0
        z = np.where(u > 0, prev + (LV[i] - prev) * f, z) if i else LV[0] * f
    ripple = 0.006 * np.sin(2 * math.pi * 0.55 * t - 5.5 * X + 2.0 * Y)
    return BASE + HMAX * z + ripple + RIPPLE_A * ring_at(t) * SUBJ_MASK

def ring_at(t):
    ring = np.zeros(R * R)
    for t0 in ripple_starts():
        if t > t0: ring += np.exp(-((RR - RIPPLE_V * (t - t0)) / RIPPLE_W) ** 2)
    return np.minimum(ring, 1.0)

CX0 = (X * LV[-1]).sum() / LV[-1].sum(); CY0 = (Y * LV[-1]).sum() / LV[-1].sum()
RR = np.hypot(X - CX0, Y - CY0); SUBJ_MASK = (LV[-1] > 0.03).astype(float)
co = np.zeros(R * R * 3)
for f in range(F0, F1, EVERY):
    t = f / FPS
    co[0::3], co[1::3], co[2::3] = X, Y, heights(t)
    k = 0
    for i in range(len(LEVELS)):
        if t >= step_start(i): k = i
    u = np.clip((t - step_start(k) - delay) / 0.3, 0, 1)[:, None]          # colour flips with the wave
    cc = CV[k] * u + (CV[k - 1] if k else CV[0] * 0) * (1 - u)
    cc = cc * (1 + 1.8 * (ring_at(t) * SUBJ_MASK)[:, None])          # the ring lights the caps as it passes
    rgba = np.c_[cc, np.ones(len(cc))].ravel()
    me.attributes["col"].data.foreach_set("color", rgba)
    me.vertices.foreach_set("co", co); me.update()
    th, d, az = camera(t); th = th + TH_OVERRIDE; th, az = math.radians(th), math.radians(az)
    cam.location = (d * math.sin(th) * math.sin(az), -d * math.sin(th) * math.cos(az), d * math.cos(th))
    cam.rotation_euler = (th, 0, az); cam.data.dof.focus_distance = d
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", f, flush=True)
