"""SPOT IT v3 (15:00, 2026-12-11): WHICH DIGGER / DUMPS ON ITSELF?
64 identical orange EXCAVATORS (side view) on two building-site blocks (A-D face right, E-H face left, a haul road
between them; 8 columns x 8 terraces).  Every digger digs a bucket of earth from the trench in front of it, lifts it,
slews round (the whole upper body swings to the back) and dumps it on its spoil heap behind, then swings back - 3 or 4
cycles per 12 s loop, random phase, speed jitter and a wobble inside every cycle, so arms are swinging everywhere.
Decoys: in some cycles a digger lifts the full bucket HIGH over its own cab and holds it there before swinging round
(legal: nothing falls) - several do this right when the odd one breaks the rule, plus random ones all loop long.
ONE (ODD) twice per loop lifts the bucket over its cab and TIPS it: the earth lands on its own cab roof (~0.5 s).
Rule type: LANDS WRONG / WRONG SPOT (dumps on itself).  Accent: ORANGE.  Family: excavators (new).
Arrangement: TWO SITE BLOCKS facing a central haul road, each row an earth terrace.
Sound: soft gravel scrape per dig, a low clunk when the slew stops, a gravel 'shff' per dump; the odd one's roof dump
has a faint tinny tick on top.  Reproduce: python3 spot_diggers.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/diggers"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 132.0, 958.0
GAP = 34.0
CWD = (X1 - X0 - GAP) / NC
YTOP, YBOT = 520.0, 1500.0
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "5"))
PRAND = float(os.environ.get("PRAND", "0.14"))
EV = [float(x) for x in os.environ.get("EV", "3.4,9.4").split(",")]
SEED = int(os.environ.get("SEED", "1511"))
DS = float(os.environ.get("DS", "1.08"))
rng = np.random.default_rng(SEED)

def colx(i): return X0 + (i + .5) * CWD + (GAP if i >= 4 else 0)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=colx(i), gy=YTOP + (r + .5) * RH + 40, face=1 if i < 4 else -1))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- kinematics ----------------
PIV = (8.0, -27.0); L1, L2 = 38.0, 33.0
# pose = (slew deg (0 front, 180 back), boom deg, stick deg, bucket curl deg)
DIG = (0, 0, -80, -40); SCOOP = (0, 6, -70, 40); CARF = (0, 48, -20, 60); CARB = (180, 48, -20, 60)
DUMPB = (180, 36, -72, -60); TALL = (0, 60, 178, 70); TIP = (0, 60, 178, -100)
NORMAL = [(0, DIG), (.12, SCOOP), (.26, CARF), (.40, CARB), (.52, DUMPB), (.60, DUMPB), (.68, CARB), (.82, CARF), (1, DIG)]
# special cycles: the TALL pose happens at u ~ .30-.40 (odd one: tips at .33)
DECOY = [(0, DIG), (.10, SCOOP), (.20, CARF), (.29, TALL), (.41, TALL), (.49, CARF), (.58, CARB), (.66, DUMPB),
         (.72, DUMPB), (.78, CARB), (.89, CARF), (1, DIG)]
ODDC = [(0, DIG), (.10, SCOOP), (.20, CARF), (.29, TALL), (.335, TIP), (.39, TIP), (.45, TALL), (.51, CARF),
        (.60, CARB), (.68, DUMPB), (.72, DUMPB), (.78, CARB), (.89, CARF), (1, DIG)]
U_TALL = .33     # where the special moment sits in a cycle

def interp(kf, u):
    for k in range(len(kf) - 1):
        a, pa = kf[k]; b, pb = kf[k + 1]
        if a <= u <= b:
            w = ss((u - a) / (b - a)) if b > a else 1
            return tuple(pa[j] + (pb[j] - pa[j]) * w for j in range(4))
    return kf[-1][1]

def loaded(kind, u):
    if kind == "n": return .10 < u < .56
    if kind == "d": return .08 < u < .69
    return .08 < u < .34
DUMP_U = {"n": .555, "d": .685, "o": .335}

for g in G:
    n = 4 if g["odd"] else int(rng.choice([3, 4, 4]))
    g["n"] = n
    T = LOOP / n
    if g["odd"]:
        g["phi"] = (U_TALL - EV[0] / T) % 1.0
        g["wob"] = 0.0
    else:
        g["phi"] = rng.uniform(0, 1); g["wob"] = rng.uniform(.025, .05)
    g["wm"] = int(rng.choice([1, 2, 3])); g["wp"] = rng.uniform(0, 6.28)
    g["kinds"] = ["n"] * n
    g["dsign"] = 1 if rng.random() < .5 else -1

def cyc(g, t):
    v = g["n"] * t / LOOP + g["phi"] + g["wob"] * math.sin(2 * math.pi * g["wm"] * t / LOOP + g["wp"])
    k = int(math.floor(v)); u = v - k
    return k % g["n"], u

def cycle_time(g, k, u):
    """time (mod LOOP) when cycle k is at phase u (ignores the small wobble: solve numerically)"""
    T = LOOP / g["n"]
    t = ((k + u - g["phi"]) * T) % LOOP
    for _ in range(6):
        kk, uu = cyc(g, t)
        d = (kk + uu) - (k + u)
        d = (d + g["n"] / 2) % g["n"] - g["n"] / 2
        t = (t - d * T) % LOOP
    return t

# odd one: its cycles that hit EV become odd cycles
for e in EV:
    k, u = cyc(ODDG, e % LOOP)
    ODDG["kinds"][k] = "o"
def cdist(a, b): d = abs(a - b) % LOOP; return min(d, LOOP - d)
# decoys near the odd one, timed to the EV moments
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
DEC = []
ci = 0
for e in EV:
    for _ in range(NDEC):
        g = cand[ci]; ci += 1
        T = LOOP / g["n"]
        te = (e + rng.uniform(-.35, .35)) % LOOP
        k, u = cyc(g, te)
        # shift the phase so that a cycle's special moment lands at te
        g["phi"] = (g["phi"] + (U_TALL - u)) % 1.0
        k, u = cyc(g, te)
        g["kinds"][k] = "d"; DEC.append((g["lab"], round(te, 2)))
# random legal decoys all over
for g in G:
    if g["odd"]: continue
    for k in range(g["n"]):
        if g["kinds"][k] == "n" and rng.random() < PRAND: g["kinds"][k] = "d"

def pose(g, t):
    k, u = cyc(g, t % LOOP)
    kind = g["kinds"][k]
    kf = NORMAL if kind == "n" else DECOY if kind == "d" else ODDC
    return interp(kf, u), kind, u, k

def fk(p):
    sl, b, s, cu = p
    br, sr = math.radians(b), math.radians(s)
    E = (PIV[0] + L1 * math.cos(br), PIV[1] - L1 * math.sin(br))
    Tp = (E[0] + L2 * math.cos(sr), E[1] - L2 * math.sin(sr))
    return E, Tp

# dump events: (time, digger, kind, cycle) -> clods
for g in G:
    evs = []
    for k in range(g["n"]):
        kind = g["kinds"][k]
        evs.append((cycle_time(g, k, DUMP_U[kind]), kind))
        if kind == "o":
            pass
    g["dumps"] = evs
    g["digs"] = [cycle_time(g, k, .06) for k in range(g["n"])]
    g["stops"] = [cycle_time(g, k, .41 if g["kinds"][k] == "n" else .59 if g["kinds"][k] == "d" else .61) for k in range(g["n"])]

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1T, L2T = os.environ.get("L1", "WHICH DIGGER"), os.environ.get("L2", "DUMPS ON ITSELF?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .55, .16)
O_HI, O_MID, O_LO = (1.0, .74, .38), (.98, .50, .12), (.62, .26, .04)
STEEL_HI, STEEL, STEEL_LO = (.55, .53, .50), (.25, .24, .23), (.10, .10, .10)
EARTH_HI, EARTH, EARTH_LO = (.62, .44, .28), (.40, .27, .16), (.18, .12, .07)
GLASS = (.20, .32, .38)

def draw_tracks(c):
    c.drawRRect(rr(-31, -13, 31, 0, 6.5), lin(0, -13, 0, 0, [STEEL_HI, STEEL, STEEL_LO], [0, .4, 1]))
    for x in (-23, -8, 8, 23):
        c.drawCircle(x, -6.5, 4.0, P_((.62, .52, .34)))
        c.drawCircle(x, -6.5, 1.6, P_(STEEL_LO))
    c.drawRRect(rr(-31, -13, 31, 0, 6.5), S_((.05, .05, .05), .8, 1.4))

def draw_upper(c, p, load):
    sl, b, s, cu = p
    sx = math.cos(math.radians(sl))
    sx = math.copysign(max(abs(sx), .24), sx)    # never a paper-thin sliver mid-slew
    c.save(); c.scale(sx, 1)
    # turntable
    c.drawRect(skia.Rect(-12, -17, 12, -13), P_(STEEL))
    # counterweight + house
    c.drawRRect(rr(-33, -31, -20, -16, 4), lin(0, -31, 0, -16, [STEEL_HI, STEEL], None))
    c.drawRRect(rr(-26, -32, 18, -16, 4), lin(0, -32, 0, -16, [O_HI, O_MID, O_LO], [0, .45, 1]))
    c.drawLine(-22, -24, 12, -24, S_(O_LO, .7, 1.2))
    # cab
    cab = skia.Path(); cab.moveTo(-6, -32); cab.lineTo(-6, -53); cab.lineTo(10, -53); cab.lineTo(16, -40)
    cab.lineTo(16, -32); cab.close()
    c.drawPath(cab, lin(0, -53, 0, -32, [O_HI, O_MID], None))
    win = skia.Path(); win.moveTo(-2, -35); win.lineTo(-2, -50); win.lineTo(8, -50); win.lineTo(13, -40); win.lineTo(13, -35); win.close()
    c.drawPath(win, lin(-2, -50, 13, -35, [(.55, .70, .74), GLASS], None))
    c.drawLine(1, -48, 6, -38, S_((1, 1, 1), .35, 1.4))
    c.drawRect(skia.Rect(-7, -55, 11, -52.5), P_(STEEL))           # roof
    # arm
    E, Tp = fk(p)
    c.drawLine(PIV[0], PIV[1], E[0], E[1], S_(O_LO, 1, 8.5))
    c.drawLine(PIV[0], PIV[1], E[0], E[1], S_(O_MID, 1, 6.5))
    c.drawLine(PIV[0], PIV[1] - 1.5, E[0], E[1] - 1.5, S_(O_HI, .55, 2))
    c.drawLine(E[0], E[1], Tp[0], Tp[1], S_(O_LO, 1, 6.5))
    c.drawLine(E[0], E[1], Tp[0], Tp[1], S_(O_MID, 1, 4.6))
    # hydraulic ram on the boom
    c.drawLine(PIV[0] - 4, PIV[1] + 6, (PIV[0] + E[0]) / 2, (PIV[1] + E[1]) / 2, S_((.85, .83, .78), .9, 2.2))
    c.drawCircle(PIV[0], PIV[1], 3, P_(STEEL)); c.drawCircle(E[0], E[1], 3, P_(STEEL))
    # bucket
    sr = math.radians(s)
    ang = -s + cu   # degrees in screen space
    c.save(); c.translate(Tp[0], Tp[1]); c.rotate(-(s) + 90 + cu)
    bk = skia.Path(); bk.moveTo(-7, 0); bk.cubicTo(-9, 10, -2, 17, 9, 15); bk.lineTo(9, 11); bk.lineTo(5, 9)
    bk.cubicTo(1, 6, 3, 2, 6, 0); bk.close()
    if load > 0:
        c.drawCircle(1, 5.5, 7.5 * load, lin(0, -2, 0, 12, [EARTH_HI, EARTH], None))
    c.drawPath(bk, lin(-8, 0, 9, 16, [STEEL_HI, STEEL, STEEL_LO], [0, .5, 1]))
    for ty in (12.5, 15.0):
        c.drawLine(9, ty, 12, ty + .6, S_((.75, .72, .66), .9, 1.6))
    c.restore()
    c.restore()

def draw_digger(c, g, t):
    p, kind, u, k = pose(g, t)
    load = 1.0 if loaded(kind, u) else 0.0
    draw_tracks(c)
    draw_upper(c, p, load)
    return p

def bucket_world(g, p):
    E, Tp = fk(p)
    sx = math.cos(math.radians(p[0])); sx = math.copysign(max(abs(sx), .24), sx) * g["face"] * DS
    return g["cx"] + Tp[0] * sx, g["gy"] + Tp[1] * DS

HEAPX = -40.0   # local x of the spoil heap centre
TRX = 44.0      # local x of the trench

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], colx(i), 500, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 14, YTOP + (r + .5) * RH + 22, F_AX, ACC, .95, align="right")
        # haul road
        xr0, xr1 = X0 + 4 * CWD + 3, X0 + 4 * CWD + GAP - 3
        c.drawRect(skia.Rect(xr0, YTOP + 10, xr1, YBOT + 4), P_((.20, .15, .10), .55))
        for y in np.arange(YTOP + 22, YBOT, 30):
            c.drawLine((xr0 + xr1) / 2, y, (xr0 + xr1) / 2, y + 12, S_(CREAM, .25, 2))
        for r in range(NR):
            gy = YTOP + (r + .5) * RH + 40
            for blk in (0, 1):
                xa = X0 + (blk * (4 * CWD + GAP)) - 6
                xb = xa + 4 * CWD + 12
                c.drawRect(skia.Rect(xa, gy, xb, gy + 16), lin(0, gy, 0, gy + 16, [EARTH, EARTH_LO], None))
                c.drawLine(xa, gy, xb, gy, S_(EARTH_HI, .75, 2))
            for g in [g for g in G if g["r"] == r]:
                f = g["face"]
                # trench in front
                tx = g["cx"] + f * TRX * DS
                tr = skia.Path(); tr.moveTo(tx - 12, gy); tr.cubicTo(tx - 9, gy + 11, tx + 9, gy + 11, tx + 12, gy); tr.close()
                c.drawPath(tr, P_((.07, .05, .03), .95))
                # spoil heap behind
                hx = g["cx"] + f * HEAPX * DS
                hp = skia.Path(); hp.moveTo(hx - 17, gy + 1); hp.cubicTo(hx - 10, gy - 15, hx + 10, gy - 15, hx + 17, gy + 1); hp.close()
                c.drawPath(hp, lin(0, gy - 13, 0, gy, [EARTH_HI, EARTH], None))
                for kk in range(5):
                    c.drawCircle(hx - 9 + kk * 4.5, gy - 6 - 3 * math.sin(kk * 1.7) - (4 if kk == 2 else 0), 2.2, P_(EARTH_HI, .7))
    return s.makeImageSnapshot()

CL = rng.uniform(-1, 1, (9, 3))
def clods(c, g, t):
    """earth falling after each dump (the odd one's lands on its own cab roof, sits there, then slides off)"""
    for te, kind in g["dumps"]:
        d = (t - te) % LOOP
        if d > (1.0 if kind == "o" else .75): continue
        kf = {"n": NORMAL, "d": DECOY, "o": ODDC}[kind]
        p = interp(kf, DUMP_U[kind])
        bx, by = bucket_world(g, p)
        if kind == "o":
            rx = g["cx"] + g["face"] * 5 * DS       # cab roof centre
            ty = g["gy"] - 56 * DS
        else:
            rx = bx; ty = g["gy"] - 11
        for j in range(9):
            size = 3.6 + 1.6 * (CL[j, 1] + 1)
            dd = max(0, d - .025 * j)
            col = EARTH_HI if j % 3 == 0 else EARTH
            if kind != "o":
                y = by + 8 + 420 * dd * dd; x = bx + CL[j, 0] * 14 * dd * 1.6
                if y > ty:
                    tl = math.sqrt(max(0, (ty - by - 8) / 420)); da = dd - tl
                    if da > .25: continue
                    y = ty; x += CL[j, 2] * 4 * da
                al = 1.0 if d < .55 else max(0, (.75 - d) / .2)
                c.drawCircle(x, y, size, P_(col, al)); continue
            # odd: fall from the bucket onto the roof, pile there, then slide off the back
            restx = rx + (j - 4) * 3.4 * DS
            resty = ty - 3 - (4 - abs(j - 4)) * 1.6
            tl = math.sqrt(max(1e-6, (resty - by - 6) / 420))
            if dd < tl:
                w = dd / tl
                x = bx + (restx - bx) * w; y = by + 6 + 420 * dd * dd
            elif d < .58:
                x, y = restx, resty
            else:
                q = d - .58 - .02 * j
                if q < 0: x, y = restx, resty
                else:
                    side = -g["face"]
                    x = restx + side * (40 * q + 60 * q * q)
                    y = resty + 300 * q * q
                    if y > g["gy"] - 2: continue
            c.drawCircle(x, y, size, P_(col, 1.0))
        if .12 < d < .75:
            dp = (d - .12) / .63
            c.drawCircle(rx, ty - 2, 8 + 22 * dp, P_((.75, .62, .48), .16 * (1 - dp)))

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
        for g in G:
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(g["face"] * DS, DS)
            draw_digger(c, g, t)
            c.restore()
        for g in G:
            clods(c, g, t)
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
def gravel(f0, dur=.35, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for _ in range(14):
        d = int(_cr.uniform(0, .18) * SR)
        m = n - d; tt = np.arange(m) / SR
        s[d:] += np.sin(2 * np.pi * f0 * _cr.uniform(1.5, 3.5) * tt) * np.exp(-tt * 90) * _cr.uniform(.2, .5)
    s += bp(_cr.standard_normal(n), 300, 2500 * bright) * np.exp(-t * 12) * .35
    return s * np.minimum(1, t * 400) * .7
def clunk(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 22) + .3 * np.sin(2 * np.pi * f0 * 1.01 * t) * np.exp(-t * 35)
    return s * np.minimum(1, t * 900) * .6
def tick(f0):
    n = int(.12 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * 4.1 * t) * np.exp(-t * 70) * np.minimum(1, t * 2000) * .22
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (7 - g["r"]) // 2 + (g["i"] % 3), 130.81)
        for td in g["digs"]: evs.append((td, f0, "s", g["cx"]))
        for ts in g["stops"]: evs.append((ts, f0, "c", g["cx"]))
        for te, kind in g["dumps"]:
            evs.append((te + .12, f0, "o" if kind == "o" else "g", g["cx"]))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, p, kind, x) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        key = (round(p, 2), kind)
        if key not in SND:
            if kind == "s": SND[key] = gravel(p, .25, .6) * .6
            elif kind == "c": SND[key] = clunk(p)
            elif kind == "g": SND[key] = gravel(p)
            else:
                a = gravel(p); b = tick(p * 1.06); a[:len(b)] += b; SND[key] = a
        m.add(SND[key], t0, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless low site rumble bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 300) ** 2) * (fr > 40)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "diggers; odd", ODD, "EV", EV, "odd kinds", ODDG["kinds"], "odd dumps",
          [(round(a, 2), b) for a, b in ODDG["dumps"]], "decoys", DEC)
    nd = sum(k == "d" for g in G for k in g["kinds"]); print("decoy cycles total", nd)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_diggers.mp4"))
