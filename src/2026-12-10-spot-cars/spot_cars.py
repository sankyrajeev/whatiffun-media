"""SPOT IT v3 (18:00, 2026-12-10): WHICH CAR / RUNS THE RED LIGHT?
63 identical pink cartoon cars at 63 traffic lights: 7 columns A-G x 9 rows, every row one city street (side view),
odd rows drive right, even rows drive left (two-way streets). Each cell = one junction: a pole with an overhanging
3-lamp head (red / amber / green), a zebra crossing on the road just past the stop line.
Every light cycles RED -> GREEN -> AMBER 3-4 times per 12 s loop (random phase, +-25% tempo jitter).
On red a car rolls in, brakes (nose dip) and waits at the line; on green it pulls away; on a long green a second car
cruises straight through. So cars are always arriving, waiting, leaving, cruising.
Decoys at the odd one's moments: cars that cruise straight through on GREEN in the cells around it.
ONE (ODD) twice per loop doesn't stop: a car cruises straight through while its light is RED (~0.55 s in view).
Rule type: STARTS EARLY / MOVES WHILE IT SHOULD BE STILL (runs the red).  Accent colour: PINK.  Family: cars at
traffic lights (new).  Arrangement: CITY STREET GRID, alternating directions (new).
Sound: a soft tick on every light change (pentatonic by row, panned by x, density-normalised) and a soft tyre whoosh
as each car passes its pole; the odd one's red-light whoosh is a touch brighter.
Reproduce: python3 spot_cars.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cars"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 138.0, 972.0
YTOP, YBOT = 520.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.7,10.7").split(",")]
SEED = int(os.environ.get("SEED", "2212"))
rng = np.random.default_rng(SEED)

CS = 1.34           # car drawing scale
CL = 64.0 * CS      # car length (~86 px)
XIN = -CWD / 2      # nose x when the car is just fully left of the cell panel
XSTOP = 10.0        # nose at the stop line
XPOLE = 34.0        # light head centre x (just past the stop line)
XOUT = CWD / 2 + CL + 4
ROADY = 30.0        # road surface below cell centre
AMB = .45

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, d=1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
def make_cell(g):
    odd = g["odd"]
    k = 4 if odd else int(rng.choice([3, 4, 4]))
    if odd:
        cyc = [LOOP / k] * k
    else:
        w = rng.uniform(.8, 1.25, k); cyc = list(w / w.sum() * LOOP)
    phases = []   # (t0, t1, colour) colour 0 red 1 green 2 amber
    cars = []     # dict(kind, ...)
    t = 0.0
    for ci, C in enumerate(cyc):
        R = C * (rng.uniform(.36, .46) if not odd else .42)
        Gd = C - R - AMB
        phases += [(t, t + R, 0), (t + R, t + R + Gd, 1), (t + R + Gd, t + C, 0)]   # red / green only
        v = 280 * rng.uniform(.8, 1.2) if not odd else 300
        runner = odd and ci in (1, 3)
        if runner:
            # cruise straight through the middle of the red
            tpass = t + R * .5
            te = tpass - (XPOLE + CL / 2 - XIN) / v
            cars.append(dict(kind="thru", te=te, v=v, run=True, tpass=tpass))
            tdep = None
        else:
            wait = rng.uniform(.10, .35)
            Td = R - wait + AMB * rng.uniform(.3, .6)     # roll in slowly from the amber of the cycle before
            v = 2 * (XSTOP - XIN) / Td
            ta = t + R - Td - wait
            react = rng.uniform(.10, .28)
            tdep = t + R + react
            acc = 1150 * rng.uniform(.85, 1.15)
            cars.append(dict(kind="stop", ta=ta, v=v, Td=Td, tdep=tdep, a=acc,
                             tpass=tdep + math.sqrt(2 * (XPOLE + CL / 2 - XSTOP) / acc)))
        # cars cruising through on green while there is room
        t_free = (tdep + .38) if tdep is not None else (t + R + .05)
        v2 = 240 * rng.uniform(.8, 1.2)
        while True:
            te2 = max(t_free, t + R + .05) + rng.uniform(0, .25)
            tpass2 = te2 + (XPOLE + CL / 2 - XIN) / v2
            if te2 + (CWD / 2 + CL - XIN) / v2 >= t + R + Gd - .06: break     # fully gone before the red
            cars.append(dict(kind="thru", te=te2, v=v2, run=False, tpass=tpass2))
            t_free = te2 + (CL + 14) / v2
        t += C
    assert abs(t - LOOP) < 1e-6
    g["phases"] = phases; g["cars"] = cars
    g["pstart"] = np.array([p[0] for p in phases])

for g in G: make_cell(g)

def car_x(c, t):
    """nose position (cell coords, in travel direction) and pitch (deg, + = nose down) at absolute loop time t."""
    if c["kind"] == "thru":
        ref = c["te"]
        u = ((t - ref + 1.5) % LOOP) - 1.5
        return XIN + c["v"] * u, 0.0
    ref = c["ta"]
    u = ((t - ref + 1.5) % LOOP) - 1.5
    v, Td = c["v"], c["Td"]
    tdep = c["tdep"] - ref
    if u < 0: return XIN + v * u, 0.0
    if u < Td:
        dcl = v / Td
        return XIN + v * u - .5 * dcl * u * u, 2.2 * min(1, u / .15)
    if u < tdep:
        s = u - Td
        return XSTOP, 2.2 * math.exp(-s * 6) * math.cos(s * 22)
    s = u - tdep
    return XSTOP + .5 * c["a"] * s * s, -2.0 * min(1, s / .12) * math.exp(-s * 3)

def light(g, tl):
    k = int(np.searchsorted(g["pstart"], tl, side="right") - 1)
    return g["phases"][k][2]

def set_off(g, tc, target): g["off"] = (target - tc) % LOOP

runs = [c for c in ODDG["cars"] if c.get("run")]
set_off(ODDG, runs[0]["tpass"], EV[0])
for g in G:
    if not g["odd"]: g["off"] = rng.uniform(0, LOOP)

# decoys: cars cruising through on green at the odd one's moments, in nearby cells (not adjacent)
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 4 and abs(g["i"] - ODDG["i"]) <= 4
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]

rng.shuffle(cand)
ci = 0
for e in EV:
    for _ in range(NDEC):
        g = cand[ci]; ci += 1
        th = g["cars"]
        c = th[int(rng.integers(len(th)))]
        g["dec"] = True
        set_off(g, c["tpass"], e + rng.uniform(-.2, .2))
DEC = [g["lab"] for g in G if g.get("dec")]

def cell_state(g, t):
    tl = (t - g["off"]) % LOOP
    L = light(g, tl)
    cs = []
    for c in g["cars"]:
        x, p = car_x(c, tl)
        if XIN - 2 < x < XOUT:
            cs.append((x, p, c.get("run", False)))
    return L, cs

# sanity: no two cars overlap in a cell, nobody (except the odd runner) passes the line on red
def check():
    bad = 0
    for g in G:
        for f in range(0, TOTAL * 4):
            t = f / (FPS * 4)
            L, cs = cell_state(g, t)
            xs = sorted(x for x, _, _ in cs)
            for a, b in zip(xs, xs[1:]):
                if b - a < CL + 6: bad += 1; print("overlap", g["lab"], round(t, 2), xs); break
            for x, p, run in cs:
                if L == 0 and XSTOP + 1 < x < CWD / 2 + CL - 4 and not run:
                    # a car past the line on red that is not the runner = illegal
                    tl = (t - g["off"]) % LOOP
                    print("red-run!", g["lab"], round(t, 2), round(x, 1)); bad += 1; break
    return bad

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(x, y, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CAR RUNS"), os.environ.get("L2", "THE RED LIGHT?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .45, .70)                               # pink accent
CAR_HI, CAR, CAR_LO = (1.0, .70, .84), (.96, .40, .64), (.56, .16, .34)
GLASS_HI, GLASS = (.55, .62, .70), (.12, .15, .20)
TYRE, HUB = (.07, .06, .06), (.85, .68, .38)
ROAD_HI, ROAD, ROAD_LO = (.20, .19, .19), (.13, .12, .12), (.07, .065, .065)
KERB = (.42, .39, .36)
CRM_HI = (1.0, .97, .90)
BGC = (.085, .07, .06)
POLE = (.30, .29, .29)
LAMP = {0: (1.0, .18, .14), 2: (1.0, .70, .12), 1: (.20, 1.0, .45)}
LAMP_OFF = {0: (.25, .07, .06), 2: (.25, .18, .05), 1: (.05, .22, .10)}

CL0 = 64.0
def draw_car(c):
    """car facing +x, tail at x=0, nose at x=CL0, wheels on y=0 (road)."""
    # shadow
    c.drawOval(skia.Rect(-2, -3, CL0 + 2, 4), P_((0, 0, 0), .45))
    body = skia.Path()
    body.moveTo(2, -8); body.lineTo(1, -19); body.cubicTo(1, -23, 4, -24, 9, -24)
    body.lineTo(17, -24); body.cubicTo(21, -34, 26, -37, 32, -37)            # rear pillar up to roof
    body.lineTo(42, -37); body.cubicTo(47, -37, 50, -33, 54, -25)            # roof -> windscreen
    body.cubicTo(60, -24, CL0 - 1, -22, CL0 - 1, -16); body.lineTo(CL0 - 2, -8)
    body.close()
    c.drawPath(body, lin(0, -37, 0, -6, [CAR_HI, CAR, CAR_LO], [0, .45, 1]))
    # windows
    win = skia.Path(); win.moveTo(20, -25); win.cubicTo(23, -32, 27, -34, 32, -34); win.lineTo(41, -34)
    win.cubicTo(45, -34, 48, -30, 51, -25); win.close()
    c.drawPath(win, lin(0, -34, 0, -25, [GLASS_HI, GLASS]))
    c.drawLine(35, -34, 35, -25, S_(CAR_LO, 1, 2.4))
    # waist line + door seam + handle
    c.drawLine(4, -19, CL0 - 3, -19, S_(CAR_HI, .45, 1.2))
    c.drawLine(35, -24, 35, -10, S_(CAR_LO, .7, 1.0))
    c.drawLine(38, -20, 42, -20, S_(CRM_HI, .7, 1.6))
    # bumpers, lights
    c.drawRRect(rr(CL0 - 5, -14, CL0 + 1, -9, 2), P_((.82, .80, .76)))
    c.drawRRect(rr(-1, -14, 5, -9, 2), P_((.82, .80, .76)))
    c.drawRRect(rr(CL0 - 5, -20, CL0 - .5, -16, 2), P_((1, .97, .80)))
    c.drawRRect(rr(.5, -20, 4, -16, 1.5), P_((.95, .15, .12)))
    # roof highlight
    c.drawLine(30, -36, 44, -36, S_((1, 1, 1), .35, 1.6))
    # wheels
    for wx in (14, CL0 - 14):
        c.drawCircle(wx, -7, 8.2, P_(TYRE))
        c.drawCircle(wx, -7, 3.8, P_(HUB))
        c.drawCircle(wx - 1, -8, 1.4, P_((1, 1, 1), .6))

CAR_SPR = None
def car_sprite():
    S = 3
    pad = 10
    w, h = int((CL0 + 2 * pad) * S), int((40 + 2 * pad) * S)
    s = skia.Surface(w, h)
    with s as c:
        c.clear(skia.ColorTRANSPARENT)
        c.scale(S, S); c.translate(pad, 40 + pad - 2)
        draw_car(c)
    return s.makeImageSnapshot(), S, pad

HW, HT = CWD / 2 - 5, RH / 2 - 3      # panel half width / half height (gutter between cells)
HY = -27.0                             # light head centre (relative to cell centre)
def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    rs = np.random.default_rng(7)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for g in G:
            cx, cy = g["cx"], g["cy"]
            ry = cy + ROADY
            panel = rr(cx - HW, cy - HT, cx + HW, cy + HT, 10)
            c.drawRRect(panel, lin(0, cy - HT, 0, cy + HT, [(.13, .11, .10), (.10, .085, .075)]))
            c.save(); c.clipRRect(panel, True)
            # faint skyline behind the street
            x = cx - HW - rs.uniform(0, 20)
            while x < cx + HW:
                bw = rs.uniform(18, 34); bh = rs.uniform(18, 46)
                c.drawRect(skia.Rect(x, ry - 10 - bh, x + bw - 3, ry - 8), P_((.18, .15, .13), .6))
                for wy in np.arange(ry - 6 - bh, ry - 14, 8):
                    for wx in np.arange(x + 3, x + bw - 6, 7):
                        if rs.random() < .25:
                            c.drawRect(skia.Rect(wx, wy, wx + 3, wy + 4), P_((.95, .75, .40), .16))
                x += bw
            # sidewalk + road
            c.drawRect(skia.Rect(cx - HW, ry - 8, cx + HW, ry - 2), P_(KERB, .35))
            c.drawRect(skia.Rect(cx - HW, ry - 2, cx + HW, cy + HT), lin(0, ry - 2, 0, cy + HT, [ROAD_HI, ROAD, ROAD_LO], [0, .4, 1]))
            for k in range(-3, 4):
                xx = cx + k * 30
                c.drawLine(xx, ry + 9, xx + 13, ry + 9, S_(CRM_HI, .14, 1.6))
            # zebra crossing just past the stop line
            lo, hi = cx + XSTOP + 6, cx + XPOLE + 16
            for k in range(4):
                sx = lo + 2 + k * (hi - lo - 4) / 3.4
                p = skia.Path(); p.moveTo(sx, ry - 1); p.lineTo(sx + 5, ry - 1); p.lineTo(sx + 2, ry + 13); p.lineTo(sx - 3, ry + 13); p.close()
                c.drawPath(p, P_(CRM_HI, .5))
            # bold stop line
            c.drawLine(cx + XSTOP + 3, ry - 1, cx + XSTOP + 1, ry + 13, S_(CRM_HI, .95, 3.4))
            # signal pole on the far kerb (behind the cars), straight down from the head
            px = cx + XPOLE + 12
            c.drawLine(px, ry - 5, px, cy + HY, S_(POLE, 1, 4.4))
            c.drawLine(px - 1, ry - 5, px - 1, cy + HY, S_((.55, .53, .50), .45, 1.2))
            c.drawOval(skia.Rect(px - 5, ry - 8, px + 5, ry - 3), P_(POLE))
            c.restore()
            c.drawRRect(panel, S_((.30, .26, .23), .8, 1.4))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 496, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 24, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

def draw_head(c, g, L):
    cx, cy = g["cx"], g["cy"]
    ry = cy + ROADY
    hx, hy = cx + XPOLE, cy + HY
    w, h = 56, 28
    col = LAMP[L]
    lx = {0: hx - 13, 1: hx + 13}
    c.drawCircle(lx[L], hy, 34, rad(lx[L], hy, 34, [col, col], [.45, 0]))
    # light pool on the road at the stop line
    c.drawOval(skia.Rect(cx + XSTOP - 26, ry - 3, cx + XSTOP + 46, ry + 12), rad(cx + XSTOP + 10, ry + 4, 36, [col, col], [.28, 0]))
    c.drawRRect(rr(hx - w / 2, hy - h / 2, hx + w / 2, hy + h / 2, 9), P_((.06, .055, .055)))
    c.drawRRect(rr(hx - w / 2, hy - h / 2, hx + w / 2, hy + h / 2, 9), S_((.50, .47, .44), .9, 1.5))
    for k in (0, 1):
        x = lx[k]
        if k == L:
            c.drawCircle(x, hy, 11, P_(LAMP[k]))
            c.drawCircle(x - 3, hy - 3, 3.8, P_((1, 1, .95), .75))
        else:
            c.drawCircle(x, hy, 10, P_(LAMP_OFF[k]))

BASE = None
def frame(f):
    global BASE, CAR_SPR
    if BASE is None: BASE = static_layer()
    if CAR_SPR is None: CAR_SPR = car_sprite()
    spr, S, pad = CAR_SPR
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        states = [cell_state(g, t) for g in G]
        for g, (L, cs) in zip(G, states):
            cx, cy = g["cx"], g["cy"]
            ry = cy + ROADY
            c.save()
            c.clipRRect(rr(cx - HW, cy - HT, cx + HW, cy + HT, 10), True)
            for (x, p, run) in cs:
                c.save()
                c.translate(cx + x - CL, ry + 1)   # tail position
                c.rotate(p)  # nose-down pitch
                c.scale(CS, CS)
                c.translate(-pad, -(40 + pad - 2))
                c.scale(1 / S, 1 / S)
                c.drawImage(spr, 0, 0, SAMP)
                c.restore()
            c.restore()
        for g, (L, cs) in zip(G, states):
            draw_head(c, g, L)
        yb = 1574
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
def tick(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 38) + .25 * np.sin(2 * np.pi * f0 * 3.01 * t) * np.exp(-t * 70)
    s += bp(_cr.standard_normal(n), 2000, 7000) * np.exp(-t * 160) * .25
    return s * np.minimum(1, t * 1500)
def whoosh(bright=False):
    n = int(.5 * SR); t = np.arange(n) / SR
    env = np.exp(-((t - .2) / .09) ** 2)
    lo, hi = (360, 1700) if not bright else (400, 1950)
    return bp(_cr.standard_normal(n), lo, hi) * env * .9
WH, WHB = whoosh(), whoosh(True)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(7 + (8 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        for (t0, t1, colr) in g["phases"]:
            evs.append(((t0 + g["off"]) % LOOP, ("tick", f0 * (1.0 if colr != 1 else 1.122)), g["cx"]))
        for cc in g["cars"]:
            evs.append(((cc["tpass"] + g["off"] - .2) % LOOP, ("wh", bool(cc.get("run"))), g["cx"] + g["d"] * XPOLE))
    allt = np.sort([e[0] for e in evs])
    for (t0, (kind, p), x) in evs:
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if kind == "tick":
            key = round(p, 2)
            if key not in SND: SND[key] = tick(p)
            m.add(SND[key], t0, .16 / math.sqrt(max(1, dens)), x)
        else:
            m.add(WHB if p else WH, t0, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft city bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 220) ** 2)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .025
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "cars; odd", ODD, "EV", EV, "decoys", DEC)
    for e in EV:
        mv = 0
        for g in G:
            L, cs = cell_state(g, e)
            mv += any(abs(car_x_ - XSTOP) > 1 and XIN < car_x_ < XOUT - CL for car_x_, _, _ in cs)
        L, cs = cell_state(ODDG, e)
        print(f"event {e}: cells with a moving car in view {mv}/{len(G)}; odd light {L} cars {[(round(x), r) for x, _, r in cs]}")
    rw = [round((c['tpass'] + ODDG['off']) % LOOP, 2) for c in ODDG['cars'] if c.get('run')]
    print("odd red-run pole-pass times:", rw)
    if sys.argv[1] == "check":
        print("bad", check())
    elif sys.argv[1] == "preview":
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_cars.mp4"))
