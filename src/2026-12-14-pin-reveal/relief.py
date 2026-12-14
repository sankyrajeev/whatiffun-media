"""Height map for the pin board: an elephant in profile, built from simple shapes (our own drawing),
puffed up into a soft relief (distance from the edge), with the ear and the eye as extra detail."""
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box
from shapely import affinity
from shapely.ops import unary_union
from scipy.ndimage import distance_transform_edt, gaussian_filter
from matplotlib.path import Path

def ell(cx, cy, w, h, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, 128), w / 2, h / 2)
    return affinity.translate(affinity.rotate(e, rot), cx, cy)

def elephant():
    body = ell(0.15, 0.05, 1.15, 0.80)
    head = ell(-0.42, 0.20, 0.52, 0.56)
    trunk_t = np.linspace(0, 1, 120)
    tx = -0.62 - 0.10 * np.sin(trunk_t * 2.2) + 0.12 * trunk_t ** 3
    ty = 0.12 - 0.70 * trunk_t
    trunk = LineString(np.c_[tx, ty]).buffer(0.075, 32).union(Point(tx[-1], ty[-1]).buffer(0.08))
    legs = [box(x - 0.09, -0.62, x + 0.09, -0.15) for x in (-0.22, -0.02, 0.38, 0.58)]
    tail = LineString([(0.72, 0.18), (0.82, -0.05), (0.84, -0.22)]).buffer(0.025, 16)
    tusk = LineString([(-0.55, -0.02), (-0.66, -0.12), (-0.78, -0.10)]).buffer(0.03, 16)
    g = unary_union([body, head, trunk, tail, tusk] + legs).buffer(0.03, 32).buffer(-0.03, 32)
    ear = ell(-0.22, 0.20, 0.36, 0.50, 10)
    return g, ear, (-0.52, 0.30)

def raster(poly, n, span):
    xs = (np.arange(n) + .5) / n * 2 * span - span
    X, Y = np.meshgrid(xs, -xs)
    pts = np.c_[X.ravel(), Y.ravel()]
    geoms = getattr(poly, "geoms", [poly])
    m = np.zeros(len(pts), bool)
    for gg in geoms:
        m |= Path(np.asarray(gg.exterior.coords)).contains_points(pts)
    return m.reshape(n, n), X, Y

def heightmap(n=512):
    g, ear, eye = elephant()
    span = 1.0
    m, X, Y = raster(g, n, span)
    d = distance_transform_edt(m) / n * 2 * span
    h = np.where(m, 0.35 + 0.65 * (1 - np.exp(-d / 0.10)), 0.0)
    me, _, _ = raster(ear, n, span)
    de = distance_transform_edt(me) / n * 2 * span
    h += np.where(me & m, 0.18 * (1 - np.exp(-de / 0.04)), 0)            # the ear stands out from the head
    h -= 0.25 * np.exp(-((X - eye[0]) ** 2 + (Y - eye[1]) ** 2) / (2 * 0.025 ** 2))   # a little eye dimple
    h = gaussian_filter(h, n / 400)
    return np.clip(h / h.max(), 0, 1)

def pooled(R, n=512):
    h = heightmap(n)
    return h.reshape(R, n // R, R, n // R).mean(axis=(1, 3))

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 6, figsize=(18, 3.2))
    for a, R in zip(ax, (4, 8, 16, 32, 64, 128)):
        a.imshow(pooled(R), cmap="copper", interpolation="nearest"); a.set_title(f"{R*R:,} pins"); a.axis("off")
    plt.savefig("/tmp/claude-0/-home-claude/b80fb3d7-c92a-5f2f-9979-490bc62e1076/scratchpad/relief.png", dpi=70, bbox_inches="tight")
