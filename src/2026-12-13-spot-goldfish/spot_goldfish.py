"""SPOT IT v3 (18:00, 2026-12-13): WHICH GOLDFISH / SWIMS BACKWARDS?
63 identical cartoon GOLDFISH, each in its own round glass bowl, on 9 BOOKCASE SHELVES (7 columns A-G).
Every goldfish swims head first across its bowl, turns round at the glass, and swims back, ~9-11 times per 12 s loop,
random phase, +-25% timing.
Legal DECOYS at the odd one's moments: UTURN (turns round half way and swims back, head first), DART (a fast dash),
WIGGLE (turns, turns back, then goes), BUBBLE (stops mid-bowl and blows a bubble).
ONE (ODD) twice per loop swims the whole way across TAIL FIRST for ~0.58 s.
Rule type: WRONG WAY (backwards).  Accent: TANGERINE.  Family: goldfish (new; No. 87 tanks was 15 days ago,
different rule and look).  Arrangement: BOOKCASE SHELVES (7 x 9).
Sound: soft bubble 'blup' per turn-round + tiny water swish per start (pentatonic by row, panned by x,
density-normalised); the odd one's swish is a touch higher.
Reproduce: python3 spot_goldfish.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/fish"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 160.0, 968.0
YTOP, YBOT = 536.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "4.1"))
SEED = int(os.environ.get("SEED", "1813"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

BR = 49.0           # bowl radius
D = float(os.environ.get("D", "24"))   # swim half-span
SC = float(os.environ.get("SC", "1.12"))

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
MOVES = {"S": "SWIM", "X": "BACK", "UT": "UTURN", "DA": "DART", "WG": "WIGGLE", "BU": "BUBBLE"}
TOGGLE = {"SWIM", "BACK", "DART", "WIGGLE"}       # change side
def tok(n):
    if n == "R": return [rng.uniform(.34, .70), "rest"]
    if n == "S": return [rng.uniform(.58, .80), "SWIM"]
    if n == "X": return [XDUR, "BACK"]
    if n == "UT": return [rng.uniform(.85, 1.0), "UTURN"]
    if n == "DA": return [rng.uniform(.36, .42), "DART"]
    if n == "WG": return [rng.uniform(.95, 1.1), "WIGGLE"]
    if n == "BU": return [rng.uniform(.9, 1.05), "BUBBLE"]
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
kinds = ["UT", "DA", "WG", "UT", "BU", "DA"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - center_of(segs, MOVES[kind])[0])
    DEC.append((g["lab"], MOVES[kind], round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["UT", "DA", "WG", "BU"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("UTURN", "DART", "WIGGLE", "BUBBLE") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    side = -1 if rng.random() < .5 else 1
    for s in g["segs"]:
        s["side"] = side
        if s["kind"] in TOGGLE: side = -side
    # facing on arrival at each rest: after SWIM/DART/WIGGLE the fish faces outward (= its new side);
    # after BACK it faces inward; after UTURN/BUBBLE it faces outward too (it swam back head first)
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

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def state(g, t):
    """-> x offset, face (+1 right / -1 left, fractional while turning), wag speed, kind, bubble 0..1"""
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
            tu = ss_((x - .05) / .45)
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
    if kind == "BUBBLE":
        # to the middle, hover + blow a bubble, turn round, back home head first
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
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None, mode=skia.TileMode.kClamp):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, mode))
def rad(x, y, r, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH GOLDFISH"), os.environ.get("L2", "SWIMS BACKWARDS?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .58, .16)                         # tangerine
FISH_HI, FISH, FISH_LO = (1.0, .78, .32), (1.0, .50, .10), (.82, .30, .04)
FIN = (1.0, .66, .30)
WAT_HI, WAT, WAT_LO = (.20, .36, .42), (.10, .22, .28), (.05, .11, .15)
GL = (.86, .93, .96)
WOOD_HI, WOOD, WOOD_LO = (.52, .34, .20), (.36, .22, .12), (.20, .12, .07)
CR_HI = (.98, .94, .86)
WTOP = -27.0        # water surface rel. to bowl centre
NECK = -40.0        # glass rim

def bowl_path(cx, cy):
    """round bowl: circle of radius BR with an open neck at NECK and a flat base at +42"""
    th0 = math.atan2(NECK, math.sqrt(BR * BR - NECK * NECK))   # right rim angle (negative, screen y down)
    p = skia.Path(); n = 160
    for k in range(n + 1):
        th = th0 + (math.pi - 2 * th0) * k / n                  # right rim -> bottom -> left rim
        x = cx + BR * math.cos(th); y = min(cy + BR * math.sin(th), cy + 42.0)
        if k == 0: p.moveTo(x, y)
        else: p.lineTo(x, y)
    p.close()
    return p

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 508, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 24, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        # bookcase back + shelves
        c.drawRRect(rr(X0 - 14, YTOP - 6, X1 + 14, YBOT + 8, 14), P_((.10, .07, .05), .55))
        for r in range(NR):
            y = YTOP + (r + .5) * RH + 42
            c.drawRRect(rr(X0 - 18, y, X1 + 18, y + 11, 3), lin(0, y, 0, y + 11, [WOOD_HI, WOOD, WOOD_LO]))
            c.drawRect(skia.Rect(X0 - 18, y + 11, X1 + 18, y + 17), P_((0, 0, 0), .25))
        for g in G:
            cx, cy = g["cx"], g["cy"]
            bp_ = bowl_path(cx, cy)
            c.save(); c.clipPath(bp_, doAntiAlias=True)
            c.drawRect(skia.Rect(cx - BR, cy + WTOP, cx + BR, cy + BR),
                       lin(0, cy + WTOP, 0, cy + 44, [WAT_HI, WAT, WAT_LO], [0, .4, 1], alphas=[.95, .95, .95]))
            c.drawRect(skia.Rect(cx - BR, cy + WTOP, cx + BR, cy + WTOP + 2.5), P_(GL, .35))
            # pebbles
            prng = np.random.default_rng(g["i"] * 31 + g["r"] * 7)
            for k in range(13):
                px = cx + prng.uniform(-34, 34); py = cy + 38 + prng.uniform(-3, 4)
                c.drawCircle(px, py, prng.uniform(3, 5.5), P_((.62, .56, .48) if k % 3 else (.80, .70, .55), .9))
            c.restore()
    return base.makeImageSnapshot()

def glass_front(c, g):
    cx, cy = g["cx"], g["cy"]
    bp_ = bowl_path(cx, cy)
    c.drawPath(bp_, S_(GL, .42, 2.2))
    rx = math.sqrt(BR * BR - NECK * NECK)
    c.drawOval(skia.Rect(cx - rx, cy + NECK - 3.5, cx + rx, cy + NECK + 3.5), S_(GL, .55, 2.2))
    # highlight arc
    p = skia.Path(); p.addArc(skia.Rect(cx - BR + 7, cy - BR + 7, cx + BR - 7, cy + BR - 7), 195, 45)
    c.drawPath(p, S_((1, 1, 1), .32, 3.5))
    c.drawCircle(cx + 28, cy - 14, 2.5, P_((1, 1, 1), .35))

# fish in local coords: origin = body centre, facing +x
def draw_fish(c, wag, blink):
    # tail (fan) with wag
    c.save(); c.translate(-15, 0); c.rotate(wag * 22)
    p = skia.Path(); p.moveTo(2, 0)
    p.cubicTo(-8, -6, -14, -17, -22, -16); p.cubicTo(-17, -6, -17, 6, -22, 16); p.cubicTo(-14, 17, -8, 6, 2, 0)
    c.drawPath(p, lin(0, -16, 0, 16, [FIN, FISH, FIN]))
    c.drawPath(p, S_(FISH_LO, .55, 1.2))
    for yy in (-9, 0, 9):
        c.drawLine(-3, yy * .3, -17, yy, S_(FISH_LO, .35, 1.0))
    c.restore()
    # dorsal fin
    p = skia.Path(); p.moveTo(-8, -10); p.cubicTo(-4, -20, 6, -20, 9, -10); p.close()
    c.drawPath(p, P_(FIN, .95))
    # belly fin
    p = skia.Path(); p.moveTo(-2, 9); p.cubicTo(0, 16, 6, 16, 7, 9); p.close()
    c.drawPath(p, P_(FIN, .9))
    # body
    body = skia.Rect(-19, -12, 19, 12)
    c.drawOval(body, lin(0, -12, 0, 12, [FISH_HI, FISH, FISH_LO], [0, .5, 1]))
    c.drawOval(body, S_(FISH_LO, .5, 1.2))
    # gill + scale hint
    p = skia.Path(); p.addArc(skia.Rect(2, -8, 12, 8), 120, 120); c.drawPath(p, S_(FISH_LO, .55, 1.4))
    c.drawOval(skia.Rect(-10, -9, 4, -4), P_((1, 1, 1), .25))
    # side fin
    p = skia.Path(); p.moveTo(2, 3); p.cubicTo(-4, 4, -6, 9, -2, 10); p.close()
    c.drawPath(p, P_(FIN, .9))
    # eye + mouth
    if blink:
        c.drawLine(8.5, -3.5, 14.5, -3.5, S_((.1, .05, .02), .9, 1.8))
    else:
        c.drawCircle(11.5, -3.5, 4.3, P_(CR_HI)); c.drawCircle(12.6, -3.5, 2.3, P_((.03, .02, .02)))
        c.drawCircle(13.3, -4.4, .8, P_((1, 1, 1)))
    c.drawCircle(19.0, 2.0, 1.6, P_(FISH_LO))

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
            xo, face, wsp, kind, bub = state(g, t)
            cx, cy = g["cx"], g["cy"]
            bob = 3.0 * math.sin(2 * math.pi * .55 * g["wf"] * t + g["bob"])
            wag = math.sin(2 * math.pi * wsp * 1.6 * g["wf"] * t + g["ph"])
            blink = ((t - g["blink"]) % 3.1) < .12
            c.save(); c.clipPath(bowl_path(cx, cy), doAntiAlias=True)
            c.clipRect(skia.Rect(cx - BR, cy + WTOP + 2, cx + BR, cy + BR))
            fy = cy + 4 + bob
            # bubbles (decoy BUBBLE + idle tiny bubbles)
            if bub > 0:
                q = bub
                if q < 1:
                    c.drawCircle(cx + face * 22, fy - 2, 1.5 + 4.5 * q, S_((1, 1, 1), .7, 1.4))
                else:
                    by = fy - 2 - (q - 1) * 90
                    c.drawCircle(cx + 6, by, 6, S_((1, 1, 1), .6 * max(0, 1 - (q - 1)), 1.4))
            c.save()
            c.translate(cx + xo, fy)
            fs = face if abs(face) > .38 else .38 * (1 if face >= 0 else -1)
            c.scale(fs * SC, SC)
            draw_fish(c, wag, blink)
            c.restore()
            c.restore()
            glass_front(c, g)
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb - 4, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def blup(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    f = f0 * 2 * (1 + 1.2 * t / .16)                 # rising bubble pitch
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    return s * np.minimum(1, t * 900) * .4
def swish(f0):
    n = int(.12 * SR); t = np.arange(n) / SR
    s = bp(_cr.standard_normal(n), 900, 3800) * np.sin(np.pi * t / .12) ** 2 * .45
    s += np.sin(2 * np.pi * f0 * 4 * t) * np.exp(-t * 70) * .08
    return s * .32
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for k, s in enumerate(g["segs"]):
            kd = s["kind"]; d = s["t1"] - s["t0"]
            if kd in ("SWIM", "DART", "WIGGLE", "UTURN", "BUBBLE"):
                st = s["t0"] + (.45 * d if kd == "WIGGLE" else 0)
                evs.append((st, ("s", round(f0, 2)), g["cx"], .5))
            if kd == "BACK":
                evs.append((s["t0"], ("s", round(f0 * 1.07, 2)), g["cx"], .5))
            if kd == "rest" and s["f0"] != s["f1"]:
                evs.append((s["t0"] + .2 * d, ("b", round(f0, 2)), g["cx"], .7))
            if kd == "BUBBLE":
                evs.append((s["t0"] + .65 * d, ("b", round(f0 * 1.5, 2)), g["cx"], .6))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = blup(key[1]) if key[0] == "b" else swish(key[1])
        m.add(SND[key], t0, gain * .34 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft aquarium-water bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 70)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "BACK"]
    print(len(G), "goldfish; odd", ODD, "EV", [round(e, 2) for e in EV], "durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[3] != "rest")
        print(f"  at {e:.2f}: {busy}/{len(G)} moving")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_goldfish.mp4"))
