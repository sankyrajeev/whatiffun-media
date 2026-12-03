"""SPOT IT v3 (10:00, 2026-12-03): WHICH TOILET LID / SLAMS TWICE?
72 identical toilets (cream porcelain bowl + tank, a walnut seat and lid, a brass flush lever) seen side-on, laid out
as BACK-TO-BACK PAIRS: 8 columns A-H x 9 rows; columns A,C,E,G face left and B,D,F,H face right, so the tanks of each
pair share a brass water pipe; each row stands on its own tiled floor strip. Letters on top, numbers on the left.
Every lid runs non-stop: it DROPS (accelerating, ~0.2 s), slams onto the seat with a small bounce and the toilet
shudders, stays shut, is lifted slowly back up (~0.9 s) to lean on the tank and waits, 3-4 slams per 12 s loop,
random phase, +-25% speed.
DECOYS slam at the odd one's moments with a big legal rebound (the lid bounces 45-62 deg and falls back: one slam).
ONE toilet (ODD) slams twice: twice per loop, right after it slams, the lid flies all the way back up in 0.2 s and
slams a SECOND time (0.42 s in all). Rule type: TWICE.
Sound: a wooden lid clack + a porcelain thunk on every slam (pentatonic by row, panned by x, density-normalised), a
soft hinge creak on each lift; the odd one's second slam is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_toilets.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/toilets"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
CP = 110.0
RP = 118.0
Y0 = 661.0                      # floor line of row 1
SC = float(os.environ.get("SC", "0.80"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.5,9.5").split(",")]
XO = float(os.environ.get("XO", "0.20")); XC = float(os.environ.get("XC", "0.14"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1203")))

X0 = 540 - (NC - 1) * CP / 2
def col_x(i): return X0 + i * CP
def row_y(r): return Y0 + r * RP

UP, DOWN = 96.0, 0.0            # lid angle: 0 = shut on the seat, 96 = leaning on the tank
G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4, 4]))
        P = LOOP / k
        sp = rng.uniform(.8, 1.25)
        Ts = .20 * sp
        Tr = min(P * .38, rng.uniform(.8, 1.1) * sp)
        h1 = min(P - Ts - .4 - Tr - .3, rng.uniform(.25, .7))
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i,
                      k=k, P=P, Ts=Ts, B=.22 * sp, Tr=Tr, h1=h1, ph=rng.uniform(0, LOOP), extra=set(),
                      amp={c: (rng.uniform(24, 34) if rng.random() < .1 else rng.uniform(7, 15)) for c in range(k)}))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=3, P=4.0, Ts=.20, B=.22, Tr=.95, h1=.5)
ODDG["amp"] = {c: 11.0 for c in range(3)}
ODDG["ph"] = (EV[0] - ODDG["Ts"]) % LOOP
for c in range(ODDG["k"]):
    st = (ODDG["ph"] + c * ODDG["P"] + ODDG["Ts"]) % LOOP
    if any(min(abs(st - e), LOOP - abs(st - e)) < .05 for e in EV): ODDG["extra"].add(c)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
for n, j in enumerate(rng.permutation(len(cand))[:2 * NDEC]):
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.2, .25)
    g["ph"] = (e - g["Ts"]) % LOOP
    g["amp"][0] = rng.uniform(45, 62); g["B"] = .36
    g["dec"] = True

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def eout(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3

def state(g, t):
    """(lid angle deg, shudder px). Seamless over LOOP."""
    v = (t - g["ph"]) % LOOP
    c = int(v // g["P"]); u = v - c * g["P"]
    Ts, B, Tr, h1 = g["Ts"], g["B"], g["Tr"], g["h1"]
    if u < Ts:
        return UP - (UP - DOWN) * (u / Ts) ** 2, 0.0
    s = u - Ts
    sh = 3.2 * math.exp(-s * 12) * math.sin(s * 70)
    extra = 0.0
    if c in g["extra"]:
        if s < XO: return DOWN + (UP - 4 - DOWN) * eout(s / XO), sh
        if s < XO + XC: return UP - 4 - (UP - 4 - DOWN) * ((s - XO) / XC) ** 2, 0.0
        s -= XO + XC; extra = XO + XC
        sh = 3.2 * math.exp(-s * 12) * math.sin(s * 70)
    A = g["amp"][c]
    if s < B: return DOWN + A * math.sin(math.pi * s / B), sh
    if s < B + .13: return DOWN + A * .16 * math.sin(math.pi * (s - B) / .13), sh
    s2 = s - B - .13 - h1
    if s2 < 0: return DOWN, sh
    if s2 < Tr: return DOWN + (UP - DOWN) * ease(s2 / Tr), 0.0
    s3 = s2 - Tr
    return UP + 1.5 * math.exp(-s3 * 9) * math.sin(s3 * 24), 0.0

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, a=1.0):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH TOILET LID", "SLAMS TWICE?"
def fit(s, size):
    while size > 60:
        f = font(TF_BOLD, size)
        if sum(f.measureText(ch) for ch in s) + len(s) < 860: return f
        size -= 2
    return font(TF_BOLD, size)
F_Q1 = fit(L1, 84); F_Q2 = F_Q1
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

POR_HI, POR, POR_LO = (1, .98, .93), (.93, .89, .80), (.62, .56, .48)
WAL_HI, WAL, WAL_LO = (.88, .58, .31), (.68, .40, .19), (.40, .22, .10)
BRASS, BRASS_HI, BRASS_LO = (.86, .70, .40), (1, .92, .66), (.52, .40, .20)
WATER, WATER_HI = (.16, .22, .25), (.45, .58, .62)

def path(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 4: p.quadTo(*q)
        elif len(q) == 6: p.cubicTo(*q)
        else: p.lineTo(*q)
    if close: p.close()
    return p

# canonical toilet seen from the front, camera EPS above; origin = floor under its centre; units before SC
EPS = math.radians(35); KF, KU = math.sin(EPS), math.cos(EPS)
RIM_Y, RX, RY = -54.0, 36.0, 18.0          # seat/rim ellipse
HY = RIM_Y - RY + 2                       # hinge line (back of the seat)
LL = 2 * RY / KF                          # lid length in its own plane
TANK = skia.RRect.MakeRectXY(skia.Rect(-42, -140, 42, -66), 7, 7)
CAP = skia.RRect.MakeRectXY(skia.Rect(-46, -147, 46, -137), 4, 4)
BOWL = path([(-35, RIM_Y), (-34, -30, -18, -18), (-15, -9, -21, 0), (21, 0), (15, -9, 18, -18), (34, -30, 35, RIM_Y)])

def oval(cx, cy, rx, ry): return skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xl, xr = X0 - CP / 2 + 4, X0 + (NC - 1) * CP + CP / 2 - 4
        for r in range(NR):
            y = row_y(r)
            top = y - 112
            c.drawRect(skia.Rect(xl, top, xr, y), lin(0, top, 0, y, [(.10, .09, .08), (.17, .15, .13)], a=.8))
            for gx in np.arange(xl, xr, 25):
                c.drawLine(gx, top, gx, y, S_((.32, .28, .24), .16, 1))
            for gy in np.arange(top + 28, y, 28):
                c.drawLine(xl, gy, xr, gy, S_((.32, .28, .24), .16, 1))
            c.drawRect(skia.Rect(xl, y - 2, xr, y + 8), P_((.24, .19, .15), .95))
            c.drawLine(xl, y - 2, xr, y - 2, S_(BRASS, .5, 1.6))
            for i in range(NC - 1):              # stall partitions
                xm = col_x(i) + CP / 2
                c.drawRect(skia.Rect(xm - 3, top + 6, xm + 3, y - 12), lin(xm - 3, 0, xm + 3, 0, [WAL_LO, WAL, WAL_LO]))
                c.drawLine(xm, y - 12, xm, y - 2, S_(BRASS, .8, 2))
    return s.makeImageSnapshot()

def lid_paths(ang):
    """(hidden-face rect, visible-face rect, which) for a lid at ang degrees (0 = shut, 90 = upright)."""
    th = math.radians(ang)
    f = math.sin(EPS - th)                        # screen-y per unit along the lid (+ = toward viewer)
    off = 7.0 * math.cos(th - EPS)                # thickness offset
    cy = HY + f * LL / 2
    ry = max(.8, abs(f) * LL / 2)
    a = oval(0, cy, RX + 1, ry)
    b = oval(0, cy + off, RX + 1, ry)
    return f, a, b

def draw_lid(c, ang, ghost=None):
    f, a, b = lid_paths(ang)
    if ghost is not None:
        c.drawOval(a, P_(WAL_HI, ghost)); return
    if f >= 0:      # outer top face visible, its edge below
        c.drawOval(b, P_(WAL_LO)); c.drawOval(a, lin(0, a.top(), 0, a.bottom(), [WAL_HI, WAL]))
        c.drawOval(oval(0, a.centerY() - a.height() * .18, RX * .55, a.height() * .16), P_((1, .85, .6), .18))
    else:           # underside visible (lid raised): outer face behind, inner face in front
        c.drawOval(a, P_(WAL_LO)); c.drawOval(b, lin(0, b.top(), 0, b.bottom(), [WAL, WAL_HI]))

def draw_toilet(c, g, t, ghost=None):
    ang, sh = state(g, t)
    c.save()
    c.translate(g["x"] + sh * .4, g["y"])
    c.scale(SC, SC)
    if ghost is not None:
        draw_lid(c, ang, ghost); c.restore(); return
    c.drawOval(skia.Rect(-44, -5, 44, 6), P_((0, 0, 0), .5))
    c.translate(0, -abs(sh) * .35)
    c.drawRRect(TANK, lin(-42, 0, 42, 0, [POR_LO, POR_HI, POR, POR_LO], [0, .35, .7, 1]))
    c.drawRRect(CAP, lin(0, -147, 0, -137, [POR_HI, POR]))
    c.drawLine(-34, -129, -19, -129, S_(BRASS_HI, 1, 4.5))         # flush lever
    c.drawCircle(-35, -129, 4.2, P_(BRASS))
    c.drawPath(BOWL, lin(-35, 0, 35, 0, [POR_LO, POR_HI, POR, POR_LO], [0, .35, .7, 1]))
    c.drawPath(BOWL, S_(POR_LO, .5, 1))
    # seat ring + water (seen when the lid is up)
    c.drawOval(oval(0, RIM_Y + 2.5, RX, RY), P_(WAL_LO))
    c.drawOval(oval(0, RIM_Y, RX, RY), lin(0, RIM_Y - RY, 0, RIM_Y + RY, [WAL_HI, WAL]))
    c.drawOval(oval(0, RIM_Y + 1, RX - 11, RY - 6), P_(WATER))
    c.drawOval(oval(4, RIM_Y + 3, RX - 22, RY - 13), P_(WATER_HI, .35))
    draw_lid(c, ang)
    c.restore()
    if abs(sh) > .9 and ang < 20:                                    # slam lines beside the bowl
        a_ = min(1, (abs(sh) - .9) / 1.2)
        ty = g["y"] + SC * RIM_Y
        for sd in (-1, 1):
            for k in (-1, 0, 1):
                x1 = g["x"] + sd * SC * (RX + 6)
                c.drawLine(x1, ty + k * 7, x1 + sd * 9, ty + k * 10, S_((1, .95, .8), .8 * a_, 2.4))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q1, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q2, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 512, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 82, row_y(r) - 46, F_AX, AMBER, .9)
        for g in G:
            a0 = state(g, t)[0]; a1 = state(g, t - .5 / FPS)[0]
            if abs(a0 - a1) > 22:
                for k_, al in ((.66, .16), (.33, .28)):
                    draw_toilet(c, g, t - k_ / FPS, ghost=al)
            draw_toilet(c, g, t)
        yb = 1560
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 37, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 35, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def slam(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.35 * SR); t = np.arange(n) / SR
    b = 1.05 if bright else 1.0
    wood = bp(rg.standard_normal(n), 700 * b, 3200 * b) * np.exp(-t * 70) * .5
    body = np.sin(2 * np.pi * 120 * b * t) * np.exp(-t * 30) * .45
    ring = np.sin(2 * np.pi * f0 * b * t) * np.exp(-t * 12) * .08          # porcelain ring
    return (wood + body + ring) * np.minimum(1, t * 3000)
def creak(seed, d):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    s = bp(rg.standard_normal(n), 500, 1800) * (.6 + .4 * np.sin(2 * np.pi * 19 * t))
    return s * np.sin(np.pi * t / d) ** 2 * .03

def events(g):
    ev = []
    for c_ in range(g["k"]):
        t0 = g["ph"] + c_ * g["P"]
        ev.append(("slam", (t0 + g["Ts"]) % LOOP, 0))
        sh = 0.0
        if c_ in g["extra"]:
            ev.append(("slam2", (t0 + g["Ts"] + XO + XC) % LOOP, 0)); sh = XO + XC
        ev.append(("tap", (t0 + g["Ts"] + sh + g["B"]) % LOOP, 0))
        ev.append(("lift", (t0 + g["Ts"] + sh + g["B"] + .13 + g["h1"]) % LOOP, g["Tr"]))
    return ev

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, e) for k, g in enumerate(G) for e in events(g)]
    et = np.array([e[1][1] for e in ev])
    for k, (kind, t0, d) in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .12) | (np.abs(et - t0) > LOOP - .12)).sum()))
        f0 = 523.25 * 2 ** ((PENTA[g["r"] % 5] + 12 * (g["r"] // 5)) / 12)
        if kind == "slam":
            m.add(slam(k * 131 + int(t0 * 977), f0), t0, .55 / dens, g["x"])
        elif kind == "slam2":
            m.add(slam(k * 7 + int(t0 * 97), f0, bright=True), t0, .55 / dens, g["x"])
        elif kind == "tap":
            m.add(slam(k * 5 + int(t0 * 91), f0) * .25, t0, .3 / dens, g["x"])
        else:
            m.add(creak(k * 17 + int(t0 * 31), d), t0, .5 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 60, 400) * .008
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "toilets; odd", ODD, "extra cycles", ODDG["extra"])
    print("decoys:", [(g["lab"], round((g["ph"] + g["Ts"]) % LOOP, 2)) for g in G if g.get("dec")])
    mv = [np.mean([abs(state(g, t)[0] - state(g, t + 1 / 30)[0]) > .5 for g in G]) for t in np.arange(0, 12, .25)]
    print("fraction moving", round(min(mv), 2), round(max(mv), 2))
    for e in EV:
        print("at", e, "moving", round(np.mean([abs(state(g, e + .1)[0] - state(g, e + .13)[0]) > .5 for g in G]), 2))
    print("seam", max(abs(state(g, 0)[0] - state(g, LOOP)[0]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_toilets.mp4"))
