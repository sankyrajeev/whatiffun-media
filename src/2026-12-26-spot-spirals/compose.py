"""3D SPOT IT spirals. Overlay the headline / labels, loop the 4 s render x3, build the sound. python3 compose.py still|video"""
import sys, os, json, math, subprocess
import numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
P = json.load(open(HERE + "/params.json")); OUT = os.environ.get("OUT", "/tmp/spirals")
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf") or TF_SEMI
def cx(i): return P["X0"] + i * (P["X1"] - P["X0"]) / (P["COLS"] - 1)
def cy(j): return P["Y0"] + j * (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1)
def overlay():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.clear(skia.Color4f(0, 0, 0, 0))
        text(c, "WHICH SPIRAL", W / 2, 262, font(XB, 88), CREAM)
        text(c, "SUCKS YOU IN?", W / 2, 354, font(XB, 88), (.98, .70, .28))
        f = font(XB, 36); b = "SCREENSHOTS WON'T HELP YOU"; w = f.measureText(b)
        c.drawRoundRect(skia.Rect(W/2 - w/2 - 30, 388, W/2 + w/2 + 30, 446), 29, 29, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(.75, .2, .14, .95)))
        text(c, b, W / 2, 430, f, (1, 1, 1))
        fl = font(XB, 34)
        for i in range(P["COLS"]): text(c, "ABCDEFGH"[i], cx(i), 512, fl, (.98,.74,.36))
        for j in range(P["ROWS"]): text(c, str(j + 1), 62, cy(j) + 12, fl, (.98,.74,.36))
        text(c, "Comment its letter + number", W / 2, 1636, font(TF_SEMI, 40), CREAM)
        text(c, "@whatiffun", W / 2, 1682, font(TF_SERIF_I, 36), CREAM, .7)
    s.makeImageSnapshot().save(OUT + "/ov.png", skia.kPNG)
def audio(path):
    L = 12.0; m = Mix(L + 2); cc, cr = (P["COLS"] - 1) / 2, (P["ROWS"] - 1) / 2; n = int(L * SR)
    rhcw = (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1) / ((P["X1"] - P["X0"]) / (P["COLS"] - 1))
    for j in range(P["ROWS"]):                       # each disc ticks softly as it crests: the ripple rings outward in sound
        for i in range(P["COLS"]):
            rad = math.hypot(i - cc, (j - cr) * rhcw)
            t0 = ((math.pi / 2 + P["K"] * rad) / (2 * math.pi) % 1) * P["PERIOD"]
            sig = glass_click(note(max(0, 9 - int(round(rad * 1.8)))), 45, .16, .1)
            for k in range(3): m.add(sig, t0 + k * P["PERIOD"], .14, cx(i))
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)
overlay()
if sys.argv[1] == "still":
    for t in sys.argv[2].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/S_{t}.jpg", "-i", OUT + "/ov.png", "-filter_complex", "overlay", f"{OUT}/C_{t}.jpg"], check=True)
else:
    print(audio(OUT + "/a.wav"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-framerate", "30", "-i", OUT + "/f_%04d.jpg", "-i", OUT + "/ov.png", "-i", OUT + "/a.wav",
      "-filter_complex", "[0][1]overlay,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-preset", "medium",
      "-c:a", "aac", "-b:a", "192k", "-t", "12", "-movflags", "+faststart", OUT + "/spot_spirals.mp4"], check=True)
