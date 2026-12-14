"""Sitting-cat silhouette built from primitives (our own drawing), resampled for the Fourier machine."""
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box
from shapely import affinity
from shapely.ops import unary_union

def ell(cx, cy, w, h, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, 128), w / 2, h / 2)
    return affinity.translate(affinity.rotate(e, rot), cx, cy)

def cat():
    parts = [
        ell(-0.05, -0.55, 1.15, 0.95),            # haunch
        ell(0.12, -0.05, 0.62, 1.15, -12),         # chest
        Point(0.3, 0.68).buffer(0.30, 128),        # head
        ell(0.52, 0.58, 0.22, 0.16, -10),          # muzzle
        Polygon([(0.08, 0.86), (0.13, 1.22), (0.30, 0.96)]),   # back ear
        Polygon([(0.33, 0.97), (0.50, 1.24), (0.56, 0.84)]),   # front ear
        box(0.22, -1.02, 0.40, -0.25),             # front legs
        ell(0.36, -0.98, 0.26, 0.10),              # paw
    ]
    th = np.linspace(0, 1, 200)                     # tail: sweeps out left along the ground and curls up
    tx = -0.55 - 0.55 * np.sin(th * np.pi * 0.85)
    ty = -0.92 + 0.95 * th ** 1.6
    parts.append(LineString(np.c_[tx, ty]).buffer(0.07, 32))
    g = unary_union(parts).buffer(0.035, 64).buffer(-0.035, 64)
    g = g.intersection(box(-3, -1.03, 3, 3))       # flat ground line
    return g

def outline(n=4096):
    g = cat()
    if g.geom_type != "Polygon": g = max(g.geoms, key=lambda p: p.area)
    xy = np.asarray(g.exterior.coords)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    s = np.linspace(0, seg[-1], n, endpoint=False)
    z = np.interp(s, seg, xy[:, 0]) + 1j * np.interp(s, seg, xy[:, 1])
    z -= z.mean()
    return z / np.abs(z).max()

def coeffs(z):
    n = len(z); c = np.fft.fft(z) / n; k = np.fft.fftfreq(n, 1 / n).astype(int)
    order = np.argsort(-np.abs(c))
    return k[order], c[order]          # largest first

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    z = outline(); k, c = coeffs(z); t = np.linspace(0, 2 * np.pi, 2000)
    Ns = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]
    fig, ax = plt.subplots(1, 11, figsize=(33, 3.4))
    for a, N in zip(ax, Ns):
        w = (c[:N, None] * np.exp(1j * k[:N, None] * t)).sum(0)
        a.plot(w.real, w.imag, lw=1.2); a.set_aspect("equal"); a.axis("off"); a.set_title(str(N))
    plt.savefig("/tmp/claude-0/-home-claude/b80fb3d7-c92a-5f2f-9979-490bc62e1076/scratchpad/ladder.png", dpi=60, bbox_inches="tight")
