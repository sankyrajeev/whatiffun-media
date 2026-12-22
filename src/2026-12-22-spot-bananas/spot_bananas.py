"""SPOT IT v3 (15:00, 2026-12-22): WHICH BANANA / PEELS ITSELF?
63 identical cartoon bananas (big, bright yellow, little faces), standing up, 7 columns A-G x 9 rows on a plain indigo
panel. Every banana dances all the time (sways from its foot, bobs), and 6-8 times per loop it hops, twirls round or
squats wide.
ONE (ODD) twice per loop flops its peel open in three strips (cream fruit showing) and zips it back up, ~0.6 s.
Decoys: neighbours squat wide or twirl at those moments.
Rule type: BODY GAG (a part comes off).  Accent: BANANA YELLOW.  Family: bananas.
Reproduce: python3 spot_bananas.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bananas"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = (7, 9)
X0, X1 = 150.0, 962.0
YTOP, YBOT = 532.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "6.4"))
SEED = int(os.environ.get("SEED", "2215"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".86"))
OD = float(os.environ.get("OD", ".6"))
MOVES = ["hop", "twirl", "squat"]
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 6.0]

def build(at=(), kind=None):
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)),
                   k=str(rng.choice(MOVES, p=[.5, .5, 0] if kind == "odd" else [.40, .30, .30])), sg=1 if rng.random() < .5 else -1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else str(rng.choice(["squat", "squat", "twirl"])), sg=1 if rng.random() < .5 else -1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "peel")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
def ss_(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([3, 4, 4, 5]))                   # sway cycles per loop (speed jitter, seamless)
    g["kb"] = 2 * g["k"]                                       # bob twice per sway
    g["ph"] = float(rng.uniform(0, 6.28)); g["A"] = float(rng.uniform(8, 14))
    g["fl"] = 1 if rng.random() < .5 else -1                   # which way it curves

def _active(t):
    return sum(1 for g in G for e in g["ev"] if (t - e["t"]) % LOOP < e["d"] + .1)
T0 = min([t for t in np.arange(0, LOOP, 1 / FPS) if 5.0 <= (EV0 - t) % LOOP <= 6.0], key=_active) if os.environ.get("CON") else min(np.arange(0, LOOP, 1 / FPS), key=_active)   # calmest frame opens the loop; first peel after 5 s

def pose(g, t):
    w = 2 * math.pi * g["k"] / LOOP
    s = dict(x=g["cx"], y=g["cy"] + 42, rot=g["A"] * math.sin(w * t + g["ph"]), sx=g["fl"], sy=1., peel=0.)
    s["y"] -= 5 * abs(math.sin(w * t + g["ph"]))
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u)
            if e["k"] == "hop":
                s["y"] -= 16 * b; s["rot"] *= 1 - b
                sq = math.exp(-((u - .04) / .06) ** 2) + math.exp(-((u - .96) / .06) ** 2)
                s["sy"] *= 1 - .22 * sq; s["sx"] *= 1 + .2 * sq
            elif e["k"] == "twirl":
                s["sx"] *= math.cos(2 * math.pi * ss_(u)); s["y"] -= 10 * b
            elif e["k"] == "squat":
                s["sy"] *= 1 - .3 * b; s["sx"] *= 1 + .38 * b; s["rot"] += e["sg"] * 14 * math.sin(3 * math.pi * u) * b
            elif e["k"] == "peel":
                s["peel"] = min(1, 1.25 * b ** .7); s["y"] -= 6 * b
    return s

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BANANA"), os.environ.get("L2", "PEELS ITSELF?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .85, .22)
INK = (.17, .10, .05)
YEL, YEL_D = (1.0, .90, .25), (.93, .68, .06)
FRUIT, FRUIT_D = (1.0, .97, .84), (.94, .86, .62)
PANEL = (.22, .21, .52)
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT)

# banana in local coords: foot at (0,0), up is -y, ~100 px tall; spine bulges to +x
NS = 28
SP = []
for k in range(NS + 1):
    s = k / NS
    bx, by = (1 - s) ** 2 * -4 + 2 * (1 - s) * s * 54 + s * s * -8, (1 - s) ** 2 * 0 + 2 * (1 - s) * s * -50 + s * s * -100
    dx, dy = 2 * (1 - s) * (54 + 4) + 2 * s * (-8 - 54), 2 * (1 - s) * -50 + 2 * s * (-100 + 50)
    L = math.hypot(dx, dy); nx, ny = dy / L, -dx / L               # normal (points right of travel = outward bulge)
    wdt = 4 + 22 * math.sin(math.pi * s) ** .7
    SP.append((bx, by, nx, ny, wdt))
S0 = int(NS * .42)                                               # where the peel splits

def band(k0, k1, f0, f1, shrink=1.0):
    p = skia.Path()
    pts = [(SP[k][0] + SP[k][2] * SP[k][4] * f0 * shrink, SP[k][1] + SP[k][3] * SP[k][4] * f0 * shrink) for k in range(k0, k1 + 1)]
    pts += [(SP[k][0] + SP[k][2] * SP[k][4] * f1 * shrink, SP[k][1] + SP[k][3] * SP[k][4] * f1 * shrink) for k in range(k1, k0 - 1, -1)]
    p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

BODY_LO = band(0, S0 + 1, -1, 1)
FRUIT_P = band(S0, NS - 2, -.78, .78)
STRIPS = [band(S0, NS, -1, -1 / 3), band(S0, NS, -1 / 3, 1 / 3), band(S0, NS, 1 / 3, 1)]
BASES = [(SP[S0][0] + SP[S0][2] * SP[S0][4] * f, SP[S0][1] + SP[S0][3] * SP[S0][4] * f) for f in (-2 / 3, 0, 2 / 3)]
TOPX, TOPY = SP[NS][0], SP[NS][1]
FACE = (SP[int(NS * .5)][0] - 2, SP[int(NS * .5)][1])

def stem(c):
    c.save(); c.translate(TOPX, TOPY); c.rotate(-20)
    c.drawRRect(rr(-5, -14, 5, 2, 3), P_((.42, .52, .16))); c.drawRRect(rr(-5, -14, 5, -10, 2), P_((.30, .22, .10)))
    c.restore()

def _strip(c, k, p, yl, ol):
    bx, by = BASES[k]; st = STRIPS[k]
    c.save(); c.translate(bx, by)
    if k == 1: c.scale(1, 1 - 1.8 * p)
    else: c.rotate((-140 if k == 0 else 158) * p)
    c.translate(-bx, -by)
    c.drawPath(st, ol); c.drawPath(st, yl)
    if k == 1: stem(c)
    c.restore()

def banana(c, s):
    p = s["peel"]; ol = S_(INK, 1, 5)
    yl = lin(-25, 0, 45, 0, [YEL, YEL_D])
    if p > .01: _strip(c, 1, p, yl, ol)                               # middle strip folds back behind
    c.drawPath(BODY_LO, ol)
    if p > .01:
        c.drawPath(FRUIT_P, ol); c.drawPath(FRUIT_P, lin(-20, 0, 40, 0, [FRUIT, FRUIT_D]))
        c.drawCircle(TOPX + 3, TOPY + 10, 7, P_(FRUIT_D))
    else:
        for st in STRIPS: c.drawPath(st, ol)
        stem(c)
    c.drawPath(BODY_LO, yl)
    c.drawCircle(-4, -2, 4, P_((.30, .20, .08)))                     # dark foot tip
    if p <= .01:
        for st in STRIPS: c.drawPath(st, yl)
        c.drawPath(STRIPS[1], S_(YEL_D, .55, 2))
    if p > .01:
        for k in (0, 2): _strip(c, k, p, yl, ol)
    fx, fy = FACE                                                     # face on the lower body
    fy = fy + 18
    for sd in (-1, 1):
        c.drawCircle(fx + sd * 8, fy, 6.2, P_((1, 1, 1))); c.drawCircle(fx + sd * 8 + 1, fy + 1, 3.4, P_(INK))
    c.drawPath(_smile(fx, fy + 10), S_(INK, 1, 3.2))

def _smile(x, y):
    p = skia.Path(); p.moveTo(x - 7, y); p.quadTo(x, y + 7, x + 7, y); return p

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(PANEL))
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS + T0) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        for ln, y0, col in ((L1, 262, CREAM), (L2, 360, ACC)):
            fq = FQ
            while sum(font(TF_BOLD, fq).measureText(ch) for ch in ln) + len(ln) > 884: fq -= 1
            text(c, ln, W / 2, y0, font(TF_BOLD, fq), col, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        for g in G:
            s = pose(g, t)
            c.save(); c.translate(s["x"], s["y"]); c.rotate(s["rot"]); c.scale(KS * s["sx"], KS * s["sy"])
            c.translate(-16, 0); banana(c, s); c.restore()
        c.restore()
        yb = 1562
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 34, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 32, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def boing(f0):                                           # soft rubbery hop: a little pitch bend
    n = int(.22 * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .35 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22) * np.minimum(1, t * 600) * .4
def tick(f0):                                            # soft glassy tick, pitched by row
    n = int(.12 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 38) + .3 * np.sin(2 * np.pi * f0 * 5.1 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t * 900) * .45
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 330.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "peel" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .42)); evs.append((e["t"] + .05, -round(f * .35, 2), g["cx"], .4))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key) if key > 0 else boing(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless soft room bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("T0", round(float(T0), 3), "active", _active(T0)); print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        for f in range(TOTAL):
            w.p.stdin.write(frame(f).makeImageSnapshot().toarray().tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_bananas.mp4"))
