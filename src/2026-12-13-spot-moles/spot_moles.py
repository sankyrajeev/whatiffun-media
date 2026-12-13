"""SPOT IT v3 (13:00, 2026-12-13): WHICH MOLE IS / UPSIDE DOWN?
63 identical WHACK-A-MOLE holes (cobalt-rimmed holes on dark cobalt arcade decks) in 9 STAGGERED ROWS
(7 columns A-G, alternate rows shifted left/right). Every mole pops up head first, looks around (wobble + blink),
and ducks back down, 4-6 times per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: WAVE (pops up waving both pink paws out beside its head), TURN (pops up, turns its back to you: no face, tail low), PEEK (half up, tilted),
HOP (leaps right out of its hole, feet showing, and drops back).
ONE (ODD) twice per loop pops up UPSIDE DOWN for ~0.58 s: tail and two pink feet on top, face upside down at the rim.
Rule type: LANDS WRONG / UPSIDE DOWN.  Accent: COBALT.  Family: whack-a-mole moles (new).
Arrangement: STAGGERED ARCADE ROWS.
Sound: soft wooden 'pok' per pop-up, muffled thud per duck (pentatonic by row, panned by x, density-normalised);
the odd one's pok is a touch higher.
Reproduce: python3 spot_moles.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/moles"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 150.0, 950.0
YTOP, YBOT = 522.0, 1492.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
STAG = float(os.environ.get("STAG", "13"))
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "3.7"))
SEED = int(os.environ.get("SEED", "1312"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

HOLE_DY = 30.0      # hole centre below cell centre
HRX, HRY = 41.0, 12.5
BH = 80.0           # mole body height above the hole when fully up
BW = 31.0           # half body width

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD + (STAG if r % 2 else -STAG), cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
def tok(n):
    if n == "R": return [rng.uniform(.10, .38), 0, "lin", "rest"]
    if n == "U": return [rng.uniform(.22, .32), 1, "out", "up"]
    if n == "H": return [rng.uniform(.55, 1.15), 1, "lin", "hold"]
    if n == "D": return [rng.uniform(.17, .25), 0, "in", "down"]
    if n == "X": return [XDUR, 0, "hump", "FLIP"]
    if n == "TU": return [rng.uniform(.85, 1.0), 0, "hump", "TURN"]
    if n == "PK": return [rng.uniform(.55, .65), 0, "hump", "PEEK"]
    if n == "HP": return [rng.uniform(.58, .66), 0, "hump", "HOP"]
    if n == "WV": return [rng.uniform(.70, .85), 0, "hump", "WAVE"]
    raise KeyError(n)
FIXED = ("FLIP",)

def cycle(sp=None):
    seq = [tok("R")]
    if sp: seq += [tok(sp), tok("R")]
    seq += [tok("U"), tok("H"), tok("D")]
    return seq

def compile_seq(seq):
    tot_fixed = sum(s[0] for s in seq if s[3] in FIXED)
    tot = sum(s[0] for s in seq if s[3] not in FIXED)
    sc = (LOOP - tot_fixed) / tot
    segs = []; t = 0.0; u = 0.0
    for d, ue, e, kind in seq:
        d2 = d if kind in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, u0=u, u1=ue, ease=e, kind=kind))
        t += d2; u = ue
    segs[-1]["t1"] = LOOP
    return segs, sc

def build(specials=(), n=None):
    for _ in range(300):
        n_ = n or int(rng.choice([4, 5, 5, 6]))
        sp = list(specials)
        slots = sorted(rng.choice(n_, size=len(sp), replace=False)) if sp else []
        seq = []
        for k in range(n_):
            seq += cycle(sp[slots.index(k)] if k in slots else None)
        segs, sc = compile_seq(seq)
        if .8 <= sc <= 1.25: return segs
    return segs

def odd_build():
    for _ in range(600):
        seq = cycle("X") + cycle() + cycle() + cycle("X") + cycle()
        segs, sc = compile_seq(seq)
        xs = [s for s in segs if s["kind"] == "FLIP"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.3 <= gap <= 6.7: return segs
    return segs

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - center_of(osegs, "FLIP")[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "FLIP")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["TU", "WV", "HP", "TU", "PK", "WV"][:NDEC]
KN = {"TU": "TURN", "PK": "PEEK", "HP": "HOP", "WV": "WAVE"}
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - center_of(segs, KN[kind])[0])
    DEC.append((g["lab"], KN[kind], round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["TU", "PK", "HP", "WV"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("TURN", "PEEK", "HOP", "WAVE") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["ph"] = rng.uniform(0, 2 * math.pi); g["wf"] = rng.uniform(.75, 1.25)
    g["side"] = 1 if rng.random() < .5 else -1
    g["blink"] = rng.uniform(0, LOOP)

def state(g, t):
    """-> u (0 hidden .. 1 up, >1 hop), pose, tilt(deg), kind, x"""
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    x = min(1, max(0, (tt - s["t0"]) / d))
    pose, tilt = "n", 0.0
    wob = math.sin(2 * math.pi * 1.5 * g["wf"] * t + g["ph"])
    if s["ease"] == "hump":
        h = math.sin(math.pi * x)
        if s["kind"] == "FLIP":
            u = min(1.0, 1.55 * h); pose = "x"
        elif s["kind"] == "TURN":
            u = min(1.0, 2.2 * h); pose = "back" if .22 < x < .80 else "n"
            tilt = 4 * wob
        elif s["kind"] == "PEEK":
            u = .62 * h ** .8; tilt = 30 * g["side"] * h
        elif s["kind"] == "HOP":
            u = 1.75 * h ** .9; pose = "hop"
        elif s["kind"] == "WAVE":
            u = min(1.0, 2.0 * h); pose = "wave"; tilt = 5 * wob
    else:
        if s["ease"] == "out": e = 1 - (1 - x) ** 3
        elif s["ease"] == "in": e = x ** 2
        else: e = x
        u = s["u0"] + (s["u1"] - s["u0"]) * e
        if s["kind"] == "hold":
            tilt = 9 * wob
            u = 1 + .025 * math.sin(2 * math.pi * 2.3 * g["wf"] * t + g["ph"])
        elif s["kind"] == "up" and x > .85:
            u = 1 + .06 * math.sin(math.pi * (x - .85) / .15)
    return u, pose, tilt, s["kind"], x

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None, mode=skia.TileMode.kClamp):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, mode))
def rad(cx, cy, r, cols, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)]))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH MOLE IS"), os.environ.get("L2", "UPSIDE DOWN?")
FQ = float(os.environ.get("FQ", "90"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.36, .58, 1.0)
CB_HI, CB, CB_LO, CB_DK = (.55, .72, 1.0), (.20, .40, .92), (.08, .18, .52), (.03, .06, .20)
FUR_HI, FUR, FUR_LO = (.66, .48, .33), (.50, .34, .22), (.30, .19, .12)
BELLY = (.86, .72, .56)
PINK, PINK_LO = (1.0, .66, .70), (.85, .45, .52)
CR_HI = (.98, .94, .86)

def hole_c(g): return g["cx"], g["cy"] + HOLE_DY

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + HOLE_DY - 2, F_AX, ACC, .95, align="right")
        for r in range(NR):          # arcade deck strip per row
            y = YTOP + (r + .5) * RH + HOLE_DY
            off = STAG if r % 2 else -STAG
            c.drawRRect(rr(X0 + off - 6, y - 24, X1 + off + 6, y + 24, 22),
                        lin(0, y - 24, 0, y + 24, [CB_LO, CB_DK], alphas=[.75, .9]))
            c.drawRRect(rr(X0 + off - 6, y - 24, X1 + off + 6, y + 24, 22), S_(CB, .35, 1.6))
        for g in G:
            hx, hy = hole_c(g)
            c.drawOval(skia.Rect(hx - HRX - 5, hy - HRY - 5, hx + HRX + 5, hy + HRY + 6), P_(CB_LO, 1))
            c.drawOval(skia.Rect(hx - HRX, hy - HRY, hx + HRX, hy + HRY),
                       lin(0, hy - HRY, 0, hy + HRY, [(0, 0, 0), (.08, .05, .04)]))
            # back half of rim
            p = skia.Path(); p.addArc(skia.Rect(hx - HRX - 2, hy - HRY - 2, hx + HRX + 2, hy + HRY + 2), 180, 180)
            c.drawPath(p, S_(CB, .9, 4))
    return base.makeImageSnapshot()

def rim_front(c, g):
    hx, hy = hole_c(g)
    p = skia.Path(); p.addArc(skia.Rect(hx - HRX - 2, hy - HRY - 2, hx + HRX + 2, hy + HRY + 2), 0, 180)
    c.drawPath(p, S_(CB_HI, .95, 5))
    p2 = skia.Path(); p2.addArc(skia.Rect(hx - HRX - 6, hy - HRY - 4, hx + HRX + 6, hy + HRY + 7), 15, 150)
    c.drawPath(p2, S_(CB_LO, .9, 3))

def body_path():
    p = skia.Path()
    p.addRRect(rr(-BW, -BH, BW, 40, BW))
    return p
BODY = body_path()

def eye(c, x, y, closed):
    if closed:
        c.drawLine(x - 4.5, y, x + 4.5, y, S_((0.05, .03, .02), 1, 2.4))
    else:
        c.drawCircle(x, y, 5.0, P_((.04, .03, .02)))
        c.drawCircle(x + 1.6, y - 1.8, 1.7, P_(CR_HI))

def draw_face(c, blink):
    c.drawOval(skia.Rect(-19, -46, 19, -6), P_(BELLY, .55))          # muzzle patch
    eye(c, -12, -56, blink); eye(c, 12, -56, blink)
    c.drawOval(skia.Rect(-9, -47, 9, -35), lin(0, -47, 0, -35, [PINK, PINK_LO]))
    c.drawCircle(-3, -43, 1.6, P_(CR_HI, .8))
    c.drawRRect(rr(-5.5, -33, -.6, -24, 1.5), P_(CR_HI)); c.drawRRect(rr(.6, -33, 5.5, -24, 1.5), P_(CR_HI))
    for s in (-1, 1):
        for k, dy in enumerate((-41, -37)):
            c.drawLine(s * 12, dy, s * 27, dy - 3 + k * 5, S_(CR_HI, .55, 1.1))

def draw_paws(c, y):
    for s in (-1, 1):
        c.drawOval(skia.Rect(s * 26 - 10, y - 7, s * 26 + 10, y + 7), lin(0, y - 7, 0, y + 7, [PINK, PINK_LO]))
        for k in (-5, 0, 5):
            c.drawLine(s * 26 + k, y + 4, s * 26 + k, y + 8, S_(CR_HI, .8, 1.6))

def draw_mole(c, pose, blink):
    c.drawPath(BODY, lin(-BW, 0, BW, 0, [FUR_LO, FUR_HI, FUR, FUR_LO], [0, .35, .7, 1]))
    if pose == "back":
        c.drawPath(BODY, lin(0, -BH, 0, 0, [(0, 0, 0), (0, 0, 0)], alphas=[.18, 0]))
        c.drawLine(0, -BH + 10, 0, 10, S_(FUR_LO, .55, 5))           # back stripe
        for s in (-1, 1):                                              # ears from behind
            c.drawOval(skia.Rect(s * 20 - 6, -BH + 8, s * 20 + 6, -BH + 20), P_(FUR_LO))
        tl = skia.Path(); tl.moveTo(0, -4); tl.quadTo(7, -14, 3, -22)   # little tail low on the back
        c.drawPath(tl, S_(PINK_LO, 1, 4.5))
        return
    c.drawOval(skia.Rect(-20, -40, 20, 30), P_(BELLY, .35))           # belly
    draw_face(c, blink)
    if pose == "wave":                                                 # both paws up above the head
        for s in (-1, 1):
            c.save(); c.translate(s * 30, -BH + 40); c.rotate(s * 55)
            c.drawRRect(rr(-5, -16, 5, 4, 4), P_(FUR_LO))
            c.drawOval(skia.Rect(-9, -28, 9, -12), lin(0, -28, 0, -12, [PINK, PINK_LO]))
            for k in (-5, -1.7, 1.7, 5):
                c.drawLine(k, -27, k * 1.15, -32, S_(CR_HI, .9, 1.6))
            c.restore()
    else:
        draw_paws(c, -12)

def draw_upside(c):
    """odd: upside-down mole - tail + two hind feet on top, face upside down near the rim"""
    c.drawPath(BODY, lin(-BW, 0, BW, 0, [FUR_LO, FUR_HI, FUR, FUR_LO], [0, .35, .7, 1]))
    c.drawOval(skia.Rect(-20, -BH + 8, 20, -18), P_(BELLY, .35))
    # hind feet sticking up (soles to camera, splayed) + tail
    tl = skia.Path(); tl.moveTo(0, -BH + 6); tl.quadTo(6, -BH - 10, 1, -BH - 18)
    c.drawPath(tl, S_(PINK_LO, 1, 4.5))
    for s in (-1, 1):
        c.save(); c.translate(s * 17, -BH + 6); c.rotate(s * 32)
        c.drawRRect(rr(-4.5, -12, 4.5, 4, 4), P_(FUR_LO))                    # ankle
        c.drawOval(skia.Rect(-10, -30, 10, -8), lin(0, -30, 0, -8, [PINK, PINK_LO]))   # sole
        c.drawOval(skia.Rect(-5, -24, 5, -14), P_(PINK_LO, .8))
        for k in (-7, -3.5, 0, 3.5, 7):
            c.drawLine(k, -29, k * 1.15, -35, S_(CR_HI, .9, 1.8))
        c.restore()
    # face upside down, just above the rim
    c.save()
    c.translate(0, -62); c.scale(1, -1)      # maps face y range (-60..-24) to (-2..-38)
    draw_face(c, False)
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
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            u, pose, tilt, kind, x = state(g, t)
            hx, hy = hole_c(g)
            if u > .01:
                blink = ((t - g["blink"]) % 2.7) < .12 and pose == "n"
                c.save()
                c.clipRect(skia.Rect(hx - 60, hy - 260, hx + 60, hy + 1))
                c.translate(hx, hy + (1 - u) * (BH + 6))
                c.rotate(tilt)
                if pose == "x": draw_upside(c)
                else:
                    draw_mole(c, pose, blink)
                c.restore()
                if pose == "hop" and u > 1.12:      # feet visible under a hopping mole
                    c.save(); c.translate(hx, hy + (1 - u) * (BH + 6))
                    for s in (-1, 1):
                        c.drawOval(skia.Rect(s * 14 - 9, 26, s * 14 + 9, 40), P_(PINK_LO))
                    c.restore()
            rim_front(c, g)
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
def pok(f0):
    n = int(.22 * SR); t = np.arange(n) / SR
    fsw = f0 * 2 * (1 + .35 * np.exp(-t * 60))
    s = np.sin(2 * np.pi * np.cumsum(fsw) / SR) * np.exp(-t * 30) + .25 * np.sin(2 * np.pi * f0 * 5.1 * t) * np.exp(-t * 70)
    s += bp(_cr.standard_normal(n), 900, 3500) * np.exp(-t * 120) * .25
    return s * np.minimum(1, t * 1800) * .4
def thud(f0):
    n = int(.25 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 32) + bp(_cr.standard_normal(n), 120, 700) * np.exp(-t * 55) * .35
    return s * np.minimum(1, t * 900) * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for s in g["segs"]:
            k = s["kind"]
            if k in ("up", "TURN", "PEEK", "HOP", "WAVE"): evs.append((s["t0"] + .02, ("k", round(f0, 2)), g["cx"], .8 if k != "PEEK" else .5))
            if k == "FLIP": evs.append((s["t0"] + .02, ("k", round(f0 * 1.07, 2)), g["cx"], .8))
            if k in ("down", "TURN", "HOP", "FLIP", "WAVE"): evs.append((s["t1"] - .02, ("t", round(f0, 2)), g["cx"], .6))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = thud(key[1]) if key[0] == "t" else pok(key[1])
        m.add(SND[key], t0, gain * .34 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft arcade-room tone
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 450) ** 2) * (fr > 50)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "FLIP"]
    print(len(G), "holes; odd", ODD, "EV", [round(e, 2) for e in EV], "flip durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[3] in ("up", "down", "TURN", "PEEK", "HOP", "FLIP", "WAVE"))
        up = sum(1 for g in G if state(g, e)[0] > .5)
        print(f"  at {e:.2f}: {busy}/{len(G)} rising/ducking, {up} up")
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "1"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .4 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_moles.mp4"))
