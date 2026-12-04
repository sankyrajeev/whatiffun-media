"""SPOT IT v3 (15:00, 2026-12-04): WHICH SPINNING TOP / NEVER FALLS?
72 identical wooden spinning tops (lattu: amber + cream painted segments, a brass nail tip, a small knob) on a
CHECKERBOARD MAT: 8 columns A-H x 9 rows, every top on its own walnut/dark tile.  Every top is launched (it hops
upright with a whoosh), spins with a small precession wobble, slows, wobbles wider and wider and TOPPLES onto its side
with a wooden clack and a rattle, lies still, then is launched again: 3-4 cycles per loop, +-25% speed, random phase.
ONE top (ODD) NEVER FALLS: twice per loop it slows and wobbles wide exactly like a top about to fall - and then it
straightens up and speeds back up, never touching the mat.  At those moments 5 decoys wobble wide and DO fall and
5 decoys are launched.  Rule type: NEVER STOPS (never falls).  Sound: a clack + rattle at every fall (pentatonic by
row, panned by x), a soft whoosh at every launch, a tip scrape at every wide wobble (the odd one's 4% brighter), a
faint whirr that follows how many are spinning.  12 s seamless loop.
Reproduce: python3 spot_tops.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tops"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 9
CP = float(os.environ.get("CP", "104"))
RP = float(os.environ.get("RP", "104"))
SC = float(os.environ.get("SC", "1.12"))
Y0 = float(os.environ.get("Y0", "598"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.9,10.2").split(",")]
OW = float(os.environ.get("OW", "0.30"))       # half-width of the odd one's near-fall (s)
AMAX = float(os.environ.get("AMAX", "0.50"))   # widest legal wobble (rad) just before a fall
LIE = 1.22                                     # lean when lying on the mat (rad)
rng = np.random.default_rng(int(os.environ.get("SEED", "1504")))

def col_x(i): return 560 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
LAUNCH, FALL = .30, .26

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      x=col_x(i), y=row_y(r) + 30))          # y = where the tip touches the mat
ODDG = [g for g in G if g["odd"]][0]

def bump(t, c, w):
    d = (t - c + LOOP / 2) % LOOP - LOOP / 2
    u = np.clip(1 - np.abs(d) / w, 0, 1)
    return u * u * (3 - 2 * u)

def cycles(sp, first_spin=None):
    """list of (spin D, rest R) whose cycles (LAUNCH + D + FALL + R) sum to LOOP"""
    n = 3 if rng.uniform() < .55 else 4
    D = rng.uniform(1.5, 2.7, n) * sp
    R = rng.uniform(.6, 1.2, n) * sp
    if first_spin is not None: D[0] = first_spin
    fixed = n * (LAUNCH + FALL)
    free = LOOP - fixed
    # keep D[0] if pinned, scale the rest
    if first_spin is not None:
        k = (free - D[0]) / (D[1:].sum() + R.sum())
        D[1:] *= k; R *= k
    else:
        k = free / (D.sum() + R.sum()); D *= k; R *= k
    return list(zip(D, R))

def build(g, t0, cyc):
    mode = np.zeros(NS, int); u = np.zeros(NS); dur = np.ones(NS)
    t = t0; g["launches"], g["falls"], g["wob"] = [], [], []
    for (D, R) in cyc:
        for m, L in ((3, LAUNCH), (0, D), (1, FALL), (2, R)):
            a = int(round((t % LOOP) * RES)); n = int(round(L * RES))
            idx = (a + np.arange(n)) % NS
            mode[idx] = m; u[idx] = np.arange(n) / RES; dur[idx] = L
            if m == 3: g["launches"].append(t % LOOP)
            if m == 1: g["falls"].append(t % LOOP); g["wob"].append((t - .22) % LOOP)
            t += L
    g["mode"], g["u"], g["dur"] = mode, u, dur

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_fall = cand[:NDEC * len(EV)]
dec_up = cand[NDEC * len(EV):2 * NDEC * len(EV)]
for g in G:
    sp = rng.uniform(.8, 1.2); g["sp"] = sp
    g["w0"] = 2 * math.pi * rng.uniform(1.5, 2.1) / sp * (1 if rng.uniform() < .5 else -1)
    g["side"] = 1 if rng.uniform() < .5 else -1
    if g["i"] == 0: g["side"] = 1
    if g["i"] == NC - 1: g["side"] = -1
    if g["odd"]: continue
    if g in dec_fall:
        e = EV[dec_fall.index(g) % len(EV)] + rng.uniform(-.1, .12)
        D0 = rng.uniform(1.6, 2.3) * sp
        build(g, e + .06 - LAUNCH - D0, cycles(sp, D0)); g["dec"] = "falls"
    elif g in dec_up:
        e = EV[dec_up.index(g) % len(EV)] + rng.uniform(-.12, .1)
        build(g, e - .1, cycles(sp)); g["dec"] = "launch"
    else:
        build(g, rng.uniform(0, LOOP), cycles(sp))

# ---- pass 1: wobble amplitude A, spin rate w, precession rate Om
for g in G:
    w0 = g["w0"]
    if g["odd"]:
        b = sum(bump(TT, e, OW) for e in EV)
        A = .075 + .02 * np.sin(TT * 2 * math.pi / 6 + 1) + (AMAX - .075) * b
        w = w0 * (1 - .62 * b)
        Om = 2 * math.pi * (1.0 + 1.7 * b)
        g["A"], g["w"], g["Om"] = A, w, Om
        g["mode"] = np.zeros(NS, int); g["u"] = np.zeros(NS); g["launches"] = []; g["falls"] = []; g["wob"] = [e - .02 for e in EV]
        continue
    m, u, D = g["mode"], g["u"], g["dur"]
    A = np.zeros(NS); w = np.zeros(NS); Om = np.zeros(NS)
    s = m == 0
    q = u[s] / D[s]
    tail = np.clip((u[s] - (D[s] - .55)) / .55, 0, 1)
    A[s] = .075 + .22 * np.exp(-u[s] / .14) + (AMAX - .075) * tail ** 1.4
    w[s] = w0 * (1 - .45 * q ** 1.6 - .2 * tail)
    Om[s] = 2 * math.pi * (1.0 + 1.7 * tail)
    f = m == 1
    w[f] = w0 * .35 * (1 - u[f] / FALL); Om[f] = 2 * math.pi * 2.7
    l = m == 3
    w[l] = w0; Om[l] = 2 * math.pi
    g["A"], g["w"], g["Om"] = A, w, Om

def loopint(rate, off):
    th = np.cumsum(rate) / RES
    tot = th[-1]
    k = round(tot / (2 * math.pi)) * 2 * math.pi
    if k == 0: k = 2 * math.pi * (1 if tot >= 0 else -1)
    return th * (k / tot) + off

# ---- pass 2: lean (2D), squash, hop
for g in G:
    g["ph"] = loopint(g["w"], rng.uniform(0, 6.28))
    g["pp"] = loopint(g["Om"], rng.uniform(0, 6.28))
    A, pp, m, u = g["A"], g["pp"], g["mode"], g["u"]
    lean = A * np.sin(pp); sq = np.cos(A * np.cos(pp)); hop = np.zeros(NS)
    if not g["odd"]:
        s_ = g["side"]
        for k in range(NS):
            if m[k] == 1:
                k0 = k - int(round(u[k] * RES))
                l0 = A[(k0 - 1) % NS] * math.sin(pp[(k0 - 1) % NS])
                q0 = math.cos(A[(k0 - 1) % NS] * math.cos(pp[(k0 - 1) % NS]))
                p = u[k] / FALL
                lean[k] = l0 + (s_ * LIE - l0) * p * p
                sq[k] = q0 + (1 - q0) * p
            elif m[k] == 2:
                lean[k] = s_ * (LIE - .16 * math.exp(-u[k] / .13) * abs(math.sin(2 * math.pi * 3.2 * u[k])))
                sq[k] = 1
            elif m[k] == 3:
                p = u[k] / LAUNCH
                e = p * p * (3 - 2 * p)
                lean[k] = s_ * LIE * (1 - e)
                sq[k] = 1
                hop[k] = -20 * math.sin(math.pi * min(1, p * 1.15))
    g["lean"], g["sq"], g["hop"] = lean, sq, hop

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])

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
L1, L2 = os.environ.get("L1", "WHICH SPINNING TOP"), os.environ.get("L2", "NEVER FALLS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
RED = (.72, .20, .13)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
T1, T2 = (.30, .19, .11), (.17, .11, .07)

# top profile: h up from the tip (unit px at SC = 1)
HB0, HW, HTOP = 9.0, 46.0, 66.0
def prof(h):
    if h < HB0: return 0.0
    if h <= HW: return 29.0 * ((h - HB0) / (HW - HB0)) ** .72
    v = 1 - ((h - HW) / (HTOP - HW + 4)) ** 2
    return 29.0 * math.sqrt(max(0.0, v))
HS = np.concatenate([np.linspace(HB0, HW, 14), np.linspace(HW, HTOP, 9)[1:]])
RS = np.array([prof(h) for h in HS])
OUTLINE = [(r_, -h) for h, r_ in zip(HS, RS)] + [(-r_, -h) for h, r_ in zip(HS[::-1], RS[::-1])]

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        y0, y1 = row_y(0) - RP / 2, row_y(NR - 1) + RP / 2
        c.drawRRect(rr(x0 - 6, y0 - 6, x1 + 6, y1 + 6, 10), P_((.06, .04, .03)))
        for r in range(NR):
            text(c, str(r + 1), x0 - 14, row_y(r) + 11, F_AX, AMBER, .9, align="right")
            for i in range(NC):
                cx, cy = col_x(i), row_y(r)
                base = T1 if (i + r) % 2 == 0 else T2
                c.drawRect(skia.Rect(cx - CP / 2 + 1, cy - RP / 2 + 1, cx + CP / 2 - 1, cy + RP / 2 - 1),
                           lin(0, cy - RP / 2, 0, cy + RP / 2, [mixc(base, (.6, .45, .3), .18), base, mixc(base, (0, 0, 0), .25)], [0, .5, 1]))
        for i in range(NC + 1):
            xx = x0 + i * CP
            c.drawLine(xx, y0, xx, y1, S_(BRASS, .28, 1.2))
        for r in range(NR + 1):
            yy = y0 + r * RP
            c.drawLine(x0, yy, x1, yy, S_(BRASS, .28, 1.2))
        c.drawRRect(rr(x0 - 6, y0 - 6, x1 + 6, y1 + 6, 10), S_(BRASS_LO, .8, 2))
    return s.makeImageSnapshot()

def sector_path(a1, a2):
    """front-visible part of the body between meridians a1 < a2 (radians, 0 = facing us)"""
    a1 = max(a1, -math.pi / 2); a2 = min(a2, math.pi / 2)
    if a2 <= a1: return None
    p = skia.Path()
    s1, s2 = math.sin(a1), math.sin(a2)
    for k, (h, r_) in enumerate(zip(HS, RS)):
        (p.moveTo if k == 0 else p.lineTo)(r_ * s1, -h)
    for h, r_ in zip(HS[::-1], RS[::-1]):
        p.lineTo(r_ * s2, -h)
    p.close()
    return p

OUT_PATH = skia.Path()
for k, (x_, y_) in enumerate(OUTLINE): (OUT_PATH.moveTo if k == 0 else OUT_PATH.lineTo)(x_, y_)
OUT_PATH.close()

def draw_top(c, g, t):
    lean = samp(g["lean"], t); sq = samp(g["sq"], t); hop = samp(g["hop"], t); ph = samp(g["ph"], t)
    # rest the body on the mat when it leans far: lift so its lowest point sits on the floor
    cl, sl = math.cos(lean), math.sin(lean)
    lift = 0.0
    for (px, py) in OUTLINE[::2]:
        py *= sq
        yy = px * sl + py * cl
        lift = max(lift, yy)
    tipx = g["x"] - math.copysign(1, lean) * 22 * SC * min(1, abs(lean) / LIE) ** 2
    tipy = g["y"] + hop
    # shadow
    sh_a = .45 * (1 - min(1, -hop / 40))
    cxs = tipx + math.sin(lean) * 34 * SC
    c.drawOval(skia.Rect(cxs - 30 * SC, tipy - 5, cxs + 30 * SC, tipy + 6), P_((0, 0, 0), sh_a))
    c.save(); c.translate(tipx, tipy - lift * SC); c.rotate(math.degrees(lean)); c.scale(SC, SC * sq)
    # brass nail
    c.drawPath(_nail(), lin(-3, 0, 3, 0, [BRASS_HI, BRASS, BRASS_LO]))
    # painted segments (6, alternating amber / cream) turning with the spin
    c.save(); c.clipPath(OUT_PATH, True)
    c.drawPath(OUT_PATH, P_(AMB_LO))
    for k in range(6):
        a1 = ((ph + k * math.pi / 3 + math.pi) % (2 * math.pi)) - math.pi
        a2 = a1 + math.pi / 3
        for off in (0, -2 * math.pi):
            pth = sector_path(a1 + off, a2 + off)
            if pth is None: continue
            am = (max(a1 + off, -math.pi / 2) + min(a2 + off, math.pi / 2)) / 2
            lit = .55 + .45 * math.cos(am + .45)
            cols = (AMB_LO, AMB, AMB_HI) if k % 2 == 0 else (CRM_LO, CRM, CRM_HI)
            col = mixc(cols[0], cols[2], lit) if lit > .5 else mixc(cols[0], cols[1], lit * 2)
            c.drawPath(pth, P_(col))
    # red rings (string grooves) + round shading + highlight
    for hh, wd in ((24, 3.0), (36, 2.2)):
        r_ = prof(hh)
        c.drawLine(-r_, -hh, r_, -hh, S_(RED, .95, wd))
    c.drawPath(OUT_PATH, lin(-30, 0, 30, 0, [(1, 1, 1), (1, 1, 1), (0, 0, 0), (0, 0, 0)], [0, .35, .7, 1], [.0, .0, .0, .30]))
    c.drawOval(skia.Rect(-19, -52, -9, -26), P_((1, 1, 1), .22))
    c.restore()
    c.drawPath(OUT_PATH, S_((.22, .12, .05), .7, 1.2))
    # knob
    c.drawRRect(rr(-5, -HTOP - 9, 5, -HTOP + 1, 3), lin(-5, 0, 5, 0, [CRM_HI, CRM, CRM_LO]))
    c.drawOval(skia.Rect(-5, -HTOP - 11, 5, -HTOP - 7), P_(AMB))
    c.restore()

def _nail():
    p = skia.Path(); p.moveTo(0, 0); p.lineTo(2.6, -6); p.lineTo(2.6, -HB0 - 3); p.lineTo(-2.6, -HB0 - 3); p.lineTo(-2.6, -6); p.close()
    return p

def draw_swoosh(c, g, t):
    for l0 in g["launches"]:
        d = (t - l0) % LOOP
        if d < .42:
            a = (1 - d / .42) * .7
            x, y = g["x"], g["y"] - 40 * SC
            for k, rr_ in enumerate((34, 42)):
                p = skia.Path()
                p.addArc(skia.Rect(x - rr_ * SC, y - rr_ * .45 * SC, x + rr_ * SC, y + rr_ * .45 * SC), 200 + 60 * d, 110)
                c.drawPath(p, S_(CRM, a * (.9 - .35 * k), 2.6 - k))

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
            text(c, LET[i], col_x(i), 528, F_AX, AMBER, .9)
        for g in G:
            draw_top(c, g, t)
        for g in G:
            draw_swoosh(c, g, t)
        yb = 1552
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 34, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 32, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def clack(f0):
    n = int(.7 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 18) * .8
    s += .3 * np.sin(2 * np.pi * f0 * 2.7 * t) * np.exp(-t * 30)
    s += bp(_cr.standard_normal(n), 900, 5000) * np.exp(-t * 90) * .5
    # rattle: a few quick decaying taps as it rocks
    for k, (dt, a) in enumerate(((.075, .45), (.135, .28), (.18, .16), (.215, .09))):
        i0 = int(dt * SR); m = n - i0; tt = np.arange(m) / SR
        s[i0:] += a * (np.sin(2 * np.pi * f0 * 1.5 * tt) * np.exp(-tt * 45) + bp(_cr.standard_normal(m), 1500, 6000) * np.exp(-tt * 150) * .5)
    return s * np.minimum(1, t * 3000)
def whoosh():
    n = int(.32 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / .32) ** 2
    return bp(_cr.standard_normal(n), 700, 2600) * env * .5
def scrape(bright=False):
    n = int(.42 * SR); t = np.arange(n) / SR
    f = 3200 * (1.04 if bright else 1.0)
    env = np.sin(np.pi * t / .42) ** 1.5
    s = bp(_cr.standard_normal(n), f * .8, f * 1.25) * env * .6
    s += np.sin(2 * np.pi * f * .5 * t) * env * .05 * (1.3 if bright else 1.0)
    return s
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (NR - 1 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        for s0 in g["falls"]: evs.append(((s0 + FALL - .01) % LOOP, "clack", f0, False, g["x"]))
        for s0 in g["launches"]: evs.append((s0 % LOOP, "whoosh", 0, False, g["x"]))
        for s0 in g["wob"]: evs.append(((s0 - .18) % LOOP, "scrape", 0, g["odd"], g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "clack"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, p, br)
        if key not in SND:
            SND[key] = {"clack": lambda: clack(p), "whoosh": whoosh, "scrape": lambda: scrape(br)}[kind]()
        dens = np.searchsorted(allt, t0 + .08) - np.searchsorted(allt, t0 - .08)
        gain = {"clack": .34, "whoosh": .10, "scrape": .07}[kind] / math.sqrt(max(1, dens if kind == "clack" else 1))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    spin = np.mean([(g["mode"] == 0).astype(float) for g in G], axis=0)
    tt = np.arange(n) / SR
    env = np.interp(tt, TT, spin)
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 300, 1400) * .010 * env + .006 * np.sin(2 * np.pi * 110 * tt) * env
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "tops; odd", ODD, "EV", EV)
    print("decoys fall:", [g["lab"] for g in dec_fall], "launch:", [g["lab"] for g in dec_up])
    print("cycles per top", np.bincount([len(g["falls"]) for g in G if not g["odd"]]))
    down = np.mean([[samp(g["mode"], f / 10) in (1, 2) for g in G] for f in range(120)])
    print("avg fraction down", round(down, 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_tops.mp4"))
