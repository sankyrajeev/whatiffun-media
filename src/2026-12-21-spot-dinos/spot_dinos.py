"""SPOT IT v3 (13:00, 2026-12-21): WHICH T-REX / MOONWALKS?
60 identical chunky T-rexes, 6 columns A-F x 10 rows on one plain lavender floor. Every T-rex stomps across its patch
FACE FIRST, turns round, stomps back, ~9-11 times per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: UTURN (turns half way, back face first), DART (a dash), WIGGLE (turns, turns
back, then goes), ROAR (stops in the middle, roars, goes home face first).
ONE (ODD) twice per loop slides the whole way across TAIL FIRST for ~0.58 s: the moonwalk.
Rule type: WRONG WAY (backwards).  Accent: LIME.  Family: dinosaurs (new).
Timeline engine from src/2026-12-13-spot-goldfish.   VEH=bee draws the other opening-frame idea.
Reproduce: python3 spot_dinos.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/dino"
VEH = os.environ.get("VEH", "dino"); T = VEH == "dino"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 138.0, 966.0
YTOP, YBOT = 536.0, 1514.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "5.3"))
SEED = int(os.environ.get("SEED", "2121"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
KS = float(os.environ.get("KS", ".92"))
rng = np.random.default_rng(SEED)

D = float(os.environ.get("D", "23"))   # swim half-span

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + 6 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 9))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
MOVES = {"S": "SWIM", "X": "BACK", "UT": "UTURN", "DA": "DART", "WG": "WIGGLE", "RO": "ROAR"}
TOGGLE = {"SWIM", "BACK", "DART", "WIGGLE"}       # change side
def tok(n):
    if n == "R": return [rng.uniform(.34, .70), "rest"]
    if n == "S": return [rng.uniform(.58, .80), "SWIM"]
    if n == "X": return [XDUR, "BACK"]
    if n == "UT": return [rng.uniform(.85, 1.0), "UTURN"]
    if n == "DA": return [rng.uniform(.36, .42), "DART"]
    if n == "WG": return [rng.uniform(.95, 1.1), "WIGGLE"]
    if n == "RO": return [rng.uniform(.9, 1.05), "ROAR"]
    raise KeyError(n)
FIXED = ("BACK",)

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
        mv = ["S"] * n
        for k, sp in zip(rng.choice(n, size=len(specials), replace=False), specials): mv[k] = sp
        if ntoggle(mv) % 2: continue
        segs, sc = compile_seq(mkseq(mv))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(2000):
        n = int(rng.choice([10, 11, 12]))
        a = int(rng.integers(0, n)); b = (a + n // 2) % n
        mv = ["S"] * n; mv[a] = "X"; mv[b] = "X"
        if ntoggle(mv) % 2: continue
        segs, sc = compile_seq(mkseq(mv))
        xs = [s for s in segs if s["kind"] == "BACK"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.6 <= gap <= 6.6: return segs
    raise RuntimeError("odd")

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - center_of(osegs, "BACK")[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "BACK")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["UT", "DA", "WG", "UT", "RO", "DA"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - center_of(segs, MOVES[kind])[0])
    DEC.append((g["lab"], MOVES[kind], round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["UT", "DA", "WG", "RO"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("UTURN", "DART", "WIGGLE", "ROAR") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    side = -1 if rng.random() < .5 else 1
    for s in g["segs"]:
        s["side"] = side
        if s["kind"] in TOGGLE: side = -side
    # facing on arrival at each rest: after SWIM/DART/WIGGLE it faces outward (= its new side);
    # after BACK it faces inward; after UTURN/ROAR it faces outward too (it swam back head first)
    n = len(g["segs"])
    for k, s in enumerate(g["segs"]):
        if s["kind"] != "rest": continue
        prev = g["segs"][k - 1]; nxt = g["segs"][(k + 1) % n]
        arr = s["side"] if prev["kind"] != "BACK" else -s["side"]
        want = s["side"] if nxt["kind"] == "BACK" else -s["side"]   # BACK starts facing the wall
        s["f0"], s["f1"] = arr, want
    g["ph"] = rng.uniform(0, 2 * math.pi); g["wf"] = rng.uniform(.75, 1.25)
    g["blink"] = rng.uniform(0, LOOP)
    g["bob"] = rng.uniform(0, 2 * math.pi)
    g["st"] = int(rng.integers(24, 35)); g["tk"] = int(rng.integers(9, 15))

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def state(g, t):
    """-> x offset, face (+1 right / -1 left, fractional while turning), wag speed, kind, roar 0..1"""
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    x = min(1, max(0, (tt - s["t0"]) / d))
    sd = s["side"]; kind = s["kind"]
    if kind == "rest":
        xo = sd * D
        if s["f0"] == s["f1"]:
            face = s["f0"]
        else:
            tu = ss_((x - .1) / .3)
            face = s["f0"] * (1 - 2 * tu)
        return xo, face, .8, kind, 0.0
    if kind in ("SWIM", "DART"):
        return sd * D - sd * 2 * D * ss_(x), -sd, 2.2 if kind == "SWIM" else 3.4, kind, 0.0
    if kind == "BACK":
        return sd * D - sd * 2 * D * ss_(x), sd, 2.0, kind, 0.0
    if kind == "UTURN":
        # head first to just past the middle, turn, back home head first
        if x < .4: return sd * D - sd * 1.15 * D * ss_(x / .4), -sd, 2.2, kind, 0.0
        if x < .6:
            tu = ss_((x - .4) / .2); return sd * D - sd * 1.15 * D, -sd * (1 - 2 * tu), 1.4, kind, 0.0
        return sd * D - sd * 1.15 * D * (1 - ss_((x - .6) / .4)), sd, 2.2, kind, 0.0
    if kind == "WIGGLE":
        # at the wall (facing inward): turns to the wall, turns back, then swims across head first
        if x < .45:
            q = x / .45; tu = math.sin(math.pi * ss_(q))
            return sd * D, -sd * (1 - 2 * tu), 1.4, kind, 0.0
        return sd * D - sd * 2 * D * ss_((x - .45) / .55), -sd, 2.4, kind, 0.0
    if kind == "ROAR":
        # to the middle, stop + roar, turn round, back home head first
        if x < .3: return sd * D - sd * D * ss_(x / .3), -sd, 2.0, kind, 0.0
        if x < .65: return 0.0, -sd, .6, kind, (x - .3) / .35
        if x < .78:
            tu = ss_((x - .65) / .13); return 0.0, -sd * (1 - 2 * tu), 1.2, kind, 1.0 + (x - .65) / .35
        return sd * D * ss_((x - .78) / .22), sd, 2.0, kind, 1.0 + (x - .65) / .35
    raise KeyError(kind)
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
L1, L2 = os.environ.get("L1", "WHICH T-REX" if T else "WHICH BEE"), os.environ.get("L2", "MOONWALKS?" if T else "FLIES BACKWARDS?")
FQ = float(os.environ.get("FQ", "116"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.60, .90, .25) if T else (.45, .80, 1.0)
INK = (.07, .10, .08)
GR, GR_L, GR_D = (.30, .74, .20), (.56, .92, .34), (.13, .50, .14)
BELLY = (.93, .97, .66)
FLOOR, FLOOR2 = ((.80, .74, .97), (.70, .62, .91)) if T else ((.62, .86, .98), (.62, .86, .98))
BOARD = skia.Rect(X0 - 8, YTOP - 12, X1 + 14, YBOT)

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
# T-rex, faces right, origin = floor under the hips
HEAD = path(("m", 4, -62), (0, -91, 22, -91), (52, -91, 52, -76), (52, -66, 44, -65), (26, -63), (16, -52), "z")
JAW = path(("m", 12, -64), (44, -64), (46, -53, 32, -53), (16, -52, 12, -64), "z")
def body_path(tw):
    return path(("m", 8, -70), (26, -62, 24, -42), (22, -18, 2, -17), (-14, -16, -22, -25), (-34, -30, -48, -38 + tw, -54, -52 + tw),
                (-46, -56 + tw * .8, -32, -50, -22, -48), (-10, -54, -8, -74), "z")
def leg(c, x, lift, sw, col):
    p = path(("m", x - 10, -28), (x - 13 + sw * .4, -12 - lift, x - 7 + sw, -9 - lift), (x - 7 + sw, -1 - lift), (x + 13 + sw, -1 - lift), (x + 14 + sw, -9 - lift, x + 6 + sw, -10 - lift), (x + 11, -18, x + 10, -28), "z")
    c.drawPath(p, S_(INK, 1, 6)); c.drawPath(p, P_(col))
def dino(c, ph, tail, roar, blink, back):
    a, b = math.sin(ph), math.cos(ph)
    lf = 9 * (1 - back); sw = 9 + 4 * back                 # moonwalk: flat feet slide, body leans back
    leg(c, 7, max(0, -b) * lf, -a * sw, GR_D)
    bob = 2.4 * math.cos(2 * ph) * (1 - back)
    c.save(); c.translate(0, bob); c.rotate(-7 * roar - 9 * back + 2.5 * a)
    B = body_path(7 * tail)
    c.drawPath(B, S_(INK, 1, 7)); 
    c.save(); c.translate(6, -62); c.rotate(-16 * roar + 3 * math.sin(ph + 1)); c.translate(-6, 62)
    c.save(); c.translate(12, -64); c.rotate(7 + 26 * roar + 4 * max(0, b)); c.translate(-12, 64)
    c.drawPath(JAW, S_(INK, 1, 7)); c.drawPath(JAW, P_(GR_D)); c.restore()
    if roar > .1: c.drawPath(path(("m", 16, -65), (44, -67), (36, -56 + 6 * roar), "z"), P_((.90, .22, .26)))
    c.drawPath(HEAD, S_(INK, 1, 7)); c.restore()
    c.drawPath(B, lin(0, -74, 0, -17, [GR_L, GR, GR_D], [0, .5, 1]))
    c.save(); c.clipPath(B, doAntiAlias=True); c.drawOval(skia.Rect(6, -58, 36, -16), P_(BELLY)); c.restore()
    for q, (x, y) in enumerate(((-11, -58), (-17, -45), (-31, -46 + 2 * tail))): c.drawPath(path(("m", x - 2, y - 5), (x + 7, y + 1), (x + 3, y + 8), "z"), P_(GR_D))
    c.save(); c.translate(6, -62); c.rotate(-16 * roar + 3 * math.sin(ph + 1)); c.translate(-6, 62)
    c.drawPath(HEAD, lin(0, -91, 0, -58, [GR_L, GR], [0, 1]))
    for x in (28, 35, 42): c.drawPath(path(("m", x - 3.2, -65), (x + 3.2, -66), (x, -59), "z"), P_((1, 1, 1)))
    c.drawCircle(46, -80, 1.9, P_(INK))
    if blink: c.drawLine(15, -78, 27, -78, S_(INK, 1, 3.5))
    else: c.drawCircle(22, -79, 8.6, P_(INK)); c.drawCircle(22, -79, 6.8, P_((1, 1, 1))); c.drawCircle(24.2, -78.6, 3.9, P_(INK)); c.drawCircle(25.6, -80.4, 1.4, P_((1, 1, 1)))
    c.restore()
    for w, col in ((9, INK), (4.6, GR_L)):
        c.drawPath(path(("m", 15, -44), (27, -42 + 3 * a), (31, -47 + 3 * a)), S_(col, 1, w))
    c.restore()
    leg(c, -7, max(0, b) * lf, a * sw, GR)
def bee(c, ph, tail, roar, blink, back, t):
    c.translate(0, -44 + 4 * math.sin(ph * .5)); c.rotate(6 - 12 * back); c.scale(1.08, 1.08)
    fl = abs(math.sin(t * 34 + ph))
    for dx, ro in ((-9, -28), (5, 8)):
        c.save(); c.translate(dx, -20); c.rotate(ro); c.scale(1, .5 + .5 * fl); o = skia.Rect(-12, -40, 12, 4)
        c.drawOval(o, S_(INK, 1, 5)); c.drawOval(o, P_((.93, .98, 1))); c.restore()
    c.drawPath(path(("m", -36, -5), (-50, 2), (-36, 7), "z"), P_(INK))
    o = skia.Rect(-42, -25, 26, 25); b = skia.Path(); b.addOval(o)
    c.drawPath(b, S_(INK, 1, 7)); c.drawPath(b, lin(0, -25, 0, 25, [(1, .90, .35), (1, .78, .10), (.95, .60, .05)], [0, .5, 1]))
    c.save(); c.clipPath(b, doAntiAlias=True)
    for x in (-29, -10): c.drawRect(skia.Rect(x, -30, x + 10, 30), P_(INK))
    c.restore()
    c.drawPath(path(("m", 26, -16), (30, -34, 40, -32)), S_(INK, 1, 4)); c.drawCircle(40, -32, 3.5, P_(INK))
    c.drawCircle(24, -2, 20, S_(INK, 1, 6)); c.drawCircle(24, -2, 20, P_((1, .84, .22)))
    c.drawCircle(31, -6, 7, P_((1, 1, 1))); c.drawCircle(33, -6, 4.2, P_(INK)); c.drawCircle(34.5, -8, 1.4, P_((1, 1, 1)))
    c.drawPath(path(("m", 27, 7), (34, 12, 39, 5)), S_(INK, 1, 3))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + 6 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(BOARD, P_(FLOOR))
        if T:
            for r in range(NR): y = YTOP + (r + 1) * RH; c.drawRect(skia.Rect(BOARD.left(), y - 13, BOARD.right(), y - 4), P_(FLOOR2, .8))
        c.restore()
    return base.makeImageSnapshot()

def actor(c, g, t):
    xo, face, wsp, kind, ro = state(g, t)
    if kind != "ROAR": ro = 0
    ro = math.sin(math.pi * min(1, ro)) ** .6 if 0 < ro < 1 else 0
    ph = 2 * math.pi * g["st"] * t / LOOP + g["ph"]; tail = math.sin(2 * math.pi * g["tk"] * t / LOOP + g["bob"])
    blink = ((t - g["blink"]) % 3.0) < .12
    fs = face if abs(face) > .6 else .6 * (1 if face >= 0 else -1)
    bk = 0.
    if kind == "BACK":
        s = [q for q in g["segs"] if q["kind"] == "BACK" and (t - q["t0"]) % LOOP <= q["t1"] - q["t0"] + 1e-6][0]
        u = ((t - s["t0"]) % LOOP) / (s["t1"] - s["t0"]); bk = min(1, 1.5 * math.sin(math.pi * min(1, u)))
    c.save(); c.translate(g["cx"] + xo, g["gy"])
    if T: c.drawOval(skia.Rect(-36, -6, 32, 6), P_((.28, .16, .50), .38))
    c.scale(fs * KS, KS)
    if T: dino(c, ph, tail, ro, blink, bk)
    else: bee(c, ph, tail, ro, blink, bk, t)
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
        for g in G: actor(c, g, t)                         # back row first
        yb = 1562
        text(c, "Comment its letter + number", W / 2, yb - 3, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 37, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 35, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def stomp(f0):                                          # soft rubbery foot thump
    n = int(.13 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * (t - .9 * t * t)) * np.exp(-t * 38) + bp(_cr.standard_normal(n), 250, 1300) * np.exp(-t * 60) * .5
    return s * np.minimum(1, t * 1200) * .6
def bloop(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    f = f0 * (1 + .7 * np.minimum(1, t / .09))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 120) * np.exp(-t * 26) * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 294.0)
        for s in g["segs"]:
            kd = s["kind"]; d = s["t1"] - s["t0"]
            if kd == "rest":
                if s["f0"] != s["f1"]: evs.append((s["t0"] + .2 * d, round(f0, 2), g["cx"], .45))
                continue
            f = f0 * (.92 if kd == "BACK" else 1)
            for q in ((.12, .45, .8) if d < .85 else (.1, .3, .7, .9)): evs.append((s["t0"] + q * d, -round(f * .5, 2), g["cx"], .4))
            if kd == "ROAR": evs.append((s["t0"] + .32 * d, round(f0 * .75, 2), g["cx"], .5))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = bloop(key) if key > 0 else stomp(-key)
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
    print(len(G), "runners; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_dinos.mp4"))
