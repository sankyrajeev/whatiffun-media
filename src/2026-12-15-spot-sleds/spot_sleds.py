"""SPOT IT v3 (18:00, 2026-12-15): WHICH SLED / LANDS UPSIDE DOWN?
60 identical cartoon kids on wooden sleds, each on its own snowy hillside with a little snow kicker
(6 columns A-F x 10 rows; the slope runs down to the right on odd rows and to the left on even rows).
Every sled slides in, hits the kicker, flies, lands on its runners in a puff of snow and slides off;
4-6 runs per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: FLIP (a full backflip, lands on its runners), BIG (big air),
WOB (wobbles in the air, lands upright).
ONE (ODD) twice per loop does only HALF a flip and lands UPSIDE DOWN (kid under the sled) and skids
~0.5 s on its head, then rolls back over and slides off.
Rule type: LANDS WRONG.  Accent: SKY BLUE.  Family: sleds / sledging kids (new, a CHARACTER + VEHICLE).
Arrangement: SNOWY HILLSIDE ROWS (alternating slope direction by row).
Sound: soft snow hiss as each sled sets off + a soft 'pomf' on landing (pentatonic by row, panned by x);
the odd one's pomf is a touch higher.
Reproduce: python3 spot_sleds.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/sl"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "5.2"))
SEED = int(os.environ.get("SEED", "1218"))
NDEC = int(os.environ.get("NDEC", "6"))
RAND_SPECIAL = float(os.environ.get("RS", "0.5"))
FS = float(os.environ.get("FS", "1.15"))
rng = np.random.default_rng(SEED)

# cell-local slope (direction +1 = downhill to the right): ground y = SL*x + GY0
SL = .18
GY0 = 34.0
XLIP, XLAND = -16.0, 16.0
XIN, XOUT = -CWD / 2 + 14, CWD / 2 - 10
def ground(x):
    y = SL * x + GY0
    if -40 < x <= XLIP:                          # the kicker: rises above the slope
        y -= 10 * ((x + 40) / (XLIP + 40)) ** 1.6
    return y

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, d=1 if r % 2 == 0 else -1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# a cycle = W (hidden) + S (slide to the kicker) + F|B|P|V|Q (flight) + L (land) + O (slide off)
#           ODD: Q (half flip) + X (upside-down skid) + Y (roll back) + O
FIXED = ("F", "B", "P", "V", "Q", "X", "Y", "L", "O")
FIXD = dict(F=.52, B=.66, P=.70, V=.60, Q=.62, X=.50, Y=.28, L=.16, O=.50)

def compile_seq(seq):
    tf = sum(d for d, k in seq if k in FIXED)
    tv = sum(d for d, k in seq if k not in FIXED)
    sc = (LOOP - tf) / tv
    segs = []; t = 0.0
    for d, k in seq:
        d2 = d if k in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, kind=k)); t += d2
    segs[-1]["t1"] = LOOP
    return segs, sc

def mk(n, repl):
    seq = []
    for j in range(n):
        k = repl.get(j, "F")
        seq.append((rng.uniform(.0, .08), "W"))
        seq.append((rng.uniform(.6, .85), "S"))
        seq.append((FIXD[k], k))
        if k == "Q":
            seq += [(FIXD["X"], "X"), (FIXD["Y"], "Y")]
        else:
            seq.append((FIXD["L"], "L"))
        seq.append((FIXD["O"], "O"))
    return seq

def build(specials=()):
    for _ in range(800):
        n = int(rng.choice([5, 6, 6, 7]))
        js = rng.choice(n, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(n, {int(j): sp for j, sp in zip(js, specials)}))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(4000):
        n = int(rng.choice([5, 6]))
        a = int(rng.integers(0, n)); b = (a + n // 2) % n
        segs, sc = compile_seq(mk(n, {a: "Q", b: "Q"}))
        xs = [s for s in segs if s["kind"] == "X"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .8 <= sc <= 1.3 and 5.0 <= gap <= 7.0: return segs
    raise RuntimeError("odd")

MOMENT = dict(X=.3, P=.85, B=.6, V=.6)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "X")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "X")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["P", "P", "B", "P", "V", "P"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e % LOOP, 2)))
SPK = ["P", "P", "B", "V"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(200):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("P", "B", "V") for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["starts"] = [s["t0"] for s in g["segs"] if s["kind"] == "S"]
    g["lands"] = [s["t0"] for s in g["segs"] if s["kind"] in ("L", "X")]

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d)), d

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
SLA = math.degrees(math.atan(SL))
HJ = dict(F=10, B=20, P=14, V=12, Q=14)

def state(g, t):
    """-> x, y (cell-local, slope to the right), angle (deg, clockwise), upside, hidden"""
    s, u, d = seg_at(g, t); k = s["kind"]
    if k == "W": return XIN, ground(XIN), SLA, False, True
    if k == "S":
        x = XIN + (XLIP - XIN) * u ** 1.35
        # angle follows the kicker
        a = math.degrees(math.atan2(ground(x + 2) - ground(x - 2), 4))
        return x, ground(x), a, False, False
    if k in ("F", "B", "P", "V", "Q"):
        x = XLIP + (XLAND - XLIP) * u
        base = ground(XLIP) + (ground(XLAND) - ground(XLIP)) * u
        y = base - HJ[k] * 4 * u * (1 - u)
        a0 = -20 + (SLA + 20) * u
        if k == "P": a = a0 - 360 * ss_((u - .05) / .85)
        elif k == "Q": a = a0 - 180 * ss_((u - .05) / .85)
        elif k == "V": a = a0 + 30 * math.sin(u * 2 * math.pi * 1.5) * math.sin(math.pi * u)
        else: a = a0
        return x, y, a, False, False
    if k == "L":
        x = XLAND + 6 * u
        return x, ground(x) + 2 * math.sin(math.pi * u), SLA, False, False
    if k == "X":
        x = XLAND + 14 * (1 - (1 - u) ** 2)
        return x, ground(x), SLA - 180, True, False
    if k == "Y":
        x = XLAND + 14 + 4 * u
        return x, ground(x) - 10 * math.sin(math.pi * u), SLA - 180 - 180 * ss_(u), u < .5, False
    # O: slides off
    x0 = XLAND + (18 if s.get("after_odd") else 6)
    x = x0 + (XOUT - x0) * u ** 1.1
    return x, ground(x), SLA, False, False

# mark O segments that follow a Y
for g in G:
    for j, s in enumerate(g["segs"]):
        if s["kind"] == "O" and g["segs"][j - 1]["kind"] == "Y": s["after_odd"] = True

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
L1, L2 = os.environ.get("L1", "WHICH SLED"), os.environ.get("L2", "LANDS UPSIDE DOWN?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)

ACC = (.45, .76, 1.0)                          # sky blue
SKY_T, SKY_B = (.09, .12, .24), (.20, .27, .45)
SNOW_T, SNOW_B = (.97, .98, 1.0), (.74, .80, .92)
WOOD, WOOD_D = (.72, .42, .22), (.50, .27, .13)
RUN = (.88, .70, .40)
COAT, COAT_D = ACC, (.25, .50, .80)
SKIN = (.97, .78, .62)
HAT = (.96, .92, .84)
SCARF = (.92, .30, .22)
BOOT = (.30, .20, .14)
INK = (.06, .06, .10)

def card(g):
    return skia.Rect(g["cx"] - CWD / 2 + 4, g["cy"] - RH / 2 + 4, g["cx"] + CWD / 2 - 4, g["cy"] + RH / 2 - 4)

def ground_path(close_bottom):
    p = skia.Path(); xs = np.linspace(-CWD / 2 - 5, CWD / 2 + 5, 60)
    p.moveTo(xs[0], ground(xs[0]))
    for x in xs[1:]: p.lineTo(x, ground(x))
    if close_bottom:
        p.lineTo(CWD / 2 + 5, RH); p.lineTo(-CWD / 2 - 5, RH); p.close()
    return p

def tree(c, x, y, s):
    p = skia.Path(); p.moveTo(x, y - 30 * s); p.lineTo(x + 11 * s, y); p.lineTo(x - 11 * s, y); p.close()
    c.drawPath(p, P_((.10, .24, .22), .95))
    p = skia.Path(); p.moveTo(x, y - 30 * s); p.lineTo(x + 6 * s, y - 16 * s); p.lineTo(x - 6 * s, y - 16 * s); p.close()
    c.drawPath(p, P_((.92, .95, 1.0), .8))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    srng = np.random.default_rng(3)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = card(g); cx, cy = g["cx"], g["cy"]
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), lin(0, R_.top(), 0, R_.bottom(), [SKY_T, SKY_B]))
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 10, 10), skia.ClipOp.kIntersect, True)
            for _ in range(5):
                c.drawCircle(cx + srng.uniform(-60, 60), cy + srng.uniform(-40, -10), srng.uniform(.6, 1.3),
                             P_((1, 1, 1), srng.uniform(.3, .7)))
            c.translate(cx, cy); c.scale(g["d"], 1)
            tree(c, 46, ground(46) - 3, .7); tree(c, -48, ground(-48) - 2, .5)
            c.drawPath(ground_path(True), lin(0, -10, 0, RH / 2, [SNOW_T, SNOW_B]))
            c.drawPath(ground_path(False), S_((1, 1, 1), .9, 2))
            c.restore()
    return base.makeImageSnapshot()

def draw_sled(c):
    """origin = middle of the sled's runners on the ground; sled points +x; kid sits on top."""
    # runners
    p = skia.Path(); p.moveTo(-30, 0); p.lineTo(22, 0); p.cubicTo(32, 0, 34, -10, 27, -12)
    c.drawPath(p, S_(INK, .95, 5.5)); c.drawPath(p, S_(RUN, 1, 3))
    for x in (-20, 12):
        c.drawLine(x, 0, x, -6, S_(INK, .9, 4)); c.drawLine(x, 0, x, -6, S_(WOOD_D, 1, 2.2))
    # deck
    c.drawRRect(rr(-31, -11, 24, -5, 2.5), S_(INK, .95, 2.4))
    c.drawRRect(rr(-31, -11, 24, -5, 2.5), lin(0, -11, 0, -5, [WOOD, WOOD_D]))
    # kid: legs forward, body, arms holding the rope
    c.drawRRect(rr(-8, -20, 20, -11, 4.5), S_(INK, .95, 2.4)); c.drawRRect(rr(-8, -20, 20, -11, 4.5), P_((.22, .24, .36)))
    c.drawRRect(rr(15, -19, 24, -11, 3), P_(BOOT))
    c.drawRRect(rr(-20, -35, -2, -12, 8), S_(INK, .95, 2.6))
    c.drawRRect(rr(-20, -35, -2, -12, 8), lin(0, -35, 0, -12, [COAT, COAT_D]))
    p = skia.Path(); p.moveTo(-6, -27); p.lineTo(6, -24); p.lineTo(18, -16)
    c.drawPath(p, S_(INK, .95, 7)); c.drawPath(p, S_(COAT, 1, 4.6))
    c.drawCircle(18, -16, 3.2, P_(SCARF))
    c.drawLine(18, -16, 27, -12, S_((.9, .85, .7), .9, 1.2))
    # scarf
    c.drawRRect(rr(-19, -37, -1, -32, 2.5), P_(SCARF))
    p = skia.Path(); p.moveTo(-18, -35); p.lineTo(-30, -31); p.lineTo(-28, -27); p.lineTo(-17, -32); p.close()
    c.drawPath(p, P_(SCARF))
    # head + bobble hat
    hx, hy = -10, -44
    c.drawCircle(hx, hy, 9, S_(INK, .95, 2.4)); c.drawCircle(hx, hy, 9, P_(SKIN))
    c.drawCircle(hx + 4.5, hy, 1.5, P_(INK))
    c.drawCircle(hx + 6.5, hy + 3.5, 2.0, P_((.95, .55, .5), .7))
    hat = skia.Path(); hat.moveTo(hx - 10, hy - 2); hat.cubicTo(hx - 10, hy - 16, hx + 9, hy - 16, hx + 9, hy - 2); hat.close()
    c.drawPath(hat, S_(INK, .95, 2.4)); c.drawPath(hat, P_(HAT))
    c.drawRRect(rr(hx - 11, hy - 4, hx + 10, hy + 0, 2), P_(ACC))
    c.drawCircle(hx - 3, hy - 16, 4.2, S_(INK, .9, 2)); c.drawCircle(hx - 3, hy - 16, 4.2, P_(ACC))

flakes = np.random.default_rng(11).uniform(0, 1, (90, 4))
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
        for g in G:
            R_ = card(g); cx, cy = g["cx"], g["cy"]
            c.save(); c.clipRect(skia.Rect(R_.left(), R_.top() - 7, R_.right(), R_.bottom()), skia.ClipOp.kIntersect, True)
            c.translate(cx, cy); c.scale(g["d"], 1)
            x, y, a, up, hid = state(g, t)
            # snow puffs on landing (and a bigger one for the upside-down crash)
            for tl in g["lands"]:
                aa = (t - tl) % LOOP
                if aa < .5:
                    w = 8 + 50 * aa
                    c.drawOval(skia.Rect(XLAND - w, ground(XLAND) - 8 - 14 * aa, XLAND + w + 10, ground(XLAND) + 2),
                               P_((1, 1, 1), .55 * (1 - aa / .5)))
            if not hid:
                PIV = 28 * FS
                s_, u_, _ = seg_at(g, t)
                fade = min(1, u_ / .07) if s_["kind"] == "S" else (min(1, (1 - u_) / .1) if s_["kind"] == "O" else 1)
                c.save(); c.translate(x, y - PIV + (5 * FS if up else 0))
                c.rotate(a); c.translate(0, PIV); c.scale(FS, FS)
                if fade < 1: c.saveLayerAlpha(None, int(255 * fade))
                draw_sled(c)
                if fade < 1: c.restore()
                c.restore()
                # snow spray behind a sliding sled
                s, u, d = seg_at(g, t)
                if s["kind"] in ("S", "O", "X"):
                    for k in range(5):
                        q = (t * 7 + k * .2) % 1
                        c.drawCircle(x - 28 - 22 * q, ground(x - 28) - 6 - 10 * q * (1 - q) * 4,
                                     2.4 * (1 - q) + .6, P_((1, 1, 1), .7 * (1 - q)))
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), S_((.8, .9, 1), .28, 1.6))
        # gentle snowfall over the grid
        for (fx, fy, fs, fp) in flakes:
            yy = YTOP + ((fy + t / LOOP * (1 + int(fs * 2))) % 1) * (YBOT - YTOP)
            xx = X0 + fx * (X1 - X0) + 6 * math.sin(2 * math.pi * (t / LOOP * 3 + fp))
            c.drawCircle(xx, yy, 1.2 + 1.6 * fs, P_((1, 1, 1), .35 + .3 * fs))
        yb = 1564
        text(c, "Comment its letter + number", W / 2, yb - 4, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def hiss():
    n = int(.6 * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / .12) * np.exp(-t * 4)
    return bp(_cr.standard_normal(n), 1800, 6000) * env * .08
def pomf(f0):
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 18) + .3 * np.sin(2 * np.pi * 2 * f0 * t) * np.exp(-t * 26)
    s += bp(_cr.standard_normal(n), 200, 1800) * np.exp(-t * 25) * .5
    return s * np.minimum(1, t * 800) * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 130.81) * (1.06 if g["odd"] else 1.0)
        for te in g["lands"]:
            evs.append((te - .01, ("p", round(f0, 2)), g["cx"], .7))
        for te in g["starts"]:
            evs.append((te + .05, ("h", 0), g["cx"], .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = hiss() if key[0] == "h" else pomf(key[1])
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft winter-air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 600) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .025
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "sleds; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if not state(g, e)[4])
        print(f"  at {e:.2f}: {busy}/{len(G)} visible")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_sleds.mp4"))
