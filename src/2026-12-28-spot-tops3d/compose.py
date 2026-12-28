"""Overlay the headline / labels, loop the 4 s render x3, build the sound. python3 compose.py still|video"""
import sys, os, json, math, subprocess
import numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
P = json.load(open(HERE + "/params.json")); OUT = os.environ.get("OUT", "/tmp/tt")
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf") or TF_SEMI
def cx(i): return P["X0"] + i * (P["X1"] - P["X0"]) / (P["COLS"] - 1)
def cy(j): return P["Y0"] + j * (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1)
def overlay():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.clear(skia.Color4f(0, 0, 0, 0))
        text(c, "ONE TOP SPINS", W / 2, 262, font(XB, 88), CREAM)
        text(c, "THE WRONG WAY", W / 2, 354, font(XB, 88), (.98, .70, .28))
        f = font(XB, 36); b = "PAUSING WON'T HELP YOU"; w = f.measureText(b)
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
    for j in range(P["ROWS"]):                       # each top gives a soft glass tick as it leans towards you: the two-armed swirl sweeps round
        for i in range(P["COLS"]):
            dy = (j - cr) * (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1) / ((P["X1"] - P["X0"]) / (P["COLS"] - 1)); ph = P["ARMS"] * math.atan2(dy, i - cc) + P["TWIST"] * math.hypot(i - cc, dy)
            t0 = ((math.pi / 2 - ph) / (2 * math.pi) % 1) * P["PERIOD"]
            sig = glass_click(note(int(round(math.hypot(i - cc, j - cr) * 1.6)) + 3), 45, .16, .1)
            for k in range(3): m.add(sig, t0 + k * P["PERIOD"], .16, cx(i))
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR                            # soft whir of 56 spinning tops: low hum, breathing once per 4 s cycle (loops seamlessly)
    hum = (np.sin(2*np.pi*98*tt) + .5*np.sin(2*np.pi*196*tt + .7) + .25*np.sin(2*np.pi*294*tt)) * (.6 + .4*np.sin(2*np.pi*tt/P["PERIOD"]))
    m.L += .012 * hum; m.R += .012 * hum
    return m.save(path, fade_in=.0, fade_out=.01)
overlay()
if sys.argv[1] == "still":
    for t in sys.argv[2].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/S_{t}.jpg", "-i", OUT + "/ov.png", "-filter_complex", "overlay", f"{OUT}/C_{t}.jpg"], check=True)
else:
    print(audio(OUT + "/a.wav"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-framerate", "30", "-i", OUT + "/f_%04d.jpg", "-i", OUT + "/ov.png", "-i", OUT + "/a.wav",
      "-filter_complex", "[0][1]overlay,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-preset", "medium",
      "-c:a", "aac", "-b:a", "192k", "-t", "12", "-movflags", "+faststart", OUT + "/spot_tops3d.mp4"], check=True)
