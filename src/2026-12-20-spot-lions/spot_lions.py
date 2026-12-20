"""SPOT IT v3 (15:00, 2026-12-20): WHICH LION / WEARS A WIG?
63 identical sitting lions, 7 columns A-G x 9 rows on a plain two-tone teal tile floor. Every lion swings its
head and tail and shakes its mane, roars or leaps 6-8 times per loop.
ONE (ODD) twice per loop: its whole MANE pops off into the air, showing a small bald head (~0.6 s).
Rule type: COMES APART.  Accent: TANGERINE.  Family: lions (new).
Sound: soft purr-like bloop per move + low pad on landing (pentatonic by row, panned), light breeze.
Reproduce: python3 spot_lions.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lion"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 144.0, 962.0
YTOP, YBOT = 548.0, 1506.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "8"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "5.2"))
SEED = int(os.environ.get("SEED", "2015"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".91"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 7))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(17, 22)),
                   k=str(rng.choice(["shake", "roar", "leap"], p=[.36, .34, .30]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=22., k=kind if kind != "mix" else str(rng.choice(["leap", "leap", "roar"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "wig")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([22, 24, 26, 28])); g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([4, 5, 6]))
    g["dir"] = 1 if rng.random() < .5 else -1

def pose(g, t):
    w = 2 * math.pi * g["k"] * t / LOOP / 3 + g["ph"]; w2 = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(y=0., lean=3.5 * math.sin(w2), head=11 * math.sin(w2), hx=6 * math.sin(w2), hy=2 * math.sin(2 * w2), mane=7 * math.sin(w2 * 2), puff=1.,
             roar=0., tail=34 * math.sin(w), wig=0., wrot=0., sq=0., ear=0.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u); arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            if e["k"] == "shake": s["mane"] += 34 * b * math.sin(2 * math.pi * 2.5 * u); s["head"] += 15 * b * math.sin(2 * math.pi * 2.5 * u + .8); s["puff"] += .1 * b
            elif e["k"] == "roar": s["roar"] = arc; s["puff"] += .13 * arc; s["hy"] += 6 * arc; s["head"] *= 1 - .7 * arc
            elif e["k"] == "leap": s["y"] = 23 * arc; s["puff"] += .07 * arc; s["mane"] += 16 * math.cos(math.pi * u) * b
            else:
                s["wig"] = 63 * arc; s["wrot"] = 26 * math.sin(2 * math.pi * u); s["hy"] += 8 * arc; s["mane"] *= 1 - arc; s["head"] *= 1 - .8 * arc
        elif d < e["d"] + .3 and e["k"] in ("leap", "wig"): s["sq"] = math.sin(math.pi * (d - e["d"]) / .3) * .1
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
def rad(x, y, r, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc).toColor() for cc in cols], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH LION"), os.environ.get("L2", "WEARS A WIG?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .62, .20)                          # tangerine
INK = (.27, .09, .05)
MN, MN_L, MN_D = (.93, .36, .07), (1.0, .54, .14), (.72, .22, .04)
FC, FC_L, FC_D = (1.0, .78, .33), (1.0, .89, .55), (.93, .62, .20)
CR = (1.0, .95, .82)
BOARD = skia.Rect(X0, YTOP, X1 + 12, YBOT)

def scallop(R, n, dip, rot=0.):
    p = skia.Path()
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n + rot, 2 * math.pi * (k + 1) / n + rot; am = (a0 + a1) / 2
        if k == 0: p.moveTo(R * dip * math.cos(a0), R * dip * math.sin(a0))
        p.cubicTo(R * 1.10 * math.cos(a0 + .05), R * 1.10 * math.sin(a0 + .05), R * 1.10 * math.cos(a1 - .05), R * 1.10 * math.sin(a1 - .05),
                  R * dip * math.cos(a1), R * dip * math.sin(a1))
    p.close(); return p
MANE, MANE2 = scallop(46, 13, .86), scallop(35, 12, .84, .2)
HOLE = skia.Path(); HOLE.addOval(skia.Rect(-21, -19, 21, 23))
RING = skia.Op(MANE, HOLE, skia.PathOp.kDifference_PathOp); RING2 = skia.Op(MANE2, HOLE, skia.PathOp.kDifference_PathOp)
FR = skia.Path(); FR.moveTo(-25, -9); FR.quadTo(-25, -30, 0, -31); FR.quadTo(25, -30, 25, -9); FR.quadTo(19, -10, 16, -18); FR.quadTo(11, -8, 6, -18)
FR.quadTo(0, -6, -6, -18); FR.quadTo(-11, -8, -16, -18); FR.quadTo(-19, -10, -25, -9); FR.close()

def mane(c, ring):
    a, b = (RING, RING2) if ring else (MANE, MANE2)
    c.drawPath(a, S_(INK, 1, 6)); c.drawPath(a, rad(-8, -14, 62, [MN_L, MN, MN_D], [0, .55, 1])); c.drawPath(b, P_(MN_D))
def fringe(c):
    c.drawPath(FR, S_(INK, 1, 3)); c.drawPath(FR, P_(MN_L))
def lion(c, s):                                        # origin = floor under the middle of the lion, faces us
    c.translate(0, -s["y"]); c.scale(1 + s["sq"], 1 - s["sq"]); c.rotate(s["lean"] * .5)
    c.save(); c.translate(19, -10); c.rotate(s["tail"] + 34)      # tail
    tp = skia.Path(); tp.moveTo(0, 0); tp.cubicTo(10, -8, 10, -20, 4, -32)
    c.drawPath(tp, S_(INK, 1, 11)); c.drawPath(tp, S_(FC_D, 1, 5.5))
    tf = skia.Path(); tf.moveTo(-5, -30); tf.quadTo(-8, -46, 5, -52); tf.quadTo(17, -42, 11, -30); tf.close(); c.drawPath(tf, S_(INK, 1, 5)); c.drawPath(tf, P_(MN)); c.restore()
    b = skia.Path(); b.moveTo(-27, -2); b.cubicTo(-34, -22, -20, -50, 0, -50); b.cubicTo(20, -50, 34, -22, 27, -2); b.close()
    c.drawPath(b, S_(INK, 1, 6)); c.drawPath(b, lin(0, -50, 0, 0, [FC, FC_D])); c.drawOval(skia.Rect(-13, -36, 13, 0), P_(FC_L))
    for sd in (-1, 1):
        q = skia.Rect(sd * 15 - 11, -12, sd * 15 + 11, 2); c.drawOval(q, S_(INK, 1, 5)); c.drawOval(q, P_(FC_L))
        for k in (-3.5, 3.5): c.drawLine(sd * 15 + k, -4, sd * 15 + k, 0, S_(INK, .8, 1.8))
    c.translate(s["hx"], -59 + s["hy"]); wig = s["wig"] > .5
    c.save(); c.rotate(s["head"])
    if not wig: c.save(); c.rotate(s["mane"]); c.scale(s["puff"], s["puff"]); mane(c, False); c.restore()
    for sd in (-1, 1):                                 # ears
        ex, ey, er = (sd * 21, -23, 10) if not wig else (sd * 24, -7, 9)
        c.drawCircle(ex, ey, er, S_(INK, 1, 5)); c.drawCircle(ex, ey, er, P_(FC)); c.drawCircle(ex, ey + 1, er * .5, P_(MN_D))
    f = skia.Rect(-25, -25, 25, 27); c.drawOval(f, S_(INK, 1, 5)); c.drawOval(f, lin(0, -25, 0, 27, [FC_L, FC]))
    if wig:                                            # shiny bald head with three sad hairs
        c.drawOval(skia.Rect(-13, -21, 1, -13), P_((1, 1, 1), .9))
        for k in (-5, 0, 5): hp = skia.Path(); hp.moveTo(k * .5, -25); hp.quadTo(k * 1.2, -32, k * 1.9, -33); c.drawPath(hp, S_(INK, 1, 2.2))
    else: fringe(c)
    r = s["roar"]
    for sd in (-1, 1):
        if wig: c.drawCircle(sd * 10, -2, 6.4, P_((1, 1, 1))); c.drawCircle(sd * 10, -2, 6.4, S_(INK, 1, 2)); c.drawCircle(sd * 10, -2, 2.8, P_(INK))
        elif r > .4: ep = skia.Path(); ep.moveTo(sd * 15, -5); ep.lineTo(sd * 7, -1); ep.lineTo(sd * 15, 1); c.drawPath(ep, S_(INK, 1, 2.8))
        else: c.drawOval(skia.Rect(sd * 10 - 3.8, -6.5, sd * 10 + 3.8, 2.5), P_(INK)); c.drawCircle(sd * 10 + 1.2, -4, 1.4, P_((1, 1, 1)))
    if r > .05 or wig:
        o = max(r * 1.0, .45 if wig else 0); m = skia.Rect(-12 * (.6 + .4 * o), 10, 12 * (.6 + .4 * o), 12 + 19 * o); c.drawOval(m, S_(INK, 1, 4)); c.drawOval(m, P_((.55, .07, .08)))
        if r > .4:
            c.drawOval(skia.Rect(-7, 21, 7, 11 + 18 * o), P_((1, .48, .48)))
            for sd in (-1, 1): k = skia.Path(); k.moveTo(sd * 9, 13); k.lineTo(sd * 4, 13); k.lineTo(sd * 6.5, 20); k.close(); c.drawPath(k, P_((1, 1, 1)))
    for sd in (-1, 1): c.drawOval(skia.Rect(sd * 6 - 8, 5, sd * 6 + 8, 17), P_(CR))
    n = skia.Path(); n.moveTo(-6.5, 3); n.lineTo(6.5, 3); n.quadTo(4, 10, 0, 10.5); n.quadTo(-4, 10, -6.5, 3); n.close(); c.drawPath(n, P_(INK))
    if r <= .05 and not wig: c.drawArc(skia.Rect(-8, 8, 0, 17), 0, 150, False, S_(INK, 1, 2.2)); c.drawArc(skia.Rect(0, 8, 8, 17), 30, 150, False, S_(INK, 1, 2.2))
    c.restore()
    if wig: c.save(); c.translate(0, -s["wig"]); c.rotate(s["wrot"] + s["head"]); kw = 1 - .2 * min(1, s["wig"] / 50); c.scale(kw, kw); mane(c, True); fringe(c); c.restore()
def under(c, s):
    k = 1 - min(.4, s["y"] / 60); c.drawOval(skia.Rect(-38 * k, -7, 38 * k, 7), P_((0, .10, .13), .45))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 505, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 14, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        for r in range(NR):
            for i in range(NC): c.drawRect(skia.Rect(X0 + i * CWD, YTOP + r * RH, X0 + (i + 1) * CWD + (12 if i == NC - 1 else .5), YTOP + (r + 1) * RH + .5), P_((.05, .45, .50) if (i + r) % 2 else (.08, .53, .57)))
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
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 880: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        ps = [pose(g, t) for g in G]
        for r in range(NR):                                # back row first
            row = [(g, s) for g, s in zip(G, ps) if g["r"] == r]
            for g, s in row: c.save(); c.translate(g["cx"], g["gy"]); under(c, s); c.restore()
            for g, s in sorted(row, key=lambda q: q[1]["wig"]): c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); lion(c, s); c.restore()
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
def clack(f0):                                          # soft mud squelch
    n = int(.17 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * (t - .9 * t * t)) * np.exp(-t * 34)
    s += bp(_cr.standard_normal(n), 250, 1500) * (np.exp(-t * 45) + .6 * np.exp(-((t - .07) / .018) ** 2)) * .8
    return s * np.minimum(1, t * 1200) * .6
def bloop(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    f = f0 * (1 + .7 * np.minimum(1, t / .09))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 120) * np.exp(-t * 26) * .7
def jingle(f0):
    n = int(.22 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * k * t + k) * np.exp(-t * d) * a for k, d, a in ((2, 24, 1), (4.1, 34, .35), (6.3, 50, .18)))
    return s * np.minimum(1, t * 1500) * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 294.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "wig" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .45)); evs.append((e["t"] + e["d"] - .04, -round(f * .5, 2), g["cx"], .5))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = bloop(key) if key > 0 else clack(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "lions; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_lions.mp4"))
