"""Counter, stake line and sound on top of the render. Every sound is an event of the sim.  python3 compose.py"""
import sys, os, json, math, subprocess
import numpy as np, skia
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../2026-11-05-asmr-samples")
from kit import *
OUT = "/tmp/saw"; M = json.load(open(OUT + "/meta.json")); F = M["frames"]; N = len(F); L = M["L"]; HOLD = M["HOLD"]; FALL = M["FALL"]; LIM = M["C"]["LIM"]
B0 = L + HOLD                                          # first frame of the burst
XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
RED = (1, .22, .16)
def mixc(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def draw(f, img):
    s = skia.Surface(img)
    with s as c:
        n = F[f]["count"]; prev = F[max(0, f - 3)]["count"]; q = n / LIM
        k = 1 + .06 * min(1, (n - prev) / max(1, n) * 5)
        for th in (125, 250, 375):                     # the count jumps and flashes when a crack appears
            j = next((g for g in range(max(0, f - 12), f + 1) if F[g]["count"] >= th and F[max(0, g - 1)]["count"] < th), None)
            if j is not None: k += .14 * (1 - (f - j) / 12)
        if F[f]["phase"] == 1: k = 1.08 + .04 * math.sin((f - L) * 1.6)
        if F[f]["phase"] == 2: k = 1 + .25 * math.exp(-(f - B0) / 6)
        col = CREAM if n <= 1 else mixc(mixc(CREAM, (1, .72, .3), min(1, q / .5)), RED, max(0, (q - .5) / .5))
        dx = dy = 0
        if F[f]["phase"] in (1, 2): dx, dy = F[f]["kx"] * .6, F[f]["ky"] * .6
        c.save(); c.translate(W / 2 + dx, 300 + dy); c.scale(k, k); text(c, f"{n:,}", 0, 0, font(XB, 190), col); c.restore()
        text(c, "THE CRATE BURSTS AT 500", W / 2, 378, font(XB, 40), (.98, .70, .28))
        text(c, "@whatiffun", W / 2, 1668, font(TF_SERIF_I, 38), CREAM, .75)
    return s
def noise(d, lo, hi, dec, seed=0):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), r.standard_normal(n)) * np.exp(-t * dec)
def creak(d, f0, seed):                                  # a wooden groan: a buzzy, wavering low tone through a band-pass
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .12 * np.sin(2 * np.pi * 3.1 * t) + .05 * r.standard_normal(n).cumsum() / np.sqrt(n))
    ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.sign(np.sin(ph)) * (np.abs(np.sin(ph)) ** .3)
    x = sosfilt(butter(2, [f0 * 1.5, f0 * 9], "band", fs=SR, output="sos"), x)
    env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / .15) * (.6 + .4 * np.sin(2 * np.pi * 7 * t) ** 2)
    return x * env
def audio():
    D = N / 30; m = Mix(D + 2.5); ev = [l.split() for l in open(OUT + "/ev.txt")]
    T = np.array([F[f].get("t", 0) for f in range(L)])
    tp = np.array([x for x in json.load(open(OUT + "/meta.json")).get("T", [])]) if False else None
    # physics time -> video time (the first hit plays in slow motion)
    sim = np.fromfile(OUT + "/sim.bin", np.float32); i = 0; TT = []
    while i < len(sim): n = int(sim[i]); TT.append(float(sim[i + 3])); i += 4 + 8 * n
    TT = np.array(TT); vt = lambda t: float(np.interp(t, TT, np.arange(len(TT)) / 30))
    slow = lambda t: M["first_frame"] - 4 <= vt(t) * 30 <= M["first_frame"] + 8
    # the saw's whine follows the blade: steady buzz, panned by x, a grind on every cut
    n = int(D * SR); tt = np.arange(n) / SR; fidx = np.minimum(N - 1, (tt * 30).astype(int))
    bx = np.array([F[f]["bx"] for f in range(N)])[fidx]; on = np.ones(n)
    ph = np.array([F[f]["phase"] for f in range(N)])[fidx]
    bf = B0 / 30; rb = (B0 + FALL) / 30
    on = np.where(tt < bf, 1, np.where(tt < rb, np.exp(-(tt - bf) * 9), np.clip((tt - rb) / ((N / 30) - rb), 0, 1) ** 2))
    f0 = 118 * np.where(tt < rb, 1, .55 + .45 * on)
    pha = 2 * np.pi * np.cumsum(f0) / SR
    whine = sum(np.sin(pha * h) / h ** 1.1 for h in range(1, 14)) * (.8 + .2 * np.sin(2 * np.pi * 21 * tt))
    whine = sosfilt(butter(2, [200, 4000], "band", fs=SR, output="sos"), whine) * on * .095
    p = np.clip((bx - 540) / 440, -.9, .9); m.L[:n] += whine * np.cos((p + 1) * np.pi / 4); m.R[:n] += whine * np.sin((p + 1) * np.pi / 4)
    bucket = {}
    for e in ev:
        t = float(e[1]); v = vt(t)
        if v * 30 >= L: continue
        if e[0] == "S":                                   # carriage hits the end stop: the beat
            nn = int(e[2]); m.add(thud(70, .35), v, .55, 540 + (330 if int(e[3]) else -330)); m.add(mallet(note(-8), .3, .4), v, .25, 540 + (330 if int(e[3]) else -330))
        if e[0] == "W" and int(e[5]) < 50:
            m.add(glass_click(note(4 + int(e[4]) % 5) * .5, 90, .06, .5), v, .6 / math.sqrt(int(e[5])), float(e[2]))
        if e[0] == "H":
            nn, g, x = int(e[5]), int(e[4]), float(e[2]); b = int(v * 50); bucket[b] = bucket.get(b, 0) + 1
            if nn == 2:                                    # the first cut: slow, low, heavy
                m.add(thud(48, .9), v, 1.6, x); m.add(mallet(note(0) / 2, 2.2, .9), v, .7, x)
                m.add(noise(.6, 900, 6000, 6, 1), v, .7, x); continue
            if bucket[b] > 3: continue
            a = .4 if nn < 10 else .32 / (nn ** .25)
            m.add(mallet(note((g * 2) % 15 + 3), .9 if nn < 40 else .4, .9), v, a, x)
            if nn < 150 or bucket[b] == 1: m.add(noise(.09, 2500, 9000, 35, nn % 97), v, .45 * (1.4 if nn < 20 else 1) / (1 + nn / 120), x)
        if e[0] == "B" and int(e[4]) < 200 and int(v * 20) not in bucket: bucket[int(v * 20)] = 1; m.add(glass_click(2600, 160, .04, .6), v, .12, float(e[2]))
    # cracks at 25 / 50 / 75 %: a sharp split and a groan; the groan grows as the crate bulges
    cnt = [F[f]["count"] for f in range(L)]
    for j, th in enumerate((125, 250, 375)):
        f = next(g for g in range(L) if cnt[g] >= th); v = f / 30; x = (200, 880, 540)[j]
        m.add(noise(.12, 1200, 8000, 30, 30 + j), v, 1.1 + .3 * j, x); m.add(creak(.7 + .2 * j, 80 - 8 * j, j), v + .04, .7 + .25 * j, x)
    # the hold: near silence, one long deep groan
    m.add(creak(.6, 52, 9), L / 30, 1.0, 540)
    # the burst: the loudest moment
    m.add(noise(.5, 200, 9000, 5, 7), bf, 1.9, 420); m.add(noise(.5, 1500, 12000, 6, 8), bf + .01, 1.5, 660)
    k = int(1.4 * SR); t = np.arange(k) / SR; m.add(np.sin(2 * np.pi * (38 * t + 30 * (1 - np.exp(-t * 7)) / 7)) * np.exp(-t * 2.6), bf, 1.7)
    m.add(noise(1.5, 60, 600, 1.6, 12), bf, 1.1, 540)                                 # low slow-motion roar
    r = np.random.default_rng(6)
    for q in range(90):
        d = r.uniform(.25, 2.0); m.add(glass_click(r.uniform(350, 1300), r.uniform(25, 60), .12, .8), bf + d, .5 * math.exp(-max(0, d - 1.4) * 2), r.uniform(120, 960))
    # the rewind: a rising whoosh, then the cube lands back on its start
    k = int((N - B0 - FALL) / 30 * SR); t = np.arange(k) / k
    m.add(noise(k / SR, 300, 3000, 0, 21) * t ** 2 * .9, rb, .9, 540)
    for j, qn in enumerate((0, 4, 7)): m.add(mallet(note(qn + 5), 1.6, .6), rb + .25 + j * .1, .3, 380 + 150 * j)
    for ch in (m.L, m.R): ch[:len(ch) - n] += ch[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rms = m.save(OUT + "/a.wav", fade_in=0, fade_out=.01); print("rms/s", rms); return D
D = audio()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", OUT + "/a.wav",
                      "-af", "volume=-1dB,aresample=192000,alimiter=limit=0.52:attack=0.5:release=40:level=false,aresample=48000", "-ar", "48000", "-c:v", "libx264", "-crf", "18", "-maxrate", "16M", "-bufsize", "28M",
                      "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.3f}", "-movflags", "+faststart", OUT + "/saw_crate.mp4"], stdin=subprocess.PIPE)
for f in range(N):
    img = skia.Image.open(f"{OUT}/f_{f:04d}.jpg").toarray(colorType=skia.kRGBA_8888_ColorType).copy(); draw(f, img); p.stdin.write(img.tobytes())
p.stdin.close(); print("rc", p.wait(), D)
