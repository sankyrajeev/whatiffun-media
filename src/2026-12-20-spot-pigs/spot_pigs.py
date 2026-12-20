"""SPOT IT v3 (13:00, 2026-12-20): WHICH PIG / CAN FLY?
70 identical pigs, 7 columns A-G x 10 staggered rows, all in one big chocolate mud pen. Every pig trots
on the spot and keeps leaping, rearing up and kicking its heels 6-8 times per loop; white doves flutter past.
ONE (ODD) twice per loop sprouts two white WINGS and flaps up into the air (~0.6 s), then they fold away.
Rule type: BREAKS PHYSICS (flies).  Accent: BUTTER YELLOW.  Family: pigs (new).
Sound: springy bloop per hop + soft mud squelch on landing (pentatonic by row, panned), light breeze.
Reproduce: python3 spot_pigs.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/pg"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
X0, X1 = 144.0, 962.0
YTOP, YBOT = 556.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "4")))
EV0 = float(os.environ.get("EV0", "5.3"))
SEED = int(os.environ.get("SEED", "2013"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".93"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD + (6 if r % 2 else -6), gy=YTOP + (r + 1) * RH - 12))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(17, 22)),
                   k=str(rng.choice(["jump", "rear", "kick"], p=[.5, .25, .25]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=22., k=kind if kind != "mix" else str(rng.choice(["jump", "jump", "rear"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "fly")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
DOVES = []                                             # (cell, start, dir, dur): white doves flutter past, behind the pig
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([22, 24, 26, 28])); g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([4, 5, 6]))
    g["dir"] = 1 if rng.random() < .5 else -1
def dv(g, t):
    for _ in range(60):                                # never two doves close to each other at the same time
        if not any(abs((d["t"] - t + 6) % 12 - 6) < 1.4 and abs(d["g"]["r"] - g["r"]) <= 1 and abs(d["g"]["i"] - g["i"]) <= 2 for d in DOVES): break
        g = far[int(rng.integers(len(far)))]
    else: return
    DOVES.append(dict(g=g, t=t % LOOP, s=int(rng.choice([-1, 1])), d=float(rng.uniform(1.0, 1.3)), h=float(rng.uniform(74, 84)), ph=float(rng.uniform(0, 6.28))))
far = [g for g in G if max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) > 1 and g["r"] > 0 and 0 < g["i"] < NC - 1]
for k in range(34): dv(far[int(rng.integers(len(far)))], k * LOOP / 34 + float(rng.uniform(-.2, .2)))
for a in EV:
    for g in rng.permutation(far)[:3]: dv(g, a - .25 + float(rng.uniform(-.15, .15)))

def pose(g, t):
    w = 2 * math.pi * g["k"] * t / LOOP + g["ph"]; w2 = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(x=4 * math.sin(w2), y=0., tilt=2.5 * math.sin(w), rear=0., kick=0., fly=0., flap=0., gait=w, bob=1.8 * abs(math.sin(w)),
             ear=9 * math.sin(w), head=5 * math.sin(w2), sq=0., splash=0., su=0.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            s["ear"] += 34 * math.sin(math.pi * u)
            if e["k"] == "jump": s["y"] = e["h"] * 1.1 * arc; s["tilt"] += -13 * math.cos(math.pi * u)
            elif e["k"] == "rear": s["rear"] = 24 * arc; s["y"] = 3 * arc
            elif e["k"] == "kick": s["kick"] = 22 * arc; s["y"] = 3 * arc
            else:
                s["y"] = 27 * arc; s["fly"] = min(1, 1.9 * math.sin(math.pi * u) ** .7); s["flap"] = math.sin(2 * math.pi * 2.5 * u + .9); s["tilt"] += -8
        elif d < e["d"] + .34: s["splash"] = (d - e["d"]) / .34; s["sq"] = math.sin(math.pi * min(1, s["splash"] * 1.4)) * .1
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
L1, L2 = os.environ.get("L1", "WHICH PIG"), os.environ.get("L2", "CAN FLY?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .86, .36)                          # butter yellow
INK = (.24, .08, .12)
PK, PK_L, PK_D = (1.0, .66, .70), (1.0, .80, .80), (.90, .46, .54)
MUD, MUD_L, MUD_D = (.43, .26, .17), (.58, .38, .26), (.30, .17, .11)
BOARD = skia.Rect(X0 - 16, 524, X1 + 16, YBOT + 4)

def wing(c, x, y, flap, k, far_=False):
    """feathered wing from the shoulder; flap -1 (down) .. 1 (up)"""
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(-52 * flap - 18)
    p = skia.Path(); p.moveTo(7, 5); p.cubicTo(6, -14, -12, -24, -44, -24); p.quadTo(-42, -15, -35, -12); p.quadTo(-36, -5, -27, -3)
    p.quadTo(-26, 4, -17, 5); p.quadTo(-8, 12, 7, 5); p.close()
    c.drawPath(p, S_(INK, 1, 5)); c.drawPath(p, P_((.84, .90, .98) if far_ else (1, 1, 1)))
    if not far_:
        for a, b in (((-34, -13), (-14, -13)), ((-26, -4), (-8, -6))): c.drawLine(*a, *b, S_((.66, .76, .90), 1, 2.4))
    c.restore()
def leg(c, x, y, a, far_=False):
    c.save(); c.translate(x, y); c.rotate(a)
    b = rr(-6, -6, 6, 16, 5); c.drawRRect(b, S_(INK, 1, 5)); c.drawRRect(b, P_(PK_D if far_ else PK))
    c.drawRRect(rr(-6, 7, 6, 16, 4), P_(MUD_D)); c.restore()
def pig(c, s, dr):                                     # origin = on the mud under the middle of the pig, faces right
    c.translate(s["x"], -s["y"] - s["bob"]); c.scale(dr, 1); c.scale(1 + s["sq"], 1 - s["sq"])
    if s["rear"]: c.translate(-20, -6); c.rotate(-s["rear"]); c.translate(20, 6)
    if s["kick"]: c.translate(20, -6); c.rotate(s["kick"]); c.translate(-20, 6)
    c.translate(0, -30); c.rotate(s["tilt"]); c.translate(0, 30)
    g_ = 24 * math.sin(s["gait"]); air = min(1, s["y"] / 16)
    a1, a2 = g_ * (1 - air) - 38 * air, -g_ * (1 - air) + 38 * air
    if s["fly"]: wing(c, 0, -48, s["flap"], s["fly"], True)
    leg(c, 17, -17, a2 * .9, True); leg(c, -21, -17, a1 * .9, True)
    tl = skia.Path(); tl.moveTo(-32, -34); tl.cubicTo(-46, -30, -48, -46, -39, -45); tl.cubicTo(-32, -43, -40, -33, -49, -40)
    c.drawPath(tl, S_(INK, 1, 7)); c.drawPath(tl, S_(PK_D, 1, 3.2))
    b = skia.Rect(-36, -57, 30, -11)
    c.drawOval(b, S_(INK, 1, 6)); c.drawOval(b, lin(0, -57, 0, -11, [PK_L, PK, PK_D], [0, .5, 1]))
    c.save(); p = skia.Path(); p.addOval(b); c.clipPath(p, skia.ClipOp.kIntersect, True)
    for mx, my, mr in ((-24, -8, 11), (-8, -6, 10), (8, -9, 11), (24, -8, 8)): c.drawCircle(mx, my, mr, P_(MUD))
    c.drawOval(skia.Rect(-20, -54, 4, -46), P_((1, .93, .92), .75)); c.restore()
    leg(c, 11, -15, a1); leg(c, -15, -15, a2)
    c.save(); c.translate(27, -40); c.rotate(s["head"])
    hd = skia.Rect(-18, -20, 20, 17); c.drawOval(hd, S_(INK, 1, 6)); c.drawOval(hd, lin(0, -20, 0, 17, [PK_L, PK]))
    e2 = skia.Path(); e2.moveTo(5, -15); e2.lineTo(13, -27); e2.lineTo(16, -11); e2.close(); c.drawPath(e2, S_(INK, 1, 5)); c.drawPath(e2, P_(PK_D))
    c.save(); c.translate(-5, -15); c.rotate(-s["ear"] * .8)
    e1 = skia.Path(); e1.moveTo(-8, 2); e1.quadTo(-12, -14, 0, -17); e1.quadTo(9, -8, 8, 3); e1.close()
    c.drawPath(e1, S_(INK, 1, 5)); c.drawPath(e1, P_(PK_D)); c.restore()
    c.drawOval(skia.Rect(-6, 3, 5, 10), P_((1, .44, .52), .7))
    c.drawCircle(6, -5, 4.2, P_(INK)); c.drawCircle(7.2, -6.4, 1.5, P_((1, 1, 1)))
    sn = skia.Rect(12, -7, 27, 11); c.drawOval(sn, S_(INK, 1, 4.6)); c.drawOval(sn, P_((1, .52, .60)))
    c.drawOval(skia.Rect(16, -2, 18.8, 5), P_(INK)); c.drawOval(skia.Rect(21.2, -2, 24, 5), P_(INK))
    c.restore()
    if s["fly"]: wing(c, -6, -46, s["flap"], s["fly"] * 1.12)
def under(c, s):                                       # wet puddle shadow + mud splash crown
    k = 1 - min(.4, s["y"] / 60)
    c.drawOval(skia.Rect(s["x"] - 40 * k, -7, s["x"] + 40 * k, 8), P_((.13, .06, .04), .55))
def splash(c, s):
    u = s["splash"]
    if not 0 < u < 1: return
    for a in range(8):                                 # a crown of mud thrown out to both sides, behind the pig
        sd = 1 if a % 2 else -1; m_ = a // 2
        x = sd * (26 + m_ * 5 + (12 + 7 * m_) * u); y = -4 - (40 - 8 * m_) * math.sin(math.pi * min(1, u * .9 + .08))
        c.drawCircle(x, y, (9 - 1.5 * m_) * (1 - u * .6), S_(MUD_D, 1, 3.4))
        c.drawCircle(x, y, (9 - 1.5 * m_) * (1 - u * .6), P_((.70, .47, .32)))
def dove(c, d, t):
    u = ((t - d["t"]) % LOOP) / d["d"]
    if u >= 1: return
    g = d["g"]; x = d["s"] * (u * 2 - 1) * 74; y = -d["h"] - 12 * math.sin(math.pi * u)
    k = min(1, 5 * u, 5 * (1 - u)); f = math.sin(2 * math.pi * 4.5 * u + d["ph"])
    c.save(); c.translate(g["cx"] + x, g["gy"] + y); c.scale(d["s"] * k * 1.2, k * 1.2)
    wing(c, 2, -2, f, .62, True)
    b = skia.Path(); b.moveTo(-26, -4); b.lineTo(-24, 5); b.quadTo(0, 13, 13, 1); b.quadTo(18, -8, 10, -9); b.quadTo(0, -4, -10, -2); b.close()
    c.drawPath(b, S_(INK, 1, 5)); c.drawPath(b, P_((1, 1, 1))); bk = skia.Path(); bk.moveTo(14, -6); bk.lineTo(22, -3); bk.lineTo(14, -1); bk.close()
    c.drawPath(bk, P_((1, .62, .16))); c.drawCircle(10, -5, 1.6, P_(INK)); wing(c, 0, -1, f, .72); c.restore()

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 14, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [(.56, .36, .24), (.46, .28, .18), (.40, .235, .15)]))
        for k in range(260):                           # wet swirls across the whole pen
            x, y = float(q.uniform(R_.left(), R_.right())), float(q.uniform(R_.top(), R_.bottom())); w_ = float(q.uniform(14, 60))
            c.drawArc(skia.Rect(x - w_, y - w_ * .2, x + w_, y + w_ * .2), float(q.choice([0, 180])), 150, False, S_(MUD_L if k % 2 else MUD_D, .38, float(q.uniform(2, 4.5))))
        for g in G:                                    # one glossy puddle per pig
            x, y = g["cx"], g["gy"] + 1
            c.drawOval(skia.Rect(x - 55, y - 14, x + 55, y + 13), P_(MUD_D, .9)); c.drawOval(skia.Rect(x - 50, y - 11, x + 50, y + 11), lin(0, y - 11, 0, y + 11, [(.36, .21, .14), (.52, .33, .23)]))
            c.drawArc(skia.Rect(x - 45, y - 8, x + 45, y + 9), 20, 60, False, S_((1, .86, .70), .55, 3))
        for r in range(NR + 1):                        # grass tufts + daisies between the puddles
            for i in range(NC):
                x = X0 + i * CWD + float(q.uniform(-9, 9)) + (6 if r % 2 else -6); y = YTOP + (r + .62) * RH - 30 + float(q.uniform(-8, 8))
                for a in (-30, -14, 2, 18, 32):
                    L = 17 - abs(a) * .18; c.drawLine(x, y, x + L * math.sin(math.radians(a)), y - L * math.cos(math.radians(a)), S_((.36, .60, .24) if a % 4 else (.52, .76, .30), 1, 4.2))
                if q.random() < .45:
                    fx, fy = x + 9, y - 14
                    for a in range(5): c.drawCircle(fx + 4.2 * math.cos(a * 1.257), fy + 4.2 * math.sin(a * 1.257), 2.9, P_((1, .97, .92)))
                    c.drawCircle(fx, fy, 2.7, P_(ACC))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_((.80, .56, .32), 1, 7)); c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_((1, .80, .52), .7, 2))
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
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        ps = [pose(g, t) for g in G]
        for r in range(NR):                                # back row first
            row = [(g, s) for g, s in zip(G, ps) if g["r"] == r]
            for g, s in row: c.save(); c.translate(g["cx"], g["gy"]); under(c, s); splash(c, s); c.restore()
            for d in DOVES:
                if d["g"]["r"] == r: dove(c, d, t)
            for g, s in sorted(row, key=lambda q: q[1]["fly"]):
                c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); c.save(); pig(c, s, g["dir"]); c.restore(); c.restore()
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
            f = f0 * (.92 if e["k"] == "fly" else 1)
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
    print(len(G), "pigs; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_pigs.mp4"))
