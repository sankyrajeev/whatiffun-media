"""SPOT IT v3 (15:00, 2026-11-30): WHICH HORSE / NEVER STOPS?
70 identical rocking horses (cream body, amber mane + tail, red saddle, walnut bow rockers, brass handle) in
FACING ROWS on a striped nursery rug: 7 columns A-G x 10 rows, odd rows face right, even rows face left.
Every horse is pushed, rocks big (12-17 deg, period 0.8-1.25 s with +-25% jitter, random phase), its swing dies
down, it SETTLES LEVEL AND RESTS 1.0-1.6 s, then is pushed again (2 or 3 cycles per loop).
DECOYS: at each of the odd one's moments ~5 horses are relaunching right after a rest, and ~5 are in the
last tiny wobbles before they settle.
ONE horse (ODD) never stops: twice per loop, just as its swing has died down to a small wobble, it surges
straight back to a full rock (no rest, no push) in ~0.6 s.  It is never still for the whole loop.
Rule type: NEVER STOPS.  Sound: a soft wooden rocker 'tock' at each swing end (pentatonic by row, panned by x,
density-normalised) + a faint thump on each push; the odd horse's tock is a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_horses.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/horses"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
CP = float(os.environ.get("CP", "118"))
RP = float(os.environ.get("RP", "96"))
SC = float(os.environ.get("SC", "1.0"))
Y0 = float(os.environ.get("Y0", "628"))      # floor line of row 1
RK = 100.0                                  # rocker radius
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.3,10.1").split(",")]   # odd one's surges (end of its low wobble)
rng = np.random.default_rng(int(os.environ.get("SEED", "11301500")))

def col_x(i): return W / 2 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

NS = 3600
TT = np.arange(NS) / NS * LOOP

def cycle_wave(D, T0, A, tail):
    """one push: theta over D seconds, ends at 0. tail = fraction of amplitude left at the end (0 = settles)."""
    m = max(2, int(round(D / (T0 / 2))))
    n = int(round(D / LOOP * NS))
    u = np.arange(n) / n
    env = A * (tail + (1 - tail) * (1 - u) ** 1.3) if tail > 0 else A * (1 - u) ** 1.3
    return env * np.sin(np.pi * m * u)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r),
                      face=1 if r % 2 == 0 else -1))
ODDG = [g for g in G if g["odd"]][0]
near = lambda g: abs(g["i"] - ODDG["i"]) <= 1 and abs(g["r"] - ODDG["r"]) <= 1
cand = [g for g in G if not g["odd"] and not near(g)]
perm = list(rng.permutation(len(cand)))
dec_re = [cand[j] for j in perm[:NDEC * len(EV)]]                 # relaunch right at EV after a rest
dec_tail = [cand[j] for j in perm[NDEC * len(EV):2 * NDEC * len(EV)]]   # settling right at EV

def build(g, anchor=None, kind=None):
    jit = rng.uniform(.8, 1.25)
    T0 = 1.0 / jit
    n = int(rng.choice([2, 3], p=[.35, .65]))
    seg = LOOP / n
    th = np.zeros(NS)
    if g["odd"]:
        n = len(EV); starts = []
        # cycle k starts at EV[k-1] (the surge) and ends at EV[k]; no rest at all
        for k in range(n):
            s0, s1 = EV[k - 1], EV[k]
            D = (s1 - s0) % LOOP
            w = cycle_wave(D, T0, 15.5, .22)
            idx = (int(round(s0 / LOOP * NS)) + np.arange(len(w))) % NS
            th[idx] = w
            starts.append(s0)
        g["pushes"] = starts
    else:
        rests = [rng.uniform(1.0, 1.6) for _ in range(n)]
        off = rng.uniform(0, LOOP)
        if kind == "re":     # a push starts right at the anchor
            off = anchor + rng.uniform(-.15, .1)
        g["pushes"] = []
        t = off
        for k in range(n):
            D = seg - rests[k]
            if kind == "tail" and k == 0:
                t = anchor - D + rng.uniform(-.1, .35)     # the swing is dying out right at the anchor
            w = cycle_wave(D, T0, rng.uniform(12, 17), 0)
            idx = (int(round((t % LOOP) / LOOP * NS)) + np.arange(len(w))) % NS
            th[idx] = w
            g["pushes"].append(t % LOOP)
            t += seg
    g["th"] = th
    g["T0"] = T0

for g in G:
    if g in dec_re: build(g, EV[dec_re.index(g) % len(EV)], "re"); g["dec"] = "relaunch"
    elif g in dec_tail: build(g, EV[dec_tail.index(g) % len(EV)], "tail"); g["dec"] = "settling"
    else: build(g)

def angle(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    return g["th"][k] * (1 - f) + g["th"][(k + 1) % NS] * f

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH HORSE", "NEVER STOPS?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .9), (.95, .89, .77), (.74, .65, .50)
AMB_HI, AMB, AMB_LO = (1.0, .78, .40), (.90, .58, .20), (.66, .38, .12)
RED, RED_LO = (.78, .22, .15), (.52, .12, .08)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL_HI, WAL, WAL_LO = (.52, .32, .17), (.36, .21, .11), (.22, .12, .06)

# ---- horse sprite (facing right), origin = rocker bottom centre ----
S = 3
HW, HT = 118, 104            # sprite box in px (scale 1): x -59..59, y -96..8
def P(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 2: p.lineTo(*q)
        else: p.cubicTo(*q)
    p.close(); return p
def make_horse():
    surf = skia.Surface(HW * S, HT * S)
    with surf as c:
        c.clear(skia.ColorTRANSPARENT)
        c.translate(HW * S / 2, 96 * S); c.scale(S, S)
        # legs (back pair behind, darker)
        for (x0, x1, dark) in [(-22, -34, True), (22, 34, True), (-17, -27, False), (17, 27, False)]:
            col = CRM_LO if dark else CRM
            c.drawLine(x0, -38, x1, -11, S_(col, 1, 7.5))
            c.drawLine(x1, -11, x1 + (2 if x1 > 0 else -2), -8, S_((.25, .15, .08), 1, 7.5))   # hoof
        # rocker: a bow arc, centre (0,-RK)
        a = math.degrees(math.asin(54 / RK))
        ov = skia.Rect(-RK, -2 * RK, RK, 0)
        c.drawArc(ov, 90 - a, 2 * a, False, S_(WAL_LO, 1, 9))
        c.drawArc(ov, 90 - a, 2 * a, False, S_(WAL, 1, 6))
        ov2 = skia.Rect(-RK + 2.2, -2 * RK + 2.2, RK - 2.2, -2.2)
        c.drawArc(ov2, 90 - a * .93, 2 * a * .93, False, S_(WAL_HI, .8, 1.6))
        # cross bar
        c.drawLine(-34, -10, 34, -10, S_(WAL, 1, 3.5))
        # tail (amber, flowing back/down)
        tail = P([(-34, -52), (-48, -54, -56, -44, -54, -30), (-50, -34, -46, -40, -40, -44)])
        c.drawPath(tail, lin(-56, -54, -40, -30, [AMB_HI, AMB, AMB_LO]))
        # body barrel
        body = P([(-36, -50), (-36, -62, -20, -64, 0, -63), (14, -62, 26, -62, 32, -56),
                  (38, -50, 36, -38, 24, -36), (8, -34, -14, -34, -28, -37), (-37, -40, -37, -45, -36, -50)])
        c.drawPath(body, lin(0, -64, 0, -34, [CRM_HI, CRM, CRM_LO], [0, .45, 1]))
        c.drawPath(body, S_((.45, .36, .26), .7, 1.1))
        # neck + head
        head = P([(18, -60), (22, -72, 26, -84, 34, -90), (38, -93, 44, -92, 47, -88),
                  (52, -82, 57, -76, 58, -71), (59, -67, 56, -64, 52, -65), (46, -67, 42, -70, 38, -72),
                  (36, -66, 34, -58, 32, -54)])
        c.drawPath(head, lin(20, -92, 50, -60, [CRM_HI, CRM, CRM_LO], [0, .5, 1]))
        c.drawPath(head, S_((.45, .36, .26), .7, 1.1))
        # ear
        c.drawPath(P([(36, -90), (35, -98, 38, -100, 40, -99), (41, -96, 41, -93, 40, -90)]), P_(CRM_LO))
        # mane (amber tufts along the neck)
        mane = P([(34, -91), (28, -90, 22, -82, 18, -72), (15, -66, 13, -62, 14, -58), (18, -62, 20, -64, 21, -66),
                  (20, -70, 24, -76, 27, -80), (30, -84, 32, -86, 36, -88)])
        c.drawPath(mane, lin(14, -90, 36, -58, [AMB_HI, AMB, AMB_LO]))
        for k in range(4):
            yy = -86 + k * 7; xx = 30 - k * 4
            c.drawLine(xx, yy, xx - 7, yy + 3, S_(AMB_LO, .8, 2.4))
        # eye, nostril, mouth
        c.drawCircle(44, -82, 2.4, P_((.12, .07, .04)))
        c.drawCircle(44.6, -82.7, .8, P_((1, 1, 1), .8))
        c.drawCircle(55, -70, 1.3, P_((.35, .22, .14)))
        # bridle (red)
        c.drawLine(41, -88, 48, -70, S_(RED, 1, 1.8))
        c.drawLine(44, -72, 56, -67, S_(RED, 1, 1.8))
        # saddle + blanket
        c.drawPath(P([(-14, -63), (-14, -50), (12, -50), (12, -63)]), lin(0, -63, 0, -50, [RED, RED_LO]))
        c.drawPath(P([(-11, -63), (-12, -70, -6, -69, 0, -66), (6, -69, 10, -70, 10, -63)]),
                   lin(0, -70, 0, -63, [(.55, .3, .15), (.32, .16, .08)]))
        c.drawLine(-14, -56, 12, -56, S_(BRASS, .9, 1.4))
        # brass handle through the neck
        c.drawLine(24, -76, 24, -70, S_(BRASS_LO, 1, 2.2))
        c.drawLine(18, -76, 30, -76, S_(BRASS_HI, 1, 3.4))
        # stirrup
        c.drawLine(-1, -50, -1, -42, S_(BRASS_LO, 1, 1.2))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-4.5, -43, 2.5, -39), 1.5, 1.5), S_(BRASS, 1, 1.6))
        # dapples
        for (dx, dy, rr) in [(-24, -50, 3), (-18, -44, 2.4), (20, -46, 2.6), (26, -52, 2), (-28, -42, 2)]:
            c.drawCircle(dx, dy, rr, P_(CRM_LO, .45))
    return surf.makeImageSnapshot()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xa, xb = col_x(0) - CP / 2 - 2, col_x(NC - 1) + CP / 2 + 2
        ya, yb = row_y(0) - 100, row_y(NR - 1) + 18
        # nursery rug: rounded, warm stripes per row, cream border
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, ya, xb, yb), 18, 18),
                    lin(0, ya, 0, yb, [(.13, .085, .06), (.17, .11, .075)]))
        for r in range(NR):
            y = row_y(r)
            c.drawRect(skia.Rect(xa + 8, y - 6, xb - 8, y + 10),
                       lin(0, y - 6, 0, y + 10, [(.24, .15, .09), (.19, .115, .07)]))
            c.drawLine(xa + 10, y + 10, xb - 10, y + 10, S_(AMB_LO, .25, 1))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, ya, xb, yb), 18, 18), S_(CRM_LO, .35, 2))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa + 7, ya + 7, xb - 7, yb - 7), 13, 13), S_(AMB_LO, .3, 1.2))
    return s.makeImageSnapshot()

HORSE = None
def draw_horse(c, g, t):
    th = angle(g, t)
    x, y = g["x"], g["y"]
    sh = g["face"] * math.radians(th) * RK * SC          # rolling: centre moves RK * theta
    # shadow on the rug
    c.drawOval(skia.Rect(x + sh - 44 * SC, y - 4, x + sh + 44 * SC, y + 6), P_((0, 0, 0), .35))
    c.save()
    c.translate(x + sh, y - RK * SC)
    c.rotate(g["face"] * th)
    c.translate(0, RK * SC)
    c.scale(g["face"] * SC / S, SC / S)
    c.drawImage(HORSE, -HW * S / 2, -96 * S, SAMP)
    c.restore()

BASE = None
def frame(f):
    global BASE, HORSE
    if BASE is None: BASE = static_layer(); HORSE = make_horse()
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
        for r in range(NR):
            text(c, str(r + 1), 104 if r < 9 else 104, row_y(r) - 30, F_AX, AMBER, .9)
        for g in G: draw_horse(c, g, t)
        yb = 1556
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def tock(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.09 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 55) * .5 + .25 * np.sin(2 * np.pi * 2.7 * f * t) * np.exp(-t * 110)
    s += bp(rg.standard_normal(n), 600 * (1.08 if bright else 1), 2600) * np.exp(-t * 160) * .3
    return s * np.minimum(1, t * 3000)
def thump(seed):
    rg = np.random.default_rng(seed)
    n = int(.14 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 95 * t) * np.exp(-t * 30) * .6 + bp(rg.standard_normal(n), 120, 600) * np.exp(-t * 50) * .3)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        th = g["th"]; d = np.diff(np.concatenate([th, th[:1]]))
        # swing ends: velocity sign changes with a meaningful angle
        sc = np.nonzero((np.sign(d) != np.sign(np.roll(d, 1))) & (np.abs(th) > 1.2))[0]
        for j in sc: ev.append((k, TT[j], min(1, abs(th[j]) / 14), "tock"))
        for p in g["pushes"]:
            if not g["odd"]: ev.append((k, p, 1.0, "thump"))
    et = np.array([e[1] for e in ev])
    for k, t0, lv, kind in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .05) | (np.abs(et - t0) > LOOP - .05)).sum()))
        if kind == "tock":
            s = tock(k * 131 + int(t0 * 977), note(4 + (9 - g["r"]) // 2 + (g["i"] % 3), 220.0), g["odd"])
            m.add(s, t0, .55 * (.35 + .65 * lv) / dens, g["x"])
        else:
            m.add(thump(k * 17 + int(t0 * 31)), t0, .25 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 800) * .010        # quiet room
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "horses; odd", ODD)
    print("decoys relaunch:", [g["lab"] for g in dec_re], "settling:", [g["lab"] for g in dec_tail])
    still = lambda g, t: abs(angle(g, t)) < .4 and abs(angle(g, t + .1)) < .4
    print("fraction still", [round(np.mean([still(g, t) for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("odd ever still?", any(still(ODDG, t) for t in np.arange(0, 12, 1 / 30)))
    print("odd min |amp| near EV", [round(max(abs(angle(ODDG, t)) for t in np.arange(e - .6, e, .01)), 1) for e in EV])
    print("seam", max(abs(g["th"][0] - g["th"][-1]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_horses.mp4"))
