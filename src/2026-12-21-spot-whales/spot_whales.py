"""SPOT IT v3 (15:00, 2026-12-21): WHICH WHALE / SWIMS UPSIDE DOWN?
60 identical chubby blue whales, 6 columns A-F x 10 rows on one plain sunflower-yellow sea with a drifting current.
Every whale swims on the spot and breaches, dives or leaps 6-8 times per loop.
ONE (ODD) twice per loop rolls belly up, swims upside down (~0.6 s) and rolls back.
Rule type: UPSIDE DOWN.  Accent: SUNFLOWER.  Family: whales (new).
VEH=horse draws the other opening-frame idea, WHICH HORSE / IS A UNICORN? (ranked 2nd, 7.5; a usable spare).
Reproduce: python3 spot_whales.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/whale"
VEH = os.environ.get("VEH", "whale"); HO = VEH == "horse"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH" if HO else "ABCDEF"
NC, NR = (8, 8) if HO else (6, 10)
X0, X1 = 140.0, 968.0
YTOP, YBOT = 538.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "F" if HO else "B"), int(os.environ.get("ON", "3" if HO else "7")))
EV0 = float(os.environ.get("EV0", "5.35"))
SEED = int(os.environ.get("SEED", "2115"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", "1.0" if HO else ".9"))
OD = float(os.environ.get("OD", ".6"))
MOVES = ["toss", "whinny", "jump"]
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(17, 22)),
                   k=str(rng.choice(MOVES, p=[.36, .34, .30]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=22., k=kind if kind != "mix" else str(rng.choice(["toss", "jump", "toss", "whinny"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "odd")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([22, 24, 26, 28])); g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([4, 5, 6]))
    g["dir"] = 1 if rng.random() < .5 else -1

def pose(g, t):
    w = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(x=5 * math.sin(w), y=0., rot=6 * math.sin(w), hd=9 * math.sin(2 * w), mouth=0., ear=0., mv=math.sin(3 * w), horn=0., flip=0., spout=0., blink=(t * 1. - g["ph"]) % 3.0 < .12)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u); arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2)); k = e["k"]
            if k == "toss": s["hd"] = s["hd"] * (1 - arc) + 27 * math.sin(2 * math.pi * 1.5 * u + .3) * b; s["rot"] -= 9 * b; s["ear"] = arc; s["mv"] += 2.2 * math.cos(9 * u) * b; s["y"] += 5 * b
            elif k == "whinny": s["hd"] = s["hd"] * (1 - arc) - 27 * arc + 2.5 * math.sin(40 * u) * arc; s["mouth"] = arc; s["ear"] = .7 * arc; s["spout"] = arc; s["mv"] += 1.2 * b
            elif k == "jump": s["y"] += 19 * arc; s["hd"] += 13 * math.sin(2 * math.pi * u) - 4 * arc; s["ear"] = arc; s["mv"] += 2 * math.sin(2 * math.pi * u)
            else:
                s["horn"] = min(1, u / .16, (1 - u) / .14); s["y"] += 9 * arc; s["hd"] *= 1 - arc; s["hd"] -= 7 * arc; s["ear"] = .6 * arc; s["mv"] += 1.2 * b
                s["flip"] = ss(u / .3) if u < .5 else 1 + ss((u - .7) / .3)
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
L1, L2 = os.environ.get("L1", "WHICH HORSE" if HO else "WHICH WHALE"), os.environ.get("L2", "IS A UNICORN?" if HO else "SWIMS UPSIDE DOWN?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .50, .68) if HO else (1.0, .82, .25)
INK = (.20, .06, .13) if HO else (.03, .08, .20)
WH, WH_D = (1, .985, .96), (.90, .84, .84)
MN, MN_L = (.46, .22, .13), (.64, .34, .19)
FLOOR, RAIL = (.80, .13, .36), (.58, .06, .24)
BOARD = skia.Rect(X0 - 4, YTOP - 12, X1 + 10, YBOT)
RB = [(1, .27, .30), (1, .60, .12), (1, .88, .20), (.25, .82, .40), (.20, .62, 1), (.62, .36, .95)]

def path(*ops):
    p = skia.Path()
    for o in ops:
        n = len(o)
        if o == "z": p.close()
        elif n == 3: p.moveTo(o[1], o[2])
        elif n == 2: p.lineTo(*o)
        elif n == 4: p.quadTo(*o)
        else: p.cubicTo(*o)
    return p
NECK = path(("m", -34, 40), (-34, 0, -36, -44, -16, -74), (6, -92, 16, -62), (12, -40, 22, -18, 26, 40), "z")
# head: origin = poll/jaw joint, muzzle points right-down
HEADP = path(("m", -17, -10), (-15, -25, 4, -25), (18, -23, 28, -10), (44, 6), (55, 18, 44, 28), (34, 34, 24, 26), (14, 18, 2, 18), (-18, 16, -17, -10), "z")
JAW = path(("m", 6, 12), (22, 20, 36, 27), (36, 38, 24, 36), (8, 32, 0, 16), "z")
def tuft(k, sw):                                       # k-th lock of mane along the back of the neck
    x, y = [(-8, -84), (-22, -72), (-30, -55), (-34, -37), (-36, -18), (-36, 2)][k]
    d = sw * (3 + k * .4)
    return path(("m", x + 9, y - 9), (x - 9, y - 12, x - 21 - d, y + 6), (x - 12 - d * .5, y + 9, x - 15 - d, y + 21), (x + 4, y + 20, x + 13, y + 12), "z")
def wpose(g, t):
    w = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(x=6 * math.sin(w), y=4 * math.sin(2 * w + 1), rot=7 * math.sin(2 * w), tail=math.sin(2 * math.pi * 3 * g["k"] / 2 * t / LOOP + g["ph"]), flip=0., spout=0., mouth=0., sc=1.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2)); k = e["k"]
            if k == "toss": s["rot"] = s["rot"] * (1 - arc) - 54 * arc; s["y"] += 2 * arc; s["sc"] = 1 - .13 * arc; s["spout"] = arc          # breach
            elif k == "whinny": s["rot"] = s["rot"] * (1 - arc) + 44 * arc; s["y"] += 2 * arc; s["sc"] = 1 - .14 * arc                          # dive
            elif k == "jump": s["rot"] = s["rot"] * (1 - arc) - 36 * math.cos(math.pi * u) * arc; s["y"] += 13 * arc; s["sc"] = 1 - .06 * arc; s["mouth"] = arc   # leap
            else: s["rot"] *= 1 - arc; s["y"] += 3 * arc; s["flip"] = ss(u / .15) if u < .5 else 1 + ss((u - .85) / .15)
    return s
def horse(c, s):                                       # origin = rail line under the horse
    c.translate(s["x"], -s["y"]); c.rotate(s["rot"]); hn = s["horn"]
    T_ = [tuft(k, s["mv"]) for k in range(6)]
    for p in T_: c.drawPath(p, S_(INK, 1, 7))
    c.drawPath(NECK, S_(INK, 1, 7))
    for k in range(5, -1, -1):
        a, b_ = MN, MN_L
        if hn > .3: a = b_ = RB[k]
        c.drawPath(T_[k], P_(a if k % 2 else b_))
    c.drawPath(NECK, lin(-34, 0, 26, 0, [WH_D, WH, WH], [0, .35, 1]))
    c.save(); c.translate(-2, -68); c.rotate(s["hd"])
    def ear(dx, col, ro):
        c.save(); c.translate(dx, -20); c.rotate(ro); e = path(("m", -7, 4), (-9, -14, 1, -24), (10, -12, 7, 4), "z")
        c.drawPath(e, S_(INK, 1, 6)); c.drawPath(e, P_(col)); 
        if col is WH: c.drawPath(path(("m", -3, 2), (-4, -9, 1, -16), (5, -8, 3, 2), "z"), P_((1, .62, .70)))
        c.restore()
    er = -26 + 30 * s["ear"]
    ear(8, WH_D, er + 14)
    if s["mouth"] > .08:
        c.save(); c.translate(6, 14); c.rotate(24 * s["mouth"]); c.translate(-6, -14)
        c.drawPath(JAW, S_(INK, 1, 6)); c.drawPath(JAW, P_(WH_D)); c.restore()
        m = path(("m", 12, 18), (44, 26), (32, 24 + 13 * s["mouth"]), "z"); c.drawPath(m, P_((.75, .12, .20)))
    if hn > .02:
        c.save(); c.translate(17, -19); c.rotate(28); c.scale(.6 + .4 * hn, hn)
        h = path(("m", -8, 5), (0, -46), (8, 5), "z"); c.drawPath(h, S_(INK, 1, 7)); c.drawPath(h, lin(-8, 0, 8, 0, [(1, .93, .45), (1, .74, .10)]))
        for q in (-4, -15, -26): c.drawLine(-6 + abs(q) * .13, q, 6 - abs(q) * .13, q - 5, S_((.80, .45, .04), 1, 2.6))
        c.restore()
    c.drawPath(HEADP, S_(INK, 1, 7)); c.drawPath(HEADP, lin(0, -25, 10, 32, [WH, WH, WH_D], [0, .6, 1]))
    if s["mouth"] > .3:
        for q in range(3): c.drawRRect(rr(29 + q * 5.2, 25 - q * .3, 33.6 + q * 5.2, 32 - q * .3, 1.5), P_((1, 1, 1)))
    c.save(); c.clipPath(HEADP, doAntiAlias=True); c.drawCircle(47, 25, 17, P_((1, .70, .74))); c.restore()
    c.drawOval(skia.Rect(42, 13, 47, 19), P_(INK))
    if s["mouth"] <= .08: c.drawPath(path(("m", 29, 25), (35, 27, 40, 24)), S_(INK, 1, 3))
    if s["blink"]: c.drawLine(8, -5, 19, -3, S_(INK, 1, 3.5))
    else: c.drawOval(skia.Rect(8, -12, 19, 3), P_(INK)); c.drawCircle(15, -8, 2.3, P_((1, 1, 1)))
    ear(-5, WH, er)
    f = path(("m", -9, -26), (6, -34 - 2 * s["mv"], 17, -20), (14, -12, 8, -10 + 2 * s["mv"]), (4, -17, -9, -16), "z")
    c.drawPath(f, S_(INK, 1, 4)); c.drawPath(f, P_(RB[0] if hn > .3 else MN_L))
    c.restore()

BL, BL_L, BL_D = (.12, .36, .86), (.30, .58, 1.0), (.07, .22, .62)
WB = path(("m", 56, -22), (60, -62, 14, -72, -6, -62), (-26, -52, -32, -36, -46, -38), (-52, -30, -48, -4, -14, -2), (30, 2, 54, 2, 56, -22), "z")
WT = path(("m", -40, -30), (-54, -40, -50, -56), (-68, -52, -72, -70), (-56, -74, -46, -62), (-40, -76, -24, -72), (-26, -58, -40, -54), (-40, -46, -30, -40), "z")
def whale(c, s):                                       # origin = under the middle of the whale
    c.translate(s["x"] - 1, -s["y"] - 40); c.rotate(s["rot"]); c.scale(s["sc"], s["sc"])
    if s["flip"]:
        k = math.cos(math.pi * s["flip"]); c.scale(1, math.copysign(max(.45, abs(k) ** .6), k))
    c.translate(5, 36)
    h = 28 * s["spout"]
    if h > 3:
        for wd, col in ((13, INK), (7, (.86, .97, 1))):
            for sd in (-1, 1): c.drawPath(path(("m", 16, -60), (16, -66 - h, 16 + sd * 13, -64 - h * .55)), S_(col, 1, wd))
    c.save(); c.translate(-40, -34); c.rotate(17 * s["tail"]); c.translate(40, 34); c.drawPath(WT, S_(INK, 1, 7)); c.drawPath(WT, P_(BL)); c.restore()
    c.drawPath(WB, S_(INK, 1, 7)); c.drawPath(WB, lin(0, -70, 0, 0, [BL_L, BL, BL_D], [0, .5, 1]))
    c.save(); c.clipPath(WB, doAntiAlias=True); c.drawOval(skia.Rect(-34, -22, 74, 26), P_((.94, .97, 1)))
    for q in range(4): c.drawLine(4 + q * 12, -12, 0 + q * 12, 0, S_((.62, .74, .92), 1, 3))
    c.drawOval(skia.Rect(-14, -66, 12, -57), P_((1, 1, 1), .35))
    c.restore()
    c.drawCircle(34, -36, 8.4, P_(INK)); c.drawCircle(34, -36, 7, P_((1, 1, 1))); c.drawCircle(35.8, -36, 4.4, P_(INK)); c.drawCircle(37, -38, 1.5, P_((1, 1, 1)))
    c.drawPath(path(("m", 54, -24), (42, -13, 31, -21)), S_(INK, 1, 3.4))
    c.save(); c.translate(-3, -22); c.rotate(26 * s["tail"]); f = path(("m", 8, 2), (0, 25, -15, 25), (-17, 8, -8, -2), "z"); c.drawPath(f, S_(INK, 1, 5)); c.drawPath(f, P_(BL_D)); c.restore()
def current(c, t):                                     # soft wave lines drifting left: everyone swims against them
    per = (BOARD.right() - BOARD.left()) / 6
    for r in range(NR):
        for k, (yy, sp) in enumerate(((.12, 6), (.62, 8))):
            off = -(sp * per * t / LOOP + (r * 37 + k * 71)) % per; y = YTOP + (r + yy) * RH
            for i in range(-1, 7):
                x = BOARD.left() + off + i * per
                c.drawPath(path(("m", x, y), (x + 14, y - 9, x + 28, y), (x + 42, y + 9, x + 56, y)), S_((1, .95, .66), .95, 6))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 508, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 16, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(FLOOR if HO else (1, .80, .22)))
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        for ln, y0, col in ((L1, 262, CREAM), (L2, 360, ACC)):
            fq = FQ
            while sum(font(TF_BOLD, fq).measureText(ch) for ch in ln) + len(ln) > 884: fq -= 1
            text(c, ln, W / 2, y0 if HO else y0 - 4, font(TF_BOLD, fq), col, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        ps = [(pose if HO else wpose)(g, t) for g in G]
        c.save(); c.clipRRect(rr(BOARD.left(), 0 if HO else BOARD.top(), BOARD.right(), BOARD.bottom(), 22), skia.ClipOp.kIntersect, True)
        if not HO: current(c, t)
        for r in range(NR):                                # back row first, each row behind its own rail
            y = YTOP + (r + 1) * RH
            if HO: c.save(); c.clipRect(skia.Rect(0, 0, W, y - 6))
            for g, s in zip(G, ps):
                if g["r"] != r: continue
                c.save(); c.translate(g["cx"] - 5, g["gy"] - (0 if HO else 8)); c.scale(KS, KS); (horse if HO else whale)(c, s); c.restore()
            if HO: c.restore(); c.drawRect(skia.Rect(BOARD.left(), y - 13, BOARD.right(), y), P_(RAIL)); c.drawRect(skia.Rect(BOARD.left(), y - 13, BOARD.right(), y - 10), P_((.92, .32, .52)))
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
_cr = np.random.default_rng(9)
def clack(f0):                                          # soft mud squelch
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
            f = f0 * (.92 if e["k"] == "odd" else 1)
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
    print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_whales.mp4"))
