"""SPOT IT v3 (10:00, 2026-12-05): WHICH HAMSTER / RUNS BACKWARDS?
61 identical hamsters in brass hamster wheels on an ARCHED PET-SHOP WALL: 7 columns A-G x 9 rows, the two top corner
cells left empty, every row on its own walnut shelf with sawdust.  Every hamster runs in bursts (its wheel spins
clockwise, 0.8-1.4 rev/s, +-25% speed jitter, random phase), then stops dead: the wheel carries it up the back of the
wheel and it swings back down (the wheel rocks backwards, legal), sits for a moment, and sprints off again.
ONE hamster (ODD) RUNS BACKWARDS: twice per loop, for ~0.55 s, it keeps running facing right but its legs go the other
way and its wheel spins hard the WRONG way (anticlockwise, ~1.1 rev/s).  At those moments 8 decoys nearby (4 per
moment) are swinging back after a stop (their wheels also turn anticlockwise, slower, hamster tumbling) and 3 sprint
off.  Rule type: WRONG WAY.  Sound: a soft wire tick each time a wheel's amber rung passes the top (pentatonic by row,
panned by x, density-normalised), a little squeak on every start, a soft thump on every stop; the odd one's ticks
while reversing are 4% brighter.  12 s seamless loop.
Reproduce: python3 spot_hamsters.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/ham"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "120"))
RP = float(os.environ.get("RP", "110"))
SC = float(os.environ.get("SC", "1.1"))
Y0 = float(os.environ.get("Y0", "570"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "6")))
NDEC = int(os.environ.get("NDEC", "4"))
EV = [float(x) for x in os.environ.get("EV", "5.6,10.7").split(",")]
RW = 45.0 * SC          # wheel outer radius
RI = 39.0 * SC          # inner running surface
REV = float(os.environ.get("REV", "1.1"))      # odd one's backwards speed (rev/s)
OHW = float(os.environ.get("OHW", "0.27"))     # half-width of the odd reversal (s)
HSC = float(os.environ.get("HSC", "1.35"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1205")))
EMPTY = {(0, 0), (NC - 1, 0)}     # arched top: the two top corners stay empty

def col_x(i): return 560 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
STOP = 1.45                      # stop + swing-back segment length
OMP = 2 * math.pi / 0.95         # swing frequency when carried up
KD = 2.4                         # swing damping

G = []
for r in range(NR):
    for i in range(NC):
        if (i, r) in EMPTY: continue
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]

def build(g, t0, sp, pin_stop=None):
    """segments RUN(D) -> STOP -> REST(R) -> ..., summing to LOOP.  mode 0 run, 1 stop/swing, 2 rest"""
    n = 3
    D = rng.uniform(1.2, 2.3, n) * sp
    R = rng.uniform(.35, .9, n) * sp
    free = LOOP - n * STOP
    k = free / (D.sum() + R.sum()); D *= k; R *= k
    mode = np.zeros(NS, int); u = np.zeros(NS); dur = np.ones(NS)
    if pin_stop is not None: t0 = pin_stop - D[0]
    t = t0; g["starts"], g["stops"] = [], []
    for j in range(n):
        for m, L in ((0, D[j]), (1, STOP), (2, R[j])):
            a = int(round((t % LOOP) * RES)); nn = int(round(L * RES))
            idx = (a + np.arange(nn)) % NS
            mode[idx] = m; u[idx] = np.arange(nn) / RES; dur[idx] = L
            if m == 0: g["starts"].append(t % LOOP)
            if m == 1: g["stops"].append(t % LOOP)
            t += L
    g["mode"], g["u"], g["dur"] = mode, u, dur

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_swing = cand[:NDEC * len(EV)]
dec_go = cand[NDEC * len(EV):NDEC * len(EV) + 3 * len(EV)]
for g in G:
    sp = rng.uniform(.8, 1.2); g["sp"] = sp
    g["w"] = 2 * math.pi * rng.uniform(.85, 1.35) / sp
    if g["odd"]:
        # stops placed well away from the events: runs cover EV +- 0.6
        build(g, 0, sp, pin_stop=EV[0] + .75); g["dec"] = "odd"
        ok = all(g["mode"][int(round(((e + d) % LOOP) * RES)) % NS] == 0 for e in EV for d in (-.45, 0, .45))
        tries = 0
        while not ok and tries < 200:
            build(g, 0, sp, pin_stop=EV[0] + .75 + rng.uniform(0, .3)); tries += 1
            ok = all(g["mode"][int(round(((e + d) % LOOP) * RES)) % NS] == 0 for e in EV for d in (-.45, 0, .45))
        assert ok, "odd schedule"
        continue
    if g in dec_swing:
        e = EV[dec_swing.index(g) % len(EV)] + rng.uniform(-.12, .12)
        build(g, 0, sp, pin_stop=e - .3); g["dec"] = "swing"      # swinging back at e
    elif g in dec_go:
        e = EV[dec_go.index(g) % len(EV)] + rng.uniform(-.15, .1)
        build(g, 0, sp, pin_stop=e - .3 - STOP - .4 * sp); g["dec"] = "go"
    else:
        build(g, rng.uniform(0, LOOP), sp)

def ramp(x): return np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def plateau(t, c, hw, edge=.09):
    d = (t - c + LOOP / 2) % LOOP - LOOP / 2
    return ramp((hw - np.abs(d)) / edge + 0) if edge else (np.abs(d) < hw).astype(float)

for g in G:
    m, u, D = g["mode"], g["u"], g["dur"]
    w = g["w"] * (1 + .12 * np.sin(TT * 2 * math.pi / 4 + rng.uniform(0, 6)))
    run = (m == 0).astype(float)
    # spin up over 0.25 s at the start of each run
    spd = w * run * ramp(u / .25)
    rev = np.zeros(NS)
    if g["odd"]:
        rev = sum(plateau(TT, e, OHW) for e in EV)
        spd = spd * (1 - rev) - 2 * math.pi * REV * rev
    g["rev"] = rev
    th = np.cumsum(spd) / RES
    tot = th[-1]
    k = max(1, round(tot / (2 * math.pi))) * 2 * math.pi
    sc = k / tot
    spd *= sc; th *= sc
    # carried-up swing after each stop: psi (position of hamster on the wheel, + = up the back/left side)
    psi = np.zeros(NS)
    s = m == 1
    v0 = np.zeros(NS)
    # speed just before the stop
    for st in g["stops"]:
        a = int(round(st * RES)) % NS
        v = spd[(a - 2) % NS]
        nn = int(round(STOP * RES))
        uu = np.arange(nn) / RES
        taper = np.clip((STOP - uu) / .35, 0, 1)
        A = v / OMP
        idx = (a + np.arange(nn)) % NS
        psi[idx] = A * np.exp(-KD * uu) * np.sin(OMP * uu) * taper
    g["psi"] = psi
    g["th"] = th + psi + rng.uniform(0, 2 * math.pi)
    g["spd"] = spd
    # leg phase: runs with the wheel speed (backwards when reversing)
    g["leg"] = np.cumsum(np.where(m == 0, spd * 2.2, 0)) / RES + rng.uniform(0, 6)

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])
def sampi(arr, t): return arr[int(round(t * RES)) % NS]

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH HAMSTER"), os.environ.get("L2", "RUNS BACKWARDS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
PINK = (.93, .58, .55)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL, WAL_HI, WAL_LO = (.36, .22, .12), (.52, .34, .19), (.18, .11, .06)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        for r in range(NR):
            yy = row_y(r)
            text(c, str(r + 1), x0 - 8, yy + 11, F_AX, AMBER, .9, align="right")
            ia = 1 if r == 0 else 0
            ib = NC - 2 if r == 0 else NC - 1
            xa, xb = col_x(ia) - CP / 2 + 4, col_x(ib) + CP / 2 - 4
            # warm cubby back
            c.drawRRect(rr(xa, yy - RP / 2 + 3, xb, yy + RP / 2 - 3, 12),
                        lin(0, yy - RP / 2, 0, yy + RP / 2, [(.11, .08, .06), (.07, .05, .04)]))
            # walnut shelf + sawdust
            fy = yy + RW + 6
            c.drawRRect(rr(xa, fy, xb, fy + 9, 3), lin(0, fy, 0, fy + 9, [WAL_HI, WAL, WAL_LO]))
            rs = np.random.default_rng(r + 7)
            for _ in range(int((xb - xa) / 3)):
                px = rs.uniform(xa + 4, xb - 4); py = fy - rs.uniform(0, 3.5)
                c.drawCircle(px, py, rs.uniform(.9, 2.0), P_(mixc(CRM, AMB, rs.uniform(0, .6)), rs.uniform(.35, .75)))
            # stands (static): two splayed legs from hub to shelf, drawn behind the wheel
            for i in range(NC):
                if (i, r) in EMPTY: continue
                cx = col_x(i)
                for sd in (-1, 1):
                    c.drawLine(cx, yy, cx + sd * 24 * SC, fy, S_(BRASS_LO, 1, 5 * SC))
                    c.drawLine(cx, yy, cx + sd * 24 * SC, fy, S_(BRASS, .9, 2.6 * SC))
                c.drawOval(skia.Rect(cx - 30 * SC, fy - 2, cx + 30 * SC, fy + 3), P_((0, 0, 0), .35))
        # corner plaques: little brass paw prints in the empty cells
        for (i, r) in EMPTY:
            cx, cy = col_x(i), row_y(r)
            for (dx, dy, rr_) in ((0, 6, 9), (-11, -8, 4.5), (-4, -14, 4.5), (4, -14, 4.5), (11, -8, 4.5)):
                c.drawCircle(cx + dx, cy + dy, rr_, P_(BRASS, .22))
    return s.makeImageSnapshot()

def draw_wheel(c, g, t):
    cx, cy = g["x"], g["y"]
    th = samp(g["th"], t)
    spd = samp(g["spd"], t) + (samp(g["th"], t + .02) - samp(g["th"], t - .02)) / .04 * (samp(g["psi"], t) != 0)
    # back disc
    c.drawCircle(cx, cy, RW - 1, rad(cx, cy - 10, RW, [(.20, .15, .10), (.10, .07, .05)], [1, 1]))
    c.save(); c.translate(cx, cy); c.rotate(math.degrees(th))
    # motion ghosts of the spokes
    gh = min(1, abs(spd) / (2 * math.pi * 1.0))
    for k in range(6):
        a = k * math.pi / 3
        if gh > .05:
            for j in (1, 2, 3):
                b = a - math.copysign(1, spd) * j * .09 * gh
                c.drawLine(0, 0, RI * math.cos(b), RI * math.sin(b), S_(BRASS, .16 * gh * (4 - j) / 3, 3.2 * SC))
        c.drawLine(0, 0, RI * math.cos(a), RI * math.sin(a), S_(BRASS_HI if k == 0 else BRASS, .95, 2.6 * SC))
    # rim (two rings) + rungs
    c.drawCircle(0, 0, RW - 2 * SC, S_(BRASS_LO, 1, 4.5 * SC))
    c.drawCircle(0, 0, RW - 2 * SC, S_(BRASS_HI, .85, 2.2 * SC))
    c.drawCircle(0, 0, RI, S_(BRASS, .9, 1.6 * SC))
    for k in range(20):
        a = k * 2 * math.pi / 20
        ca, sa = math.cos(a), math.sin(a)
        col, wd = (AMB_HI, 4.2 * SC) if k == 0 else (CRM, 1.8 * SC)
        c.drawLine(RI * ca, RI * sa, (RW - 2) * ca, (RW - 2) * sa, S_(col, .95, wd))
    c.restore()
    # hub
    c.drawCircle(cx, cy, 6 * SC, rad(cx - 2, cy - 2, 7 * SC, [BRASS_HI, BRASS, BRASS_LO], [1, 1, 1]))
    c.drawCircle(cx, cy, 2.2 * SC, P_(AMB_LO))

def draw_hamster(c, g, t):
    m = sampi(g["mode"], t); u = samp(g["u"], t); psi = samp(g["psi"], t)
    rev = samp(g["rev"], t); spd = samp(g["spd"], t)
    leg = samp(g["leg"], t)
    running = m == 0 and abs(spd) > .5
    pos = psi if m == 1 else (-.13 * min(1, spd / 7) if m == 0 else 0)
    if rev > 0: pos = .10 * rev
    curl = 0.0
    if m == 1: curl = min(1, u / .12) * (1 - min(1, max(0, (u - 1.0) / .3)))
    bob = 1.4 * math.sin(leg * 2) if running else (.6 * math.sin(t * 9 + g["x"]) if m == 2 else 0)
    c.save(); c.translate(g["x"], g["y"]); c.rotate(math.degrees(pos)); c.translate(0, RI - 2)
    c.scale(SC * HSC, SC * HSC)
    # legs (behind body)
    LEG = (.62, .40, .34)
    for (lx, ph0) in ((-9, 0), (9, math.pi)):
        for side in (0, 1):
            ph = leg + ph0 + side * math.pi * .5
            sw = (math.sin(ph) * 5.0) if running else 0
            ext = 1 - .55 * curl
            c.drawLine(lx + side * 2, -5 + bob * .3, lx + side * 2 + sw * ext, -1 + 3 * curl * -1, S_(LEG, .95 - .35 * side, 3.6))
    c.translate(0, bob * .5 - 1)
    # body + head (one rounded shape), facing +x
    b1 = skia.Path(); b1.addOval(skia.Rect(-20, -27 + 3 * curl, 15, -2))
    b2 = skia.Path(); b2.addCircle(12 - 3 * curl, -15, 10.5)
    body = skia.Op(b1, b2, skia.PathOp.kUnion_PathOp)
    c.drawPath(body, lin(0, -27, 0, -1, [AMB_HI, AMB, (.78, .44, .16)], [0, .55, 1]))
    c.drawOval(skia.Rect(-12, -11, 14, -1), P_(CRM_HI, .95))          # cream belly
    c.drawCircle(15 - 3 * curl, -12, 6.5, P_(CRM_HI, .95))             # cream cheek/muzzle
    c.drawPath(body, S_(AMB_LO, .55, 1.1))
    # ear, eye, nose, tail
    ex = 8 - 3 * curl
    c.drawCircle(ex, -26, 5.2, P_(AMB)); c.drawCircle(ex, -26, 3.0, P_(PINK))
    c.drawCircle(17 - 3 * curl, -18, 2.6, P_((.06, .04, .03)))
    c.drawCircle(17.8 - 3 * curl, -18.9, .9, P_((1, 1, 1), .9))
    c.drawCircle(23 - 3 * curl, -13, 2.0, P_(PINK))
    c.drawLine(22 - 3 * curl, -12, 29 - 3 * curl, -14, S_(CRM, .5, .8)); c.drawLine(22 - 3 * curl, -11, 29 - 3 * curl, -9, S_(CRM, .5, .8))
    c.drawCircle(-20, -12, 2.4, P_(PINK, .9))
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), Y0 - RP / 2 - 14, F_AX, AMBER, .9)
        for g in G:
            draw_wheel(c, g, t)
            draw_hamster(c, g, t)
        yb = 1574
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 28, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 26, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1638, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def tick(f0, bright=False):
    n = int(.12 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 55) + .35 * np.sin(2 * np.pi * f * 2.9 * t) * np.exp(-t * 90)
    s += bp(_cr.standard_normal(n), 2500, 7000) * np.exp(-t * 400) * .35
    return s * np.minimum(1, t * 4000)
def squeak():
    n = int(.16 * SR); t = np.arange(n) / SR
    f = 1900 + 700 * np.sin(np.pi * t / .16)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .16) ** 2 * .35
def thump():
    n = int(.3 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 140 * t) * np.exp(-t * 28) + bp(_cr.standard_normal(n), 200, 1200) * np.exp(-t * 60) * .4) * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(5 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        th = g["th"]
        # amber rung passes the top: th + (-pi/2 offset) crosses a multiple of 2pi
        q = np.floor((th + math.pi / 2) / (2 * math.pi))
        for k in np.nonzero(np.diff(q) != 0)[0]:
            tk = (k + 1) / RES
            br = g["odd"] and g["rev"][k] > .5
            evs.append((tk, "tick", f0, br, g["x"]))
        for s0 in g["starts"]: evs.append((s0, "squeak", 0, False, g["x"]))
        for s0 in g["stops"]: evs.append((s0, "thump", 0, False, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "tick"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"tick": lambda: tick(p, br), "squeak": squeak, "thump": thump}[kind]()
        dens = np.searchsorted(allt, t0 + .06) - np.searchsorted(allt, t0 - .06)
        gain = {"tick": .30, "squeak": .035, "thump": .16}[kind] / math.sqrt(max(1, dens if kind == "tick" else 1))
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    tt = np.arange(n) / SR
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 2000, 6000) * .006   # faint sawdust rustle
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "hamsters; odd", ODD, "EV", EV)
    print("decoys swing:", [g["lab"] for g in dec_swing], "go:", [g["lab"] for g in dec_go])
    for e in EV:
        k = int(e * RES)
        back = [g["lab"] for g in G if not g["odd"] and (g["th"][(k + 5) % NS] - g["th"][(k - 5) % NS]) < 0]
        runs = sum(1 for g in G if g["mode"][k] == 0)
        print(f"t={e}: wheels turning backwards {len(back)} {back}; running {runs}/{len(G)}")
    print("odd rev speed deg/s", round(float(np.min(np.diff(ODDG['th'])) * RES * 57.3)),
          "max decoy back deg/s", round(float(min(np.min(np.diff(g['th'])) for g in G if not g['odd']) * RES * 57.3)))
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_hamsters.mp4"))
