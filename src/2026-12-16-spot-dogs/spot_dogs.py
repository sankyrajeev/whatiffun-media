"""SPOT IT v3 (13:00, 2026-12-16): WHICH DOG / LANDS ON ITS BACK?
60 identical cartoon dogs, each in its own little back garden (6 columns A-F x 10 rows, a picket fence behind,
gardens mirrored like a checkerboard). In every garden it's a game of catch: an orange frisbee is thrown in from
behind the dog, alternately from the left and the right; the dog chases it, leaps, catches it in its mouth and lands
on its feet. 6 throws per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: FLIP (a full backflip catch - lands on its FEET), MISS (leaps too early, the
frisbee lands on the grass, the dog fetches it), BIG (big leap).
ONE (ODD) twice per loop turns only half way over in the air and lands FLAT ON ITS BACK, legs kicking in the air,
frisbee in its mouth (~0.6 s), then rolls back over.
Rule type: LANDS WRONG.  Accent: ORANGE.  Family: dogs (new, a CHARACTER).
Arrangement: CHECKERBOARD GARDENS (mirrored by cell), dusk-plum sky, throws alternate left/right.
Sound: soft whoosh on every throw, a soft 'clop' on every catch (pentatonic by row, panned by x);
the odd one's clop when it lands on its back is a touch higher.
Reproduce: python3 spot_dogs.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/dg"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "9")))
EV0 = float(os.environ.get("EV0", "4.9"))
SEED = int(os.environ.get("SEED", "1612"))
NDEC = int(os.environ.get("NDEC", "6"))
RAND_SPECIAL = float(os.environ.get("RS", "0.55"))
FS = float(os.environ.get("FS", "1.26"))
rng = np.random.default_rng(SEED)

GY = 36.0                      # ground line (cell-local)
XCATCH, XL = 16.0, 44.0        # catch spot (dog origin), where a dropped frisbee lands (throw frame)
XF0 = -CWD / 2 - 10            # frisbee comes in from behind the dog
XFLEE = -52.0
LEAP = 18.0
MOX, MOY = 37.0, 29.0          # mouth offset from the dog origin (facing right, unscaled)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, d=1 if (i + r) % 2 == 0 else -1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# A game of catch across each garden: throws alternate left->right and right->left, so a normal dog ALWAYS runs
# the same way its frisbee flies.
# normal throw: W (wait) + T|P|B (chase + leap catch) + K (land) + H (frisbee taken, dog turns for the next throw)
# MISS:  W + M (leaps early, misses) + G (fetch from the grass) + H
# ODD:   W + Q (runs AWAY, against the frisbee) + Z (cowers, turns) + G + H
FIXED = ("T", "P", "B", "M", "Q", "X", "Y", "K", "G", "H")
FIXD = dict(T=.80, P=.95, B=.85, M=.80, Q=.85, X=.60, Y=.26, K=.20, G=.42, H=.26)
FLIGHT = dict(T=.80, P=.95, B=.85, M=.80, Q=.85)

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
        k = repl.get(j, "T")
        seq.append((rng.uniform(.35, .75), "W"))
        if k in ("T", "P", "B"):
            seq += [(FIXD[k], k), (FIXD["K"], "K")]
        elif k == "M":
            seq += [(FIXD["M"], "M"), (FIXD["G"], "G")]
        else:
            seq += [(FIXD["Q"], "Q"), (FIXD["X"], "X"), (FIXD["Y"], "Y")]
        seq.append((FIXD["H"], "H"))
    return seq

def annotate(segs):
    """direction s per throw (alternating) + dog start/end x in the throw's own frame."""
    s = 1; x = -XCATCH - 3
    for sg in segs:
        k = sg["kind"]
        sg["s"] = s; sg["xa"] = x
        if k in ("T", "P", "B", "Q"): x = XCATCH
        elif k == "K": x = XCATCH + 3
        elif k == "M": x = 0.0
        elif k in ("X", "Y"): x = XCATCH + 3
        elif k == "G": x = XL - MOX * FS
        sg["xb"] = x
        if k == "H":
            s = -s; x = -x                  # same spot seen from the next throw's frame
    return segs

def build(specials=(), n=None):
    for _ in range(800):
        nn = n or 6
        js = rng.choice(nn, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(nn, {int(j): sp for j, sp in zip(js, specials)}))
        if .75 <= sc <= 1.35: return annotate(segs)
    raise RuntimeError("build")

def odd_build():
    for _ in range(4000):
        n = 6
        a = int(rng.integers(0, n)); b = (a + 3) % n
        segs, sc = compile_seq(mk(n, {a: "Q", b: "Q"}))
        qs = [s for s in segs if s["kind"] == "Q"]
        gap = (qs[1]["t0"] - qs[0]["t0"]) % LOOP
        if .75 <= sc <= 1.35 and 5.0 <= gap <= 7.0: return annotate(segs)
    raise RuntimeError("odd")

MOMENT = dict(Q=1.15, M=.75, P=.85, B=.9)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "Q")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "Q")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["P", "M", "P", "B", "P", "M"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e % LOOP, 2)))
SPK = ["M", "P", "B", "P"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(200):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("M", "P", "B") for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["throws"] = [(s["t0"], s["kind"]) for s in g["segs"] if s["kind"] in FLIGHT]
    g["catches"] = [s["t1"] for s in g["segs"] if s["kind"] in ("T", "P", "B", "Q")]
    g["drops"] = [s["t0"] + FLIGHT[s["kind"]] for s in g["segs"] if s["kind"] == "M"]
    g["backs"] = [s["t0"] for s in g["segs"] if s["kind"] == "X"]

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        k = (k - 1) % len(g["segs"]); s = g["segs"][k]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return k, s, min(1, max(0, (tt - s["t0"]) / d)), d

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def leap_h(kind):
    return 30.0 if kind in ("B", "P") else LEAP

def dog_frame(g, t):
    """in the current throw's frame -> x, lift, facing, running, tilt, carrying, tail_mood, seg, u, prev"""
    k, s, u, d = seg_at(g, t); kind = s["kind"]
    prev = g["segs"][(k - 1) % len(g["segs"])]
    xa, xb = s["xa"], s["xb"]
    if kind == "W":
        return xa, 5 * abs(math.sin(u * d * 2 * math.pi * 1.6)), 1, .3, 0, False, 1
    if kind in ("T", "P", "B", "Q"):
        L = leap_h(kind)
        v = u
        x = xa + (xb - xa) * sm(v ** .9)
        lift = (L * math.sin(math.pi / 2 * (v - .55) / .45) if v > .55 else 2 * abs(math.sin(v * 9)))
        tilt = -14 * min(1, max(0, (v - .5) / .2)) if v > .5 else 0
        if kind == "P": tilt = -14 - 346 * sm((v - .50) / .40)        # full backflip, lands on its feet (K)
        if kind == "Q": tilt = -14 - 166 * sm((v - .62) / .38)        # only half way round...
        return x, lift, 1, 1 if v > 0 else .2, tilt, v > .97, 1
    if kind == "K":
        L = leap_h(prev["kind"])
        t0 = -360 if prev["kind"] == "P" else -14
        return xa + (xb - xa) * u, L * math.cos(math.pi / 2 * min(1, u * 1.3)), 1, .4, t0 + (8 - t0) * min(1, u * 1.6) if prev["kind"] == "P" else -14 + 22 * u, True, 1
    if kind == "M":
        x = xa + (xb - xa) * sm(u / .7)
        lift = LEAP * math.sin(math.pi * (u - .5) / .5) if u > .5 else 2 * abs(math.sin(u * 9))
        return x, max(0, lift), 1, 1, ((-14 if u < .75 else 8) if u > .5 else 0), False, 1
    if kind == "X":                          # ...and lands flat ON ITS BACK, legs kicking in the air
        return xa, BACKL * (1 - math.exp(-u * 14)) + LEAP * math.exp(-u * 14) * 0, 1, 1.2, -180, True, 1
    if kind == "Y":                          # rolls back over
        return xa, BACKL + (0 - BACKL) * sm(u) + 6 * math.sin(math.pi * u), 1, .3, -180 - 180 * sm(u), True, 1
    if kind == "G":
        x = xa + (xb - xa) * sm(u / .85)
        return x, 2 * abs(math.sin(u * 9)), 1, 1, 6 if u > .85 else 0, u > .9, 1
    # H: frisbee taken by the thrower on this side, dog turns round for the next throw
    return xa, 2 * abs(math.sin(u * 7)), 1 if u < .5 else -1, .2, 0, u < .45, 1

PIV = 21.0                     # rotation pivot height (unscaled) = body centre
BACKL = (PIV - 9.0) * 1.26     # lift that rests the flipped dog's back on the grass
def mouth(x, lift, face, tilt=0):
    a = math.radians(tilt)
    mx, my = MOX * FS, -MOY * FS + PIV * FS
    rx, ry = mx * math.cos(a) - my * math.sin(a), mx * math.sin(a) + my * math.cos(a)
    return x + face * rx, GY - lift - PIV * FS + ry

def dog_state(g, t):
    k, s, u, d = seg_at(g, t); sd = s["s"]
    x, lift, face, run, tilt, carry, mood = dog_frame(g, t)
    return sd * x, lift, sd * face, run, tilt, carry, mood

def frisbee_state(g, t):
    """-> (x, y, ang, alpha) in cell coords, or None"""
    k, s, u, d = seg_at(g, t); kind = s["kind"]; sd = s["s"]
    x, lift, face, run, tilt, carry, mood = dog_frame(g, t)
    if kind == "W": return None
    # the throw that this segment belongs to
    j = k
    while g["segs"][j]["kind"] not in FLIGHT: j = (j - 1) % len(g["segs"])
    th = g["segs"][j]; tk = th["kind"]
    dt = (t - th["t0"]) % LOOP; fl = FLIGHT[tk]
    if dt < fl * .97 and kind in FLIGHT:
        v = dt / fl
        if tk in ("T", "P", "B", "Q"):
            ex, ey = mouth(th["xb"], leap_h(tk), 1, -14); arc = 16
        else:
            ex, ey = XL, GY - 4; arc = 30 if tk == "M" else 20
        y0 = GY - 52
        return sd * (XF0 + (ex - XF0) * v), y0 + (ey - y0) * v - arc * 4 * v * (1 - v), sd * (-8 + 16 * v), 1.0
    if carry:
        mx, my = mouth(x, lift, face, tilt)
        if kind == "H":
            v = sm(u / .45)
            return sd * (mx + (CWD / 2 + 20 - mx) * v), my - 14 * v, 0, 1.0
        return sd * mx, my, 0, 1.0
    if kind in ("G", "M"):
        aa = dt - fl
        b = 5 * abs(math.sin(min(aa, .3) / .3 * math.pi)) * (1 - min(1, aa / .3))
        return sd * (XL + 4 * min(1, aa / .3)), GY - 4 - b, 0, 1.0
    return None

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
L1, L2 = os.environ.get("L1", "WHICH DOG"), os.environ.get("L2", "LANDS ON ITS BACK?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)

ACC = (1.0, .56, .16)                          # orange
SKY_T, SKY_B = (.18, .12, .20), (.44, .27, .26)
GRASS_T, GRASS_B = (.26, .52, .24), (.14, .32, .15)
FENCE = (.90, .86, .76)
FUR, FUR_D = (.86, .62, .36), (.58, .36, .18)
CHEST = (.98, .92, .80)
COLLAR = (.25, .55, .95)
INK = (.06, .06, .08)

def card(g):
    return skia.Rect(g["cx"] - CWD / 2 + 4, g["cy"] - RH / 2 + 4, g["cx"] + CWD / 2 - 4, g["cy"] + RH / 2 - 4)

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
            c.translate(cx, cy); c.scale(g["d"], 1)
            # moon-ish glow + a star or two
            for _ in range(3):
                c.drawCircle(srng.uniform(-60, 60), srng.uniform(-44, -24), srng.uniform(.6, 1.2),
                             P_((1, 1, 1), srng.uniform(.3, .6)))
            # picket fence
            fy0, fy1 = GY - 34, GY - 6
            c.drawRect(skia.Rect(-80, fy0 + 8, 80, fy0 + 12), P_(FENCE, .32))
            c.drawRect(skia.Rect(-80, fy1 - 10, 80, fy1 - 6), P_(FENCE, .32))
            for px in np.arange(-72, 80, 12):
                p = skia.Path(); p.moveTo(px - 3.5, fy1); p.lineTo(px - 3.5, fy0 + 3); p.lineTo(px, fy0)
                p.lineTo(px + 3.5, fy0 + 3); p.lineTo(px + 3.5, fy1); p.close()
                c.drawPath(p, P_(FENCE, .38))
            # lawn
            c.drawRect(skia.Rect(-80, GY - 8, 80, RH), lin(0, GY - 8, 0, RH / 2, [GRASS_T, GRASS_B]))
            c.drawLine(-80, GY - 8, 80, GY - 8, S_((.45, .75, .35), .7, 1.6))
            for _ in range(14):
                gx = srng.uniform(-70, 70); gy = srng.uniform(GY - 6, RH / 2 - 4)
                c.drawLine(gx, gy, gx + srng.uniform(-2, 2), gy - 4, S_((.40, .68, .32), .6, 1.2))
            c.restore()
    return base.makeImageSnapshot()

def draw_dog(c, run_ph, run, tilt, tail_mood, t):
    """origin = ground under the middle of the dog; faces +x."""
    c.save(); c.rotate(tilt); c.scale(FS, FS)
    sw = 28 * run * math.sin(run_ph)
    def leg(x, y, ang, col):
        a = math.radians(ang)
        ex, ey = x + 13 * math.sin(a), y + 13 * math.cos(a)
        c.drawLine(x, y, ex, ey, S_(INK, .95, 7.4)); c.drawLine(x, y, ex, ey, S_(col, 1, 5))
    # far legs (darker)
    leg(-15, -14, -sw, FUR_D); leg(11, -14, sw, FUR_D)
    # tail
    if tail_mood:
        wag = 18 * math.sin(t * 2 * math.pi * 4.0)
        a = math.radians(-50 + wag)
        tx, ty = -22 - 14 * math.cos(a), -22 + 14 * math.sin(a)
    else:
        tx, ty = -31, -10                   # tucked down
    p = skia.Path(); p.moveTo(-20, -22); p.quadTo(-28, -22, tx, ty)
    c.drawPath(p, S_(INK, .95, 7)); c.drawPath(p, S_(FUR, 1, 4.6))
    # body
    c.drawRRect(rr(-24, -31, 16, -12, 9.5), S_(INK, .95, 2.6))
    c.drawRRect(rr(-24, -31, 16, -12, 9.5), lin(0, -31, 0, -12, [FUR, FUR_D]))
    c.drawOval(skia.Rect(4, -26, 17, -13), P_(CHEST, .9))
    # near legs
    leg(-19, -14, sw, FUR); leg(7, -14, -sw, FUR)
    # head (lower when running away)
    hy = -36 if tail_mood else -30
    c.drawRRect(rr(8, -31 + (0 if tail_mood else 4), 16, -24, 2), P_(COLLAR))
    c.drawCircle(19, hy, 10.5, S_(INK, .95, 2.6)); c.drawCircle(19, hy, 10.5, P_(FUR))
    c.drawRRect(rr(21, hy - 1, 38, hy + 8, 4.5), S_(INK, .95, 2.4))
    c.drawRRect(rr(21, hy - 1, 38, hy + 8, 4.5), P_(CHEST))
    c.drawCircle(37, hy + 1, 3.2, P_(INK))
    c.drawCircle(22, hy - 3, 2.0, P_(INK))
    c.drawCircle(22.6, hy - 3.6, .7, P_((1, 1, 1)))
    # floppy ear
    e = skia.Path(); e.moveTo(14, hy - 9); e.cubicTo(5, hy - 8, 6, hy + 6, 11, hy + 8); e.cubicTo(15, hy + 4, 16, hy - 4, 14, hy - 9)
    c.drawPath(e, S_(INK, .9, 2)); c.drawPath(e, P_(FUR_D))
    c.restore()

def draw_frisbee(c, x, y, ang, a):
    c.save(); c.translate(x, y); c.rotate(ang)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    R_ = skia.Rect(-14, -4.5, 14, 4.5)
    c.drawOval(R_, S_(INK, .95, 2.6))
    c.drawOval(R_, lin(0, -4.5, 0, 4.5, [(1, .78, .45), ACC, (.78, .34, .06)]))
    c.drawOval(skia.Rect(-9, -3.6, 9, -.6), P_((1, .95, .85), .55))
    if a < 1: c.restore()
    c.restore()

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
            c.save(); c.clipRect(skia.Rect(R_.left(), R_.top() - 6, R_.right(), R_.bottom()), skia.ClipOp.kIntersect, True)
            c.translate(cx, cy); c.scale(g["d"], 1)
            x, lift, face, run, tilt, carry, mood = dog_state(g, t)
            fr = frisbee_state(g, t)
            # shadow
            c.drawOval(skia.Rect(x - 24, GY - 3, x + 24, GY + 3), P_(INK, .35 * (1 - min(.7, lift / 40))))
            c.save(); c.translate(x, GY - lift - PIV * FS); c.scale(face, 1); c.rotate(tilt); c.translate(0, PIV * FS)
            draw_dog(c, t * 2 * math.pi * (6.0 if abs(tilt + 180) < 1 else 3.4) + g["i"], run, 0, mood, t + g["r"] * .13)
            c.restore()
            if fr: draw_frisbee(c, *fr)
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), S_((.9, .85, .7), .25, 1.6))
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
def whoosh():
    n = int(.5 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / .5) ** 2
    return bp(_cr.standard_normal(n), 900, 3500) * env * .06
def clop(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 22) + .35 * np.sin(2 * np.pi * 2.01 * f0 * t) * np.exp(-t * 30)
    s += bp(_cr.standard_normal(n), 600, 3000) * np.exp(-t * 60) * .4
    return s * np.minimum(1, t * 900) * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        for te in g["catches"]:
            evs.append((te - .01, ("c", round(f0 * (1.06 if g["odd"] and any(abs((b - te) % LOOP) < .05 for b in g["backs"]) else 1.0), 2)), g["cx"], .7))
        for te in g["drops"]:
            evs.append((te, ("c", round(f0 * (1.06 if g["odd"] else 1.0) * .75, 2)), g["cx"], .55))
        for (te, k) in g["throws"]:
            evs.append((te + .05, ("w", 0), g["cx"], .4))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = whoosh() if key[0] == "w" else clop(key[1])
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft evening-garden air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "dogs; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_dogs.mp4"))
