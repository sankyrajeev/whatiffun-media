"""Overlay the headline / labels, loop the 4 s render x3, build the sound. python3 compose.py still T1,T2 | video"""
import sys, os, json, math, subprocess
import numpy as np, skia
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
P = json.load(open(HERE + "/params.json")); OUT = os.environ.get("OUT", "/tmp/pw")
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf") or TF_SEMI
cw = (P["X1"] - P["X0"]) / (P["COLS"] - 1); rh = (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1)
def cx(i): return P["X0"] + i * cw
def cy(j): return P["Y0"] + j * rh
L1, L2 = P.get("H1", "WHICH PINWHEEL"), P.get("H2", "SPINS BACKWARDS?")
def overlay():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.clear(skia.Color4f(0, 0, 0, 0))
        for line, y, col in ((L1, 262, CREAM), (L2, 354, (.98, .70, .28))):
            sz = 88
            while font(XB, sz).measureText(line) > 900: sz -= 2
            text(c, line, W / 2, y, font(XB, sz), col)
        f = font(XB, 36); b = P.get("PILL", "PAUSING WON'T HELP YOU"); w = f.measureText(b)
        c.drawRoundRect(skia.Rect(W/2 - w/2 - 30, 388, W/2 + w/2 + 30, 446), 29, 29, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(.75, .2, .14, .95)))
        text(c, b, W / 2, 430, f, (1, 1, 1))
        fl = font(XB, 34)
        for i in range(P["COLS"]): text(c, "ABCDEFGH"[i], cx(i), 506, fl, (.98, .74, .36))
        for j in range(P["ROWS"]): text(c, str(j + 1), 52, cy(j) + 12, fl, (.98, .74, .36))
        sh = skia.GradientShader.MakeLinear([(0, 1548), (0, 1600)], [skia.Color4f(.03, .008, .0, 0), skia.Color4f(.03, .008, .0, 1)])
        c.drawRect(skia.Rect(0, 1548, W, H), skia.Paint(Shader=sh))
        text(c, "Comment its letter + number", W / 2, 1636, font(TF_SEMI, 40), CREAM)
        text(c, "@whatiffun", W / 2, 1682, font(TF_SERIF_I, 36), CREAM, .7)
    s.makeImageSnapshot().save(OUT + "/ov.png", skia.kPNG)
def audio(path):
    L = 12.0; m = Mix(L + 2); n = int(L * SR); cc, cr = (P["COLS"] - 1) / 2, (P["ROWS"] - 1) / 2
    for j in range(P["ROWS"]):            # a soft glass tick as the wind ripple reaches each pinwheel: rings of ticks flowing outwards
        for i in range(P["COLS"]):
            rad = math.hypot(i - cc, (j - cr) * rh / cw)
            t0 = ((P["K"] * rad + math.pi / 2) / (2 * math.pi) % 1) * P["PERIOD"]
            sig = glass_click(note(int(round(rad * 1.4)) + 4), 50, .16, .08)
            for k in range(4): m.add(sig, t0 + k * P["PERIOD"], .13, cx(i)); m.add(sig, t0 + (k + .5) * P["PERIOD"], .07, cx(i))
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    # wind bed: band-passed noise that swells each time the ripple leaves the centre, plus a paper flutter at the vane rate; 4 s periodic
    rng = np.random.default_rng(3); N4 = int(P["PERIOD"] * SR); t = np.arange(N4) / SR
    nz = rng.standard_normal(N4 * 2)
    wind = sosfilt(butter(2, [250, 1600], btype="band", fs=SR, output="sos"), nz)[N4:]
    flut = sosfilt(butter(2, [2500, 7000], btype="band", fs=SR, output="sos"), rng.standard_normal(N4 * 2))[N4:]
    env = .55 + .45 * np.cos(2 * np.pi * t / P["PERIOD"]) ** 2
    rate = 2 * P["SPINS"] / P["PERIOD"] * 4          # vane passes per second
    flutter = flut * (.5 + .5 * np.sin(2 * np.pi * rate * t)) ** 3
    bed = (wind / np.abs(wind).max() * .05 + flutter / np.abs(flutter).max() * .018) * env
    bed[:200] *= np.linspace(0, 1, 200); bed[-200:] *= np.linspace(1, 0, 200)   # tiny seam fade
    m.L += np.tile(bed, 3)[:n]; m.R += np.tile(np.roll(bed, 4000), 3)[:n]
    return m.save(path, fade_in=.0, fade_out=.01)
overlay()
if sys.argv[1] == "still":
    for t in sys.argv[2].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/S_{t}.jpg", "-i", OUT + "/ov.png", "-filter_complex", "overlay", f"{OUT}/C_{t}.jpg"], check=True)
else:
    print(audio(OUT + "/a.wav"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-framerate", "30", "-i", OUT + "/f_%04d.jpg", "-i", OUT + "/ov.png", "-i", OUT + "/a.wav",
      "-filter_complex", "[0][1]overlay,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-preset", "medium",
      "-c:a", "aac", "-b:a", "192k", "-t", "12", "-movflags", "+faststart", OUT + "/spot_pinwheels3d.mp4"], check=True)
