"""Candidate mystery subjects: an emoji glyph (Noto Color Emoji, OFL) turned into a height map
(silhouette = raised, lighter parts higher), then pooled to coarse 'block' resolutions."""
import numpy as np, skia
from scipy.ndimage import gaussian_filter
TF = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
N = 512

def glyph_rgba(ch, n=N, fill=0.86):
    s = skia.Surface(n, n)
    with s as c:
        c.clear(skia.ColorTRANSPARENT)
        f = skia.Font(TF, 109); blob = skia.TextBlob(ch, f)
        b = blob.bounds(); sc = fill * n / max(b.width(), b.height())
        c.translate(n / 2, n / 2); c.scale(sc, sc); c.translate(-b.centerX(), -b.centerY())
        c.drawTextBlob(blob, 0, 0, skia.Paint(AntiAlias=True))
    return s.makeImageSnapshot().toarray().astype(float) / 255     # BGRA

def heightmap(ch, flip=False):
    a = glyph_rgba(ch)
    alpha = a[..., 3]; lum = (0.11 * a[..., 0] + 0.59 * a[..., 1] + 0.30 * a[..., 2]) / np.maximum(alpha, 1e-3)
    h = alpha * (0.30 + 0.70 * np.clip(lum, 0, 1))
    if flip: h = h[:, ::-1]
    h = gaussian_filter(h, 1.2)
    return h / h.max()

def pooled(h, s):
    """s x s blocks covering the 64x64 pin grid; each pin takes the mean of its block"""
    n = h.shape[0]; idx = (np.arange(n) * s // n)
    out = np.zeros((s, s)); cnt = np.zeros((s, s))
    np.add.at(out, (idx[:, None], idx[None, :]), h); np.add.at(cnt, (idx[:, None], idx[None, :]), 1)
    return out / cnt

def pins64(h, s):
    """the 64x64 pin heights when the board shows s x s blocks"""
    p = pooled(h, s); idx = np.arange(64) * s // 64
    return p[idx[:, None], idx[None, :]]

LEVELS = [4, 6, 8, 11, 16, 23, 32, 45, 64]

def domemap(ch, detail=0.18):
    """silhouette puffed into a soft dome (reads in 3D), plus a little of the glyph's own shading"""
    from scipy.ndimage import distance_transform_edt
    a = glyph_rgba(ch); alpha = a[..., 3] > 0.5
    lum = (0.11 * a[..., 0] + 0.59 * a[..., 1] + 0.30 * a[..., 2]) / np.maximum(a[..., 3], 1e-3)
    d = distance_transform_edt(alpha) / alpha.shape[0]
    h = np.where(alpha, 0.30 + 0.70 * (1 - np.exp(-d / 0.035)), 0) + detail * alpha * np.clip(lum, 0, 1)
    h = gaussian_filter(h, 1.5)
    return h / h.max()

def colormap(ch):
    """per-pixel colour (RGB, linear-ish) of the glyph; transparent -> near black"""
    a = glyph_rgba(ch)
    rgb = np.stack([a[..., 2], a[..., 1], a[..., 0]], -1) / np.maximum(a[..., 3:4], 1e-3)
    rgb = np.clip(rgb, 0, 1)
    m = rgb.mean(-1, keepdims=True); rgb = np.clip(m + (rgb - m) * 1.35, 0, 1) ** 2.2      # a little richer
    return rgb * a[..., 3:4] + np.array([0.012, 0.010, 0.009]) * (1 - a[..., 3:4])

def pins64_rgb(rgb, s):
    return np.stack([pins64(rgb[..., c], s) for c in range(3)], -1)
