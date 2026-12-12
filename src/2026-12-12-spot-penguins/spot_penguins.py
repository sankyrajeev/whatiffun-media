"""SPOT IT v3 (13:00, 2026-12-12): WHICH PENGUIN / SLIDES UPHILL?
63 identical cartoon PENGUINS (red scarves), each on its own curved snow ramp, in 9 ZIGZAG SLOPE ROWS (7 columns A-G;
even rows climb to the right, odd rows to the left).  Every penguin waddles up its ramp, turns at the top, flops onto its
belly and slides down head first, stands up and goes again - 3-4 times per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: a penguin that SLIPS while climbing and slides back down on its belly (feet
first, still facing uphill), a penguin that HOPS up the ramp, a penguin that lies on its belly at the bottom paddling.
ONE (ODD) twice per loop slides UP its ramp on its belly (~0.5 s) - breaks physics.
Rule type: BREAKS PHYSICS (up vs down).  Accent: CORAL RED.  Family: penguins (new).  Arrangement: ZIGZAG SLOPE ROWS.
Sound: soft snow swish per slide + belly 'thup' per flop (pentatonic by row, panned by x, density-normalised); the odd
one's swish sweeps up instead of down.
Reproduce: python3 spot_penguins.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/peng"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 140.0, 972.0
YTOP, YBOT = 520.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "3.6"))
SEED = int(os.environ.get("SEED", "1212"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.58"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

HW, RISE, BASE_DY = 45.0, 42.0, 40.0
def prof(s):            # ramp height (0..1) at s in 0..1 along the climb
    return s ** 1.45
def dprof(s):
    return 1.45 * max(s, 1e-3) ** .45

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH, dir=1))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# token: (name, dur, u_end, L_end, face_end(+1 = facing uphill), ease, kind)
def tok(name):
    if name == "R": return ["R", rng.uniform(.10, .40), None, 0, 1, "lin", "rest"]
    if name == "W": return ["W", rng.uniform(1.2, 1.9), 1, 0, 1, "lin", "waddle"]
    if name == "P": return ["P", rng.uniform(.25, .55), None, 0, -1, "smooth", "pause"]
    if name == "F": return ["F", .16, None, 1, None, "smooth", "flop"]
    if name == "S": return ["S", rng.uniform(.45, .62), 0, 1, None, "accel", "slide"]
    if name == "U": return ["U", .24, None, 0, 1, "smooth", "stand"]
    if name == "T": return ["T", .16, None, 1, 1, "smooth", "turnbelly"]
    if name == "X": return ["X", XDUR, 1, 1, 1, "smooth", "UPSLIDE"]
    if name == "U2": return ["U2", .24, None, 0, 1, "smooth", "stand"]
    raise KeyError(name)
def special(kind):
    if kind == "slip":
        a = rng.uniform(.45, .7)
        return [["Wa", rng.uniform(.6, .9), a, 0, 1, "lin", "waddle"], ["Fk", .14, None, 1, 1, "smooth", "flop"],
                ["Sk", .42, rng.uniform(.0, .12), 1, 1, "accel", "SLIP"], ["Uk", .24, None, 0, 1, "smooth", "stand"],
                ["Wb", rng.uniform(.5, .8), 1, 0, 1, "lin", "waddle"]]
    if kind == "hop":
        return [["H", rng.uniform(.6, .75), 1, 0, 1, "smooth", "HOP"]]
    if kind == "wriggle":
        return [["B", rng.uniform(.55, .7), None, 1, -1, "lin", "WRIGGLE"]]
SPECIAL_KINDS = ("SLIP", "HOP", "WRIGGLE", "UPSLIDE")

def normal_cycle(sp=None):
    """R W P F S U, optionally with one special"""
    seq = [tok("R")]
    if sp in ("slip",): seq += special("slip")
    elif sp == "hop": seq += special("hop")
    else: seq += [tok("W")]
    seq += [tok("P"), tok("F"), tok("S")]
    if sp == "wriggle": seq += special("wriggle")
    seq += [tok("U")]
    return seq

def compile_seq(seq):
    # scale to LOOP
    tot = sum(t[1] for t in seq)
    sc = LOOP / tot
    segs = []; t = 0.0; u, L, f = 0.0, 0.0, 1.0
    for name, d, ue, Le, fe, ease, kind in seq:
        d2 = d * sc if name not in ("X",) else d
        segs.append(dict(t0=t, t1=t + d2, u0=u, u1=u if ue is None else ue, L0=L, L1=L if Le is None else Le,
                         f0=f, f1=f if fe is None else fe, ease=ease, kind=kind))
        t += d2; s = segs[-1]; u, L, f = s["u1"], s["L1"], s["f1"]
    # absorb the rounding into the last segment
    segs[-1]["t1"] = LOOP
    assert abs(u) < 1e-9 and abs(L) < 1e-9 and f == 1, (u, L, f)
    return segs, sc

def build(g, specials=(), n=None):
    for _ in range(100):
        n_ = n or int(rng.choice([3, 4, 4]))
        seq = []
        sp = list(specials)
        slots = sorted(rng.choice(n_, size=len(sp), replace=False)) if sp else []
        for k in range(n_):
            seq += normal_cycle(sp[slots.index(k)] if k in slots else None)
        segs, sc = compile_seq(seq)
        if .8 <= sc <= 1.25: return segs
    return segs

def odd_build():
    for _ in range(200):
        seq = (normal_cycle()[:-1] + [tok("T"), tok("X"), tok("U2"), tok("P"), tok("F"), tok("S"), tok("U")]
               + normal_cycle()[:-1] + [tok("T"), tok("X"), tok("U2"), tok("P"), tok("F"), tok("S"), tok("U")])
        segs, sc = compile_seq(seq)
        xs = [s for s in segs if s["kind"] == "UPSLIDE"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.2 <= gap <= 6.8: return segs
    return segs

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]

def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

# odd
osegs = odd_build()
c0 = center_of(osegs, "UPSLIDE")
ODDG["segs"] = roll(osegs, EV0 - c0[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "UPSLIDE")])

# decoys: near the odd one (within 3 cells) but not in the 8 cells around it
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
kinds = ["slip", "hop", "wriggle", "slip", "hop", "slip"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build(g, [kind])
    kk = {"slip": "SLIP", "hop": "HOP", "wriggle": "WRIGGLE"}[kind]
    g["segs"] = roll(segs, e - center_of(segs, kk)[0])
    DEC.append((g["lab"], kind, round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = []
    if rng.random() < RAND_SPECIAL:
        sp = [str(rng.choice(["slip", "hop", "wriggle", "hop"]))]
    segs = build(g, sp)
    # random specials must stay clear of the odd one's moments
    for _ in range(100):
        off = rng.uniform(0, LOOP)
        rs = roll(segs, off)
        bad = False
        for kk in ("SLIP", "HOP", "WRIGGLE"):
            for c in center_of(rs, kk):
                if any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0 for e in EV): bad = True
        if not bad: break
    g["segs"] = rs
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]

def ease(e, s):
    if e == "lin": return s
    if e == "smooth": return s * s * (3 - 2 * s)
    if e == "accel": return s ** 1.7
    return s

def state(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:   # wrap check (segment crossing the seam)
        k2 = (k - 1) % len(g["segs"]); s = g["segs"][k2]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    x = min(1, max(0, (tt - s["t0"]) / d))
    e = ease(s["ease"], x)
    u = s["u0"] + (s["u1"] - s["u0"]) * e
    L = s["L0"] + (s["L1"] - s["L0"]) * (x * x * (3 - 2 * x))
    f = s["f0"] + (s["f1"] - s["f0"]) * (x * x * (3 - 2 * x))
    return u, L, f, s["kind"], x, tt - s["t0"]

def ground(g, u):
    xl, xr = g["cx"] - HW, g["cx"] + HW
    base = g["cy"] + BASE_DY
    s = .12 + .70 * u
    if g["dir"] > 0: x = xl + s * (xr - xl)
    else: x = xr - s * (xr - xl)
    y = base - RISE * prof(s)
    # tangent angle in +x screen frame
    dy_dx = -RISE * dprof(s) / (xr - xl) * g["dir"]
    return x, y, math.degrees(math.atan(dy_dx))

def pose(g, t):
    u, L, f, kind, x, el = state(g, t)
    gx, gy, th = ground(g, u)
    face = f * g["dir"]           # +1 = facing screen right
    sway = 0.0; lift = 0.0; flap = 0.0
    if kind == "waddle":
        ph = 2 * math.pi * 3.2 * el
        sway = 8 * math.sin(ph); lift = 2.2 * abs(math.sin(ph)); flap = 18 + 10 * math.sin(ph)
    elif kind == "HOP":
        lift = 20 * abs(math.sin(3 * math.pi * x)); flap = 40 * abs(math.sin(3 * math.pi * x))
    elif kind == "pause":
        flap = 25 * abs(math.sin(2 * math.pi * 2.5 * el))
    elif kind == "WRIGGLE":
        sway = 5 * math.sin(2 * math.pi * 5 * el); flap = 45 * abs(math.sin(2 * math.pi * 4 * el))
    elif kind in ("slide", "SLIP", "UPSLIDE"):
        flap = 60
    h = 35 * (1 - L) + 15 * L
    rad_ = math.radians(th)
    nx, ny = math.sin(rad_) * L, -(math.cos(rad_) * L + (1 - L))
    nn = math.hypot(nx, ny); nx, ny = nx / nn, ny / nn
    cx, cy = gx + nx * h, gy + ny * h - lift
    rot = th * L + sway * (1 - L)
    return cx, cy, rot, face, L, flap, kind, u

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
L1, L2 = os.environ.get("L1", "WHICH PENGUIN"), os.environ.get("L2", "SLIDES UPHILL?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .45, .38)
SC_HI, SC, SC_LO = (1.0, .55, .47), (.90, .22, .18), (.55, .08, .07)
BK_HI, BK, BK_LO = (.26, .30, .38), (.10, .12, .17), (.03, .035, .06)
WH_HI, WH_LO = (1.0, .99, .96), (.80, .84, .88)
OR_HI, OR, OR_LO = (1.0, .78, .35), (1.0, .55, .12), (.75, .32, .04)
SN_HI, SN_MID, SN_LO = (.98, .99, 1.0), (.84, .90, .97), (.55, .66, .80)

def draw_penguin(c, flap):
    # centred at the body centre, facing +x, upright; feet at y=+34, head top at y=-38
    c.drawOval(skia.Rect(-2, 29, 11, 36), P_(OR_LO))
    c.drawOval(skia.Rect(6, 29, 20, 36), lin(0, 29, 0, 36, [OR_HI, OR]))
    c.drawOval(skia.Rect(-19, -22, 18, 33), lin(-19, 0, 18, 0, [BK_LO, BK, BK_HI], [0, .55, 1]))
    c.drawOval(skia.Rect(-3, -12, 17, 30), lin(0, -12, 0, 30, [WH_HI, WH_LO]))
    c.drawCircle(3, -23, 15, lin(-12, -38, 18, -8, [BK_HI, BK, BK_LO], [0, .5, 1]))
    c.drawOval(skia.Rect(6, -30, 17, -15), P_(WH_HI, .95))
    c.drawCircle(11.5, -25, 2.9, P_((.05, .05, .07)))
    c.drawCircle(12.5, -26.2, 1.0, P_((1, 1, 1), .9))
    bk = skia.Path(); bk.moveTo(15, -25); bk.lineTo(28, -21); bk.lineTo(15, -17.5); bk.close()
    c.drawPath(bk, lin(15, -25, 15, -17, [OR_HI, OR, OR_LO], [0, .5, 1]))
    # scarf
    c.drawRRect(rr(-17, -12, 17, -5, 3.5), lin(0, -12, 0, -5, [SC_HI, SC, SC_LO], [0, .5, 1]))
    tail = skia.Path(); tail.moveTo(-12, -9); tail.cubicTo(-22, -6, -26, 2, -28, 9); tail.lineTo(-21, 10)
    tail.cubicTo(-19, 3, -16, -2, -8, -6); tail.close()
    c.drawPath(tail, lin(-28, -9, -8, 10, [SC, SC_LO]))
    # flipper (pivot at shoulder)
    c.save(); c.translate(-5, -6); c.rotate(-flap)
    fl = skia.Path(); fl.moveTo(-3, 0); fl.cubicTo(-9, 12, -8, 26, -2, 30); fl.cubicTo(4, 22, 5, 10, 3, 0); fl.close()
    c.drawPath(fl, lin(-9, 0, 5, 30, [BK_HI, BK_LO])); c.restore()
    c.drawOval(skia.Rect(-10, -14, 0, 8), P_((1, 1, 1), .06))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 500, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            xl, xr = g["cx"] - HW, g["cx"] + HW
            base = g["cy"] + BASE_DY
            p = skia.Path()
            N = 24
            pts = []
            for k in range(N + 1):
                s_ = k / N
                x = xl + s_ * (xr - xl) if g["dir"] > 0 else xr - s_ * (xr - xl)
                pts.append((x, base - RISE * prof(s_)))
            p.moveTo(*pts[0])
            for q in pts[1:]: p.lineTo(*q)
            hx = pts[-1][0]
            p.lineTo(hx, base + 6); p.lineTo(pts[0][0], base + 6); p.close()
            c.drawPath(p, lin(0, base - RISE, 0, base + 6, [SN_HI, SN_MID, SN_LO], [0, .45, 1]))
            # cliff face shade at the high end
            cl = skia.Path(); cl.moveTo(hx, base - RISE); cl.lineTo(hx, base + 6)
            cl.lineTo(hx - 7 * g["dir"], base + 6); cl.lineTo(hx - 7 * g["dir"], base - RISE + 4); cl.close()
            c.drawPath(cl, P_(SN_LO, .55))
            ln = skia.Path(); ln.moveTo(*pts[0])
            for q in pts[1:]: ln.lineTo(*q)
            c.drawPath(ln, S_((1, 1, 1), .9, 2.0))
            # little snow lip at the bottom
            c.drawOval(skia.Rect(pts[0][0] - 10, base - 3, pts[0][0] + 10, base + 6), P_(SN_MID, .9))
        for r in range(NR):
            base = YTOP + (r + .5) * RH + BASE_DY
            c.drawRRect(rr(X0 - 6, base + 5, X1 + 6, base + 12, 3.5), P_((.10, .16, .24), .9))
            c.drawLine(X0, base + 6, X1, base + 6, S_((.55, .72, .88), .45, 1.2))
    return s.makeImageSnapshot()

PSPR = {}
def peng_sprite(flap_q):
    if flap_q not in PSPR:
        sc = 4
        s = skia.Surface(100 * sc, 100 * sc)
        with s as c:
            c.clear(skia.ColorTRANSPARENT); c.scale(sc, sc); c.translate(50, 50); draw_penguin(c, flap_q)
        PSPR[flap_q] = s.makeImageSnapshot()
    return PSPR[flap_q]

def blit_peng(c, flap):
    q = int(round(flap / 5.0)) * 5
    spr = peng_sprite(q)
    c.save(); c.scale(.25, .25)
    c.drawImageRect(spr, skia.Rect(-200, -200, 200, 200), SAMP)
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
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
            cx, cy, rot, face, L, flap, kind, u = pose(g, t)
            # shadow
            gx, gy, th = ground(g, u)
            c.drawOval(skia.Rect(gx - 16 - 10 * L, gy - 3, gx + 16 + 10 * L, gy + 3), P_((.2, .3, .45), .28))
            c.save(); c.translate(cx, cy); c.rotate(rot)
            fs = (1 if face >= 0 else -1) * max(abs(face), .7)
            c.scale(fs, 1); c.rotate(90 * L)
            blit_peng(c, flap); c.restore()
            # snow spray while sliding on the belly
            if kind in ("slide", "SLIP", "UPSLIDE") and L > .7:
                st = state(g, t)
                for kk in range(6):
                    ph = (t * 4.0 + kk / 6.0) % 1
                    trail = -face  # spray behind the direction of travel
                    mv = 1 if kind == "UPSLIDE" else 1
                    sx = gx + trail * (14 + 26 * ph) * (1 if kind != "SLIP" else -1)
                    sy = gy - 4 - 14 * ph * (1 - ph) * 4 + (kk % 3) * 2
                    c.drawCircle(sx, sy, 2.4 - 1.2 * ph, P_((1, 1, 1), .75 * (1 - ph)))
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
def swish(dur, up=False):
    n = int((dur + .15) * SR); t = np.arange(n) / SR
    noise = _cr.standard_normal(n)
    a = bp(noise, 1500, 4500); b = bp(noise, 500, 1500)
    k = np.clip(t / dur, 0, 1)
    mix = (k if up else 1 - k)
    s = a * (.35 + .65 * mix) + b * (.35 + .65 * (1 - mix))
    env = np.minimum(1, t * 40) * np.where(t < dur, 1, np.exp(-(t - dur) * 30))
    return s * env * .22
def thup(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * (1 + .4 * np.exp(-t * 40)) * t) * np.exp(-t * 22)
    s += bp(_cr.standard_normal(n), 200, 1200) * np.exp(-t * 70) * .25
    return s * np.minimum(1, t * 800) * .7
def pat(f0):
    n = int(.12 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 60) * .35
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for s in g["segs"]:
            if s["kind"] == "flop": evs.append((s["t1"], ("t", round(f0, 2)), g["cx"], .9))
            if s["kind"] in ("slide", "SLIP"): evs.append((s["t0"], ("s", round(s["t1"] - s["t0"], 2), False), g["cx"], .8))
            if s["kind"] == "UPSLIDE": evs.append((s["t0"], ("s", round(s["t1"] - s["t0"], 2), True), g["cx"], .8))
            if s["kind"] == "HOP":
                for q in range(3): evs.append((s["t0"] + (q + 1) * (s["t1"] - s["t0"]) / 3, ("p", round(f0, 2)), g["cx"], .7))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            if key[0] == "t": SND[key] = thup(key[1])
            elif key[0] == "p": SND[key] = pat(key[1])
            else: SND[key] = swish(key[1], key[2])
        m.add(SND[key], t0, gain * .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft wind bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .03
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "UPSLIDE"]
    print(len(G), "penguins; odd", ODD, "EV", [round(e, 2) for e in EV], "upslide durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[3] not in ("rest",))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_penguins.mp4"))
