"""SPOT IT v3 (15:00, 2026-12-05): WHICH WINDMILL / NEVER STOPS?
63 identical Dutch windmills (cream tapered towers, amber caps, four lattice sails with cream cloth) on WAVY DIKE
ROWS: 7 columns A-G x 9 rows, each row standing on its own gently rolling dike so the bases rise and fall.
Every windmill is caught by a gust (cream wind streaks + a whoosh), spins its sails up, slowly loses speed, coasts
to a stop with a wooden creak and stands still 0.5-1.3 s until the next gust: 3-4 runs per loop, +-25% speed,
random phase.  ONE windmill (ODD) NEVER STOPS: twice per loop it slows to a crawl exactly like a mill about to stop -
then spins back up with no gust.  At those moments 5 mills nearby coast to a stop and 5 are caught by a gust.
Rule type: NEVER STOPS.  Sound: a soft whoosh per gust, a wooden creak + clunk per stop (pentatonic by row, panned
by x; the odd one's near-stop creak 4% brighter), a low airy whir that follows how many sails are turning.
12 s seamless loop.  Reproduce: python3 spot_windmills.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/mills"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "122"))
RP = float(os.environ.get("RP", "104"))
XC = float(os.environ.get("XC", "566"))
Y0 = float(os.environ.get("Y0", "578"))      # hub y of row 1
SC = float(os.environ.get("SC", "1.0"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.1,10.8").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1515")))

SAIL = 46.0       # sail length from hub (px)
UP, DOWN = .40, .75   # spin-up and coast-down durations (s)

def col_x(i): return XC + (i - (NC - 1) / 2) * CP
def dike(r, x): return 7 * math.sin(x / 150 + r * 1.7)          # wavy dike offset per row
def hub_y(r, x): return Y0 + r * RP + dike(r, x)

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES

G = []
for r in range(NR):
    for i in range(NC):
        x = col_x(i)
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=x, y=hub_y(r, x)))
ODDG = [g for g in G if g["odd"]][0]

def ss(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

def make_cycles(g, pin=None):
    sp = g["sp"]
    for _ in range(500):
        n = 3 if rng.uniform() < .6 else 4
        D = rng.uniform(1.3, 2.6, n) * sp
        Rs = rng.uniform(.6, 1.3, n)
        free = LOOP - (D.sum() + n * (UP + DOWN))
        if free <= 0: continue
        Rs = Rs * free / Rs.sum()
        if Rs.min() >= .45 and Rs.max() <= 1.4: break
    if pin is None: t0 = rng.uniform(0, LOOP)
    elif pin[0] == "stop": t0 = pin[1] - (UP + D[0] + DOWN)
    else: t0 = pin[1]
    runs = []; t = t0
    for k in range(n):
        runs.append((t % LOOP, D[k])); t += UP + D[k] + DOWN + Rs[k]
    return runs

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_stop = cand[:NDEC * len(EV)]
dec_go = cand[NDEC * len(EV):2 * NDEC * len(EV)]
for g in G:
    g["sp"] = rng.uniform(.8, 1.2)
    w0 = 2 * math.pi * rng.uniform(.62, .85) / g["sp"]
    g["dir"] = 1 if rng.uniform() < .5 else -1
    w = np.zeros(NS)
    g["gusts"], g["stops"], g["near"] = [], [], []
    if g["odd"]:
        F = np.ones(NS)
        for e in EV:
            d = (TT - e + LOOP / 2) % LOOP - LOOP / 2          # time from the event
            f = np.ones(NS)
            m0 = (d > -2.6) & (d <= -DOWN); f[m0] = 1 - .45 * (d[m0] + 2.6) / (2.6 - DOWN)   # slows like any run
            m1 = (d > -DOWN) & (d <= 0); f[m1] = .55 * (1 - .91 * ss((d[m1] + DOWN) / DOWN))  # coasts to a crawl
            m2 = (d > 0) & (d <= .25); f[m2] = .05                                           # almost still
            m3 = (d > .25) & (d <= .25 + UP); f[m3] = .05 + .95 * ss((d[m3] - .25) / UP)    # back up, no gust
            F *= f
            g["near"].append(e)
        w = w0 * F
    else:
        pin = None
        if g in dec_stop: pin = ("stop", EV[dec_stop.index(g) % len(EV)] + rng.uniform(-.12, .1)); g["dec"] = "stop"
        elif g in dec_go: pin = ("go", EV[dec_go.index(g) % len(EV)] + rng.uniform(.0, .3)); g["dec"] = "gust"
        for (s0, D) in make_cycles(g, pin):
            for (L, fn) in ((UP, lambda u: ss(u / UP)),
                            (D, lambda u: 1 - .45 * u / D),
                            (DOWN, lambda u: .55 * (1 - u / DOWN) ** 2)):
                a = int(round(s0 * RES)); n = int(round(L * RES))
                idx = (a + np.arange(n)) % NS
                w[idx] = w0 * fn(np.arange(n) / RES)
                s0 += L
            g["gusts"].append((s0 - UP - D - DOWN) % LOOP); g["stops"].append(s0 % LOOP)
    th = np.cumsum(w) / RES
    tot = th[-1]; q = math.pi / 2
    k = max(1, round(tot / q)) * q
    g["th"] = g["dir"] * th * (k / tot) + rng.uniform(0, 6.28)
    g["w"] = w

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w, cap=skia.Paint.kRound_Cap): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH WINDMILL"), os.environ.get("L2", "NEVER STOPS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
RED = (.74, .21, .14)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)

TOWER_H = 46.0
def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2 - 4, col_x(NC - 1) + CP / 2 + 4
        for r in range(NR):
            yr = Y0 + r * RP
            text(c, str(r + 1), x0 - 8, yr + 10, F_AX, AMBER, .9, align="right")
            # wavy dike: a soft earth band under the row
            p = skia.Path(); top = []
            for k in range(61):
                x = x0 + (x1 - x0) * k / 60
                top.append((x, yr + TOWER_H + dike(r, x)))
            p.moveTo(*top[0])
            for q in top[1:]: p.lineTo(*q)
            for q in reversed(top): p.lineTo(q[0], q[1] + 14)
            p.close()
            c.drawPath(p, lin(0, yr + TOWER_H - 8, 0, yr + TOWER_H + 22, [(.33, .24, .15), (.12, .08, .05)]))
            pl = skia.Path(); pl.moveTo(*top[0])
            for q in top[1:]: pl.lineTo(*q)
            c.drawPath(pl, S_(BRASS, .45, 1.6))
            for i in range(NC):
                g = G[r * NC + i]
                draw_tower(c, g["x"], g["y"])
    return s.makeImageSnapshot()

def draw_tower(c, x, y):
    # tapered cream tower from just under the hub down to the dike
    p = skia.Path()
    p.moveTo(x - 13, y + 4); p.lineTo(x + 13, y + 4); p.lineTo(x + 21, y + TOWER_H + 2); p.lineTo(x - 21, y + TOWER_H + 2); p.close()
    c.drawPath(p, lin(x - 21, 0, x + 21, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .7, 1]))
    c.drawPath(p, S_((.25, .18, .1), .6, 1))
    # gallery band + door + window
    c.drawLine(x - 17, y + 24, x + 17, y + 24, S_(AMB_LO, .9, 3, skia.Paint.kButt_Cap))
    c.drawRRect(rr(x - 5, y + TOWER_H - 12, x + 5, y + TOWER_H + 2, 4), P_(AMB_LO))
    c.drawRRect(rr(x - 3.5, y + 11, x + 3.5, y + 18, 2), P_((.2, .13, .07)))
    # amber cap
    cap = skia.Path()
    cap.moveTo(x - 16, y + 6); cap.cubicTo(x - 16, y - 12, x + 16, y - 12, x + 16, y + 6); cap.close()
    c.drawPath(cap, lin(x - 16, 0, x + 16, 0, [AMB_HI, AMB, AMB_LO]))

def draw_sails(c, g, t):
    th = samp(g["th"], t)
    x, y = g["x"], g["y"] - 2
    c.save(); c.translate(x, y); c.rotate(math.degrees(th)); c.scale(SC, SC)
    for k in range(4):
        c.save(); c.rotate(90 * k)
        # stock (arm)
        c.drawLine(0, 0, 0, -SAIL, S_((.30, .19, .10), 1, 3.2))
        # lattice frame + cloth on the trailing side
        cl = skia.Path(); cl.addRect(skia.Rect(1.5, -SAIL, 15, -11))
        c.drawPath(cl, lin(0, -SAIL, 0, -11, [CRM_HI, CRM, CRM_LO]))
        c.drawRect(skia.Rect(1.5, -SAIL, 15, -11), S_((.35, .22, .12), .9, 1.2, skia.Paint.kButt_Cap))
        for yy in (-SAIL + 9.5, -SAIL + 19, -SAIL + 28.5):
            c.drawLine(1.5, yy, 15, yy, S_((.35, .22, .12), .7, 1))
        c.drawLine(8.2, -SAIL, 8.2, -11, S_((.35, .22, .12), .45, .8))
        c.restore()
    c.drawCircle(0, 0, 5, lin(-5, -5, 5, 5, [BRASS_HI, BRASS, BRASS_LO]))
    c.restore()

def draw_gust(c, g, t):
    for s0 in g["gusts"]:
        d = (t - s0) % LOOP
        if d < .5:
            a = math.sin(math.pi * d / .5) * .7
            x0 = g["x"] - 58 + 90 * d / .5
            for k, dy in enumerate((-26, -6, 14)):
                p = skia.Path()
                yy = g["y"] + dy
                p.moveTo(x0 - 30 + 6 * k, yy); p.cubicTo(x0 - 12, yy - 5, x0 + 4, yy + 4, x0 + 20 - 6 * k, yy - 1)
                c.drawPath(p, S_(CRM_HI, min(1, a * 1.3) * (.95 - .2 * k), 2.8))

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
            text(c, LET[i], col_x(i), 498, F_AX, AMBER, .9)
        for g in G:
            draw_sails(c, g, t)
        for g in G:
            draw_gust(c, g, t)
        yb = 1556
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
def whoosh():
    n = int(.5 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / .5) ** 2
    return bp(_cr.standard_normal(n), 400, 1800) * env * .55
def creak(f0, bright=False):
    """wooden creak (a short pitched rub) ending in a soft clunk"""
    f0 *= 1.04 if bright else 1.0
    n = int(.55 * SR); t = np.arange(n) / SR
    rub = np.sin(2 * np.pi * (f0 * 2 * (1 - .15 * t / .55)) * t + 2 * np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * np.clip(t / .3, 0, 1)) ** 2 * .22
    rub[t > .3] = 0
    i0 = int(.3 * SR); tt = np.arange(n - i0) / SR
    s = rub
    s[i0:] += np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 20) * .7 + bp(_cr.standard_normal(n - i0), 300, 2000) * np.exp(-tt * 70) * .3
    return s
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (NR - 1 - g["r"]) // 2 + (g["i"] % 2), 196.0)
        for s0 in g["gusts"]: evs.append((s0 % LOOP, "whoosh", 0, False, g["x"]))
        for s0 in g["stops"]: evs.append(((s0 - .3) % LOOP, "creak", f0, False, g["x"]))
        for s0 in g["near"]: evs.append(((s0 - .25) % LOOP, "creak", f0, True, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "creak"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND: SND[key] = whoosh() if kind == "whoosh" else creak(p, br)
        dens = np.searchsorted(allt, t0 + .1) - np.searchsorted(allt, t0 - .1)
        gain = {"whoosh": .10, "creak": .30}[kind] / (math.sqrt(max(1, dens)) if kind == "creak" else 1)
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    spd = np.sum([np.abs(g["w"]) for g in G], axis=0); spd /= spd.max()
    tt = np.arange(n) / SR
    env = np.interp(tt, TT, spd)
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 900) * .035 * env
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "mills; odd", ODD, "EV", EV)
    print("decoys stop:", [g["lab"] for g in dec_stop], "gust:", [g["lab"] for g in dec_go])
    print("avg fraction still", round(np.mean([(g["w"] < .05 * g["w"].max()).mean() for g in G if not g["odd"]]), 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_windmills.mp4"))
