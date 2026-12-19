"""SPOT IT v3 (13:00, 2026-12-19): WHICH SNOWMAN / LOSES HIS HEAD?
64 identical snowmen, 8 columns A-H x 8 snowy terraces at sunset. Everyone bounces, sways and keeps tossing his top HAT
(hat leaves the head, the head never leaves the body). Decoys: high tosses, double flips, whole-body leaps.
ONE (ODD) twice per loop pops his whole HEAD off with the hat (~0.6 s), sky showing between head and body.
Rule type: COMES APART.  Accent: AQUA.  Family: snowmen (new).
Sound: soft felt "fwip" + low snowy thump per toss (pentatonic by row, panned by x), light wind; ODD's pop a touch lower.
Reproduce: python3 spot_snowmen.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/sn"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 142.0, 968.0
YTOP, YBOT = 562.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "5")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "1900"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".96"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 7))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]                          # start of each head pop

def build(at=(), kind=None):
    """hat tosses: dict(t start, d, h height, n flips, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.62, .86)), h=float(rng.uniform(22, 31)),
                   n=int(rng.choice([0, 1, 1, -1])), k=str(rng.choice(["toss", "leap"], p=[.74, .26]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=33., n=0, k=kind if kind != "mix" else str(rng.choice(["toss", "leap", "nod"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "head")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([6, 7, 8, 9])); g["ph"] = float(rng.uniform(0, 6.28)); g["s"] = float(rng.choice([-1, 1]))

def pose(g, t):
    w = 2 * math.pi * g["k"] * t / LOOP + g["ph"]
    s = dict(x=11 * math.sin(w), y=7 * abs(math.cos(w)), lean=9 * math.sin(w), tilt=10 * math.sin(w - .7), sq=.05 * math.cos(2 * w),
             hat=0., hr=0., head=0., arm=.25 + .2 * math.sin(w), mouth=0.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2)); s["arm"] += (1 - s["arm"]) * arc; s["mouth"] = arc
            if e["k"] == "toss": s["hat"] = e["h"] * arc; s["hr"] = 360 * e["n"] * ss(u) + 16 * math.sin(math.pi * u) * g["s"]
            elif e["k"] == "leap": s["y"] += 17 * arc; s["hat"] = 9 * arc
            elif e["k"] == "nod": s["tilt"] += 26 * g["s"] * math.sin(2 * math.pi * u); s["hat"] = 20 * arc
            elif e["k"] == "head":
                s["head"] = e["h"] * arc; s["tilt"] = s["tilt"] * (1 - arc) + 14 * g["s"] * math.sin(2 * math.pi * u); s["lean"] *= 1 - .7 * arc; s["y"] *= 1 - arc; s["sq"] -= .10 * arc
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
L1, L2 = os.environ.get("L1", "WHICH SNOWMAN"), os.environ.get("L2", "LOSES HIS HEAD?")
FQ = float(os.environ.get("FQ", "96"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.32, .90, .88)                          # aqua
INK = (.16, .08, .16)
AQ, AQ_L, AQ_D = (.12, .74, .74), (.46, .96, .92), (.04, .46, .52)
SN, SN_M, SN_D = (1.0, 1.0, 1.0), (.93, .94, 1.0), (.66, .66, .86)
ORG = (1.0, .52, .12)
BOARD = skia.Rect(X0 - 16, 524, X1 + 16, YBOT + 4)

def snowball(c, x, y, rx, ry):
    o = skia.Rect(x - rx, y - ry, x + rx, y + ry)
    c.drawOval(o, S_(INK, .95, 5)); c.drawOval(o, rad(x - rx * .35, y - ry * .45, rx * 1.75, [SN, SN_M, SN_D], [0, .45, 1]))
def hat(c):                                            # origin = centre of the brim
    b = skia.Path(); b.moveTo(-13, 0); b.lineTo(-15, -23); b.lineTo(15, -23); b.lineTo(13, 0); b.close()
    c.drawPath(b, S_(INK, .95, 5)); br = rr(-22, -4, 22, 4, 4); c.drawRRect(br, S_(INK, .95, 5))
    c.drawPath(b, lin(-15, 0, 15, 0, [AQ_L, AQ, AQ_D])); c.drawRect(skia.Rect(-13.5, -9, 13.5, -3), P_((1, .86, .35)))
    c.drawRRect(br, lin(-22, 0, 22, 0, [AQ_L, AQ, AQ_D]))
def snowman(c, s):
    # shadow
    k = 1 - min(.5, s["y"] / 60)
    c.drawOval(skia.Rect(s["x"] - 30 * k, -5, s["x"] + 30 * k, 6), P_((.30, .16, .38), .5))
    c.translate(s["x"], -s["y"]); c.rotate(s["lean"]); c.scale(1 - s["sq"], 1 + s["sq"])
    for q in (-1, 1):                                  # stick arms
        a = s["arm"]; x1, y1 = q * (35 + 5 * a), -26 - 30 * a
        for col, w in ((INK, 8), ((.62, .36, .20), 4.5)):
            c.drawLine(q * 20, -30, x1, y1, S_(col, 1, w)); c.drawLine(q * 31, -27 - 18 * a, q * 40, -24 - 17 * a, S_(col, 1, w * .75))
    snowball(c, 0, -23, 28, 24)
    for y in (-30, -18): c.drawCircle(1, y, 3, P_(INK))
    sc = rr(-17, -48, 17, -39, 4.5)
    c.save(); c.translate(0, 0)
    c.save(); c.translate(0, -45 - s["head"]); c.rotate(s["tilt"])
    snowball(c, 0, -13, 19, 17.5)
    for q in (-1, 1): c.drawCircle(q * 7, -17, 2.9, P_(INK))
    m = s["mouth"]; c.drawOval(skia.Rect(-4 - m, -7 - 1.5 * m, 4 + m, -4 + 2.5 * m), P_(INK))
    n = skia.Path(); n.moveTo(-1, -14.5); n.lineTo(15, -10); n.lineTo(-1, -7.5); n.close(); c.drawPath(n, S_(INK, .8, 2.4)); c.drawPath(n, P_(ORG))
    c.translate(0, -28 - s["hat"]); c.save(); c.translate(0, -9); c.rotate(s["hr"]); c.translate(0, 9); hat(c); c.restore()
    c.restore()
    c.drawRRect(sc, S_(INK, .95, 4)); c.drawRRect(sc, P_(AQ)); t_ = rr(8, -43, 17, -24, 3); c.drawRRect(t_, S_(INK, .95, 3.4)); c.drawRRect(t_, P_(AQ_D))
    c.restore()

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 14, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [(.36, .13, .36), (.62, .22, .40), (.78, .34, .38)]))
        for r in range(NR):                                    # eight snowy terraces with little pines behind
            y = YTOP + (r + 1) * RH - 7
            for k in range(NC + 1):
                x = X0 + k * CWD + float(q.uniform(-6, 6)); h = float(q.uniform(44, 62))
                for j in range(3):
                    p = skia.Path(); w_ = 11 + 5 * j; yy = y - 12 - h + j * h * .28
                    p.moveTo(x, yy); p.lineTo(x + w_, yy + h * .44); p.lineTo(x - w_, yy + h * .44); p.close(); c.drawPath(p, P_((.30, .12, .33), .55))
            p = skia.Path(); p.moveTo(R_.left(), y - 13)
            for k in range(8):
                x = R_.left() + (k + 1) * R_.width() / 8; p.quadTo(x - R_.width() / 16, y - 13 - 9 * (1 if (k + r) % 2 else -.2), x, y - 13)
            p.lineTo(R_.right(), y + 11); p.lineTo(R_.left(), y + 11); p.close()
            c.drawPath(p, lin(0, y - 20, 0, y + 11, [(1.0, .80, .80), (.80, .64, .84)]))
            c.drawRect(skia.Rect(R_.left(), y + 9, R_.right(), y + 24), lin(0, y + 9, 0, y + 24, [(.24, .08, .28), (.4, .14, .36)], alphas=[.5, 0]))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_(ACC, .35, 2))
    return base.makeImageSnapshot()

_f = np.random.default_rng(77)
FLK = [(float(_f.uniform(BOARD.left(), BOARD.right())), float(_f.uniform(0, 1)), int(_f.integers(1, 4)), float(_f.uniform(1.6, 3.6)), float(_f.uniform(0, 6.28))) for _ in range(90)]
def snow(c, t):
    H_ = BOARD.height() + 20
    for x, y0, k, r, ph in FLK:
        y = BOARD.top() - 10 + ((y0 + k * t / LOOP) % 1) * H_
        c.drawCircle(x + 10 * math.sin(2 * math.pi * 2 * t / LOOP + ph), y, r, P_((1, 1, 1), .55))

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
        for g in G:
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); snowman(c, pose(g, t)); c.restore()
        snow(c, t)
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
def clack(f0):
    n = int(.13 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 42) + .4 * np.sin(2 * np.pi * f0 * 2.4 * t) * np.exp(-t * 80)
    s += bp(_cr.standard_normal(n), 900, 4000) * np.exp(-t * 170) * .5
    return s * np.minimum(1, t * 2500) * .6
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
            f = f0 * (.92 if e["k"] == "head" else 1)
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
    print(len(G), "snowmen; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_snowmen.mp4"))
