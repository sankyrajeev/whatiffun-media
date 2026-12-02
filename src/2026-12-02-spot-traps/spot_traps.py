"""SPOT IT v3 (10:00, 2026-12-02): WHICH MOUSETRAP / SNAPS TWICE?
60 identical wooden mousetraps (pale wood board, brass snap bar on twin coil springs, an amber cheese wedge on the
trigger) seen in a three-quarter view, laid out in ARCHED ROWS: 6 columns A-F x 10 rows, every row sags in a gentle
smile along a brass rail, so the traps tilt with the curve; letters on top, numbers on the left. About half the traps
are set the other way round (they snap right-to-left).
Every trap runs non-stop: the bar SNAPS over (0.1 s) with a little rebound and the board hops, rests, is slowly
lifted back over to the set side (~1 s) and waits, 3-4 snaps per 12 s loop (long still pauses between), random phase, +-25% speed.
DECOYS bounce high after their snap (the bar rebounds 55-75 deg and falls back: legal, one snap).
ONE trap (ODD) snaps twice: twice per loop, right after it snaps the bar flies all the way back to the set side in
0.2 s and snaps a SECOND time (0.45 s in all). Rule type: TWICE.
Sound: a crisp wooden clack + a soft spring ping on every snap (pentatonic by row, panned by x, density-normalised),
a faint spring creak on each reset; the odd trap's second clack is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_traps.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/traps"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
CP = 140.0                      # column pitch
RP = 94.0                       # row pitch
YB = 616.0                      # board-top line of row 1 at the ends of the arc
SAG = 9.0
SC = 1.0
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "9")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.9,8.9").split(",")]   # odd's double-snap moments
XO = float(os.environ.get("XO", "0.20")); XC = float(os.environ.get("XC", "0.10"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1202")))

X0 = 540 - (NC - 1) * CP / 2
def col_x(i): return X0 + i * CP
def arc_y(x, r):
    u = (x - 540) / 430
    return YB + r * RP + SAG * (1 - u * u)
def arc_slope(x): return -SAG * 2 * (x - 540) / 430 ** 2

SET, REST = 178.0, 2.5          # bar angle (deg) when set / when snapped (0 = lying toward the bait end)
G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4, 4]))
        P = LOOP / k
        sp = rng.uniform(.8, 1.25)
        Ts = .10 * sp
        Tr = min(P * .42, rng.uniform(1.0, 1.4) * sp)
        h1 = min(P - Ts - .3 - Tr - .15, rng.uniform(.2, .55))
        x = col_x(i)
        G.append(dict(lab=lab, odd=lab == ODD, x=x, y=arc_y(x, r), tilt=math.degrees(math.atan(arc_slope(x))),
                      r=r, i=i, d=1 if rng.random() < .5 else -1, k=k, P=P, Ts=Ts, B=.24 * sp, Tr=Tr, h1=h1,
                      ph=rng.uniform(0, LOOP), extra=set(),
                      amp={c: (rng.uniform(28, 42) if rng.random() < .1 else rng.uniform(9, 18)) for c in range(k)}))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=3, P=4.0, Ts=.10, B=.24, Tr=1.2, h1=.5, d=1)
ODDG["amp"] = {c: 13.0 for c in range(3)}
def snap_t(g, c): return (g["ph"] + c * g["P"]) % LOOP
ODDG["ph"] = (EV[0] - ODDG["Ts"]) % LOOP          # snap lands at EV
for c in range(ODDG["k"]):
    st = (snap_t(ODDG, c) + ODDG["Ts"]) % LOOP
    if any(min(abs(st - e), LOOP - abs(st - e)) < .05 for e in EV): ODDG["extra"].add(c)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
for n, j in enumerate(rng.permutation(len(cand))[:2 * NDEC]):    # decoys: big rebound at the odd one's moments
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.2, .25)
    g["ph"] = (e - g["Ts"]) % LOOP
    g["amp"][0] = rng.uniform(55, 75); g["B"] = .36
    g["dec"] = True

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def eout(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3

def state(g, t):
    """(bar angle deg, board hop px). Seamless over LOOP."""
    v = (t - g["ph"]) % LOOP
    c = int(v // g["P"]); u = v - c * g["P"]
    Ts, B, Tr, h1 = g["Ts"], g["B"], g["Tr"], g["h1"]
    if u < Ts:                       # snap: accelerating
        return SET - (SET - REST) * (u / Ts) ** 2, 0.0
    s = u - Ts
    hop = 7.0 * math.exp(-s * 11) * abs(math.sin(s * 19))
    if c in g["extra"]:
        if s < XO: return REST + (SET - 3 - REST) * eout(s / XO), hop
        if s < XO + XC: return SET - 3 - (SET - 3 - REST) * ((s - XO) / XC) ** 2, 0.0
        s -= XO + XC
        hop = 7.0 * math.exp(-s * 11) * abs(math.sin(s * 19))
        u = s + Ts + XO + XC            # remaining timeline continues
    A = g["amp"][c]
    if s < B: return REST + A * math.sin(math.pi * s / B), hop
    if s < B + .14: return REST + A * .18 * math.sin(math.pi * (s - B) / .14), hop
    s2 = u - Ts - B - .14 - h1
    if c in g["extra"]: s2 -= XO + XC
    if s2 < 0: return REST, hop
    if s2 < Tr: return REST + (SET - REST) * ease(s2 / Tr), 0.0
    s3 = s2 - Tr
    return SET + 1.2 * math.exp(-s3 * 8) * math.sin(s3 * 22), 0.0

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH MOUSETRAP", "SNAPS TWICE?"
def fit(s, size):
    while size > 60:
        f = font(TF_BOLD, size)
        if sum(f.measureText(ch) for ch in s) + len(s) < 860: return f
        size -= 2
    return font(TF_BOLD, size)
F_Q1 = fit(L1, 84); F_Q2 = F_Q1
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

AMB = (.92, .60, .20)
CHEESE, CHEESE_HI, CHEESE_LO = (.98, .72, .26), (1, .86, .45), (.78, .50, .16)
WOOD_HI, WOOD, WOOD_LO = (.95, .84, .64), (.86, .72, .52), (.62, .48, .32)
BRASS, BRASS_HI, BRASS_LO = (.86, .70, .40), (1, .92, .66), (.52, .40, .20)

DX, DY = 8.0, -50.0             # oblique depth axis (z = 0 front .. 1 back)
HW = 60.0                        # board half length
TH = 11.0                        # board thickness
R = 58.0                         # bar length
HX = -2.0                        # hinge x
def pj(x, h, z): return (x + z * DX - 4, -h + z * DY)

def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):          # curved shelf band + brass rail under each row
            path = skia.Path(); band = skia.Path()
            xs = np.linspace(X0 - CP / 2 + 6, X0 + (NC - 1) * CP + CP / 2 - 6, 60)
            for n, x in enumerate(xs):
                y = arc_y(x, r) + TH + 4
                (path.moveTo if n == 0 else path.lineTo)(x, y)
            for n, x in enumerate(xs):
                y = arc_y(x, r) - 6 + DY
                (band.moveTo if n == 0 else band.lineTo)(x, y)
            for x in xs[::-1]: band.lineTo(x, arc_y(x, r) + TH + 4)
            band.close()
            c.drawPath(band, P_((.16, .12, .09), .55))
            c.drawPath(path, S_(BRASS, .55, 2.4))
    return s.makeImageSnapshot()

def draw_trap(c, g, t, ghost=None):
    ang, hop = state(g, t)
    d = g["d"]
    c.save()
    c.translate(g["x"], g["y"] - hop * .8)
    c.rotate(g["tilt"])
    def P(x, h, z): return pj(d * x, h, z)
    if ghost is None:
        c.drawOval(skia.Rect(-64, TH - 4 + hop * .8, 66, TH + 8 + hop * .8), P_((0, 0, 0), .45))
    # board: front face, side face, top face
    xl, xr = -HW, HW
    fr = [P(xl, 0, 0), P(xr, 0, 0), (P(xr, 0, 0)[0], TH), (P(xl, 0, 0)[0], TH)]
    c.drawPath(poly(fr), lin(0, 0, 0, TH, [WOOD, WOOD_LO]))
    ex = xr if d > 0 else xl              # right-hand end on screen
    side = [P(ex, 0, 0), P(ex, 0, 1), (P(ex, 0, 1)[0], P(ex, 0, 1)[1] + TH), (P(ex, 0, 0)[0], TH)]
    c.drawPath(poly(side), P_(WOOD_LO, .95))
    top = [P(xl, 0, 0), P(xr, 0, 0), P(xr, 0, 1), P(xl, 0, 1)]
    c.drawPath(poly(top), lin(0, DY, 0, 0, [WOOD, WOOD_HI]))
    c.drawPath(poly(top), S_(WOOD_HI, .6, 1))
    for gz in (.2, .45, .62, .82):           # grain
        a0, a1 = P(xl + 4, 0, gz), P(xr - 4, 0, gz)
        c.drawLine(*a0, *a1, S_(WOOD_LO, .35, 1))
    # trigger plate + cheese (bait end = +x)
    tp = [P(12, .5, .28), P(40, .5, .28), P(40, .5, .72), P(12, .5, .72)]
    c.drawPath(poly(tp), P_(BRASS_LO, .9))
    # back rod first
    q = math.radians(ang)
    def bar_pt(z, l=R): return P(HX + l * math.cos(q), 1.5 + l * math.sin(q), z)
    hinge_b, hinge_f = P(HX, 1.5, .88), P(HX, 1.5, .12)
    if ghost is None:
        rod_back = S_(BRASS_LO, 1, 6.5)
        c.drawLine(*hinge_b, *bar_pt(.88), rod_back)
    # cheese wedge (between the rods)
    cz0, cz1 = .34, .66
    ch_front = [P(16, 1, cz0), P(38, 1, cz0), P(16, 15, cz0)]
    ch_top = [P(16, 15, cz0), P(38, 1, cz0), P(38, 1, cz1), P(16, 15, cz1)]
    ch_side = [P(16, 1, cz0), P(16, 15, cz0), P(16, 15, cz1), P(16, 1, cz1)]
    if ghost is None:
        c.drawPath(poly(ch_side if d < 0 else ch_side), P_(CHEESE_LO))
        c.drawPath(poly(ch_top), P_(CHEESE_HI))
        c.drawPath(poly(ch_front), lin(0, -12, 0, 0, [CHEESE_HI, CHEESE]))
        hx, hy = P(22, 6, cz0); c.drawCircle(hx, hy, 2.4, P_(CHEESE_LO))
        hx, hy = P(28.5, 3.5, cz0); c.drawCircle(hx, hy, 1.8, P_(CHEESE_LO))
    # coil springs at the hinge
    if ghost is None:
        for z in (.88, .12):
            hx, hy = P(HX, 3.5, z)
            for k in range(3):
                c.drawCircle(hx + (k - 1) * 2.6 * d, hy, 5.6, S_(BRASS_HI if z < .5 else BRASS_LO, 1, 1.6))
        # holding arm: across the board when set, lying loose otherwise
        if ang > SET - 4:
            c.drawLine(*P(-HW + 3, 2, .5), *P(12, 3.5, .5), S_((.75, .74, .72), .95, 1.8))
        else:
            c.drawLine(*P(-HW + 3, 2, .5), *P(-HW + 30, 2.5, .62), S_((.75, .74, .72), .9, 1.8))
        c.drawCircle(*P(-HW + 3, 2, .5), 2.2, P_(BRASS_LO))
    # front rod + cross rod
    al = 1.0 if ghost is None else ghost
    if ghost is not None:
        c.drawLine(*hinge_b, *bar_pt(.88), S_(BRASS_HI, al * .7, 5.5))
    c.drawLine(*hinge_f, *bar_pt(.12), S_(BRASS_HI if ghost else BRASS_HI, al, 7.0))
    c.drawLine(*bar_pt(.12), *bar_pt(.88), S_(BRASS_HI if ghost else BRASS_HI, al, 7.0))
    if ghost is None:
        c.drawLine(*hinge_f, *bar_pt(.12), S_(BRASS_HI, .6, 1.8))
        c.drawLine(*hinge_b, *hinge_f, S_(BRASS_LO, 1, 2.2))       # staple / axle
    if ghost is None and hop > 1.2 and ang < 30:
        a_ = min(1, (hop - 1.2) / 1.5)
        ex, ey = P(HX + R + 4, 3, .5)
        for k in (-1, 0, 1):
            q2 = math.radians(-90 + 38 * k) 
            c.drawLine(ex + d * 6 * math.cos(q2 + 1.57), ey - 8 + 4 * abs(k), ex + d * 16 * math.cos(q2 + 1.57), ey - 18 + 7 * abs(k),
                       S_((1, .95, .8), .85 * a_, 2.6))
    c.restore()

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
            text(c, LET[i], col_x(i), 506, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 110, arc_y(col_x(0), r) - 6, F_AX, AMBER, .9)
        for g in G:
            # motion trail on fast swings
            a0 = state(g, t)[0]; a1 = state(g, t - .5 / FPS)[0]
            if abs(a0 - a1) > 25:
                for k_, al in ((.66, .18), (.33, .3)):
                    gg = dict(g); tt = t - k_ / FPS
                    draw_trap(c, g, tt, ghost=al)
            draw_trap(c, g, t)
        yb = 1558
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
def clack(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.25 * SR); t = np.arange(n) / SR
    b = 1.045 if bright else 1.0
    wood = bp(rg.standard_normal(n), 900 * b, 3800 * b) * np.exp(-t * 90) * .55
    body = np.sin(2 * np.pi * 180 * b * t) * np.exp(-t * 45) * .35
    ping = np.sin(2 * np.pi * f0 * b * t) * np.exp(-t * 14) * .10
    return (wood + body + ping) * np.minimum(1, t * 3000)
def creak(seed, d):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    s = bp(rg.standard_normal(n), 600, 2200) * (.6 + .4 * np.sin(2 * np.pi * 23 * t))
    return s * np.sin(np.pi * t / d) ** 2 * .035

def events(g):
    ev = []
    for c_ in range(g["k"]):
        t0 = g["ph"] + c_ * g["P"]
        ev.append(("snap", (t0 + g["Ts"]) % LOOP, 0))
        sh = 0.0
        if c_ in g["extra"]:
            ev.append(("snap2", (t0 + g["Ts"] + XO + XC) % LOOP, 0)); sh = XO + XC
        ev.append(("tap", (t0 + g["Ts"] + sh + g["B"]) % LOOP, 0))
        ev.append(("reset", (t0 + g["Ts"] + sh + g["B"] + .14 + g["h1"]) % LOOP, g["Tr"]))
    return ev

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, e) for k, g in enumerate(G) for e in events(g)]
    et = np.array([e[1][1] for e in ev])
    for k, (kind, t0, d) in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .12) | (np.abs(et - t0) > LOOP - .12)).sum()))
        f0 = note(PENTA[g["r"] % 5] + 12 * (g["r"] // 5), 523.25) if False else 523.25 * 2 ** ((PENTA[g["r"] % 5] + 12 * (g["r"] // 5)) / 12)
        if kind == "snap":
            m.add(clack(k * 131 + int(t0 * 977), f0), t0, .55 / dens, g["x"])
        elif kind == "snap2":
            m.add(clack(k * 7 + int(t0 * 97), f0, bright=True), t0, .55 / dens, g["x"])
        elif kind == "tap":
            m.add(clack(k * 5 + int(t0 * 91), f0) * .3, t0, .3 / dens, g["x"])
        else:
            m.add(creak(k * 17 + int(t0 * 31), d), t0, .5 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 60, 400) * .008   # quiet room tone
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "traps; odd", ODD, "extra cycles", ODDG["extra"])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_traps.mp4"))
