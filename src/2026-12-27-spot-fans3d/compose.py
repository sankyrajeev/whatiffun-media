"""3D SPOT IT fans. Overlay the headline / labels, loop the 4 s render x3, build the sound. python3 compose.py still|video"""
import sys, os, json, math, subprocess
import numpy as np, skia
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
WH = float(os.environ.get("WH", .008))
P = json.load(open(HERE + "/params.json")); OUT = os.environ.get("OUT", "/tmp/fans")
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf") or TF_SEMI
def cx(i): return P["X0"] + i * (P["X1"] - P["X0"]) / (P["COLS"] - 1)
def cy(j): return P["Y0"] + j * (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1)
def overlay():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.clear(skia.Color4f(0, 0, 0, 0))
        text(c, "WHICH FAN SPINS", W / 2, 262, font(XB, 88), CREAM)
        text(c, "THE WRONG WAY?", W / 2, 354, font(XB, 88), (.98, .70, .28))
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
    L = 12.0; m = Mix(L + 2); n = int(L * SR); cwid = (P["X1"] - P["X0"]) / (P["COLS"] - 1); rhcw = (P["Y1"] - P["Y0"]) / (P["ROWS"] - 1) / cwid
    for j in range(P["ROWS"]):                       # each fan's gearbox gives a soft brass click as its head turns at each end of the sweep
        for i in range(P["COLS"]):
            d = i + P["KJ"] * j * rhcw
            for side, ph in ((0, math.pi / 2), (1, 3 * math.pi / 2)):
                t0 = ((ph + P["K"] * d) / (2 * math.pi) % 1) * P["PERIOD"]
                sig = glass_click(note(6 - (i + j) // 2 + 2 * side, 220), 60, .09, .45)
                for k in range(3): m.add(sig, t0 + k * P["PERIOD"], .09, cx(i))
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rng = np.random.default_rng(3); fq = np.fft.rfftfreq(n, 1 / SR)   # soft airy whir, made periodic so the loop is seamless
    for ch in (m.L, m.R):
        sp = np.fft.rfft(rng.standard_normal(n)) * np.exp(-((np.log(fq + 1) - np.log(900)) ** 2) / 1.2)
        wh = np.fft.irfft(sp, n); wh *= WH / wh.std()
        ch += wh * (1 + .25 * np.sin(2 * np.pi * 3.75 * np.arange(n) / SR))   # gentle blade-pass flutter: 1.25 turns/s x 3 blades
    return m.save(path, fade_in=.0, fade_out=.01)
overlay()
if sys.argv[1] == "audio": print(audio(OUT + "/a.wav"))
elif sys.argv[1] == "still":
    for t in sys.argv[2].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/S_{t}.jpg", "-i", OUT + "/ov.png", "-filter_complex", "overlay", f"{OUT}/C_{t}.jpg"], check=True)
else:
    print(audio(OUT + "/a.wav"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-framerate", "30", "-i", OUT + "/f_%04d.jpg", "-i", OUT + "/ov.png", "-i", OUT + "/a.wav",
      "-filter_complex", "[0][1]overlay,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-preset", "medium",
      "-af", "volume=-3.5dB", "-c:a", "aac", "-b:a", "192k", "-t", "12", "-movflags", "+faststart", OUT + "/spot_fans.mp4"], check=True)
