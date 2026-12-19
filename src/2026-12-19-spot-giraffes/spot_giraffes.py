"""SPOT IT v3 (18:00, 2026-12-19): WHICH GIRAFFE'S / NECK STRETCHES?
63 identical cartoon giraffes, 9 columns A-I x 7 savanna ridges. Every giraffe trots on the spot, sways
its neck and keeps doing things: jumps (feet leave the ground), rears up on its hind legs, dips its head.
ONE (ODD) twice per loop keeps its feet on the ground and its NECK shoots up to ~2.4x its length (~0.6 s).
Rule type: STRETCHES (new).  Accent: EMERALD.  Family: giraffes (new).
Sound: soft 'bloop' per move + hoof clop on landing (pentatonic by row, panned), light savanna breeze.
Reproduce: python3 spot_giraffes.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/gf"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGHI"
NC, NR = 9, 7
X0, X1 = 134.0, 966.0
YTOP, YBOT = 548.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "6")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "1964"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".90"))
NK = float(os.environ.get("NK", "62"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 12))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(22, 30)),
                   k=str(rng.choice(["jump", "rear", "nod"], p=[.42, .26, .32]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=30., k=kind if kind != "mix" else str(rng.choice(["jump", "jump", "rear"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "neck")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 4]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([4, 5, 6])); g["ph"] = float(rng.uniform(0, 6.28)); g["q"] = int(rng.choice([9, 10, 11, 13]))

def pose(g, t):
    w = 2 * math.pi * g["k"] * t / LOOP + g["ph"]; w2 = 2 * math.pi * g["q"] * t / LOOP + g["ph"]
    s = dict(face=1 if g["r"] % 2 == 0 else -1, x=6 * math.sin(w) - (9 if g["r"] % 2 == 0 else -9), y=0., neck=0., rear=0., th=5 + 13 * math.sin(w), trot=w2, tr=1., tuck=0.,
             bob=2.2 * abs(math.sin(w2)), ear=14 * math.sin(w2 * 2), tail=26 * math.sin(w2 + 1), head=7 * math.sin(w + 1))
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            if e["k"] == "jump": s["y"] = e["h"] * arc; s["tuck"] = arc; s["tr"] = 1 - arc; s["th"] += 9 * math.sin(2 * math.pi * u)
            elif e["k"] == "rear": s["rear"] = 27 * arc; s["th"] += 4 * arc; s["tr"] = 1 - .6 * arc
            elif e["k"] == "nod": s["th"] += (37 - .6 * s["th"]) * arc; s["head"] += 22 * arc
            elif e["k"] == "neck": s["neck"] = NK * arc; s["th"] *= 1 - .8 * arc; s["ear"] += 12 * math.sin(6 * math.pi * u)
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
L1, L2 = os.environ.get("L1", "WHICH GIRAFFE'S"), os.environ.get("L2", "NECK STRETCHES?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.22, .90, .56)                          # emerald
INK = (.20, .11, .06)
GO, GO_L, GO_D = (1.0, .78, .30), (1.0, .88, .50), (.93, .62, .20)
BR = (.66, .34, .13)
CR = (1.0, .95, .82)
BOARD = skia.Rect(X0 - 18, 524, X1 + 14, YBOT + 4)

def blob(x, y, r, seed):
    p = skia.Path(); q = np.random.default_rng(seed); n = 6
    for k in range(n):
        a = k * 2 * math.pi / n + q.uniform(-.25, .25); rr_ = r * q.uniform(.8, 1.15)
        (p.lineTo if k else p.moveTo)(x + rr_ * math.cos(a), y + rr_ * math.sin(a))
    p.close(); return p
SPOTS = [blob(x, y, r, i) for i, (x, y, r) in enumerate([(-17, -50, 6.5), (-3, -55, 6), (-6, -41, 5.5), (10, -46, 6.5), (-22, -38, 4.5), (20, -56, 5)])]
def leg(c, hx, hy, fx, fy, back):
    c.drawLine(hx, hy, fx, fy, S_(INK, 1, 13))
def leg2(c, hx, hy, fx, fy, back):
    c.drawLine(hx, hy, fx, fy, S_(GO_D if back else GO, 1, 8))
    c.drawLine(fx, fy - 1.5, fx, fy + .5, S_(BR if not back else (.50, .25, .10), 1, 8))
def giraffe(c, s, shadow=False):                                     # origin = on the ground under the belly, faces right
    k = 1 - min(.4, s["y"] / 70)
    if shadow: c.drawOval(skia.Rect(s["x"] - 34 * k, -5, s["x"] + 34 * k, 6), P_((.02, .16, .10), .5)); return
    c.translate(s["x"], -s["y"]); c.scale(s["face"], 1)
    if s["rear"]: c.translate(-17, -4); c.rotate(-s["rear"]); c.translate(17, 4)
    b = -s["bob"] * s["tr"]
    legs = []
    for i, (hx, back) in enumerate(((-12, 1), (18, 1), (-19, 0), (11, 0))):
        ph = s["trot"] + (0, math.pi, math.pi, 0)[i]
        sw = math.sin(ph) * 7 * s["tr"]; up = max(0, math.cos(ph)) * 6 * s["tr"]
        front = hx > 0
        tx = (9 if front else -9) * s["tuck"]; ty = 10 * s["tuck"]
        if front and s["rear"]: tx += 10 * s["rear"] / 27; ty += 10 * s["rear"] / 27
        legs.append((hx, -38 + b, hx + sw + tx, -5 - up - ty, back))
    # tail
    c.save(); c.translate(-27, -52 + b); c.rotate(s["tail"])
    c.drawLine(0, 0, -8, 18, S_(INK, 1, 7)); c.drawLine(0, 0, -8, 18, S_(GO_D, 1, 3.4)); c.drawCircle(-9, 21, 5, P_(INK)); c.drawCircle(-9, 21, 3, P_(BR)); c.restore()
    for l in legs[:2]: leg(c, *l); leg2(c, *l)
    # neck
    L = 40 + s["neck"]; th = math.radians(s["th"]); bx, by = 18, -54 + b
    mx, my = bx + 4 + .5 * L * math.sin(th * .55), by - .5 * L * math.cos(th * .55)
    ex, ey = bx + 4 + L * math.sin(th), by - L * math.cos(th)
    nk = skia.Path(); nk.moveTo(bx, by + 4); nk.quadTo(mx, my, ex, ey)
    body = rr(-30, -66 + b, 29, -30 + b, 17)
    c.drawPath(nk, S_(INK, 1, 25)); c.drawRRect(body, S_(INK, 1, 6))
    for l in legs[2:]: leg(c, *l)
    for l in legs[2:]: leg2(c, *l)
    c.drawRRect(body, lin(0, -66 + b, 0, -30 + b, [GO_L, GO, GO_D]))
    c.save(); c.clipRRect(body, skia.ClipOp.kIntersect, True); c.translate(0, b)
    for p in SPOTS: c.drawPath(p, P_(BR))
    c.restore()
    c.drawPath(nk, S_(GO, 1, 19))
    n = max(2, int(round(L / 14)))
    for j in range(n):
        v = (j + .55) / (n + .25); q = 1 - v
        px = q * q * bx + 2 * q * v * mx + v * v * ex; py = q * q * (by + 4) + 2 * q * v * my + v * v * ey
        c.drawPath(blob(px + (3.6 if j % 2 else -3.6), py, 5, 20 + j), P_(BR))
    v = .13; q = 1 - v                                               # emerald scarf at the bottom of the neck
    px = q * q * bx + 2 * q * v * mx + v * v * ex; py = q * q * (by + 4) + 2 * q * v * my + v * v * ey
    c.save(); c.translate(px, py); c.rotate(s["th"] * .5)
    r_ = rr(-13, -5, 13, 5, 5); c.drawRRect(r_, S_(INK, 1, 4)); c.drawRRect(r_, P_((.08, .78, .50))); c.restore()
    # head
    c.save(); c.translate(ex, ey - 4); c.rotate(s["head"] + s["th"] * .35); c.scale(1.12, 1.12)
    for ox in (-5, 5):                                                # horns
        c.drawLine(ox, -8, ox - 1, -18, S_(INK, 1, 7)); c.drawLine(ox, -8, ox - 1, -18, S_(GO_D, 1, 3)); c.drawCircle(ox - 1, -19, 5, P_(INK)); c.drawCircle(ox - 1, -19, 3.2, P_(BR))
    c.save(); c.translate(-10, -6); c.rotate(s["ear"] - 24); e_ = skia.Rect(-13, -4.5, 2, 4.5); c.drawOval(e_, S_(INK, 1, 4.5)); c.drawOval(e_, P_(GO_D)); c.restore()
    h = rr(-13, -12, 14, 10, 10); m = rr(3, -5, 27, 11, 8)
    c.drawRRect(h, S_(INK, 1, 5.5)); c.drawRRect(m, S_(INK, 1, 5.5)); c.drawRRect(h, P_(GO_L)); c.drawRRect(m, P_(CR))
    c.drawCircle(5, -5, 5.2, P_((1, 1, 1))); c.drawCircle(6.4, -4.6, 3.4, P_(INK)); c.drawCircle(7.4, -6, 1.2, P_((1, 1, 1)))
    c.drawCircle(22, -.5, 1.5, P_(INK)); sm = skia.Path(); sm.moveTo(13, 5); sm.quadTo(18, 8, 23, 5); c.drawPath(sm, S_(INK, 1, 1.8))
    c.restore()

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 14, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        for r in range(NR):                            # seven savanna ridges: deep green backdrop, acacias, grass
            y = YTOP + (r + 1) * RH; t_ = y - RH if r else R_.top(); d = r / (NR - 1)
            c.drawRect(skia.Rect(R_.left(), t_, R_.right(), y + 6), lin(0, t_, 0, y - 20, [(.03, .22 + .03 * d, .22), (.07, .42, .32)]))
            x = R_.left() + float(q.uniform(10, 120)); T = (.10, .50, .37)
            while x < R_.right():
                z = float(q.uniform(.8, 1.15))
                c.drawLine(x, y - 20, x + 4, y - 66 * z, S_(T, .6, 6)); c.drawLine(x + 2, y - 44 * z, x + 22, y - 70 * z, S_(T, .6, 4))
                for ox, oy, w_ in ((0, -74, 40), (24, -84, 30), (-18, -84, 26)): c.drawOval(skia.Rect(x + ox - w_, y + oy * z - 9, x + ox + w_, y + oy * z + 9), P_(T, .6))
                x += float(q.uniform(150, 230))
            hill = skia.Path(); hill.moveTo(R_.left(), y + 8); ph = float(q.uniform(0, 6))
            for k in range(41):
                xx = R_.left() + R_.width() * k / 40; hill.lineTo(xx, y - 25 + 3 * math.sin(xx / 95 + ph))
            hill.lineTo(R_.right(), y + 8); hill.close(); c.drawPath(hill, lin(0, y - 28, 0, y, [(.42, .78, .40), (.20, .58, .34)]))
            for k in range(46):
                xx = float(q.uniform(R_.left(), R_.right())); yy = y - float(q.uniform(2, 18))
                c.drawLine(xx, yy, xx + float(q.uniform(-3, 3)), yy - 6, S_((.62, .90, .48), .55, 2))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_(ACC, .35, 2))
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
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        for g in G:
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); giraffe(c, pose(g, t), True); c.restore()
        for g in G:                                        # lower rows on top, so every head is always visible
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); giraffe(c, pose(g, t)); c.restore()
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
            f = f0 * (.92 if e["k"] == "neck" else 1)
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
    print(len(G), "giraffes; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_giraffes.mp4"))
