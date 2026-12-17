"""SPOT IT v3 (15:00, 2026-12-17): WHICH CRAB / WALKS FORWARDS?
60 identical cartoon crabs (top view: eyes on stalks at the front, two claws, eight legs), 6 columns A-F x 10 rows,
on ONE big sunny beach with the grid raked into the sand.
Every crab scuttles SIDEWAYS (like every crab), one or two lattice steps at a time, turns a quarter turn now and
then (so its sideways is now up/down), snaps its claws, pauses. Closed random walks of ~20-26 moves per 12 s loop,
+-25% speed jitter, random phase, so crabs move in every direction all the time.
Legal DECOYS at the odd one's moments: TURN+SCUTTLE (turns a quarter and at once scuttles off along its new
sideways, which is its old forwards) and a fast double SCUTTLE.
ONE (ODD) twice per loop takes one step FORWARDS, in the direction its eyes point (~0.5 s).
Rule type: WRONG WAY.  Accent: SUNFLOWER YELLOW.  Family: crabs (new, a CHARACTER).
Arrangement: ONE BIG BEACH, cells raked into the sand (no boxes).
Sound: a soft dry leg-click pair per step (pentatonic by row, panned by x); the odd one's forward step is a touch
higher. Seamless gentle surf bed.
Reproduce: python3 spot_crabs.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cr"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 132.0, 980.0
YTOP, YBOT = 522.0, 1514.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "4.4"))
SEED = int(os.environ.get("SEED", "1717"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", "0.92"))
rng = np.random.default_rng(SEED)

LX = float(os.environ.get("LX", "26")); LY = float(os.environ.get("LY", "13"))
FV = [(0, -1), (1, 0), (0, 1), (-1, 0)]          # facing for heading 0 up, 1 right, 2 down, 3 left
DUR = dict(S=.48, D=.62, T=.30, P=.34, F=.50)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

def ok(p): return -1 <= p[0] <= 1 and p[1] in (-1, 1)
def side(h): f = FV[h]; return (-f[1], f[0])

def walk(n, force=None):
    """closed random walk on (x, y, heading). Crabs rest facing UP (eyes up) and scuttle sideways (left/right);
    now and then one turns a quarter, scuttles sideways (= up/down on screen), turns back.
    -> segs dict(kind, p0, p1, h0, h1, t0, t1)"""
    force = force or {}
    for _ in range(20000):
        p = (int(rng.integers(-1, 2)), int(rng.choice([-1, 1]))); h = 0
        st = p; acts = []; good = True
        for j in range(n):
            k = force.get(j)
            if k is None:
                k = str(rng.choice(["S", "D", "TS", "P"], p=[.69, .08, .05, .18]))
            if k == "TS":
                h2 = int(rng.choice([1, 3])); q = (p[0], -p[1])
                acts += [("T", p, p, 0, h2), ("S", p, q, h2, h2), ("T", q, q, h2, 0)]; p = q; continue
            if k in ("S", "D"):
                st_ = 2 if k == "D" else 1; sg = int(rng.choice([-1, 1]))
                q = (p[0] + sg * st_, p[1])
                if not ok(q):
                    q = (p[0] - sg * st_, p[1])
                    if not ok(q):
                        if force.get(j): good = False; break
                        k = "P"
                if k in ("S", "D"):
                    acts.append((k, p, q, 0, 0)); p = q; continue
            if k == "F":
                if p[1] != 1: good = False; break
                q = (p[0], -1); acts.append(("F", p, q, 0, 0)); p = q; continue
            acts.append(("P", p, p, 0, 0))
        if good and p == st:
            tot = sum(DUR[a[0]] for a in acts)
            sc = LOOP / tot
            if .78 <= sc <= 1.25:
                segs = []; t = 0.0
                for a in acts:
                    du = DUR[a[0]] * sc
                    segs.append(dict(kind=a[0], p0=a[1], p1=a[2], h0=a[3], h1=a[4], t0=t, t1=t + du)); t += du
                segs[-1]["t1"] = LOOP
                return segs
    raise RuntimeError("walk")

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]

def mid(segs, kind, after=None):
    out = []
    for j, s in enumerate(segs):
        if s["kind"] != kind: continue
        if after and segs[(j + 1) % len(segs)]["kind"] != after: continue
        out.append(s["t1"] if after else (s["t0"] + s["t1"]) / 2)
    return out

def nmoves(): return int(rng.integers(18, 24))

for _ in range(5000):
    n = nmoves(); a = int(rng.integers(2, n - 2)); b = a + int(rng.integers(8, 12))
    if b >= n: continue
    try: segs = walk(n, {a: "F", b: "F"})
    except RuntimeError: continue
    ms = mid(segs, "F")
    if len(ms) != 2: continue
    gap = (ms[1] - ms[0]) % LOOP
    if 5.3 <= gap <= 6.7 and all(s["t1"] - s["t0"] <= .58 for s in segs if s["kind"] == "F"): break
ODDG["segs"] = roll(segs, EV0 - mid(segs, "F")[0])
EV = sorted([m % LOOP for m in mid(ODDG["segs"], "F")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
DEC = []
for k in range(NDEC):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    kind = "TS" if k % 3 != 2 else "D"
    for _ in range(300):
        n = nmoves()
        try: segs = walk(n, {int(rng.integers(1, n - 2)): kind}); break
        except RuntimeError: continue
    m = mid(segs, "T", after="S")[0] if kind == "TS" else mid(segs, "D")[0]
    g["segs"] = roll(segs, e - m)
    DEC.append(("%s%d" % g["lab"], kind, round(e % LOOP, 2)))
for g in G:
    if "segs" in g: continue
    g["segs"] = roll(walk(nmoves()), rng.uniform(0, LOOP))
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["steps"] = []
    for s in g["segs"]:
        if s["kind"] in ("S", "F"): g["steps"] += [(s["t0"] + .3 * (s["t1"] - s["t0"]), s["kind"]), (s["t0"] + .75 * (s["t1"] - s["t0"]), s["kind"])]
        if s["kind"] == "D": g["steps"] += [(s["t0"] + q * (s["t1"] - s["t0"]), "D") for q in (.2, .45, .7, .9)]
        if s["kind"] == "P": g["steps"] += [(s["t0"] + .5 * (s["t1"] - s["t0"]), "P")]

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        k = (k - 1) % len(g["segs"]); s = g["segs"][k]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d))

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def crab_state(g, t):
    """-> x, y, angle(deg), walk phase (legs), claw open 0..1"""
    s, u = seg_at(g, t); k = s["kind"]
    p0, p1 = s["p0"], s["p1"]
    v = sm(u)
    x = (p0[0] + (p1[0] - p0[0]) * v) * LX; y = (p0[1] + (p1[1] - p0[1]) * v) * LY
    a0 = s["h0"] * 90.0; a1 = s["h1"] * 90.0
    if a1 - a0 > 180: a1 -= 360
    if a1 - a0 < -180: a1 += 360
    ang = a0 + (a1 - a0) * v
    if k in ("S", "D", "F"):
        return x, y, ang + 3 * math.sin(u * math.pi * 4), u * (8 if k == "D" else 5), .25
    if k == "T":
        return x, y, ang, u * 3, .3
    return x, y, ang, 0, .25 + .75 * abs(math.sin(u * math.pi * 2))

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, skia.TileMode.kClamp))
def rad(x, y, r, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc).toColor() for cc in cols], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CRAB"), os.environ.get("L2", "WALKS FORWARDS?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (1.0, .80, .22)                          # sunflower yellow
SAND_L, SAND_D = (.88, .74, .52), (.70, .55, .36)
SHELL = (.93, .25, .16); SHELL_D = (.62, .12, .07); SHELL_L = (1.0, .55, .38)
BELLY = (.98, .72, .50)
INK = (.10, .05, .04)

BOARD = skia.Rect(X0 - 4, YTOP - 4, X1 + 4, YBOT + 4)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    srng = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(R_.left(), R_.top(), R_.right(), R_.bottom(), [SAND_L, (.82, .67, .45), SAND_D], [0, .5, 1]))
        # warm sun pool of light
        c.drawCircle(W * .35, YTOP + 250, 700, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
            (W * .35, YTOP + 250), 700, [c4((1, .95, .8), .22).toColor(), c4((1, .95, .8), 0).toColor()])))
        # sand grain
        for _ in range(9000):
            x = srng.uniform(R_.left(), R_.right()); y = srng.uniform(R_.top(), R_.bottom())
            col = (.55, .42, .26) if srng.random() < .55 else (1, .93, .78)
            c.drawCircle(x, y, srng.uniform(.5, 1.3), P_(col, srng.uniform(.15, .4)))
        # pebbles + tiny shells at cell corners (never under the crabs' path centre)
        for _ in range(70):
            i = srng.integers(0, NC + 1); r = srng.integers(0, NR + 1)
            x = X0 + i * CWD + srng.uniform(-14, 14); y = YTOP + r * RH + srng.uniform(-10, 10)
            if srng.random() < .5:
                c.drawOval(skia.Rect(x - 5, y - 3.5, x + 5, y + 3.5), P_((.55, .5, .45), .8))
                c.drawOval(skia.Rect(x - 3, y - 2.6, x + 2, y), P_((.85, .82, .76), .5))
            else:
                p = skia.Path(); p.moveTo(x, y + 4); p.lineTo(x - 6, y - 3); p.quadTo(x, y - 8, x + 6, y - 3); p.close()
                c.drawPath(p, P_((.98, .88, .82), .85))
                for dx in (-2.5, 0, 2.5): c.drawLine(x, y + 3, x + dx, y - 4, S_((.80, .62, .55), .7, .9))
        # raked grooves (the grid, drawn in the sand)
        for i in range(1, NC):
            px = X0 + i * CWD
            c.drawLine(px + 1.6, R_.top(), px + 1.6, R_.bottom(), S_((1, .95, .82), .55, 2.2))
            c.drawLine(px, R_.top(), px, R_.bottom(), S_((.42, .30, .17), .65, 2.6))
        for r in range(1, NR):
            py = YTOP + r * RH
            c.drawLine(R_.left(), py + 1.6, R_.right(), py + 1.6, S_((1, .95, .82), .55, 2.2))
            c.drawLine(R_.left(), py, R_.right(), py, S_((.42, .30, .17), .65, 2.6))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_((.98, .9, .7), .3, 2))
    return base.makeImageSnapshot()

def leg(c, side, j, ph):
    """one 2-segment leg; side +1 right, -1 left; j 0..3 front->back"""
    base_y = -6 + j * 6.2
    sw = math.sin(ph * math.pi * 2 + j * 1.6 + (0 if side > 0 else math.pi)) * 7
    a = math.radians(-28 + j * 22 + sw)
    kx = side * (21 + 12 * math.cos(a)); ky = base_y + 12 * math.sin(a)
    a2 = a + math.radians(38 + j * 6)
    fx = kx + side * 12 * math.cos(a2); fy = ky + 12 * math.sin(a2)
    p = skia.Path(); p.moveTo(side * 18, base_y); p.lineTo(kx, ky); p.lineTo(fx, fy)
    c.drawPath(p, S_(INK, .95, 7.6)); c.drawPath(p, S_(SHELL_D, 1, 4.8))

def draw_crab(c, ph, claw):
    """origin = body centre, faces -y (up). Top view."""
    c.save(); c.scale(KS, KS); c.translate(0, 9)
    for sd in (1, -1):
        for j in range(4): leg(c, sd, j, ph)
    # claws: arm + pincer, pointing forwards/outwards
    for sd in (1, -1):
        p = skia.Path(); p.moveTo(sd * 14, -10); p.lineTo(sd * 24, -24); p.lineTo(sd * 21, -34)
        c.drawPath(p, S_(INK, .95, 8)); c.drawPath(p, S_(SHELL, 1, 5.4))
        c.save(); c.translate(sd * 21, -36)
        c.drawOval(skia.Rect(-8, -11, 8, 7), S_(INK, .95, 2.6)); c.drawOval(skia.Rect(-8, -11, 8, 7), lin(-8, -11, 8, 7, [SHELL_L, SHELL]))
        # pincer gap (opens/closes)
        op = 2 + 7 * claw
        c.save(); c.rotate(-sd * (8 + 22 * claw))
        c.drawRect(skia.Rect(-op / 2 - .5, -14, op / 2 + .5, -1), P_(SAND_L, 1))
        c.restore()
        c.restore()
    # eye stalks (the FRONT)
    for sd in (1, -1):
        c.drawLine(sd * 7, -14, sd * 9, -27, S_(INK, .95, 5)); c.drawLine(sd * 7, -14, sd * 9, -27, S_(SHELL, 1, 3))
        c.drawCircle(sd * 9, -29, 5.4, P_(INK)); c.drawCircle(sd * 9, -29, 5.4, S_((0, 0, 0), 1, 1))
        c.drawCircle(sd * 9 - 1.6, -30.8, 1.8, P_((1, 1, 1), .95))
    # body (wide shell)
    body = skia.Rect(-23, -17, 23, 15)
    c.drawOval(body, S_(INK, .95, 3))
    c.drawOval(body, rad(-4, -8, 30, [SHELL_L, SHELL, SHELL_D], [0, .55, 1]))
    # shell pattern: mouth notch at front + spots
    c.drawArc(skia.Rect(-8, -19, 8, -9), 20, 140, False, S_(SHELL_D, .9, 2))
    for (sx, sy, sr) in ((-11, 2, 2.6), (10, 4, 2.2), (0, 8, 2.0), (-4, -4, 1.6), (13, -5, 1.5)):
        c.drawCircle(sx, sy, sr, P_(BELLY, .7))
    c.drawOval(skia.Rect(-16, -14, 2, -6), P_((1, 1, 1), .28))
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 880: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        st = [(g, crab_state(g, t)) for g in G]
        for g, (x, y, ang, ph, cl) in st:          # shadows first
            c.drawOval(skia.Rect(g["cx"] + x - 30 + 4, g["cy"] + y - 18 + 6, g["cx"] + x + 30 + 4, g["cy"] + y + 18 + 6), P_(INK, .18))
        for g, (x, y, ang, ph, cl) in st:
            c.save(); c.translate(g["cx"], g["cy"])
            c.clipRect(skia.Rect(-CWD / 2 + 2, -RH / 2 + 2, CWD / 2 - 2, RH / 2 - 2), skia.ClipOp.kIntersect, True)
            c.translate(x, y); c.rotate(ang)
            draw_crab(c, ph, cl)
            c.restore()
        c.restore()
        yb = 1564
        text(c, "Comment its letter + number", W / 2, yb - 4, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def tick(f0):
    n = int(.09 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 60) * .6
    s += bp(_cr.standard_normal(n), 1500, 5000) * np.exp(-t * 160) * .6
    return s * np.minimum(1, t * 2000) * .6
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 523.25)
        for te, k in g["steps"]:
            mul = 1.06 if k == "F" else 1.0
            evs.append((te, round(f0 * mul, 2), g["cx"], .32 if k == "P" else .55))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless soft surf: noise swelling 3x per loop
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .05
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "crabs; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        for f in range(TOTAL):
            w.p.stdin.write(frame(f).makeImageSnapshot().toarray().tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_crabs.mp4"))
