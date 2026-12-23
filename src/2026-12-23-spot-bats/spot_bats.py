"""SPOT IT v3 (15:00, 2026-12-23): WHICH BAT / ISN'T UPSIDE DOWN?
63 identical violet bats, 7 columns A-G x 9 rows, each hanging by its feet from one of nine gently sagging boughs
(alternate rows bow down / up) on a plain orange panel.
Every bat sways all the time and flaps its wings, swings on its feet, twirls or bounces 6-8 times per loop.
ONE (ODD) twice per loop lets go and flips the RIGHT WAY UP in its own cell (head up) for ~0.6 s, then grabs on again.
Decoys: neighbours swing high (up to ~62 deg) at those moments; ordinary swings stay within ~45 deg so no bat crosses into the next cell.
Rule type: UPSIDE DOWN (inverted: the one that ISN'T).  Accent: ORANGE.  Family: bats.
Reproduce: python3 spot_bats.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bats23"
VEH = os.environ.get("VEH", "bat"); BA = VEH == "bat"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = (7, 9)
X0, X1 = 150.0, 962.0
YTOP, YBOT = 532.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "2312"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".84"))
OD = float(os.environ.get("OD", ".6"))
MOVES = ["flap", "swing", "twirl", "bounce"]
rng = np.random.default_rng(SEED)
SAG = float(os.environ.get("SAG", "13"))
def sag(r, x):                                          # each bough bows; alternate rows bow down / up
    u = (x - X0) / (X1 - X0)
    return (1 if r % 2 == 0 else -1) * SAG * math.sin(math.pi * u) - (0 if r % 2 == 0 else -SAG * .2)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, by=YTOP + r * RH + 12 + sag(r, X0 + (i + .5) * CWD)))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)),
                   k=str(rng.choice(MOVES, p=[.30, .28, .22, .20])), sg=1 if rng.random() < .5 else -1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else "hiswing", sg=1 if rng.random() < .5 else -1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "odd")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([4, 5, 6]))

def pose(g, t):
    w = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(rot=9 * math.sin(w), wing=.08 + .06 * math.sin(2 * w), sx=1., st=1. + .03 * math.sin(2 * w), ear=.5 + .5 * math.sin(3 * w),
             mouth=0., blink=(t - g["ph"]) % 3.0 < .12, piv=0.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u); arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2)); k = e["k"]; sg = e["sg"]
            if k == "flap": s["wing"] = .15 + .85 * arc * (.6 + .4 * abs(math.cos(3 * math.pi * u))); s["mouth"] = arc; s["st"] += .06 * b
            elif k == "swing": s["rot"] = s["rot"] * (1 - arc) + sg * 44 * math.sin(2 * math.pi * u) ; s["wing"] += .3 * b
            elif k == "twirl": cs = math.cos(2 * math.pi * u); s["sx"] = math.copysign(max(.42, abs(cs)), cs); s["wing"] += .25 * b
            elif k == "bounce": s["st"] += .22 * math.sin(2 * math.pi * u) * b + .1 * b; s["mouth"] = .6 * b; s["wing"] += .2 * b
            elif k == "hiswing": s["rot"] = s["rot"] * (1 - arc) + sg * 62 * arc; s["wing"] += .55 * b; s["mouth"] = arc
            else:                                       # odd: lets go and flips the right way up in its own cell, then grabs on again
                s["rot"] = s["rot"] * (1 - arc) + sg * 180 * arc; s["piv"] = 46 * min(1, 2.5 * arc); s["wing"] = s["wing"] * (1 - arc) + .5 * b; s["mouth"] = arc
    return s

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)
def path(*ops):
    p = skia.Path()
    for o in ops:
        n = len(o)
        if o == "z": p.close()
        elif n == 3: p.moveTo(o[1], o[2])
        elif n == 2: p.lineTo(*o)
        elif n == 4: p.quadTo(*o)
        else: p.cubicTo(*o)
    return p

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BAT" if BA else "WHICH LADYBUG"), os.environ.get("L2", "ISN'T UPSIDE DOWN?" if BA else "WALKS BACKWARDS?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .58, .16) if BA else (.40, .92, .55)
INK = (.10, .05, .16)
BD, BD_L, BD_D = (.40, .26, .62), (.56, .40, .80), (.26, .15, .42)
WG, WG_L = (.30, .18, .48), (.44, .30, .66)
PANEL = (1.0, .74, .30) if BA else (.62, .90, .74)
BRANCH, BRANCH_L = (.36, .20, .10), (.55, .34, .18)
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT)

def wing(c, sd, w):                                     # sd = +1 right / -1 left; origin = feet, body hangs down (+y)
    tx = sd * (30 + 52 * w); ty = 20 - 20 * w
    p = skia.Path(); p.moveTo(sd * 16, 22)
    p.cubicTo(sd * 24, 14 - 6 * w, tx - sd * 8, ty - 6, tx, ty)
    p.quadTo(tx + sd * 2 * w, ty + 30 + 14 * (1 - w), sd * (24 + 36 * w), 50 + 10 * (1 - w))
    p.quadTo(sd * (20 + 26 * w), 50 + 4 * w, sd * (18 + 16 * w), 62)
    p.quadTo(sd * (16 + 6 * w), 56, sd * 14, 66)
    p.close()
    c.drawPath(p, S_(INK, 1, 6)); c.drawPath(p, lin(0, 0, tx, 0, [WG, WG_L]))
    if w > .3:
        for k in (.35, .7):
            c.drawLine(sd * 18, 26, sd * 18 + (tx - sd * 18) * k * 1.1, ty + (54 - ty) * k * .9 + 8, S_(INK, .45 * w, 2.5))

def bat(c, s):
    c.translate(0, s["piv"]); c.rotate(s["rot"]); c.translate(0, -s["piv"]); c.scale(s["sx"], 1)
    for dx in (-7, 7): c.drawLine(dx, -2, dx * 1.1, 14, S_(INK, 1, 5))
    for sd in (-1, 1): wing(c, sd, min(1, s["wing"]))
    st = s["st"]
    body = skia.Rect(-25, 10, 25, 10 + 44 * st)
    c.drawOval(body, S_(INK, 1, 6)); c.drawOval(body, lin(0, 10, 0, 64, [BD_D, BD, BD_L]))
    c.drawOval(skia.Rect(-13, 20, 13, 8 + 40 * st), P_((.66, .52, .86)))
    hy = 10 + 44 * st + 14                                  # head centre (below body)
    c.save(); c.translate(0, hy)
    e = .5 * s["ear"]
    for sd in (-1, 1):                                      # ears point DOWN (it hangs upside down)
        ep = path(("m", sd * 6, 18), (sd * (22 + 3 * e), 46 + 4 * e), (sd * 25, 10))
        ep.close(); c.drawPath(ep, S_(INK, 1, 6)); c.drawPath(ep, P_(BD))
        c.drawPath(path(("m", sd * 11, 18), (sd * (21 + 2 * e), 38 + 3 * e), (sd * 21, 14), "z"), P_((1, .62, .72)))
    c.drawCircle(0, 0, 27, S_(INK, 1, 6)); c.drawCircle(0, 0, 27, lin(0, -27, 0, 27, [BD_L, BD, BD_D]))
    if s["blink"]:
        for sd in (-1, 1): c.drawLine(sd * 6, 7, sd * 17, 7, S_(INK, 1, 3.5))
    else:
        for sd in (-1, 1):
            c.drawCircle(sd * 11, 7, 8.5, P_((1, 1, 1))); c.drawCircle(sd * 11, 9, 4.6, P_(INK)); c.drawCircle(sd * 12.5, 10.5, 1.6, P_((1, 1, 1)))
    m = s["mouth"]                                           # upside-down face: mouth sits nearer the body
    if m > .1:
        c.drawPath(path(("m", -9, -10), (0, -10 - 12 * m, 9, -10), "z"), P_((.70, .12, .25)))
    else:
        c.drawPath(path(("m", -8, -11), (0, -17, 8, -11)), S_(INK, 1, 3))
    for sd in (-1, 1): c.drawPath(path(("m", sd * 3, -10), (sd * 5, -17 - 3 * m), (sd * 7, -10), "z"), P_((1, 1, 1)))
    c.drawCircle(-17, -4, 4, P_((1, .55, .65), .55)); c.drawCircle(17, -4, 4, P_((1, .55, .65), .55))
    c.restore()

def bug(c, s, ang):                                     # ladybug top-down, for the still only
    c.rotate(ang)
    for k in (-1, 0, 1):
        for sd in (-1, 1): c.drawLine(sd * 20, k * 18, sd * 50, k * 24 - 6, S_(INK, 1, 6))
    c.drawPath(path(("m", -8, -52), (-16, -76)), S_(INK, 1, 4)); c.drawPath(path(("m", 8, -52), (16, -76)), S_(INK, 1, 4))
    c.drawCircle(0, -44, 19, P_(INK)); c.drawCircle(-8, -52, 4.5, P_((1, 1, 1))); c.drawCircle(8, -52, 4.5, P_((1, 1, 1)))
    c.drawOval(skia.Rect(-42, -40, 42, 46), S_(INK, 1, 6)); c.drawOval(skia.Rect(-42, -40, 42, 46), lin(-42, -40, 30, 46, [(1, .35, .25), (.85, .08, .08)]))
    c.drawLine(0, -38, 0, 44, S_(INK, 1, 4))
    for x, y, r in ((-20, -14, 8), (20, -14, 8), (-24, 16, 9), (24, 16, 9), (-12, 32, 6), (12, 32, 6)): c.drawCircle(x, y, r, P_(INK))
    c.drawOval(skia.Rect(-30, -32, -14, -22), P_((1, 1, 1), .45))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(PANEL))
        if BA:
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
            for r in range(NR):
                y0 = YTOP + r * RH + 12
                xs = np.linspace(BOARD.left() - 10, BOARD.right() + 10, 60)
                p = skia.Path(); p.moveTo(xs[0], y0 + sag(r, xs[0]))
                for x in xs[1:]: p.lineTo(x, y0 + sag(r, x))
                c.drawPath(p, S_(BRANCH, 1, 10)); c.save(); c.translate(0, -2.5); c.drawPath(p, S_(BRANCH_L, 1, 3.5)); c.restore()
            c.restore()
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        for ln, y0, col in ((L1, 262, CREAM), (L2, 360, ACC)):
            fq = FQ
            while sum(font(TF_BOLD, fq).measureText(ch) for ch in ln) + len(ln) > 884: fq -= 1
            text(c, ln, W / 2, y0, font(TF_BOLD, fq), col, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        if BA:
            ps = [pose(g, t) for g in G]
            order = sorted(range(len(G)), key=lambda k: (abs(ps[k]["rot"]) > 100, G[k]["r"]))
            for k in order:
                g = G[k]; c.save(); c.translate(g["cx"], g["by"]); c.scale(KS, KS); bat(c, ps[k]); c.restore()
        else:
            r2 = np.random.default_rng(4)
            for g in G:
                c.save(); c.translate(g["cx"], YTOP + (g["r"] + .5) * RH); c.scale(.92, .92); bug(c, None, float(r2.uniform(0, 360))); c.restore()
        c.restore()
        yb = 1562
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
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
def flutter(f0):                                         # soft leathery wing whoosh
    n = int(.20 * SR); t = np.arange(n) / SR
    env = np.exp(-((t - .05) / .03) ** 2) + .6 * np.exp(-((t - .12) / .03) ** 2)
    return bp(_cr.standard_normal(n), f0 * 1.2, f0 * 4.5) * env * .45
def squeak(f0):
    n = int(.13 * SR); t = np.arange(n) / SR
    f = f0 * 2 * (1 + .35 * np.sin(np.pi * np.minimum(1, t / .1)))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 200) * np.exp(-t * 30) * .45
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 330.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "odd" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .42)); evs.append((e["t"] + e["d"] * .45, -round(f * .5, 2), g["cx"], .5))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = squeak(key) if key > 0 else flutter(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless night breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1200) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_bats.mp4"))
