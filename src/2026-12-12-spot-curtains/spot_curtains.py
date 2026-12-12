"""SPOT IT v3 (15:00, 2026-12-12): WHICH CURTAIN / OPENS UPWARDS?
63 identical little THEATRE STAGES (cream/brass proscenium, scalloped valance, EMERALD velvet curtains, a cream dancer
in a warm spotlight) in 9 curved BALCONY TIERS (7 columns A-G, every row a gentle smile-shaped arc on a brass rail).
Every curtain parts SIDEWAYS (two halves gather to the sides with tiebacks) and closes again, 3-4 times per 12 s loop,
random phase, +-25% timing; all curtains ripple constantly.
Legal DECOYS at the odd one's moments: a quick PEEK (parts a little and snaps shut), a SNAP (opens and closes fast),
a BILLOW (the hem kicks up a little in the middle, as if someone walked behind it).
ONE (ODD) twice per loop flies its closed curtain straight UP (~0.58 s) instead of parting it.
Rule type: OPENS THE WRONG WAY (up, not sideways).  Accent: EMERALD.  Family: theatre curtains (new).
Arrangement: BALCONY TIERS (curved rows).
Sound: soft fabric swish + curtain-ring tick per open/close (pentatonic by row, panned by x, density-normalised);
the odd one's fly swish is slightly brighter.
Reproduce: python3 spot_curtains.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/curt"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 140.0, 962.0
YTOP, YBOT = 522.0, 1492.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
ARC = float(os.environ.get("ARC", "12"))
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "3.9"))
SEED = int(os.environ.get("SEED", "1512"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
XLIFT = float(os.environ.get("XLIFT", "0.80"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

# stage geometry relative to cell centre
SW = 51.0            # half outer width of the proscenium
OW = 44.0            # half width of the opening
TOPY, FLY = -31.0, 38.0   # opening top (under valance) and floor

G = []
for r in range(NR):
    for i in range(NC):
        u = (i - (NC - 1) / 2) / ((NC - 1) / 2)
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH - 6 + ARC * u * u))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# segment: (dur, o_end, lift_end, ease, kind)   o = open amount (0 closed, 1 open), lift = fly (odd only)
def tok(n):
    if n == "R": return [rng.uniform(.12, .40), 0, 0, "lin", "rest"]
    if n == "O": return [rng.uniform(.55, .85), 1, 0, "smooth", "open"]
    if n == "H": return [rng.uniform(.20, .55), 1, 0, "lin", "hold"]
    if n == "C": return [rng.uniform(.55, .85), 0, 0, "smooth", "close"]
    if n == "X": return [XDUR, 0, 0, "hump", "FLY"]
    if n == "PK": return [rng.uniform(.50, .62), 0, 0, "hump", "PEEK"]
    if n == "SN": return [rng.uniform(.55, .65), 0, 0, "hump", "SNAP"]
    if n == "BL": return [rng.uniform(.50, .65), 0, 0, "hump", "BILLOW"]
    raise KeyError(n)
FIXED = ("FLY",)

def cycle(sp=None):
    seq = [tok("R")]
    if sp: seq += [tok(sp), tok("R")]
    seq += [tok("O"), tok("H"), tok("C")]
    return seq

def compile_seq(seq):
    tot_fixed = sum(s[0] for s in seq if s[4] in FIXED)
    tot = sum(s[0] for s in seq if s[4] not in FIXED)
    sc = (LOOP - tot_fixed) / tot
    segs = []; t = 0.0; o = 0.0
    for d, oe, le, e, kind in seq:
        d2 = d if kind in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, o0=o, o1=oe, ease=e, kind=kind))
        t += d2; o = oe
    segs[-1]["t1"] = LOOP
    assert o == 0
    return segs, sc

def build(specials=(), n=None):
    for _ in range(200):
        n_ = n or int(rng.choice([4, 4, 5]))
        sp = list(specials)
        slots = sorted(rng.choice(n_, size=len(sp), replace=False)) if sp else []
        seq = []
        for k in range(n_):
            seq += cycle(sp[slots.index(k)] if k in slots else None)
        segs, sc = compile_seq(seq)
        if .8 <= sc <= 1.25: return segs
    return segs

def odd_build():
    for _ in range(400):
        seq = cycle("X") + cycle() + cycle() + cycle("X") + cycle()
        segs, sc = compile_seq(seq)
        xs = [s for s in segs if s["kind"] == "FLY"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.3 <= gap <= 6.7: return segs
    return segs

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - center_of(osegs, "FLY")[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "FLY")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
kinds = ["BL", "PK", "SN", "BL", "PK", "SN"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    kk = {"PK": "PEEK", "SN": "SNAP", "BL": "BILLOW"}[kind]
    g["segs"] = roll(segs, e - center_of(segs, kk)[0])
    DEC.append((g["lab"], kk, round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["PK", "SN", "BL"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("PEEK", "SNAP", "BILLOW") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["ph"] = rng.uniform(0, 2 * math.pi); g["wf"] = rng.uniform(.75, 1.25)

def state(g, t):
    """-> open, lift, billow, kind, x"""
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    x = min(1, max(0, (tt - s["t0"]) / d))
    o, lift, bil = 0.0, 0.0, 0.0
    if s["ease"] == "hump":
        h = math.sin(math.pi * x) ** .8
        if s["kind"] == "FLY": lift = XLIFT * h
        elif s["kind"] == "PEEK": o = .30 * h
        elif s["kind"] == "SNAP": o = .95 * h
        elif s["kind"] == "BILLOW": bil = h
    else:
        e = x * x * (3 - 2 * x) if s["ease"] == "smooth" else x
        o = s["o0"] + (s["o1"] - s["o0"]) * e
    return o, lift, bil, s["kind"], x

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None, mode=skia.TileMode.kClamp):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, mode))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CURTAIN"), os.environ.get("L2", "OPENS UPWARDS?")
FQ = float(os.environ.get("FQ", "90"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.38, .86, .40)
GV_HI, GV, GV_LO, GV_DK = (.30, .80, .52), (.07, .52, .30), (.02, .26, .14), (.01, .12, .07)
BR_HI, BR, BR_LO = (1.0, .86, .52), (.84, .62, .28), (.45, .30, .10)
CR_HI, CR_LO = (.98, .94, .86), (.78, .70, .58)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        # balcony rails (curved, under each row)
        for r in range(NR):
            p = skia.Path()
            for k in range(41):
                x = X0 - 4 + k / 40 * (X1 - X0 + 8)
                u = (x - (X0 + X1) / 2) / ((X1 - X0) / 2 - CWD / 2)
                y = YTOP + (r + .5) * RH - 6 + ARC * u * u + FLY + 11
                (p.moveTo if k == 0 else p.lineTo)(x, y)
            c.drawPath(p, S_((.20, .08, .06), .95, 9))
            c.drawPath(p, S_(BR, .75, 2.2))
        for g in G:
            cx, cy = g["cx"], g["cy"]
            # stage interior: warm dark box, spotlight pool, dancer
            c.drawRect(skia.Rect(cx - OW, cy + TOPY - 8, cx + OW, cy + FLY),
                       lin(0, cy + TOPY, 0, cy + FLY, [(.10, .05, .04), (.22, .11, .06)]))
            c.drawRect(skia.Rect(cx - OW, cy + FLY - 9, cx + OW, cy + FLY),
                       lin(0, cy + FLY - 9, 0, cy + FLY, [(.36, .20, .10), (.26, .13, .07)]))
            sp = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
                (cx, cy + FLY - 5), 30, [c4((1, .80, .45), .55).toColor(), c4((1, .7, .3), 0).toColor()]))
            c.drawOval(skia.Rect(cx - 30, cy + FLY - 13, cx + 30, cy + FLY + 3), sp)
            cone = skia.Path(); cone.moveTo(cx - 5, cy + TOPY - 6); cone.lineTo(cx + 5, cy + TOPY - 6)
            cone.lineTo(cx + 26, cy + FLY - 5); cone.lineTo(cx - 26, cy + FLY - 5); cone.close()
            c.drawPath(cone, lin(0, cy + TOPY, 0, cy + FLY, [(1, .85, .55), (1, .8, .5)], alphas=[.0, .16]))
            # dancer (cream silhouette, arms up)
            d = skia.Path()
            d.moveTo(cx - 13, cy + FLY - 6); d.lineTo(cx + 13, cy + FLY - 6); d.lineTo(cx + 3, cy + 6)
            d.lineTo(cx - 3, cy + 6); d.close()
            c.drawPath(d, lin(cx - 13, 0, cx + 13, 0, [CR_LO, CR_HI, CR_LO]))
            c.drawRRect(rr(cx - 4, cy - 6, cx + 4, cy + 8, 3), P_(CR_HI))
            c.drawCircle(cx, cy - 11, 5.2, P_(CR_HI))
            c.drawLine(cx - 3, cy - 3, cx - 11, cy - 17, S_(CR_HI, 1, 2.6))
            c.drawLine(cx + 3, cy - 3, cx + 11, cy - 17, S_(CR_HI, 1, 2.6))
    top = skia.Surface.MakeRaster(INFO)
    with top as c:
        c.clear(skia.ColorTRANSPARENT)
        for g in G:
            cx, cy = g["cx"], g["cy"]
            # proscenium sides + arch top
            fr = skia.Path()
            fr.addRRect(rr(cx - SW, cy + TOPY - 14, cx + SW, cy + FLY + 6, 8))
            hole = skia.Path(); hole.addRect(skia.Rect(cx - OW, cy + TOPY - 6, cx + OW, cy + FLY))
            fr2 = skia.Op(fr, hole, skia.PathOp.kDifference_PathOp)
            c.drawPath(fr2, lin(cx - SW, 0, cx + SW, 0, [BR_LO, BR_HI, BR, BR_HI, BR_LO], [0, .12, .5, .88, 1]))
            # crown
            cr = skia.Path(); cr.moveTo(cx - 20, cy + TOPY - 13); cr.quadTo(cx, cy + TOPY - 30, cx + 20, cy + TOPY - 13)
            cr.close()
            c.drawPath(cr, lin(0, cy + TOPY - 26, 0, cy + TOPY - 12, [BR_HI, BR]))
            c.drawCircle(cx, cy + TOPY - 20, 3.2, P_(GV_HI))
            # valance: green with scallops + gold fringe
            v = skia.Path(); v.moveTo(cx - OW, cy + TOPY - 7); v.lineTo(cx + OW, cy + TOPY - 7)
            v.lineTo(cx + OW, cy + TOPY + 3)
            ns = 5; wv = 2 * OW / ns
            for k in range(ns):
                xa = cx + OW - k * wv
                v.quadTo(xa - wv / 2, cy + TOPY + 13, xa - wv, cy + TOPY + 3)
            v.close()
            c.drawPath(v, lin(0, cy + TOPY - 7, 0, cy + TOPY + 11, [GV, GV_LO]))
            fz = skia.Path(); fz.moveTo(cx + OW, cy + TOPY + 3)
            for k in range(ns):
                xa = cx + OW - k * wv
                fz.quadTo(xa - wv / 2, cy + TOPY + 13, xa - wv, cy + TOPY + 3)
            c.drawPath(fz, S_(BR_HI, .95, 2.0))
            # floor apron edge
            c.drawRect(skia.Rect(cx - SW + 2, cy + FLY, cx + SW - 2, cy + FLY + 5), lin(0, cy + FLY, 0, cy + FLY + 5, [BR_HI, BR_LO]))
    return base.makeImageSnapshot(), top.makeImageSnapshot()

FOLD_COLS = [GV_LO, GV, GV_HI, GV, GV_LO]
FOLD_POS = [0, .28, .5, .72, 1]
def draw_half(c, g, side, o, lift, bil, t):
    """side -1 left, +1 right"""
    cx, cy = g["cx"], g["cy"]
    top = cy + TOPY - 4
    floor = cy + FLY
    H = floor - top
    ripple = 1.6 * math.sin(2 * math.pi * .9 * g["wf"] * t + g["ph"] + side)
    hw = OW * (1 - .82 * o)
    outer = cx + side * OW
    inner = outer - side * (hw + ripple * (1 - o) * .6 + (1.2 if o < .02 else 0))
    yb = floor - lift * H
    tie = o * .38 * H                     # inner bottom corner pulled up toward the tieback
    hem = 4 + 9 * bil                     # billow kicks the hem up near the middle
    p = skia.Path()
    p.moveTo(outer, top); p.lineTo(inner, top)
    p.lineTo(inner + side * .5 * ripple, yb - tie - (hem if o < .1 else 0) * (1 - o))
    p.quadTo(inner, yb + 2, outer, yb)
    p.close()
    per = max(5.0, (hw) / 3.2)
    c.drawPath(p, lin(outer, 0, outer - side * per, 0, FOLD_COLS, FOLD_POS, mode=skia.TileMode.kRepeat))
    c.drawPath(p, lin(0, top, 0, yb, [GV_DK, GV_DK, (0, 0, 0)], [0, .55, 1], alphas=[.45, 0, .25]))
    # gold hem trim
    hm = skia.Path(); hm.moveTo(inner + side * .5 * ripple, yb - tie - (hem if o < .1 else 0) * (1 - o))
    hm.quadTo(inner, yb + 2, outer, yb)
    c.drawPath(hm, S_(BR_HI, .9, 2.2))
    # tieback cord when open
    if o > .25:
        ty = top + H * .62
        tx = outer - side * hw * .55
        c.drawLine(outer, ty, tx, ty - 1, S_(BR_HI, min(1, (o - .25) * 3), 2.4))

BASE = TOP = None
def frame(f):
    global BASE, TOP
    if BASE is None: BASE, TOP = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            o, lift, bil, kind, x = state(g, t)
            c.save()
            c.clipRect(skia.Rect(g["cx"] - OW, g["cy"] + TOPY - 8, g["cx"] + OW, g["cy"] + FLY + 1))
            draw_half(c, g, -1, o, lift, bil, t)
            draw_half(c, g, 1, o, lift, bil, t)
            c.restore()
        c.drawImage(TOP, 0, 0)
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def swish(dur, bright=False):
    n = int((dur + .2) * SR); t = np.arange(n) / SR
    noise = _cr.standard_normal(n)
    s = bp(noise, 700, 3600) if bright else bp(noise, 350, 2600)
    k = np.clip(t / dur, 0, 1)
    env = np.sin(np.pi * k) ** 1.2 * np.where(t < dur, 1, 0) + np.where(t >= dur, np.exp(-(t - dur) * 25) * 0, 0)
    return s * env * .30
def ring_tick(f0):
    n = int(.25 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 35) + .4 * np.sin(2 * np.pi * f0 * 5.04 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t * 2000) * .35
def thump(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 26) + bp(_cr.standard_normal(n), 150, 900) * np.exp(-t * 60) * .3
    return s * np.minimum(1, t * 900) * .55
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for s in g["segs"]:
            d = round(s["t1"] - s["t0"], 2)
            if s["kind"] in ("open", "close", "PEEK", "SNAP", "BILLOW"):
                evs.append((s["t0"], ("s", d, False), g["cx"], .8 if s["kind"] != "BILLOW" else .5))
            if s["kind"] in ("open", "SNAP", "PEEK"): evs.append((s["t0"] + .03, ("k", round(f0, 2)), g["cx"], .8))
            if s["kind"] == "close": evs.append((s["t1"] - .02, ("t", round(f0, 2)), g["cx"], .7))
            if s["kind"] == "FLY":
                evs.append((s["t0"], ("s", d, True), g["cx"], .8))
                evs.append((s["t0"] + .03, ("k", round(f0 * 1.06, 2)), g["cx"], .8))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            if key[0] == "t": SND[key] = thump(key[1])
            elif key[0] == "k": SND[key] = ring_tick(key[1])
            else: SND[key] = swish(key[1], key[2])
        m.add(SND[key], t0, gain * .32 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft theatre-hall room tone
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 500) ** 2) * (fr > 50)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .025
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "FLY"]
    print(len(G), "stages; odd", ODD, "EV", [round(e, 2) for e in EV], "fly durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[3] in ("open", "close", "PEEK", "SNAP", "BILLOW", "FLY"))
        print(f"  at {e:.2f}: {busy}/{len(G)} moving")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_curtains.mp4"))
