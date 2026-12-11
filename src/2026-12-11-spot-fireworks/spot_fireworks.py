"""SPOT IT v3 (18:00, 2026-12-11): WHICH FIREWORK / BURSTS TWICE?
63 identical teal FIREWORKS (7 columns A-G x 9 rows) launched from the rooftops of ten little night skylines.
Every cell's rocket climbs from a brass tube on its roof and bursts into a ring of teal sparks that droop and fade,
4-5 times per 12 s loop (random phase, per-cycle timing jitter, +-25% climb speed, +-10% burst size), so something is
bursting everywhere all the time.
Legal DECOYS (similar at the same moment): CRACKLE bursts (sparks flicker into glitter after the ring opens) and
RING + CORE bursts (an inner cream ring opens at the same instant as the outer one) - several timed to the odd one's
moments, plus random ones all loop long.
ONE (ODD) twice per loop bursts, and ~0.38 s later bursts AGAIN from the same spot (a second flash + ring while the
first ring is still falling).  Rule type: TWICE.  Accent: TEAL.  Family: fireworks (new).
Arrangement: ROOFTOP SKYLINE ROWS (each row a strip of dark buildings, one launch tube per cell).
Sound: soft launch hiss, a muffled pop per burst (pentatonic by row, panned by x, density-normalised), glitter
crackle on crackle bursts; the odd one's second pop is 6% brighter.  Reproduce: python3 spot_fireworks.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/fw"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 152.0, 962.0
CWD = (X1 - X0) / NC
YTOP, YBOT = 520.0, 1500.0
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "4")))
NDEC = int(os.environ.get("NDEC", "5"))
PRAND = float(os.environ.get("PRAND", "0.08"))
EV = [float(x) for x in os.environ.get("EV", "6.2,11.3").split(",")]   # moments of the odd one's SECOND burst
GAP2 = float(os.environ.get("GAP2", "0.52"))
SEED = int(os.environ.get("SEED", "1812"))
RB = float(os.environ.get("RB", "47"))      # burst radius
NSP = 26
rng = np.random.default_rng(SEED)

def colx(i): return X0 + (i + .5) * CWD
G = []
for r in range(NR):
    for i in range(NC):
        yt = YTOP + r * RH
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, cx=colx(i) + rng.uniform(-6, 6),
                      yt=yt, base=yt + RH - 3, roof=yt + RH - 3 - rng.uniform(15, 21), by=yt + 49 + rng.uniform(-2, 2)))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- schedule ----------------
def make_sched(g, n):
    ivs = rng.uniform(.82, 1.18, n); ivs = ivs / ivs.sum() * LOOP
    t0 = rng.uniform(0, LOOP)
    ts = (t0 + np.concatenate([[0], np.cumsum(ivs[:-1])])) % LOOP
    return list(ts)

for g in G:
    g["climb"] = rng.uniform(.48, .75)       # +-25% climb time
    g["R"] = RB * rng.uniform(.9, 1.1)
    g["rot"] = rng.uniform(0, 2 * math.pi)
    if g["odd"]:
        # 4 cycles: two of them are double bursts; first burst of each at EV - GAP2
        b = [EV[0] - GAP2, EV[1] - GAP2]
        g["ev"] = [(b[0] % LOOP, "o"), (b[1] % LOOP, "o")]
        for a0, a1 in ((b[0], b[1]), (b[1], b[0] + LOOP)):
            for q in (1, 2):
                g["ev"].append(((a0 + (a1 - a0) * q / 3 + rng.uniform(-.15, .15)) % LOOP, "n"))
    else:
        n = int(rng.choice([5, 6, 6]))
        g["ev"] = [(t, "n") for t in make_sched(g, n)]

def cdist(a, b): d = abs(a - b) % LOOP; return min(d, LOOP - d)
# decoys near the odd one, timed to its second burst
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
DEC = []; ci = 0
for e in EV:
    for q in range(NDEC):
        g = cand[ci]; ci += 1
        kind = "r" if q % 2 == 0 else "c"
        target = (e + rng.uniform(-.25, .2)) if kind == "r" else (e - .42 + rng.uniform(-.2, .2))
        evs = g["ev"]
        j = int(np.argmin([cdist(t, target) for t, _ in evs]))
        sh = target - evs[j][0]
        g["ev"] = [((t + sh) % LOOP, k) for t, k in evs]
        g["ev"][j] = (g["ev"][j][0], kind)
        DEC.append((g["lab"], kind, round(target % LOOP, 2)))
for g in G:
    if g["odd"]: continue
    g["ev"] = [(t, k if k != "n" or rng.random() > PRAND else str(rng.choice(["r", "c"]))) for t, k in g["ev"]]

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(x, y, r, col, a):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(col, a).toColor(), c4(col, 0).toColor()]))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1T, L2T = os.environ.get("L1", "WHICH FIREWORK"), os.environ.get("L2", "BURSTS TWICE?")
FQ = float(os.environ.get("FQ", "92"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.20, .86, .80)          # teal
TEAL_HI, TEAL, TEAL_LO = (.62, 1.0, .95), (.20, .86, .80), (.05, .45, .46)
BRASS = (.80, .62, .34)
BLD, BLD_HI = (.115, .105, .115), (.17, .155, .16)
WARM = (1.0, .72, .38)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    srng = np.random.default_rng(77)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for _ in range(240):      # faint stars
            x, y = srng.uniform(110, 970), srng.uniform(505, 1500)
            c.drawCircle(x, y, srng.uniform(.6, 1.4), P_(CREAM, srng.uniform(.08, .28)))
        for i in range(NC):
            text(c, LET[i], colx(i), 500, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 16, YTOP + r * RH + RH / 2 + 12, F_AX, ACC, .95, align="right")
        for r in range(NR):
            row = [g for g in G if g["r"] == r]
            base = row[0]["base"]
            # a skyline strip: filler buildings, then one building under each launch tube
            x = X0 - 4
            while x < X1 + 4:
                w = srng.uniform(14, 30); h = srng.uniform(7, 15)
                c.drawRect(skia.Rect(x, base - h, min(x + w, X1 + 4), base), P_(BLD))
                x += w + srng.uniform(-2, 3)
            for g in row:
                bw = srng.uniform(26, 34)
                x0b, x1b = g["cx"] - bw / 2, g["cx"] + bw / 2
                c.drawRect(skia.Rect(x0b, g["roof"], x1b, base), lin(0, g["roof"], 0, base, [BLD_HI, BLD], None))
                for wy in np.arange(g["roof"] + 4, base - 3, 4.5):
                    for wx in np.arange(x0b + 4, x1b - 3, 5.5):
                        if srng.random() < .3:
                            c.drawRect(skia.Rect(wx, wy, wx + 2.4, wy + 2.2), P_(WARM, srng.uniform(.25, .6)))
                # launch tube
                c.drawRRect(rr(g["cx"] - 3.4, g["roof"] - 8, g["cx"] + 3.4, g["roof"] + .5, 1.2),
                            lin(g["cx"] - 3.4, 0, g["cx"] + 3.4, 0, [(1, .85, .55), BRASS, (.45, .32, .15)], [0, .4, 1]))
            c.drawLine(X0 - 4, base, X1 + 4, base, S_(BLD_HI, .9, 1.5))
    return s.makeImageSnapshot()

SPJ = rng.uniform(-1, 1, (len(G), 3, NSP))
GRAV = 26.0
def spark_pos(g, a, tau, R):
    rr_ = R * (1 - math.exp(-tau / .11))
    x = g["cx"] + rr_ * math.cos(a)
    y = g["by"] + rr_ * math.sin(a) + GRAV * tau * tau
    return x, y

def draw_burst(c, g, gi, tau, kind, R, second=False):
    """tau = seconds since this burst"""
    life = 1.85
    if tau < 0 or tau > life: return
    fade = 1.0 if tau < .6 else max(0, 1 - (tau - .6) / (life - .6)) ** 1.2
    # flash
    if tau < .2:
        fa = 1 - tau / .2
        c.drawCircle(g["cx"], g["by"], 34, rad(g["cx"], g["by"], 34, (1, 1, .95), .95 * fa))
    hi, mid = (TEAL_HI, TEAL)
    gr = R * 1.25
    c.drawCircle(g["cx"], g["by"] + 8 * tau, gr, rad(g["cx"], g["by"] + 8 * tau, gr, TEAL, .32 * fade * min(1, tau / .1)))
    for j in range(NSP):
        a = g["rot"] + (j + .25 * SPJ[gi, 0, j]) * 2 * math.pi / NSP + (.2 if second else 0)
        Rj = R * (1 + .06 * SPJ[gi, 1, j])
        x1, y1 = spark_pos(g, a, tau, Rj)
        x0, y0 = spark_pos(g, a, max(0, tau - .2), Rj)
        xm, ym = spark_pos(g, a, max(0, tau - .07), Rj)
        al = fade
        if kind == "c" and tau > .4:      # crackle: glitter flicker
            fl = .5 + .5 * math.sin(tau * 63 + j * 2.1 + SPJ[gi, 2, j] * 5)
            al *= .45 + .55 * fl
            if fl > .7:
                c.drawCircle(x1 + SPJ[gi, 2, j] * 3, y1 + 2, 1.8, P_((1, 1, .9), fade))
        c.drawLine(x0, y0, xm, ym, S_(TEAL, .55 * al, 2.4))
        c.drawLine(xm, ym, x1, y1, S_(TEAL_HI, al, 3.4))
        c.drawCircle(x1, y1, 2.8, P_((.9, 1, .97), al))
        if kind == "r":                    # inner cream ring at the same instant
            x1b, y1b = spark_pos(g, a + math.pi / NSP, tau, Rj * .52)
            x0b, y0b = spark_pos(g, a + math.pi / NSP, max(0, tau - .09), Rj * .52)
            c.drawLine(x0b, y0b, x1b, y1b, S_(CREAM, .75 * al, 2.4))
            c.drawCircle(x1b, y1b, 1.8, P_((1, 1, .95), al))

def draw_rocket(c, g, s):
    """s = 0..1 climb progress"""
    e = 1 - (1 - s) ** 2
    y0 = g["roof"] - 9
    y = y0 + (g["by"] - y0) * e
    yt = y0 + (g["by"] - y0) * (1 - (1 - max(0, s - .25)) ** 2)
    c.drawLine(g["cx"], yt, g["cx"], y, S_(TEAL, .55, 2.4))
    c.drawCircle(g["cx"], y, 3.0, P_((1, 1, .92), 1))
    c.drawCircle(g["cx"], y, 8, rad(g["cx"], y, 8, TEAL_HI, .6))

def cell(c, g, gi, t):
    for tb, kind in g["ev"]:
        for k in (-1, 0, 1):
            tt = t - (tb + k * LOOP)
            # climb
            if -g["climb"] <= tt < 0:
                draw_rocket(c, g, 1 + tt / g["climb"])
            if 0 <= tt <= 2.5:
                draw_burst(c, g, gi, tt, "n" if kind == "o" else kind, g["R"])
                if kind == "o" and tt >= GAP2:
                    draw_burst(c, g, gi, tt - GAP2, "n", g["R"] * .95, second=True)
    # tube glow between launches
    near = min(min((t - (tb - g["climb"])) % LOOP for tb, _ in g["ev"]), 9)
    if near < .25:
        c.drawCircle(g["cx"], g["roof"] - 9, 9, rad(g["cx"], g["roof"] - 9, 9, (1, .85, .55), .7 * (1 - near / .25)))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1T, L2T)) > 880: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1T, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2T, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRect(skia.Rect(100, 505, 980, YBOT + 6))
        for gi, g in enumerate(G):
            cell(c, g, gi, t)
        c.restore()
        yb = 1562
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def pop(f0, bright=1.0):
    n = int(.5 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 70 * t * (1 + .4 * np.exp(-t * 30))) * np.exp(-t * 16) * .8
    s += np.sin(2 * np.pi * f0 * bright * t) * np.exp(-t * 14) * .35 + np.sin(2 * np.pi * f0 * 2 * bright * t) * np.exp(-t * 22) * .12
    s += bp(_cr.standard_normal(n), 400, 2600 * bright) * np.exp(-t * 40) * .35
    return s * np.minimum(1, t * 600) * .7
def hiss(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.minimum(1, t / dur)) ** 1.5
    return bp(_cr.standard_normal(n), 2500, 7000) * env * .05
def crackle():
    n = int(.9 * SR); s = np.zeros(n)
    for _ in range(26):
        d = int(_cr.uniform(0, .8) * SR); m = min(n - d, int(.01 * SR)); tt = np.arange(m) / SR
        s[d:d + m] += _cr.standard_normal(m) * np.exp(-tt * 600) * _cr.uniform(.15, .4)
    return bp(s, 1500, 9000) * .9
SND = {}
def audio(path):
    m = Mix(LOOP + 2)
    evs = []
    for g in G:
        f0 = note(1 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for tb, kind in g["ev"]:
            evs.append((tb - g["climb"], f0, "h", g["cx"], g["climb"]))
            evs.append((tb, f0, "p", g["cx"], 0))
            if kind == "c": evs.append((tb + .4, f0, "c", g["cx"], 0))
            if kind == "o": evs.append((tb + GAP2, f0, "o", g["cx"], 0))
    allt = np.sort([e[0] % LOOP for e in evs if e[2] != "h"])
    for (t0, p, kind, x, d) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        key = (round(p, 2), kind, round(d, 2))
        if key not in SND:
            SND[key] = {"h": lambda: hiss(d), "p": lambda: pop(p), "o": lambda: pop(p, 1.06),
                        "c": crackle}[kind]()
        gain = .05 if kind == "h" else .30 / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft night-air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 400) ** 2) * (fr > 40)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .03
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "fireworks; odd", ODD, "EV", EV, "odd ev", [(round(a, 2), b) for a, b in ODDG["ev"]], "decoys", DEC)
    print("decoy bursts total", sum(k in "rc" for g in G for _, k in g["ev"]))
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "2"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .4 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_fireworks.mp4"))
