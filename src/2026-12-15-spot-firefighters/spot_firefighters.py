"""SPOT IT v3 (15:00, 2026-12-15): WHICH FIREFIGHTER / SLIDES UP THE POLE?
64 identical cartoon FIREFIGHTERS, each in its own fire-station bay (8 columns A-H x 8 rows), a brass pole
running from a hole in the ceiling to the floor. Every firefighter drops out of the hole, slides DOWN the pole,
lands with a squash and runs off to one side; then the next drop. 5-7 drops per 12 s loop, random phase,
+-25% timing.
Legal DECOYS at the odd one's moments: BOUNCE (lands and bounces a third of the way back up, then settles),
HANG (stops half way down, kicks its legs, then carries on down).
ONE (ODD) twice per loop lands and then shoots straight back UP the pole into the hole (0.5 s).
Rule type: UP vs DOWN.  Accent: HI-VIS LIME.  Family: firefighters (new, a CHARACTER).
Arrangement: FIRE-STATION BAYS (a cross-section: a ceiling slab with a hole + brass pole per bay).
Sound: a soft metallic zing as each one starts down the pole + a boot thud on landing (pentatonic by row,
panned by x); the odd one's thud is a touch higher.
Reproduce: python3 spot_firefighters.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/ff"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "4.9"))
SEED = int(os.environ.get("SEED", "1515"))
NDEC = int(os.environ.get("NDEC", "6"))
RAND_SPECIAL = float(os.environ.get("RS", "0.5"))
UPD = float(os.environ.get("UPD", "0.5"))
rng = np.random.default_rng(SEED)

# cell geometry (cell-local, relative to centre)
CT = -RH / 2 + 4; CB = RH / 2 - 4          # card top/bottom
SLAB = CT + 15                               # underside of the ceiling slab
FLOOR = CB - 9
FS = float(os.environ.get("FS", "1.5"))   # figure scale
YHID = SLAB - 34 * FS                        # figure centre when fully inside the hole
YLAND = FLOOR - 29 * FS                          # figure centre when boots on the floor
TRAV = YLAND - YHID

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# a cycle = W (hidden wait) + D|H (slide down) + L|B (land) + R|U (run off / ODD: up the pole)
FIXED = ("H", "B", "U", "L", "R")
FIXD = dict(H=1.15, B=.62, U=UPD, L=.2, R=.42)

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
    """repl: {cycle index: 'H' | 'B' | 'U'}"""
    seq = []
    for j in range(n):
        k = repl.get(j)
        seq.append((rng.uniform(.04, .22), "W"))
        seq.append((FIXD["H"], "H") if k == "H" else (rng.uniform(.55, .75), "D"))
        seq.append((FIXD["B"], "B") if k == "B" else (FIXD["L"], "L"))
        seq.append((FIXD["U"], "U") if k == "U" else (FIXD["R"], "R"))
    return seq

def build(specials=()):
    for _ in range(800):
        n = int(rng.choice([7, 8, 8, 9]))
        js = rng.choice(n, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(n, {int(j): sp for j, sp in zip(js, specials)}))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(4000):
        n = 8
        a = int(rng.integers(0, n)); b = (a + 4) % n
        segs, sc = compile_seq(mk(n, {a: "U", b: "U"}))
        xs = [s for s in segs if s["kind"] == "U"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .8 <= sc <= 1.25 and 5.3 <= gap <= 6.7: return segs
    raise RuntimeError("odd")

MOMENT = dict(U=.4, B=.35, H=.5)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "U")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "U")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["B", "H", "B", "B", "H", "B"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e % LOOP, 2)))
SPK = ["B", "H"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("B", "H") for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    for s in g["segs"]:
        s["dir"] = 1 if rng.random() < .5 else -1
    nl = len(g["segs"])
    for j, s in enumerate(g["segs"]):          # face the way it will run off
        if s["kind"] in ("D", "H"):
            s["face"] = g["segs"][(j + 2) % nl]["dir"]
            g["segs"][(j + 1) % nl]["face"] = s["face"]
            g["segs"][(j + 2) % nl]["face"] = s["face"]
    g["starts"] = [s["t0"] for s in g["segs"] if s["kind"] in ("D", "H", "U")]
    g["lands"] = [s["t0"] for s in g["segs"] if s["kind"] in ("L", "B")]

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

def state(g, t):
    """-> x, y (cell-local centre), face, pose ('slide'|'run'|'kick'), squash, run phase, hidden"""
    s, u, d = seg_at(g, t); k = s["kind"]; fc = s.get("face", 1)
    if k == "W": return 0, YHID, fc, "slide", 1.0, 0, True
    if k == "D":
        return 0, YHID + TRAV * u ** 1.7, fc, "slide", 1.0, 0, False
    if k == "H":
        if u < .3: return 0, YHID + .5 * TRAV * (u / .3) ** 1.5, fc, "slide", 1.0, 0, False
        if u < .62: return 0, YHID + .5 * TRAV, fc, "kick", 1.0, (u - .3) * d, False
        v = (u - .62) / .38
        return 0, YHID + TRAV * (.5 + .5 * v ** 1.5), fc, "slide", 1.0, 0, False
    if k == "L":
        return 0, YLAND, fc, "slide", 1 - .2 * math.sin(math.pi * u), 0, False
    if k == "B":
        if u < .2: return 0, YLAND, fc, "slide", 1 - .22 * math.sin(math.pi * u / .2), 0, False
        v = (u - .2) / .8
        return 0, YLAND - .3 * TRAV * 4 * v * (1 - v), fc, "slide", 1.0, 0, False
    if k == "U":
        return 0, YLAND - (TRAV + 4) * ss_(u) ** .8, fc, "slide", 1.0, 0, False
    # R: runs off sideways
    x = s["dir"] * (.45 * CWD) * u ** 1.15
    return x, YLAND, s["dir"], "run", 1.0, u * d, False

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
L1, L2 = os.environ.get("L1", "WHICH FIREFIGHTER"), os.environ.get("L2", "SLIDES UP THE POLE?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)

ACC = (.74, .93, .30)                          # hi-vis lime
WALL_T, WALL_B = (.27, .17, .13), (.16, .10, .08)
SLABC = (.55, .50, .46)
BRASS = (.86, .68, .38)
HELM = (.86, .20, .14)
SKIN = (.96, .76, .60)
COAT = (.80, .66, .42)
COAT_D = (.62, .49, .30)
PANTS = (.24, .30, .44)
BOOT = (.36, .20, .11)
INK = (.07, .05, .05)

def card(g):
    return skia.Rect(g["cx"] - CWD / 2 + 4, g["cy"] + CT, g["cx"] + CWD / 2 - 4, g["cy"] + CB)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = card(g); cx, cy = g["cx"], g["cy"]
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), lin(0, R_.top(), 0, R_.bottom(), [WALL_T, WALL_B]))
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 10, 10), skia.ClipOp.kIntersect, True)
            # brick hints
            for yy in np.arange(R_.top() + 24, cy + FLOOR - 4, 13):
                c.drawLine(R_.left(), yy, R_.right(), yy, S_((0, 0, 0), .18, 1))
            # side doorways (where they run off)
            for sx in (R_.left(), R_.right()):
                c.drawRRect(rr(sx - 16, cy + FLOOR - 58, sx + 16, cy + FLOOR + 1, 7), P_((.05, .03, .03), .85))
            # floor
            c.drawRect(skia.Rect(R_.left(), cy + FLOOR, R_.right(), R_.bottom()), P_((.36, .14, .11)))
            c.drawLine(R_.left(), cy + FLOOR, R_.right(), cy + FLOOR, S_((.75, .35, .25), .9, 2))
            # warm lamp glow
            c.drawCircle(cx, cy + SLAB + 6, 34, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
                (cx, cy + SLAB + 6), 40, [c4((1, .75, .45), .22).toColor(), c4((1, .75, .45), 0).toColor()])))
            c.restore()
            # pole
            px = cx
            c.drawRect(skia.Rect(px - 3.4, cy + SLAB - 2, px + 3.4, cy + FLOOR), lin(px - 3.4, 0, px + 3.4, 0,
                       [(.55, .40, .20), BRASS, (1, .92, .7), BRASS, (.5, .36, .18)], [0, .3, .45, .65, 1]))
            c.drawOval(skia.Rect(px - 8, cy + FLOOR - 2.5, px + 8, cy + FLOOR + 2.5), P_((.45, .33, .18)))
    return base.makeImageSnapshot()

def limb(c, pts, col, w):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, S_(INK, .95, w + 2.6)); c.drawPath(p, S_(col, 1, w))

def draw_ff(c, pose, ph):
    """origin = the pole at the figure's centre; body hangs on the -x side (flipped by face)."""
    if pose in ("slide", "kick"):
        kk = math.sin(ph * 2 * math.pi * 4) if pose == "kick" else 0
        # legs: one wrapped round the pole, one bent
        limb(c, [(-9, 10), (1, 18 + 3 * kk), (-2, 27 + 2 * kk)], PANTS, 6.2)
        limb(c, [(-13, 11), (-12, 20 - 4 * kk), (-4, 26 - 5 * kk)], PANTS, 6.2)
        c.drawRRect(rr(-7, 24 + 2 * kk, 3, 30 + 2 * kk, 2.5), P_(BOOT))
        c.drawRRect(rr(-10, 23 - 5 * kk, 0, 29 - 5 * kk, 2.5), P_(BOOT))
        # body
        c.drawRRect(rr(-19, -10, -1, 13, 6), S_(INK, .95, 2.6))
        c.drawRRect(rr(-19, -10, -1, 13, 6), lin(0, -10, 0, 13, [COAT, COAT_D]))
        c.drawRect(skia.Rect(-19, 1, -1, 4), P_(ACC))
        c.drawRect(skia.Rect(-19, 8, -1, 10.5), P_(ACC))
        # arms up to the pole
        limb(c, [(-6, -6), (-2, -20), (0, -29)], COAT, 5.2)
        limb(c, [(-15, -6), (-9, -21), (-1, -24)], COAT, 5.2)
        c.drawCircle(0, -29, 3.4, P_((.25, .2, .15)))
        c.drawCircle(-1, -24, 3.4, P_((.25, .2, .15)))
        hx, hy = -11, -16
    else:
        sw = math.sin(ph * 2 * math.pi * 4.2)
        limb(c, [(-6, 11), (-6 + 8 * sw, 20), (-4 + 12 * sw, 28)], PANTS, 6.2)
        limb(c, [(-6, 11), (-6 - 8 * sw, 20), (-8 - 12 * sw, 28)], PANTS, 6.2)
        c.drawRRect(rr(-8 + 12 * sw, 25, 1 + 12 * sw, 30, 2.5), P_(BOOT))
        c.drawRRect(rr(-12 - 12 * sw, 25, -3 - 12 * sw, 30, 2.5), P_(BOOT))
        c.save(); c.rotate(10)
        c.drawRRect(rr(-15, -10, 3, 13, 6), S_(INK, .95, 2.6))
        c.drawRRect(rr(-15, -10, 3, 13, 6), lin(0, -10, 0, 13, [COAT, COAT_D]))
        c.drawRect(skia.Rect(-15, 1, 3, 4), P_(ACC)); c.drawRect(skia.Rect(-15, 8, 3, 10.5), P_(ACC))
        c.restore()
        limb(c, [(-4, -5), (-4 + 10 * sw, 3), (-1 + 14 * sw, 0)], COAT, 5)
        hx, hy = -3, -17
    # head + helmet
    c.drawCircle(hx, hy, 6.8, S_(INK, .95, 2.4)); c.drawCircle(hx, hy, 6.8, P_(SKIN))
    c.drawCircle(hx + 3, hy, 1.3, P_(INK))
    hel = skia.Path(); hel.moveTo(hx - 9, hy - 2); hel.cubicTo(hx - 9, hy - 13, hx + 7, hy - 13, hx + 7, hy - 2); hel.close()
    c.drawPath(hel, S_(INK, .95, 2.4)); c.drawPath(hel, P_(HELM))
    c.drawRRect(rr(hx - 12, hy - 3.5, hx + 10, hy - .5, 1.5), S_(INK, .9, 2))
    c.drawRRect(rr(hx - 12, hy - 3.5, hx + 10, hy - .5, 1.5), P_((.72, .15, .10)))
    c.drawCircle(hx - 1, hy - 7, 2.2, P_((1, .85, .4)))       # badge
    c.drawLine(hx - 6, hy - 9, hx + 2, hy - 10.5, S_((1, 1, 1), .35, 1.4))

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
            x, y, face, pose, sq, ph, hid = state(g, t)
            if not hid:
                c.save()
                c.clipRect(skia.Rect(R_.left(), cy + SLAB, R_.right(), R_.bottom()), skia.ClipOp.kIntersect, True)
                fade = max(0.0, min(1.0, 1 - (abs(x) - .22 * CWD) / (.2 * CWD))) if pose == "run" else 1.0
                c.translate(cx + x, cy + y + 30 * FS * (1 - sq)); c.scale(face * FS, sq * FS)
                if fade < 1: c.saveLayerAlpha(None, int(255 * fade))
                if fade > 0: draw_ff(c, pose, ph)
                if fade < 1: c.restore()
                c.restore()
            # landing dust
            for tl in g["lands"]:
                a = (t - tl) % LOOP
                if a < .45:
                    w = 10 + 40 * a
                    c.drawOval(skia.Rect(cx - w, cy + FLOOR - 5 - 4 * a, cx + w, cy + FLOOR + 1),
                               P_((.9, .8, .65), .35 * (1 - a / .45)))
            # ceiling slab with the hole (drawn over the figure)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 10, 10), skia.ClipOp.kIntersect, True)
            c.drawRect(skia.Rect(R_.left(), R_.top(), R_.right(), cy + SLAB), lin(0, R_.top(), 0, cy + SLAB,
                       [(.68, .63, .58), SLABC]))
            c.restore()
            c.drawRRect(rr(cx - 17, cy + SLAB - 5, cx + 17, cy + SLAB + 1, 3), P_((.04, .03, .03)))
            c.drawRect(skia.Rect(cx - 3.4, cy + SLAB - 5, cx + 3.4, cy + SLAB + 1), lin(cx - 3.4, 0, cx + 3.4, 0,
                       [(.55, .40, .20), BRASS, (1, .92, .7), BRASS, (.5, .36, .18)], [0, .3, .45, .65, 1]))
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), S_((.95, .8, .6), .28, 1.6))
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
def zing():
    n = int(.45 * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / .03) * np.exp(-t * 6)
    s = bp(_cr.standard_normal(n), 2500, 7000) * env * .10
    s += np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 9) * .05 + np.sin(2 * np.pi * 2770 * t) * np.exp(-t * 12) * .03
    return s
def bootthud(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 22) + .35 * np.sin(2 * np.pi * 2 * f0 * t) * np.exp(-t * 30)
    s += bp(_cr.standard_normal(n), 300, 2500) * np.exp(-t * 45) * .35
    return s * np.minimum(1, t * 1500) * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((7 - g["r"]) // 2 + (g["i"] % 3), 130.81) * (1.06 if g["odd"] else 1.0)
        for te in g["lands"]:
            evs.append((te - .01, ("t", round(f0, 2)), g["cx"], .7))
        for te in g["starts"]:
            evs.append((te + .05, ("z", 0), g["cx"], .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = zing() if key[0] == "z" else bootthud(key[1])
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft room tone
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 400) ** 2) * (fr > 50)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "firefighters; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if not state(g, e)[6])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_firefighters.mp4"))
