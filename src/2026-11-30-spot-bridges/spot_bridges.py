"""SPOT IT v3 (18:00, 2026-11-30): WHICH BRIDGE / OPENS DOWNWARD?
70 identical twin-leaf drawbridges (cream leaves with an amber stripe and brass rail, a red lamp on each tip, two
little stone towers with amber windows and pointed brass roofs) in CANAL ROWS: 7 columns A-G x 10 rows, every row a
quay wall with a strip of dark canal water under each span.
Every bridge keeps opening UP (62-80 deg), holding, closing and landing with a small bounce (+-25% speed jitter,
random phase, 3-4 openings per loop).  DECOYS: at each of the odd one's moments 5 bridges land hard and bounce a
little way below the deck (14-18 deg), and ~25% of the rest bounce 8-12 deg now and then.
ONE bridge (ODD) opens DOWNWARD: twice per loop, for ~0.55 s, both leaves swing ~42 deg DOWN into the water and
back up, at moments when most bridges are mid-motion.  Rule type: UP vs DOWN.
Sound: a soft motor click at each opening and a wooden clunk at each landing (pentatonic by row, panned by x,
density-normalised) over a quiet canal room bed; the odd bridge's clunk is a touch lower.  12 s seamless loop.
Reproduce: python3 spot_bridges.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bridges"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
CP = float(os.environ.get("CP", "124"))
RP = float(os.environ.get("RP", "98"))
Y0 = float(os.environ.get("Y0", "596"))     # deck line of row 1
HS = 46.0                                   # half span (hinge x offset)
LL = 46.0                                   # leaf length
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "6")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.6,10.4").split(",")]
DW = float(os.environ.get("DW", "0.55"))    # dip length
DA = float(os.environ.get("DA", "42"))      # dip depth (deg)
DECB = float(os.environ.get("DECB", "16"))  # decoy bounce depth
rng = np.random.default_rng(int(os.environ.get("SEED", "1830")))

def col_x(i): return W / 2 + (i - (NC - 1) / 2) * CP
def deck_y(r): return Y0 + r * RP

NS = 3600
TT = np.arange(NS) / NS * LOOP
def ss_(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def wrap(t): return (t + LOOP / 2) % LOOP - LOOP / 2

def add_pulse(th, ev, s, r, h, f, A, B, odd=False):
    """opening pulse starting at s (absolute, may exceed LOOP); writes into th (deg), logs sound events"""
    d = (TT - s) % LOOP
    up = ss_(d / r); dn = 1 - ss_((d - r - h) / f)
    tot = r + h + f
    shape = np.where(d < r, up, np.where(d < r + h, 1.0, np.where(d < tot, dn, 0.0)))
    th += A * shape
    bd = d - tot; bl = .34
    th -= np.where((bd >= 0) & (bd < bl), B * np.sin(np.pi * np.clip(bd / bl, 0, 1)), 0.0)
    th -= np.where((bd >= bl) & (bd < bl + .22), B * .25 * np.sin(np.pi * np.clip((bd - bl) / .22, 0, 1)), 0.0)
    ev.append((s % LOOP, "click")); ev.append(((s + tot) % LOOP, "clunk"))

def fill(th, ev, t0, avail, j, end_pulse=False, Bfirst=None, big=False):
    """place pulses in [t0, t0+avail]; gaps random; if end_pulse the last pulse ends exactly at t0+avail"""
    n = max(1, int(round(avail / (3.0 * j))))
    while True:
        durs = [(rng.uniform(.75, 1.1) * j, rng.uniform(.2, .6) * j, rng.uniform(.75, 1.1) * j) for _ in range(n)]
        P = sum(sum(d) for d in durs)
        ng = n if end_pulse else n + 1
        free = avail - P
        if free >= ng * .38 or n == 1: break
        n -= 1
    free = max(free, ng * .2)
    gaps = .3 + (free - ng * .3) * rng.dirichlet(np.ones(ng) * 2.5)
    t = t0 + gaps[0]
    for k, (r, h, f) in enumerate(durs):
        A = rng.uniform(62, 80)
        if end_pulse and k == n - 1:
            t = t0 + avail - (r + h + f); B = Bfirst
        else:
            B = rng.uniform(8, 12) if (big and rng.random() < .5) else 3.0
        add_pulse(th, ev, t, r, h, f, A, B)
        t += r + h + f + (gaps[k + 1] if k + 1 < len(gaps) else 0)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=deck_y(r),
                      j=rng.uniform(.75, 1.25)))
ODDG = [g for g in G if g["odd"]][0]
cand = [g for g in G if not g["odd"] and not (abs(g["i"] - ODDG["i"]) <= 1 and abs(g["r"] - ODDG["r"]) <= 1)]
dec = {}
for n, k in enumerate(rng.permutation(len(cand))[:NDEC * len(EV)]):
    dec[id(cand[k])] = EV[n % len(EV)] + rng.uniform(-.12, .05)
for g in G:
    th = np.zeros(NS); ev = []
    if g["odd"]:
        e1, e2 = EV
        m = .45
        fill(th, ev, e1 + m, (e2 - e1) - 2 * m, g["j"])
        fill(th, ev, e2 + m, (LOOP - (e2 - e1)) - 2 * m, g["j"])
        for e in EV:
            d = wrap(TT - e)
            u = np.clip(d / DW + .5, 0, 1)
            th -= np.where(np.abs(d) < DW / 2, DA * np.sin(np.pi * u) ** .85, 0)
            ev.append(((e - DW / 2) % LOOP, "click")); ev.append(((e + DW / 2) % LOOP, "clunk"))
    elif id(g) in dec:
        e = dec[id(g)]; g["dec"] = True
        fill(th, ev, e, LOOP, g["j"], end_pulse=True, Bfirst=rng.uniform(DECB - 2, DECB + 2))
    else:
        fill(th, ev, rng.uniform(0, LOOP), LOOP, g["j"], big=rng.random() < .25)
    g["th"] = th; g["ev"] = ev

def theta(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    return g["th"][k] * (1 - f) + g["th"][(k + 1) % NS] * f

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
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH BRIDGE", "OPENS DOWNWARD?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30); F_LAB = font(TF_SB, 15)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM = (.96, .90, .78); CRM_LO = (.80, .70, .54)
AMB, AMB_LO = (.90, .58, .20), (.66, .38, .12)
RED = (.85, .22, .15)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
STONE, STONE_LO = (.36, .30, .25), (.22, .18, .15)
WATER = (.10, .14, .16)
WD = 30.0   # water depth below deck

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        for r in range(NR):
            y = deck_y(r)
            # canal water strip across the row (seen between the piers)
            c.drawRect(skia.Rect(x0, y + 5, x1, y + WD), lin(0, y + 5, 0, y + WD, [(.13, .17, .19), WATER, (.06, .08, .09)]))
            # quay base under the whole row
            c.drawRect(skia.Rect(x0 - 2, y + WD, x1 + 2, y + WD + 6), P_(STONE_LO))
            c.drawLine(x0 - 2, y + WD, x1 + 2, y + WD, S_(BRASS_LO, .6, 1.2))
        for g in G:
            x, y = g["x"], g["y"]
            # faint ripples in the water
            for k in range(2):
                yy = y + 14 + k * 8
                c.drawLine(x - 30 + k * 10, yy, x - 8 + k * 10, yy, S_(CRM, .10, 1.4))
                c.drawLine(x + 8 - k * 6, yy + 3, x + 26 - k * 6, yy + 3, S_(CRM, .08, 1.4))
            for sgn in (-1, 1):
                pi0, pi1 = x + sgn * HS, x + sgn * (HS + 15)
                lo, hi = min(pi0, pi1), max(pi0, pi1)
                # pier
                c.drawRect(skia.Rect(lo, y - 2, hi, y + WD), lin(lo, 0, hi, 0, [STONE, (.44, .37, .30), STONE_LO]))
                # tower
                c.drawRect(skia.Rect(lo + 1.5, y - 36, hi - 1.5, y - 2), lin(lo, 0, hi, 0, [(.46, .38, .30), (.56, .47, .37), (.34, .28, .22)]))
                c.drawRect(skia.Rect(lo + 1.5, y - 36, hi - 1.5, y - 2), S_((.16, .12, .09), .7, 1))
                cx = (lo + hi) / 2
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 2.6, y - 29, cx + 2.6, y - 20), 2.6, 2.6), P_((1, .74, .34), .95))
                c.drawCircle(cx, y - 24.5, 7, rad(cx, y - 24.5, 7, [(1, .7, .3), (1, .7, .3)], [.25, 0]))
                roof = skia.Path(); roof.moveTo(lo, y - 35); roof.lineTo(cx, y - 47); roof.lineTo(hi, y - 35); roof.close()
                c.drawPath(roof, lin(lo, 0, hi, 0, [BRASS_HI, BRASS, BRASS_LO]))
                c.drawCircle(cx, y - 48.5, 1.8, P_(BRASS_HI))
            text(c, f"{g['lab'][0]}{g['lab'][1]}", x, y + WD - 5, F_LAB, CRM, .45)
    return s.makeImageSnapshot()

def draw_leaf(c, hx, hy, sgn, th):
    """leaf hinged at (hx,hy), pointing toward the span centre (sgn=+1 → right), raised by th deg (neg = down)"""
    c.save(); c.translate(hx, hy); c.scale(sgn, 1); c.rotate(-th)
    # counterweight stub inside the pier
    c.drawRect(skia.Rect(-7, -3, 1, 6), P_(STONE_LO))
    body = skia.RRect.MakeRectXY(skia.Rect(0, -5, LL, 5), 1.5, 1.5)
    c.drawRRect(body, lin(0, -5, 0, 5, [CRM, CRM, CRM_LO], [0, .5, 1]))
    c.drawRect(skia.Rect(1, 1.2, LL - 1, 3.4), P_(AMB))
    # rail + posts
    c.drawLine(1, -10.5, LL - 2, -10.5, S_(BRASS, 1, 1.6))
    for k in range(5):
        px = 3 + k * (LL - 6) / 4
        c.drawLine(px, -5, px, -10.5, S_(BRASS_LO, 1, 1.3))
    c.drawCircle(LL - 2.5, -12.5, 2.4, P_(RED))
    c.drawCircle(LL - 2.5, -12.5, 5, rad(LL - 2.5, -12.5, 5, [(1, .3, .2), (1, .3, .2)], [.4, 0]))
    c.drawCircle(0, 0, 2.6, P_(BRASS_HI))
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 512, F_AX, AMBER, .9)
        for g in G:
            th = theta(g, t)
            for sgn in (-1, 1):
                draw_leaf(c, g["x"] + sgn * HS, g["y"], -sgn, th)
            if th < -1:   # submerged part: water tint over the leaves below the surface
                c.drawRect(skia.Rect(g["x"] - HS, g["y"] + 6, g["x"] + HS, g["y"] + WD),
                           P_(WATER, min(.22, -th / 120)))
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 40, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 38, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def clunk(f0, low=False):
    n = int(.12 * SR); t = np.arange(n) / SR
    f = f0 * (.93 if low else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 38) + .35 * np.sin(2 * np.pi * 2.7 * f * t) * np.exp(-t * 70)
    s += bp(_cr.standard_normal(n), 300, 2200) * np.exp(-t * 120) * .45
    return s * np.minimum(1, t * 3000)
def click():
    n = int(.03 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 2500, 7000) * np.exp(-t * 300) * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    allt = np.sort(np.array([e[0] for g in G for e in g["ev"]]))
    ck = click()
    for g in G:
        f0 = note(3 + (9 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        key = (round(f0, 1), g["odd"])
        if key not in SND: SND[key] = clunk(f0, g["odd"])
        for (t0, kind) in g["ev"]:
            dens = np.searchsorted(allt, t0 + .04) - np.searchsorted(allt, t0 - .04)
            if kind == "clunk": m.add(SND[key], t0, .85 / math.sqrt(max(1, dens)), g["x"])
            else: m.add(ck, t0, .35 / math.sqrt(max(1, dens)), g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 80, 500) * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "bridges; odd", ODD, "decoys:", [g["lab"] for g in G if g.get("dec")])
    for e in EV:
        mid = sum(1 for g in G if 8 < theta(g, e) < 55)
        print("at", e, "mid-motion", mid, "below -10:", [(g["lab"], round(theta(g, e + .1))) for g in G if theta(g, e + .1) < -10])
    print("min non-odd", round(min(g["th"].min() for g in G if not g["odd"]), 1), "max", round(max(g["th"].max() for g in G), 1))
    print("pulses per bridge", sorted(set(sum(1 for e in g["ev"] if e[1] == "clunk") for g in G)))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_bridges.mp4"))
