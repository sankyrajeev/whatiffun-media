"""PAUSE THIS AND IT VANISHES. Every frame is pure random gold tiles: no still contains any shape. The hidden animal's tiles
drift one way while the background drifts the other, so the eye sees it only while the video plays.
python3 vanish.py still|video|check"""
import sys, os, math, subprocess, json
import numpy as np, skia, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
OUT = os.environ.get("OUT", "/tmp/vanish"); os.makedirs(OUT, exist_ok=True)
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
EM = skia.Typeface.MakeFromFile(os.environ.get("EMOJI", "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"))
C = 10; GW, GH = 92, 102; X0, Y0 = (W - GW * C) // 2, 500           # tile size, grid, position
LOOP, N = 12, 360; SEG = N // 3
#        glyph  width(cells) step frames (shape / background, 0 = still)
LV = [("🐘", 78, 2, 0), ("🐇", 74, 2, 3), ("🐙", 62, 3, 3)]
rng = np.random.default_rng(24)
PAL = np.array([[34, 24, 14], [92, 62, 26], [168, 114, 44], [240, 188, 96]], np.uint8)
FG = rng.integers(0, 4, (GH, 840)); BGN = rng.integers(0, 4, (GH, 840))
def mask(g, wc):
    f = skia.Font(EM, 109); s = skia.Surface(200, 200)
    with s as c: c.clear(0); c.drawString(g, 30, 140, f, skia.Paint())
    a = s.makeImageSnapshot().toarray()[..., 3] > 90; ys, xs = np.where(a); a = a[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.uint8)
    h = round(a.shape[0] * wc / a.shape[1]); return cv2.resize(a * 255, (wc, h), interpolation=cv2.INTER_AREA) > 127
M = [mask(g, w) for g, w, *_ in LV]
def cells(f):
    k = f // SEG; u = (f % SEG) / SEG; m = M[k]; _, _, sf, sb = LV[k]; h, w = m.shape
    ox = round((GW - w) / 2 + 5 * math.sin(2 * math.pi * u)); oy = round((GH - h) / 2 + 5 * math.sin(4 * math.pi * u))   # slow sway
    full = np.zeros((GH, GW), bool)
    if (u > .06 or k == 0) and u < .94: full[max(0,oy):oy + h, max(0,ox):ox + w] = m[:GH, :min(w, GW - max(0,ox))]
    a = f // sf % 840; b = (f // sb if sb else 0) % 840                     # shape tiles drift right, background left
    b = (BGN if True else 0)[:, (np.arange(GW) + b) % 840]; a = FG[:, (np.arange(GW) - a) % 840]
    return np.where(full, a, b), full
BEV = np.ones((C, C, 1), np.float32); BEV[0, :] = BEV[:, 0] = 1.22; BEV[-1, :] = BEV[:, -1] = .45; BEV[-2, 1:-1] = BEV[1:-1, -2] = .86
TILE = np.stack([np.clip(BEV * p, 0, 255) for p in PAL]).astype(np.uint8)
def overlay():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(980), 0, 0)
        text(c, "PAUSE THIS", W / 2, 262, font(XB, 96), CREAM); text(c, "AND IT VANISHES", W / 2, 358, font(XB, 96), (.98, .70, .28))
        f = font(XB, 38); b = "3 ANIMALS ARE HIDING HERE"; w = f.measureText(b)
        c.drawRoundRect(skia.Rect(W/2 - w/2 - 30, 394, W/2 + w/2 + 30, 456), 31, 31, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(.75, .2, .14, 1)))
        text(c, b, W / 2, 438, f, (1, 1, 1)); text(c, "Comment all 3", W / 2, 1588, font(TF_SEMI, 46), CREAM)
        text(c, "@whatiffun", W / 2, 1640, font(TF_SERIF_I, 36), CREAM, .7)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()
BASE = overlay()
def frame(f):
    v, _ = cells(f); im = BASE.copy()
    im[Y0:Y0 + GH * C, X0:X0 + GW * C] = TILE[v].transpose(0, 2, 1, 3, 4).reshape(GH * C, GW * C, 3); return im
def audio(p):
    n = LOOP * SR; m = Mix(LOOP + 2); r = np.random.default_rng(3)
    for k, (_, _, sf, _) in enumerate(LV):
        for i in range(0, 38): m.add(glass_click(note([0, 2, 4, 7, 9][r.integers(5)] + 5), 90, .06, .3), k * 4 + .22 + i * .095, .05, 200 + 680 * r.random())
        for j, q in enumerate((0, 4, 7)): m.add(mallet(note(q + k * 2) , 1.6), k * 4 + .3 + j * .09, .32, 380 + j * 160)
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n; m.save(p, fade_in=0, fade_out=.01)
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in (60, 180, 300):
            cv2.imwrite(f"{OUT}/S{f}.png", frame(f)[..., ::-1])
            d = sum((cells(f + i)[0] != cells(f + i + 1)[0]).astype(float) for i in range(12)); cv2.imwrite(f"{OUT}/D{f}.png", cv2.resize((d / d.max() * 255).astype(np.uint8), None, fx=5, fy=5, interpolation=0))
            cv2.imwrite(f"{OUT}/M{f}.png", cv2.resize(cells(f)[1].astype(np.uint8) * 255, None, fx=5, fy=5, interpolation=0))
    else:
        audio(OUT + "/a.wav")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", OUT + "/a.wav", "-c:v", "libx264", "-crf", "18", "-maxrate", "22M", "-bufsize", "40M", "-preset", "medium", "-pix_fmt", "yuv420p", "-af", "volume=-2dB", "-c:a", "aac", "-b:a", "192k", "-t", "12", "-movflags", "+faststart", OUT + "/vanish.mp4"], stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); print("rc", p.wait())
