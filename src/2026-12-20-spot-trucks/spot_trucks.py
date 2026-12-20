"""SPOT IT v3 (18:00, 2026-12-20): WHICH TRUCK / DOES A BACKFLIP?
63 identical monster trucks, 7 columns A-G x 9 rows on one plain cream arena floor. Every truck rolls to and fro on
its big wheels and 6-8 times per loop jumps, rears up (wheelie, up to ~70 deg) or stands on its nose.
ONE (ODD) twice per loop goes all the way round: a full 360 deg backflip (~0.6 s).
Rule type: OVER THE TOP / FULL FLIP.  Accent: COBALT.  Family: monster trucks (new).
Sound: engine-like bloop per move + rubbery thump on landing (pentatonic by row, panned), light breeze.
Reproduce: python3 spot_trucks.py render x <outdir>   (VEH=heli draws the losing opening-frame idea)"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/truck"
VEH = os.environ.get("VEH", "truck")
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 144.0, 962.0
YTOP, YBOT = 548.0, 1506.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "6"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "5.2"))
SEED = int(os.environ.get("SEED", "2018"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".91"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + 6 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 11))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(17, 22)),
                   k=str(rng.choice(["jump", "wheelie", "nose"], p=[.34, .42, .24]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=22., k=kind if kind != "mix" else str(rng.choice(["wheelie", "wheelie", "jump"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "flip")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([4, 5, 6, 7])); g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([10, 11, 13, 14]))
    g["dir"] = 1 if rng.random() < .5 else -1

def pose(g, t):
    w = 2 * math.pi * g["k"] * t / LOOP + g["ph"]; w2 = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    x = 6.5 * math.sin(w)
    s = dict(x=x, roll=x / 22 * 57.3 * 3, y=0., rot=0., tilt=3.5 * math.cos(w), bob=2.2 * math.sin(w2 * 2), sq=0., dust=-1., t=t, ph=g["ph"])
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2)); hop = 1 - (2 * u - 1) ** 2
            s["roll"] += 200 * u
            if e["k"] == "jump": s["y"] = 1.25 * e["h"] * hop; s["tilt"] += 13 * math.cos(math.pi * u)
            elif e["k"] == "wheelie": s["rot"] = -(e["h"] - 17) * 4.4 * arc - 44 * arc; s["x"] += 16 * arc
            elif e["k"] == "nose": s["rot"] = (e["h"] + 14) * arc; s["x"] -= 12 * arc
            else:
                v = u * u * (3 - 2 * u); s["y"] = 24 * hop; s["spin"] = -360 * (.5 * u + .5 * v)
        elif d < e["d"] + .34:
            v = (d - e["d"]) / .34; s["sq"] = math.sin(math.pi * v) * .10; s["dust"] = v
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
def rad(x, y, r, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc).toColor() for cc in cols], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
T = VEH == "truck"
L1, L2 = os.environ.get("L1", "WHICH TRUCK" if T else "WHICH HELICOPTER"), os.environ.get("L2", "DOES A BACKFLIP?" if T else "LOOPS THE LOOP?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.36, .62, 1.0) if T else (1.0, .42, .40)
INK = (.05, .06, .16)
BL, BL_L, BL_D = (.10, .33, .95), (.36, .60, 1.0), (.05, .18, .66)
RD, RD_L, RD_D = (.95, .20, .20), (1.0, .48, .42), (.70, .08, .12)
YL = (1.0, .80, .16)
FLOOR, FLOOR2 = ((.97, .90, .76), (.90, .81, .64)) if T else ((.70, .89, .96), (.60, .83, .93))
BOARD = skia.Rect(X0, YTOP - 14, X1 + 12, YBOT)

def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); return p
TYRE = skia.Path()
for k in range(14):                                    # chunky treads
    a = 2 * math.pi * k / 14
    for j, (da, R) in enumerate(((-.16, 20.5), (-.12, 24.5), (.12, 24.5), (.16, 20.5))):
        f = TYRE.lineTo if k or j else TYRE.moveTo
        f(R * math.cos(a + da), R * math.sin(a + da))
TYRE.close()
def wheel(c, x, y, a):
    c.save(); c.translate(x, y); c.rotate(a)
    c.drawPath(TYRE, P_((.10, .11, .17))); c.drawCircle(0, 0, 20.5, P_((.10, .11, .17))); c.drawCircle(0, 0, 17, S_((.30, .32, .42), 1, 2))
    c.drawCircle(0, 0, 11.5, P_(YL)); 
    for k in range(5): c.drawCircle(7.2 * math.cos(k * 1.2566), 7.2 * math.sin(k * 1.2566), 2.3, P_(INK))
    c.drawCircle(0, 0, 3, P_((1, 1, 1))); c.restore()
BODY = skia.Path(); BODY.moveTo(-51, -42); BODY.lineTo(-52, -63); BODY.lineTo(-22, -63); BODY.lineTo(-16, -83); BODY.quadTo(-14, -87, -9, -87)
BODY.lineTo(8, -87); BODY.quadTo(13, -87, 15, -83); BODY.lineTo(24, -65); BODY.lineTo(45, -62); BODY.quadTo(52, -60, 52, -53); BODY.lineTo(52, -42)
BODY.lineTo(47, -38); BODY.lineTo(-47, -38); BODY.close()
WIN = poly([(-10, -81), (7, -81), (16, -64), (-15, -64)])
BOLT = poly([(-46, -50), (-12, -57), (-16, -50), (14, -56), (8, -49), (40, -52), (2, -41), (7, -47), (-22, -42), (-17, -49)])
def veh(c, s):                                         # origin = floor under the middle, faces right
    if not T: return heli(c, s)
    c.translate(s["x"], -s["y"])
    if "spin" in s: c.translate(0, -44); c.rotate(s["spin"]); c.translate(0, 44)
    if s["rot"] < 0: c.translate(-29, -22); c.rotate(s["rot"]); c.translate(29, 22)
    elif s["rot"] > 0: c.translate(29, -22); c.rotate(s["rot"]); c.translate(-29, 22)
    c.save(); c.translate(0, s["bob"] - 1); c.translate(0, -30); c.rotate(s["tilt"]); c.scale(1, 1 - s["sq"]); c.translate(0, 30)
    for q in (-29, 29): c.drawLine(q * .35, -36, q, -24 - s["bob"], S_(INK, 1, 9)); c.drawLine(q * .35, -36, q, -24 - s["bob"], S_((.62, .66, .76), 1, 4))
    c.drawPath(BODY, S_(INK, 1, 7)); c.drawPath(BODY, lin(0, -87, 0, -38, [BL_L, BL, BL_D], [0, .45, 1]))
    c.drawPath(WIN, S_(INK, 1, 3)); c.drawPath(WIN, P_((.80, .95, 1))); c.drawPath(poly([(-6, -81), (0, -81), (-5, -64), (-12, -64)]), P_((1, 1, 1), .8))
    c.drawPath(BOLT, P_((1, 1, 1)))
    c.drawCircle(47, -53, 4.6, S_(INK, 1, 2.5)); c.drawCircle(47, -53, 4.6, P_((1, .95, .6)))
    c.restore()
    for q in (-29, 29): wheel(c, q, -22, s["roll"])
def heli(c, s):
    c.translate(s["x"], -s["y"] * .8 - 8 + s["bob"] * 2)
    c.translate(0, -40); c.rotate(s.get("spin", 0) + s["rot"] * .6 + s["tilt"] * 1.5); c.translate(0, 40)
    for q in (-12, 14): c.drawLine(q, -20, q, -6, S_(INK, 1, 5))
    c.drawLine(-28, -5, 32, -5, S_(INK, 1, 7))
    b = skia.Path(); b.moveTo(-50, -58); b.lineTo(-44, -44); b.lineTo(-16, -30); b.quadTo(-8, -16, 10, -16); b.cubicTo(58, -16, 52, -66, 12, -66); b.lineTo(-12, -62); b.lineTo(-42, -54); b.lineTo(-46, -68); b.lineTo(-56, -68); b.close()
    c.drawPath(b, S_(INK, 1, 7)); c.drawPath(b, lin(0, -68, 0, -16, [RD_L, RD, RD_D], [0, .45, 1]))
    g = skia.Path(); g.moveTo(12, -60); g.cubicTo(44, -60, 46, -40, 40, -36); g.lineTo(12, -36); g.close(); c.drawPath(g, S_(INK, 1, 3)); c.drawPath(g, P_((.85, .97, 1)))
    c.drawLine(-8, -28, 34, -28, S_((1, 1, 1), 1, 5))
    c.drawLine(8, -66, 8, -80, S_(INK, 1, 6)); a = abs(math.cos(s["t"] * 40 + s["ph"])); L = 26 + 26 * a
    c.drawOval(skia.Rect(-46, -86, 62, -76), P_(INK, .22)); c.drawLine(8 - L, -81, 8 + L, -81, S_(INK, 1, 6))
    c.save(); c.translate(-51, -63); c.rotate(s["t"] * 900 + s["ph"] * 57); c.drawLine(-12, 0, 12, 0, S_(INK, 1, 4.5)); c.drawLine(0, -12, 0, 12, S_(INK, 1, 4.5)); c.restore()
def under(c, s):
    if not T: return
    k = 1 - min(.45, s["y"] / 80) - min(.4, abs(s["rot"]) / 130); x = s["x"] + (-27 if s["rot"] < 0 else 27) * min(1, abs(s["rot"]) / 45); c.drawOval(skia.Rect(x - 48 * k, -6, x + 48 * k, 7), P_((.45, .30, .16), .42))
def dust(c, s):
    v = s["dust"]
    if v < 0 or not T: return
    for sd in (-1, 1):
        for j in range(3): c.drawCircle(s["x"] + sd * (36 + 20 * v + j * 5), -5 - 9 * v * (j + .4), (4 + 7 * v) * (1 - .18 * j), P_((1, .985, .94), .95 * (1 - v)))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + 6 + (i + .5) * CWD, 505, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 14, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(BOARD, P_(FLOOR))
        if T:
            for r in range(NR): y = YTOP + (r + 1) * RH; c.drawRect(skia.Rect(BOARD.left(), y - 11, BOARD.right(), y - 1), P_(FLOOR2))
        c.restore()
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 880: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        ps = [pose(g, t) for g in G]
        for r in range(NR):                                # back row first
            row = [(g, s) for g, s in zip(G, ps) if g["r"] == r]
            for g, s in row: c.save(); c.translate(g["cx"], g["gy"]); under(c, s); c.restore()
            for g, s in row: c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); dust(c, s); veh(c, s); c.restore()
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
_cr = np.random.default_rng(9)
def clack(f0):                                          # rubbery thump
    n = int(.17 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * (t - .9 * t * t)) * np.exp(-t * 34)
    s += bp(_cr.standard_normal(n), 250, 1500) * (np.exp(-t * 45) + .6 * np.exp(-((t - .07) / .018) ** 2)) * .8
    return s * np.minimum(1, t * 1200) * .6
def bloop(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    f = f0 * (1 + .7 * np.minimum(1, t / .09))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 120) * np.exp(-t * 26) * .7
def jingle(f0):
    n = int(.22 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * k * t + k) * np.exp(-t * d) * a for k, d, a in ((2, 24, 1), (4.1, 34, .35), (6.3, 50, .18)))
    return s * np.minimum(1, t * 1500) * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 294.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "flip" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .45)); evs.append((e["t"] + e["d"] - .04, -round(f * .5, 2), g["cx"], .5))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = bloop(key) if key > 0 else clack(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "trucks; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_trucks.mp4"))
