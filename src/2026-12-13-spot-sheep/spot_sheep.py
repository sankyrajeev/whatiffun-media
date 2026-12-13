"""SPOT IT v3 (15:00, 2026-12-13): WHICH SHEEP / GOES UNDER?
60 identical cartoon SHEEP (cream wool, charcoal face + legs), each in its own little paddock with a raspberry-and-white
show-jump pole on two cream stands, in 10 ROLLING PASTURE ROWS (6 columns A-F, each row a gentle hill strip).
Every sheep hops OVER its pole, lands, turns round, grazes, and hops back, ~8-9 times per 12 s loop,
random phase, +-25% timing.
Legal DECOYS at the odd one's moments: SKIM (a low jump that only just clears the pole), CROUCH (a long deep crouch,
then over), REFUSE (runs up to the pole, ducks its head, backs off), BIG (an extra-high leap).
ONE (ODD) twice per loop ducks flat and scuttles UNDER its pole for ~0.58 s (the pole passes over its back).
Rule type: UP vs DOWN (under instead of over).  Accent: RASPBERRY.  Family: sheep (new).
Arrangement: ROLLING PASTURE ROWS (6 x 10).
Sound: soft hoof 'tok' per landing, tiny tick per take-off (pentatonic by row, panned by x, density-normalised);
the odd one's scuff is a touch higher.
Reproduce: python3 spot_sheep.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/sheep"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 165.0, 963.0
YTOP, YBOT = 540.0, 1505.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "3.6"))
SEED = int(os.environ.get("SEED", "1313"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

GDY = 36.0          # ground below cell centre
D = 41.0            # rest offset from the pole
PH = 29.0           # pole height (top) above ground
SC = float(os.environ.get("SC", "1.2"))
HJ = 40.0           # normal jump height (sheep's feet)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
MOVES = {"J": "JUMP", "X": "UNDER", "SK": "SKIM", "CR": "CROUCH", "RF": "REFUSE", "BG": "BIG"}
TOGGLE = {"JUMP", "UNDER", "SKIM", "CROUCH", "BIG"}
def tok(n):
    if n == "R": return [rng.uniform(.38, .80), "rest"]
    if n == "J": return [rng.uniform(.50, .60), "JUMP"]
    if n == "X": return [XDUR, "UNDER"]
    if n == "SK": return [rng.uniform(.50, .58), "SKIM"]
    if n == "CR": return [rng.uniform(.80, .95), "CROUCH"]
    if n == "RF": return [rng.uniform(.75, .90), "REFUSE"]
    if n == "BG": return [rng.uniform(.62, .70), "BIG"]
    raise KeyError(n)
FIXED = ("UNDER",)

def compile_seq(seq):
    tot_fixed = sum(s[0] for s in seq if s[1] in FIXED)
    tot = sum(s[0] for s in seq if s[1] not in FIXED)
    sc = (LOOP - tot_fixed) / tot
    segs = []; t = 0.0
    for d, kind in seq:
        d2 = d if kind in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, kind=kind))
        t += d2
    segs[-1]["t1"] = LOOP
    return segs, sc

def mkseq(moves):
    seq = []
    for m in moves: seq += [tok("R"), tok(m)]
    return seq

def ntoggle(moves): return sum(1 for m in moves if MOVES[m] in TOGGLE)

def build(specials=()):
    for _ in range(400):
        n = int(rng.choice([9, 10, 10, 11]))
        mv = ["J"] * n
        for k, sp in zip(rng.choice(n, size=len(specials), replace=False), specials): mv[k] = sp
        if ntoggle(mv) % 2: continue
        segs, sc = compile_seq(mkseq(mv))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(2000):
        n = int(rng.choice([9, 10, 11]))
        a = int(rng.integers(0, n)); b = (a + n // 2) % n
        mv = ["J"] * n; mv[a] = "X"; mv[b] = "X"
        if ntoggle(mv) % 2: continue
        segs, sc = compile_seq(mkseq(mv))
        xs = [s for s in segs if s["kind"] == "UNDER"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.6 <= gap <= 6.6: return segs
    raise RuntimeError("odd")

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - center_of(osegs, "UNDER")[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "UNDER")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["SK", "RF", "CR", "SK", "BG", "RF"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - center_of(segs, MOVES[kind])[0])
    DEC.append((g["lab"], MOVES[kind], round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["SK", "CR", "RF", "BG"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("SKIM", "CROUCH", "REFUSE", "BIG") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    # side before each segment: walk forward from an arbitrary start side, consistent because toggles are even
    side = -1 if rng.random() < .5 else 1
    for s in g["segs"]:
        s["side"] = side
        if s["kind"] in TOGGLE: side = -side
    for k, s in enumerate(g["segs"]):
        s["noturn"] = g["segs"][k - 1]["kind"] == "REFUSE"
    g["ph"] = rng.uniform(0, 2 * math.pi); g["wf"] = rng.uniform(.75, 1.25)
    g["blink"] = rng.uniform(0, LOOP)

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def state(g, t):
    """-> x offset, h (feet above ground), facing (+1 right / -1 left, can be fractional while turning),
    sx, sy squash, head dip 0..1, legs phase, kind, front(bool pole in front)"""
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    x = min(1, max(0, (tt - s["t0"]) / d))
    sd = s["side"]                      # side at start of this segment; pole at 0
    kind = s["kind"]
    h, sx, sy, dip, legs, front = 0.0, 1.0, 1.0, 0.0, 0.0, False
    if kind == "rest":
        # arrived facing away from the pole (towards outside = sd direction); turn to face the pole, then graze
        xo = sd * D
        tu = 1.0 if s.get("noturn") else ss_((x - .08) / .22)
        face = sd * (1 - 2 * tu)
        dip = max(0.0, math.sin(2 * math.pi * (1.2 * g["wf"] * tt + g["ph"] / 6))) ** 2 * (1 if .35 < x < .92 else 0)
        sy = 1 + .02 * math.sin(2 * math.pi * 2 * tt + g["ph"])
        return xo, 0.0, face, 1.0, sy, dip, 0.0, kind, False
    face = -sd
    if kind in ("JUMP", "SKIM", "BIG", "CROUCH"):
        cr = .18 if kind != "CROUCH" else .45
        hj = {"JUMP": HJ, "SKIM": PH + 7, "BIG": HJ * 1.2, "CROUCH": HJ * 1.05}[kind]
        if x < cr:
            q = x / cr
            sq = math.sin(math.pi * min(1, q * 1.15)) * (.16 if kind != "CROUCH" else .30)
            return sd * D, 0.0, face, 1 + sq * .6, 1 - sq, 0.0, 0.0, kind, False
        land = .86
        if x < land:
            p = (x - cr) / (land - cr)
            xo = sd * D - sd * 2 * D * ss_(p)
            hh = hj * math.sin(math.pi * p) ** (.45 if kind != "SKIM" else .3)
            return xo, hh, face, 1 - .05 * math.sin(math.pi * p), 1 + .08 * math.sin(math.pi * p), 0.0, p, kind, False
        q = (x - land) / (1 - land)
        sq = math.sin(math.pi * q) * .14
        return -sd * D, 0.0, face, 1 + sq * .6, 1 - sq, 0.0, 0.0, kind, False
    if kind == "UNDER":
        q = x
        if q < .14:
            e = ss_(q / .14); return sd * D - sd * 4 * e, 0.0, face, 1 + .18 * e, 1 - .48 * e, 0.0, 0.0, kind, True
        if q < .86:
            p = (q - .14) / .72
            xo = sd * (D - 4) - sd * 2 * (D - 4) * ss_(p)
            return xo, 0.0, face, 1.18, .52, 0.0, p * 6, kind, True
        e = 1 - ss_((q - .86) / .14)
        return -sd * (D - 4 * e), 0.0, face, 1 + .18 * e, 1 - .48 * e, 0.0, 0.0, kind, e > .3
    if kind == "REFUSE":
        # trot up to the pole, stop, dip head at it, back off
        p = math.sin(math.pi * x)
        xo = sd * D - sd * 14 * ss_(min(1, p * 1.4))
        dip = max(0.0, (p - .6) / .4) * .9
        return xo, 0.0, face, 1.0, 1.0, dip, x * 4, kind, False
    raise KeyError(kind)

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
L1, L2 = os.environ.get("L1", "WHICH SHEEP"), os.environ.get("L2", "GOES UNDER?")
FQ = float(os.environ.get("FQ", "92"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .30, .52)                          # raspberry
POLE_R = (.92, .20, .42)
WOOL_HI, WOOL, WOOL_LO = (1.0, .98, .93), (.93, .89, .80), (.70, .65, .56)
FACE, FACE_HI = (.17, .14, .13), (.32, .28, .26)
GR_HI, GR, GR_LO = (.22, .36, .20), (.13, .24, .13), (.05, .10, .06)
CR_HI = (.98, .94, .86)

def ground_y(g): return g["cy"] + GDY

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 498, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 32, YTOP + (r + .5) * RH + GDY - 6, F_AX, ACC, .95, align="right")
        for r in range(NR):          # rolling hill strip per row
            y = YTOP + (r + .5) * RH + GDY
            p = skia.Path(); p.moveTo(X0 - 22, y + 16)
            for k in range(0, 101):
                xx = X0 - 22 + (X1 - X0 + 44) * k / 100
                yy = y - 3 - 7 * math.sin(2 * math.pi * (xx - X0) / (CWD * 2) + r * 1.3) ** 2
                p.lineTo(xx, yy)
            p.lineTo(X1 + 22, y + 16); p.close()
            c.drawPath(p, lin(0, y - 10, 0, y + 16, [GR, GR_LO], alphas=[.95, .9]))
            c.save(); c.clipPath(p)
            c.drawRect(skia.Rect(X0 - 22, y - 12, X1 + 22, y + 1), P_(GR_HI, .35))
            c.restore()
        for g in G:                  # stands (behind sheep)
            gy = ground_y(g)
            for s in (-1, 1):
                c.drawRRect(rr(g["cx"] + s * 13 - 3, gy - PH - 9, g["cx"] + s * 13 + 3, gy + 1, 2), P_(CR_HI, .9))
                c.drawRRect(rr(g["cx"] + s * 13 - 6, gy - 2, g["cx"] + s * 13 + 6, gy + 2, 2), P_(CR_HI, .7))
    return base.makeImageSnapshot()

def draw_pole(c, g):
    gy = ground_y(g); x0, x1 = g["cx"] - 15, g["cx"] + 15
    y0, y1 = gy - PH, gy - PH + 7
    c.drawRRect(rr(x0, y0, x1, y1, 3.5), P_(CR_HI))
    c.save(); c.clipRRect(rr(x0, y0, x1, y1, 3.5))
    for k in range(-1, 4):
        xx = x0 + k * 10
        p = skia.Path(); p.moveTo(xx, y1); p.lineTo(xx + 5, y1); p.lineTo(xx + 9, y0); p.lineTo(xx + 4, y0); p.close()
        c.drawPath(p, P_(POLE_R))
    c.restore()
    for s in (-1, 1):
        c.drawCircle(g["cx"] + s * 13, gy - PH + 3.5, 2.4, P_(ACC))

# sheep in local coords: origin = feet midpoint on ground, facing +x
WOOL_PATH = skia.Path()
for (ox, oy, rr_) in [(-14, -24, 11), (-3, -29, 12), (9, -27, 11), (16, -20, 9), (-19, -16, 9), (-6, -16, 12),
                      (7, -15, 11), (14, -12, 8), (-14, -11, 8)]:
    WOOL_PATH.addCircle(ox, oy, rr_)
WOOL_PATH.setFillType(skia.PathFillType.kWinding)

def draw_sheep(c, legs, dip, blink, tuck):
    # legs
    for k, lx in enumerate((-15, -7, 7, 14)):
        sw = math.sin(legs * math.pi * 2 + k * 1.7) * 4 if legs else 0
        top = -10
        if tuck:
            c.drawLine(lx, top, lx + (-5 if lx < 0 else 5) * tuck, -2 - 3 * tuck, S_(FACE, 1, 4.2))
        else:
            c.drawLine(lx, top, lx + sw, -1, S_(FACE, 1, 4.2))
    # tail
    c.drawCircle(-24, -21, 5, P_(WOOL_LO))
    # body
    c.drawPath(WOOL_PATH, lin(0, -42, 0, -4, [WOOL_HI, WOOL, WOOL_LO], [0, .55, 1]))
    c.drawPath(WOOL_PATH, S_(WOOL_LO, .5, 1.2))
    # head (dips when grazing)
    c.save(); c.translate(20, -24); c.rotate(10 + 55 * dip)
    c.drawOval(skia.Rect(-6, -3, 6, 3), P_(FACE))                       # neck
    hd = rr(4, -10, 22, 6, 8)
    c.drawRRect(hd, lin(0, -10, 0, 6, [FACE_HI, FACE]))
    c.drawOval(skia.Rect(1, -14, 11, -7), P_(WOOL_HI))                  # wool tuft
    c.drawOval(skia.Rect(-2, -9, 8, -3), P_(FACE))                      # ear
    if blink:
        c.drawLine(12, -4, 17, -4, S_(CR_HI, .9, 1.6))
    else:
        c.drawCircle(14.5, -3.5, 2.6, P_(CR_HI)); c.drawCircle(15.2, -3.6, 1.3, P_((.02, .02, .02)))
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
            xo, h, face, sx, sy, dip, legs, kind, front = state(g, t)
            gy = ground_y(g)
            if not front: draw_pole(c, g)
            # shadow
            sh = max(.25, 1 - h / 90)
            c.drawOval(skia.Rect(g["cx"] + xo - 28 * sh, gy - 3, g["cx"] + xo + 28 * sh, gy + 4), P_((0, 0, 0), .35 * sh))
            blink = ((t - g["blink"]) % 2.9) < .12
            c.save()
            c.translate(g["cx"] + xo, gy - h)
            c.scale(face * sx * SC, sy * SC)
            tuck = min(1, h / 20) if kind != "UNDER" else 0
            draw_sheep(c, legs, dip, blink, tuck)
            c.restore()
            if front: draw_pole(c, g)
        yb = 1572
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
def hoof(f0, bright=1.0):
    n = int(.20 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 38) + .3 * np.sin(2 * np.pi * f0 * 4.7 * t) * np.exp(-t * 80)
    s += bp(_cr.standard_normal(n), 500, 2600 * bright) * np.exp(-t * 90) * .35
    return s * np.minimum(1, t * 1500) * .45
def tick(f0):
    n = int(.09 * SR); t = np.arange(n) / SR
    s = bp(_cr.standard_normal(n), 1500, 5000) * np.exp(-t * 110) * .5 + np.sin(2 * np.pi * f0 * 6 * t) * np.exp(-t * 90) * .12
    return s * .3
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (9 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for s in g["segs"]:
            k = s["kind"]; d = s["t1"] - s["t0"]
            if k in ("JUMP", "SKIM", "BIG", "CROUCH"):
                cr = .18 if k != "CROUCH" else .45
                evs.append((s["t0"] + cr * d, ("k", round(f0, 2)), g["cx"], .35))
                evs.append((s["t0"] + .86 * d, ("h", round(f0, 2)), g["cx"], .8 if k != "BIG" else .95))
            if k == "UNDER":
                evs.append((s["t0"] + .14 * d, ("k", round(f0 * 1.07, 2)), g["cx"], .35))
                evs.append((s["t0"] + .86 * d, ("h", round(f0 * 1.07, 2)), g["cx"], .7))
            if k == "REFUSE":
                evs.append((s["t0"] + .5 * d, ("h", round(f0, 2)), g["cx"], .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = hoof(key[1]) if key[0] == "h" else tick(key[1])
        m.add(SND[key], t0, gain * .34 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft meadow-air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 900) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "UNDER"]
    print(len(G), "sheep; odd", ODD, "EV", [round(e, 2) for e in EV], "durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        air = sum(1 for g in G if state(g, e)[1] > 3)
        busy = sum(1 for g in G if state(g, e)[7] != "rest")
        print(f"  at {e:.2f}: {busy}/{len(G)} moving, {air} airborne")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_sheep.mp4"))
