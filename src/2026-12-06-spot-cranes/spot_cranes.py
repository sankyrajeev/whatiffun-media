"""SPOT IT v3 (15:00, 2026-12-06): WHICH CRANE / DROPS ITS LOAD?
63 identical TOWER CRANES (cream lattice mast + jib, counterweight, little cab, teal trolley + hook carrying a teal
crate on two slings) on a building site seen in PERSPECTIVE: 7 columns A-G x 9 rows, the back rows (1) smaller and
narrower, the front rows (9) bigger, each row on its own concrete slab.
Every crane works all the time: hoists its crate, runs the trolley out or in along the jib (the crate swings on its
cable), lowers it, sets it down with a soft thud and a puff of dust, rests; 4 lifts per loop, +-25% speed jitter,
random phase.  ONE crane (ODD) DROPS ITS LOAD: twice per loop, just as it starts lowering, its crate falls free of
the slings, hits the slab, bounces and tips, and the empty hook comes down after it (~0.55 s apart).  At those
moments 4 decoys each lower FAST (cable still taut, a springy stop) and 2 others are just setting a crate down.
Rule type: DROPS IT.  Sound: a soft thud per landing (pentatonic by row, panned by x, density-normalised), a soft
winch tick when a hoist starts; the odd one's thud is 5% brighter.  12 s seamless loop.
Reproduce: python3 spot_cranes.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cranes"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CW = float(os.environ.get("CW", "116"))
XC = float(os.environ.get("XC", "566"))
YTOP, YBOT = 518.0, 1505.0
S0 = float(os.environ.get("S0", "0.82"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "4"))
NLAND = int(os.environ.get("NLAND", "2"))
EV = [float(x) for x in os.environ.get("EV", "4.3,10.3").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1506")))

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES

# perspective rows
SR_ = [S0 + (1 - S0) * r / (NR - 1) for r in range(NR)]
H0 = (YBOT - YTOP) / sum(SR_)
ROWB = []
y = YTOP
for s in SR_:
    y += H0 * s; ROWB.append(y)
def cell(i, r):
    s = SR_[r]; u = CW * s; v = H0 * s
    cx = XC + (i - (NC - 1) / 2) * u
    return cx, ROWB[r] - 7 * s, u, v, s

G = []
for r in range(NR):
    for i in range(NC):
        cx, yb, u, v, s = cell(i, r)
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, cx=cx, yb=yb, u=u, v=v, s=s))
ODDG = [g for g in G if g["odd"]][0]

def ss_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ein(x): x = np.clip(x, 0, 1); return x ** 2.3

# per-crane cycles: (start, hu, tr, lo, from, to)  positions 0 (inner) / 1 (outer)
def make_cycles(lo_start0, sp, n=4, fast0=False):
    for _ in range(800):
        cyc = []
        p0 = int(rng.integers(0, 2))
        for j in range(n):
            hu = .60 * sp * rng.uniform(.9, 1.1); tr = .80 * sp * rng.uniform(.9, 1.1)
            lo = (.38 if (fast0 and j == 0) else .60 * sp * rng.uniform(.9, 1.1))
            ls = lo_start0 + j * LOOP / n + (0 if j == 0 else rng.uniform(-.25, .25))
            a = (p0 + j) % 2
            cyc.append([ls - tr - hu, hu, tr, lo, a, 1 - a, ls])
        ok = True
        for j in range(n):
            nxt = cyc[(j + 1) % n][0] + (LOOP if j == n - 1 else 0)
            end = cyc[j][6] + cyc[j][3]
            if nxt - end < .18: ok = False
        if ok: return cyc
    raise RuntimeError("cycles")

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_f = cand[:NDEC * len(EV)]
dec_l = cand[NDEC * len(EV):NDEC * len(EV) + NLAND * len(EV)]
for g in G:
    sp = rng.uniform(.78, 1.22); g["sp"] = sp
    if g["odd"]:
        g["cyc"] = make_cycles(EV[0], sp)
        c = g["cyc"][2]; d = EV[1] - c[6]; c[0] += d; c[6] += d
        g["cyc"][0][3] = g["cyc"][2][3] = .64
        g["dec"] = "odd"
    elif g in dec_f:
        e = EV[dec_f.index(g) % len(EV)] + rng.uniform(-.06, .08)
        g["cyc"] = make_cycles(e, sp, fast0=True); g["dec"] = "fast"
    elif g in dec_l:
        e = EV[dec_l.index(g) % len(EV)] + rng.uniform(.0, .15)
        g["cyc"] = make_cycles(e - .55 * sp, sp); g["dec"] = "land"
    else:
        g["cyc"] = make_cycles(rng.uniform(0, LOOP), sp); g["dec"] = ""

GRAV = 1150.0
for g in G:
    X = np.zeros(NS); L = np.zeros(NS); HK = np.zeros(NS)   # trolley pos 0..1, crate lift 0..1, hook lift
    TILT = np.zeros(NS); FREE = np.zeros(NS, bool)
    trav = .38 * g["v"]
    g["lands"], g["hoists"], g["drops"] = [], [], []
    cyc = sorted(g["cyc"], key=lambda c: c[0] % LOOP)
    # fill rest positions first: default = position after the previous cycle
    for j, (s, hu, tr, lo, a, b, ls) in enumerate(g["cyc"]):
        nxt = g["cyc"][(j + 1) % len(g["cyc"])][0] + (LOOP if j == len(g["cyc"]) - 1 else 0)
        end = ls + lo
        u = (TT - s) % LOOP
        span = (nxt - s)
        m = u < span
        x = np.where(u < hu, a, np.where(u < hu + tr, a + (b - a) * ss_((u - hu) / tr), b))
        l = np.where(u < hu, ss_(u / hu), np.where(u < hu + tr, 1.0, np.where(u < hu + tr + lo,
              1 - (ein((u - hu - tr) / lo) if lo < .5 else ss_((u - hu - tr) / lo)), 0.0)))
        X = np.where(m, x, X); L = np.where(m, l, L); HK = np.where(m, l, HK)
        g["hoists"].append(s % LOOP); g["lands"].append(end % LOOP)
        if lo < .5:   # fast decoy: springy stop on the cable
            w = (TT - end) % LOOP
            bump = np.where(w < .32, .07 * np.sin(np.pi * w / .16) * np.exp(-w * 6), 0)
            L = np.where(m & (w < .32), np.maximum(L, np.abs(bump)), L); HK = np.where(m & (w < .32), L, HK)
        if g["odd"] and any(abs(((ls - e + 6) % LOOP) - 6) < 1e-6 for e in EV):
            t0 = ls + .04
            h0 = float(np.interp(.04, [0, lo], [1, 1]))  # crate still ~top
            tf = math.sqrt(2 * trav / GRAV)
            w = (TT - t0) % LOOP
            fall = np.clip(1 - .5 * GRAV * w ** 2 / trav, 0, 1)
            # bounce after impact
            wb = w - tf
            bounce = np.where((wb > 0) & (wb < .2), .10 * np.sin(np.pi * np.clip(wb, 0, .2) / .2), 0)
            fl = np.where(w < tf, fall, bounce)
            win = (w < lo + .02)
            L = np.where(win, np.minimum(L, fl) if False else fl, L)
            FREE |= win
            # the empty hook hangs on for a beat, then comes down after the crate
            hk = 1 - ss_((w - .14) / (lo - .14))
            HK = np.where(win, np.where(w < lo, hk, 0.0), HK)
            tilt = np.where(wb > 0, 16 * np.sin(np.clip(wb, 0, 9) * 14) * np.exp(-np.clip(wb, 0, 9) * 6) + 9 * (1 - np.exp(-np.clip(wb, 0, 9) * 20)), 0)
            # tilt relaxes back to 0 when the hook arrives (lo) over 0.25 s
            relax = np.clip(1 - (w - lo) / .25, 0, 1)
            TILT = np.where((w < lo + .25) & (wb > 0), tilt * np.where(w > lo, relax, 1), TILT)
            g["drops"].append(((t0 + tf) % LOOP))
    # pendulum swing of the crate driven by trolley acceleration
    dt = 1 / RES
    xpx = X * .28 * g["u"]
    acc = np.gradient(np.gradient(np.tile(xpx, 3), dt), dt)
    th = 0.0; om = 0.0; Lc = .45 * g["v"]; out = np.zeros(3 * NS)
    for k in range(3 * NS):
        al = -(1200 / Lc) * th - acc[k] / Lc - 3.0 * om
        om += al * dt; th += om * dt; out[k] = th
    g["X"], g["L"], g["HK"], g["TILT"], g["FREE"] = X, L, HK, TILT, FREE
    g["SW"] = np.clip(out[2 * NS:], -.22, .22)
    if g["odd"]:
        for d in g["drops"]:
            w = (TT - (d - .26)) % LOOP
            g["SW"] = g["SW"] + np.where(w < .7, .45 * np.sin(w * 15) * np.exp(-w * 4), 0)

def samp(arr, t): return arr[int(round(t * RES)) % NS]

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
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CRANE"), os.environ.get("L2", "DROPS ITS LOAD?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.90, .84, .72), (.58, .52, .42)
TEAL_HI, TEAL, TEAL_LO = (.45, .92, .86), (.16, .70, .66), (.05, .36, .35)
ACC = (.30, .82, .77)
CON_HI, CON_LO = (.22, .19, .16), (.11, .095, .08)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # column letters above the back row
        for i in range(NC):
            cx, yb, u, v, sc = cell(i, 0)
            text(c, LET[i], cx + .12 * u, YTOP - 2, F_AX, ACC, .95)
        for r in range(NR):
            cx0, yb, u, v, sc = cell(0, r)
            x0 = cx0 - u / 2; x1 = x0 + NC * u
            # slab (a shallow trapezoid: perspective)
            p = skia.Path(); p.moveTo(x0 + 4, yb - 2 * sc); p.lineTo(x1 - 4, yb - 2 * sc)
            p.lineTo(x1 + 2, yb + 8 * sc); p.lineTo(x0 - 2, yb + 8 * sc); p.close()
            c.drawPath(p, lin(0, yb - 2 * sc, 0, yb + 8 * sc, [CON_HI, CON_LO]))
            c.drawLine(x0 + 4, yb - 2 * sc, x1 - 4, yb - 2 * sc, S_((.40, .34, .27), .7, 1.2))
            text(c, str(r + 1), x0 - 14, yb - .30 * v, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

def lattice(c, xa, ya, xb, yb_, w, n, col, a, horiz):
    """two parallel chords + zigzag"""
    pw = max(1.3, 1.9 * w / 8)
    if horiz:
        c.drawLine(xa, ya, xb, ya, S_(col, a, pw * 1.3)); c.drawLine(xa, ya + w, xb, ya + w, S_(col, a, pw * 1.3))
        p = skia.Path(); p.moveTo(xa, ya + w)
        for k in range(1, n + 1):
            xx = xa + (xb - xa) * k / n; p.lineTo(xx, ya if k % 2 else ya + w)
        c.drawPath(p, S_(col, a * .8, pw * .8))
    else:
        c.drawLine(xa, ya, xa, yb_, S_(col, a, pw * 1.3)); c.drawLine(xa + w, ya, xa + w, yb_, S_(col, a, pw * 1.3))
        p = skia.Path(); p.moveTo(xa, yb_)
        for k in range(1, n + 1):
            yy = yb_ + (ya - yb_) * k / n; p.lineTo(xa + w if k % 2 else xa, yy)
        c.drawPath(p, S_(col, a * .8, pw * .8))

def draw_crane(c, g, t):
    u, v, sc, yb = g["u"], g["v"], g["s"], g["yb"]
    x0 = g["cx"] - u / 2
    mx = x0 + .22 * u; mw = .075 * u
    yj = yb - .80 * v; jh = .05 * v
    jx0, jx1 = mx - .13 * u, x0 + .97 * u
    # base
    c.drawRect(skia.Rect(mx - .05 * u, yb - .035 * v, mx + mw + .05 * u, yb), P_((.30, .27, .23)))
    # mast
    lattice(c, mx, yj + jh, mx, yb - .035 * v, mw, 12, CRM, .95, False)
    # cathead + ties
    apex = (mx + mw / 2, yj - .13 * v)
    c.drawLine(mx, yj, apex[0], apex[1], S_(CRM, .95, 1.6 * sc)); c.drawLine(mx + mw, yj, apex[0], apex[1], S_(CRM, .95, 1.6 * sc))
    c.drawLine(apex[0], apex[1], jx1 - .10 * u, yj, S_(CRM_LO, .85, 1.0 * sc))
    c.drawLine(apex[0], apex[1], jx0 + .02 * u, yj, S_(CRM_LO, .85, 1.0 * sc))
    # jib + counter jib
    lattice(c, jx0, yj, jx1, yj, jh, 18, CRM, .95, True)
    c.drawRRect(rr(jx0 - .01 * u, yj + jh, jx0 + .09 * u, yj + jh + .10 * v, 1.5), lin(0, yj + jh, 0, yj + jh + .10 * v, [(.55, .50, .44), (.30, .27, .23)]))
    # cab
    c.drawRRect(rr(mx + mw, yj + jh, mx + mw + .07 * u, yj + jh + .065 * v, 1.5), P_(CRM_HI, .95))
    c.drawRect(skia.Rect(mx + mw + .012 * u, yj + jh + .012 * v, mx + mw + .058 * u, yj + jh + .035 * v), P_(TEAL_LO, .9))
    # trolley
    X = samp(g["X"], t); L = samp(g["L"], t); HK = samp(g["HK"], t); free = bool(samp(g["FREE"], t))
    tilt = samp(g["TILT"], t); sw = samp(g["SW"], t)
    xa, xb = mx + .30 * u, mx + .58 * u
    tx = xa + (xb - xa) * X
    ty = yj + jh
    c.drawRRect(rr(tx - .045 * u, ty - 1, tx + .045 * u, ty + .035 * v, 1.5), P_(TEAL, 1))
    trav = .38 * v
    ch, cwid = .24 * v, .33 * u
    gnd = yb - .035 * v * 0 - 1
    def hang(lift):
        cb = gnd - lift * trav            # crate bottom y
        return cb
    # hook position
    hk_cb = hang(HK)
    hook_y = hk_cb - ch - .07 * v
    Lc = hook_y - (ty + .035 * v)
    hx = tx + math.sin(sw) * max(0, Lc)
    c.drawLine(tx, ty + .035 * v, hx, hook_y, S_((.10, .09, .08), 1, 3.4 * sc))
    c.drawLine(tx, ty + .035 * v, hx, hook_y, S_(CRM, 1, 2.0 * sc))
    c.drawCircle(hx, hook_y, 4.2 * sc, P_(TEAL_HI, 1))
    # crate
    cb = hang(L)
    if free:
        ccx = hx
    else:
        ccx = hx
    c.save()
    c.translate(ccx, cb)
    c.rotate(tilt if free else math.degrees(sw) * .6)
    if not free:
        c.drawLine(0, -ch - .07 * v, -cwid / 2 + 2, -ch, S_(CRM, .95, 1.7 * sc))
        c.drawLine(0, -ch - .07 * v, cwid / 2 - 2, -ch, S_(CRM, .95, 1.7 * sc))
    c.drawRRect(rr(-cwid / 2, -ch, cwid / 2, 0, 2), lin(-cwid / 2, -ch, cwid / 2, 0, [TEAL_HI, TEAL, TEAL_LO]))
    c.drawRRect(rr(-cwid / 2, -ch, cwid / 2, 0, 2), S_(TEAL_LO, 1, 1.0 * sc))
    for k in (-1, 1):
        c.drawLine(k * cwid / 6, -ch + 2, k * cwid / 6, -2, S_(TEAL_LO, .7, .9 * sc))
    c.restore()
    if free:
        # empty slings hang from the hook
        c.drawLine(hx, hook_y, hx - cwid / 2 + 4, hook_y + .07 * v, S_(CRM, .95, 1.7 * sc))
        c.drawLine(hx, hook_y, hx + cwid / 2 - 4, hook_y + .07 * v, S_(CRM, .95, 1.7 * sc))
    # dust puff after each landing
    for tl in g["lands"] + g["drops"]:
        w = (t - tl) % LOOP
        if w < .45:
            a = (1 - w / .45) * .35
            for k in (-1, 1):
                c.drawCircle(ccx + k * (cwid / 2 + 8 * sc * w / .45 * 2), gnd - 3 * sc, (3 + 9 * w / .45) * sc, P_((.75, .68, .58), a))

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
        text(c, L2, W / 2, 354, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            draw_crane(c, g, t)
        yb = 1568
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1638, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def thud(f0, bright=False):
    f = f0 * (1.05 if bright else 1.0)
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + .35 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 22) \
        + bp(_cr.standard_normal(n), 300, 1800) * np.exp(-t * 60) * .35
    return s * np.minimum(1, t * 3000)
def tick():
    n = int(.08 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 2000, 6000) * np.exp(-t * 90) * .6 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 70) * .2
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (8 - g["r"]) // 2 + (g["i"] % 2), 130.81)
        for s0 in g["lands"]:
            if g["odd"] and any(abs(((s0 - (e + .6) + 6) % LOOP) - 6) < .3 for e in EV): continue
            evs.append((s0, "thud", f0, False, g["cx"]))
        for s0 in g["drops"]: evs.append((s0, "thud", f0, True, g["cx"]))
        for s0 in g["hoists"]: evs.append((s0, "tick", 0, False, g["cx"]))
    allt = np.sort([e[0] for e in evs if e[1] == "thud"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = thud(p, br) if kind == "thud" else tick()
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        gain = {"thud": .30, "tick": .035}[kind] / (math.sqrt(max(1, dens)) if kind == "thud" else 1.0)
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "cranes; odd", ODD, "EV", EV, "drops at", ODDG["drops"], "lands", ODDG["lands"])
    print("decoys fast:", [g["lab"] for g in dec_f], "land:", [g["lab"] for g in dec_l])
    for e in EV:
        k = int((e + .2) * RES)
        moving = sum(1 for g in G if abs(g["L"][(k + 3) % NS] - g["L"][(k - 3) % NS]) + abs(g["X"][(k + 3) % NS] - g["X"][(k - 3) % NS]) > .01)
        print(f"t={e}+0.2: moving {moving}/{len(G)}")
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "3"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_cranes.mp4"))
