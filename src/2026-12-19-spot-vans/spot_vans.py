"""SPOT IT v3 (15:00, 2026-12-19): WHICH VAN / GROWS LEGS?
60 identical ice-cream vans, 6 columns A-F x 10 sunny beach roads. Every van rolls to and
fro on its wheels and keeps hopping: jumps (wheels and all), lifts on bouncy springs, wheelies.
ONE (ODD) twice per loop stands up on two LEGS in stripy socks (~0.6 s) and runs on the spot.
Rule type: GROWS LEGS (new).  Accent: BUBBLEGUM PINK.  Family: ice-cream vans (new).
Sound: springy 'boing-bloop' per hop + soft rubber thump on landing (pentatonic by row, panned), light sea breeze.
Reproduce: python3 spot_vans.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/vn"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 142.0, 968.0
YTOP, YBOT = 556.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "6"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "5.2"))
SEED = int(os.environ.get("SEED", "1915"))
NDEC = int(os.environ.get("NDEC", "8"))
KS = float(os.environ.get("KS", ".95"))
OD = float(os.environ.get("OD", ".62"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 13))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]

def build(at=(), kind=None):
    """hops: dict(t start, d, h height, k kind)"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)), h=float(rng.uniform(17, 22)),
                   k=str(rng.choice(["jump", "lift", "wheelie"], p=[.36, .42, .22]))) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, h=22., k=kind if kind != "mix" else str(rng.choice(["lift", "lift", "jump"]))))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "legs")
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
    x = 12 * math.sin(w)
    s = dict(x=x, roll=x / 11 * 57.3, y=0., lift=0., legs=0., tilt=-3.2 * math.cos(w), wh=0., bob=1.6 * math.sin(2 * w2), cone=9 * math.sin(w2), run=0.)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            s["cone"] += 14 * math.sin(4 * math.pi * u)
            if e["k"] == "jump": s["y"] = e["h"] * arc; s["tilt"] += 7 * math.sin(2 * math.pi * u)
            elif e["k"] == "lift": s["lift"] = e["h"] * arc; s["tilt"] += 5 * math.sin(2 * math.pi * u)
            elif e["k"] == "wheelie": s["wh"] = 19 * arc
            elif e["k"] == "legs": s["legs"] = e["h"] * arc; s["run"] = 2 * math.pi * 2 * u; s["tilt"] += 4 * math.sin(4 * math.pi * u)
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
L1, L2 = os.environ.get("L1", "WHICH VAN"), os.environ.get("L2", "GROWS LEGS?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .50, .74)                          # bubblegum pink
INK = (.20, .09, .16)
PK, PK_L, PK_D = (1.0, .44, .68), (1.0, .70, .84), (.82, .24, .50)
CR, CR_D = (1.0, .97, .90), (.93, .84, .76)
BOARD = skia.Rect(X0 - 16, 524, X1 + 16, YBOT + 4)

def wheel(c, x, y, a):
    c.save(); c.translate(x, y)
    c.drawCircle(0, 0, 12, P_(INK)); c.drawCircle(0, 0, 7.2, P_(CR)); c.rotate(a)
    for k in range(3): c.drawLine(-6, 0, 6, 0, S_(PK_D, 1, 2.6)); c.rotate(60)
    c.restore()
def spring(c, x, y0, y1):
    if y0 - y1 < 2: return
    p = skia.Path(); n = 5; p.moveTo(x, y0)
    for k in range(1, n + 1): p.lineTo(x + (7 if k % 2 else -7) * (k < n), y0 + (y1 - y0) * k / n)
    c.drawPath(p, S_(INK, 1, 6.5)); c.drawPath(p, S_((.80, .84, .90), 1, 3))
def van(c, s, shadow=False):                                         # origin = on the road under the middle of the van
    air = s["y"] + s["legs"]
    k = 1 - min(.35, air / 70)
    if shadow: c.drawOval(skia.Rect(s["x"] - 52 * k, -5, s["x"] + 52 * k, 6), P_((.35, .22, .30), .45)); return
    c.translate(s["x"], -s["y"])
    if s["legs"] > .5:
        L = s["legs"]
        for q in (-1, 1):                              # two running legs in stripy socks + red sneakers
            sw = math.sin(s["run"] + (q > 0) * math.pi); up = max(0, math.cos(s["run"] + (q > 0) * math.pi)) * 5 * min(1, L / 18)
            hx, fx, fy = q * 13, q * 14 + 8 * sw * min(1, L / 18), -4 - up
            top = -L - 10
            c.drawLine(hx, top, fx, fy, S_(INK, 1, 13)); c.drawLine(hx, top, fx, fy, S_((1, 1, 1), 1, 8.5))
            for j in range(1, 4):
                v = 1 - j / 4.2; px, py = hx + (fx - hx) * v, top + (fy - top) * v
                c.drawLine(px - 3.6, py, px + 3.6, py, S_((.10, .62, .60), 1, 3.2))
            sh = rr(fx - 8, fy - 5, fx + 14, fy + 5, 5); c.drawRRect(sh, S_(INK, 1, 4)); c.drawRRect(sh, P_((.95, .20, .16)))
            c.drawLine(fx - 6, fy + 4, fx + 12, fy + 4, S_((1, 1, 1), 1, 2.4))
        c.translate(0, -L)
    if s["wh"]: c.translate(-31, -12); c.rotate(-s["wh"]); c.translate(31, 12)
    lf = s["lift"]
    for q in (-31, 31): spring(c, q, -14, -16 - lf)
    for q in (-31, 31): wheel(c, q, -12, s["roll"])
    c.translate(0, -lf - 14 + s["bob"] * .5); c.rotate(s["tilt"])
    # big wobbling cone on the roof
    c.save(); c.translate(-14, -46); c.rotate(s["cone"])
    cn = skia.Path(); cn.moveTo(-9, -8); cn.lineTo(9, -8); cn.lineTo(0, 8); cn.close()
    c.drawPath(cn, S_(INK, 1, 5)); c.drawPath(cn, P_((.95, .66, .30)))
    for yy, rw, rh in ((-12, 13, 7), (-20, 9, 6)):
        o = skia.Rect(-rw, yy - rh, rw, yy + rh); c.drawOval(o, S_(INK, 1, 5))
    for yy, rw, rh in ((-12, 13, 7), (-20, 9, 6)):
        o = skia.Rect(-rw, yy - rh, rw, yy + rh); c.drawOval(o, P_(PK_L if yy > -15 else (1, 1, 1)))
    c.restore()
    # body
    b = skia.Path(); b.moveTo(-53, 0); b.lineTo(-53, -38); b.quadTo(-53, -46, -45, -46); b.lineTo(24, -46); b.quadTo(32, -46, 36, -39)
    b.lineTo(44, -23); b.quadTo(54, -21, 54, -13); b.lineTo(54, 0); b.close()
    c.drawPath(b, S_(INK, 1, 6)); c.drawPath(b, lin(0, -46, 0, 0, [CR, CR, CR_D]))
    c.save(); c.clipPath(b, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect(-60, -15, 60, 4), lin(0, -15, 0, 2, [PK, PK_D]))
    c.restore()
    for q in (-31, 31): c.drawArc(skia.Rect(q - 15, -13, q + 15, 17), 180, 180, True, P_(INK))
    # serving hatch + driver window
    c.drawRect(skia.Rect(-42, -35, 6, -18), P_((.36, .20, .34))); 
    for j, col in enumerate(((1, .85, .45), (.62, .90, .78), (1, .62, .78))):
        c.drawCircle(-33 + j * 15, -20, 5, P_(col))
    c.drawRect(skia.Rect(-45, -19, 9, -15), P_(CR)); c.drawRect(skia.Rect(-45, -19, 9, -15), S_(INK, .9, 1.6))
    for j in range(6):
        x = -46 + j * 9.4; a_ = skia.Path(); a_.moveTo(x, -39); a_.lineTo(x + 9.4, -39); a_.lineTo(x + 9.4, -31); a_.arcTo(skia.Rect(x, -35, x + 9.4, -27), 0, 180, False); a_.close()
        c.drawPath(a_, P_(PK if j % 2 else (1, 1, 1)))
    w_ = skia.Path(); w_.moveTo(15, -39); w_.lineTo(27, -39); w_.lineTo(37, -20); w_.lineTo(15, -20); w_.close()
    c.drawPath(w_, S_(INK, 1, 3)); c.drawPath(w_, P_((.62, .88, .96)))
    c.drawCircle(48, -10, 4.2, S_(INK, 1, 2.5)); c.drawCircle(48, -10, 4.2, P_((1, .90, .50)))

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 14, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, P_((.50, .84, .90)))
        for r in range(NR):                            # ten sunny beach roads: sky, sea, sand, tarmac
            y = YTOP + (r + 1) * RH; t_ = y - RH if r else R_.top()
            c.drawRect(skia.Rect(R_.left(), t_, R_.right(), y - 30), lin(0, t_, 0, y - 30, [(.60, .89, .96), (.80, .95, .95)]))
            c.drawRect(skia.Rect(R_.left(), y - 44, R_.right(), y - 26), lin(0, y - 44, 0, y - 26, [(.20, .70, .76), (.38, .82, .82)]))
            c.drawRect(skia.Rect(R_.left(), y - 29, R_.right(), y + (6 if r == NR - 1 else 0)), lin(0, y - 29, 0, y, [(1.0, .90, .68), (.96, .82, .58)]))
            c.drawRect(skia.Rect(R_.left(), y - 19, R_.right(), y - 4), P_((.60, .52, .60)))
            x = R_.left() + float(q.uniform(0, 30))
            while x < R_.right(): c.drawLine(x, y - 11.5, x + 16, y - 11.5, S_((1, .97, .88), .75, 2.2)); x += 38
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
        for g in G:                                        # every shadow first, so none falls on a cone below
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); van(c, pose(g, t), True); c.restore()
        for g in reversed(G):                              # upper rows on top, so feet and wheels are never covered
            c.save(); c.translate(g["cx"], g["gy"]); c.scale(KS, KS); van(c, pose(g, t)); c.restore()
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
            f = f0 * (.92 if e["k"] == "legs" else 1)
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
    print(len(G), "vans; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_vans.mp4"))
