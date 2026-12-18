"""SPOT IT v3 (13:00, 2026-12-18): WHICH OWL'S HEAD / DOES A FULL SPIN?
64 identical cartoon owls, 8 columns A-H x 8 rows, sitting on moonlit branches. Every owl keeps tilting its head
left and right (up to ~90 deg each way, like real owls), 16-20 moves per 12 s loop, +-25% speed, random phase,
blinking and flapping now and then. Legal DECOYS at the odd one's moments: a big fast SWEEP (-90 -> +90 through
upright) and a wing FLAP.
ONE (ODD) twice per loop spins its head a whole turn (through upside down, ~0.6 s).
Rule type: OVER THE TOP / ALL THE WAY ROUND.  Accent: LAVENDER.  Family: owls (new, a CHARACTER).
Arrangement: MOONLIT BRANCHES (one night forest, each row one continuous branch).
Sound: a soft wooden tick per head move (pentatonic by row, panned by x), soft hoot per wing flap, night bed.
Reproduce: python3 spot_owls.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/ow"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 132.0, 980.0
YTOP, YBOT = 522.0, 1514.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "4.6"))
SEED = int(os.environ.get("SEED", "1818"))
NDEC = 6
AMAX = 92
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

def seq(n):
    """closed list of tilt angles; neighbours differ by 55+ deg"""
    while True:
        a = [float(rng.uniform(-AMAX, AMAX)) for _ in range(n)]
        if all(55 <= abs(a[k] - a[k - 1]) for k in range(n)): return a

def build(ev, kinds):
    """moves whose centres sit at phase-jittered times; moves nearest to ev become `kinds` (spin / sweep / None)."""
    n = int(rng.integers(15, 20)); per = LOOP / n
    off = float(rng.uniform(0, per))
    tc = [off + k * per + float(rng.uniform(-.16, .16)) * per for k in range(n)]
    du = [float(rng.uniform(.36, .56)) * rng.uniform(.9, 1.1) for _ in range(n)]
    a = seq(n)                                  # a[k] = angle AFTER move k
    sp = {}
    for e, kd in zip(ev, kinds):
        if kd is None: continue
        k = int(np.argmin([min(abs(t - e), LOOP - abs(t - e)) for t in tc]))
        tc[k] = e
        if kd == "spin":
            sg = float(rng.choice([-1, 1])); b = sg * float(rng.uniform(35, 60))
            a[k - 1] = -b * .6; a[k] = b * .5; sp[k] = sg; du[k] = .62
        else:
            sg = float(rng.choice([-1, 1])); a[k - 1] = -sg * AMAX; a[k] = sg * AMAX; du[k] = .46
    mv = []
    for k in range(n):
        a1 = a[k] + (360 * sp[k] if k in sp else 0)
        mv.append(dict(t0=tc[k] - du[k] / 2, t1=tc[k] + du[k] / 2, a0=a[k - 1], a1=a1, spin=k in sp))
    ms = sorted(mv, key=lambda m: m["t0"])
    for p, q in zip(ms, ms[1:] + [dict(ms[0], t0=ms[0]["t0"] + LOOP)]):
        if p["t1"] > q["t0"] - .02:
            if p["t1"] - q["t0"] > .25: return build(ev, kinds)
            c = (p["t1"] + q["t0"]) / 2
            if p["spin"]: q_ = p["t1"] + .02; (ms[0] if q["t0"] > ms[-1]["t0"] else q)["t0"] = q_ - (LOOP if q["t0"] > ms[-1]["t0"] else 0)
            else: p["t1"] = q["t0"] - .02
    if any(m["t1"] - m["t0"] < .28 for m in ms): return build(ev, kinds)
    return ms

EV = [EV0, EV0 + 6.1]
ODDG["mv"] = build(EV, ["spin", "spin"])
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for k in range(NDEC):
    g = cand[k]; e = [x + rng.uniform(-.25, .25) for x in EV]
    g["mv"] = build(e, ["sweep", "sweep"]); DEC.append("%s%d" % g["lab"])
for g in G:
    if "mv" not in g: g["mv"] = build([0, 0], [None, None])
    g["flap"] = sorted(float(x) for x in (rng.uniform(0, 5.2), rng.uniform(6, 11.2)))
    g["blink"] = [float(x) for x in rng.uniform(0, LOOP, 4)]
    if g["odd"]: g["flap"] = [2.2, 8.0]; g["blink"] = [1.2, 7.1]

def cyc(t, t0): return (t - t0 + LOOP / 2) % LOOP - LOOP / 2
def ease(u):
    u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def angle(g, t):
    best = None
    for m in g["mv"]:
        d = (t - m["t0"]) % LOOP
        if best is None or d < best[0]: best = (d, m)
    d, m = best; D = m["t1"] - m["t0"]; u = d / D
    if u < 1: return m["a0"] + (m["a1"] - m["a0"]) * (u + .35 * math.sin(2 * math.pi * u) / (2 * math.pi) if m["spin"] else ease(u))
    a = m["a1"] - (360 * round(m["a1"] / 360) if m["spin"] else 0)
    s = 1 if m["a1"] > m["a0"] else -1                       # tiny settle
    return a + s * 5 * math.exp(-(d - D) * 9) * math.sin((d - D) * 22)
def flap(g, t):
    for f in g["flap"]:
        d = cyc(t, f)
        if 0 <= d < .72: return math.sin(math.pi * d / .72) ** .7 * (.6 + .4 * math.cos(d / .72 * 4 * math.pi)), d / .72
    return 0.0, 0.0
def blink(g, t):
    for b in g["blink"]:
        d = abs(cyc(t, b))
        if d < .11: return 1 - d / .11
    return 0.0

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
L1, L2 = os.environ.get("L1", "WHICH OWL'S HEAD"), os.environ.get("L2", "DOES A FULL SPIN?")
FQ = float(os.environ.get("FQ", "90"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.78, .66, 1.0)                          # lavender
INK = (.10, .06, .10)
BR, BR_L, BR_D = (.66, .42, .24), (.86, .60, .36), (.40, .23, .14)
CRM, CRM_D = (1.0, .93, .80), (.90, .76, .58)
EYE, EYE_L = (1.0, .66, .08), (1.0, .86, .30)
BOARD = skia.Rect(X0 - 4, YTOP - 4, X1 + 4, YBOT + 4)
PERCH = 50.0

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [(.16, .15, .40), (.29, .24, .56), (.42, .32, .62)], [0, .5, 1]))
        mx, my = 720, YTOP + 235
        c.drawCircle(mx, my, 620, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((mx, my), 620,
            [c4((.85, .80, 1), .50).toColor(), c4((.6, .5, .95), .16).toColor(), c4((.5, .4, .9), 0).toColor()], [0, .45, 1])))
        c.drawCircle(mx, my, 165, rad(mx - 40, my - 40, 230, [(.97, .94, 1), (.82, .77, .95)]))
        for (dx, dy, rr_) in ((-60, 30, 26), (40, -50, 18), (60, 60, 32), (-20, -80, 12)):
            c.drawCircle(mx + dx, my + dy, rr_, P_((.70, .64, .88), .45))
        for _ in range(130):
            c.drawCircle(q.uniform(R_.left(), R_.right()), q.uniform(R_.top(), R_.bottom() - 250), q.uniform(.8, 2.4), P_((1, 1, 1), q.uniform(.3, .8)))
        for lay, (col, n, wd) in enumerate((((.22, .18, .46), 7, 34), ((.15, .12, .34), 5, 52))):
            for k in range(n):
                x = R_.left() + (k + .5 + q.uniform(-.3, .3)) * (R_.width() / n)
                if abs(x - mx) < 165 + wd: continue               # keep the moon clear
                p = skia.Path(); p.moveTo(x - wd * .35, R_.top()); p.lineTo(x + wd * .35, R_.top()); p.lineTo(x + wd * .7, R_.bottom()); p.lineTo(x - wd * .7, R_.bottom()); p.close()
                c.drawPath(p, P_(col, .55))
        for r in range(NR):
            y = YTOP + r * RH + RH / 2 + PERCH
            pts = [(X0 - 20 + k * 40, y + 5 + 2.5 * math.sin(k * .7 + r * 2)) for k in range(24)]
            p = skia.Path(); p.moveTo(*pts[0])
            for a in pts[1:]: p.lineTo(*a)
            c.drawPath(p, S_(INK, .9, 15)); c.drawPath(p, S_((.36, .22, .22), 1, 11))
            c.save(); c.translate(0, -3); c.drawPath(p, S_((.62, .44, .42), .9, 3)); c.restore()
            for i in range(NC + 1):
                x = X0 + i * CWD + q.uniform(-5, 5)
                for s_ in (-1, 1):
                    c.save(); c.translate(x, y + 5); c.rotate(s_ * q.uniform(20, 50))
                    lf = skia.Path(); lf.moveTo(0, 0); lf.quadTo(-8, -12, 0, -25); lf.quadTo(8, -12, 0, 0)
                    c.drawPath(lf, P_((.30, .58, .50) if s_ > 0 else (.22, .45, .44))); c.restore()
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_(ACC, .35, 2))
    return base.makeImageSnapshot()

def wing(c, sd, fl):
    c.save(); c.translate(sd * 29, 2); c.rotate(-sd * (6 + 112 * fl))
    p = skia.Path(); p.moveTo(-sd * 5, -8); p.quadTo(sd * 17, 0, sd * 12, 27); p.quadTo(sd * 4, 42, -sd * 3, 32); p.close()
    c.drawPath(p, S_(INK, .95, 3.4)); c.drawPath(p, lin(0, -8, 0, 36, [BR, BR_D]))
    for k in (12, 21): c.drawLine(sd * 1, k, sd * 9, k + 3, S_(BR_L, .6, 2))
    c.restore()

def draw_owl(c, ang, fl, fu, bl):
    """origin = cell centre; perch at y=PERCH"""
    lift = -9 * math.sin(math.pi * fu) if fu else 0
    lean = math.sin(math.radians(max(-120, min(120, (ang + 180) % 360 - 180))))
    for sd in (-1, 1):                                     # feet
        for k in (-5, 0, 5): c.drawLine(sd * 13 + k, PERCH - 5 + lift * .6, sd * 13 + k * 1.2, PERCH + 4 + lift * .6, S_((1, .6, .2), 1, 4))
    c.save(); c.translate(0, lift + PERCH); c.rotate(lean * 4); c.translate(0, -PERCH)
    for sd in (-1, 1): 
        if fl > .25: wing(c, sd, fl)
    b = skia.Path(); b.moveTo(0, -24); b.cubicTo(44, -24, 44, 47, 0, 47); b.cubicTo(-44, 47, -44, -24, 0, -24); b.close()
    c.drawPath(b, S_(INK, .95, 4)); c.drawPath(b, lin(-30, 0, 30, 10, [BR_L, BR, BR_D], [0, .5, 1]))
    c.drawOval(skia.Rect(-21, 4, 21, 45), P_(CRM_D))
    for yy, xs in ((24, (-9, 0, 9)), (32, (-5, 5)), (39, (0,))):
        for x in xs:
            p = skia.Path(); p.moveTo(x - 4, yy - 2); p.lineTo(x, yy + 2.5); p.lineTo(x + 4, yy - 2); c.drawPath(p, S_(BR, .9, 2.4))
    for sd in (-1, 1): 
        if fl <= .25: wing(c, sd, fl)
    # head
    c.translate(lean * 7, -16); c.drawOval(skia.Rect(-30, 14, 30, 40), P_(INK, .28)); c.rotate(ang)
    for sd in (-1, 1):
        p = skia.Path(); p.moveTo(sd * 36, -14); p.quadTo(sd * 40, -34, sd * 35, -44); p.quadTo(sd * 20, -38, sd * 8, -30); p.close()
        c.drawPath(p, S_(INK, .95, 4)); c.drawPath(p, P_(BR_D))
    hd = skia.Rect(-41, -35, 41, 33)
    c.drawOval(hd, S_(INK, .95, 4)); c.drawOval(hd, rad(0, -26, 66, [BR_L, BR, BR_D], [0, .5, 1]))
    for sd in (-1, 1):
        c.drawCircle(sd * 17.5, 1, 20.5, P_(CRM)); c.drawCircle(sd * 17.5, 1, 20.5, S_(CRM_D, 1, 1.6))
    v = skia.Path(); v.moveTo(-15, -27); v.lineTo(0, -4); v.lineTo(15, -27); v.close(); c.drawPath(v, P_(BR_D))
    for sd in (-1, 1):
        x = sd * 17
        c.drawCircle(x, 0, 14.6, P_(INK)); c.drawCircle(x, 0, 13, rad(x, 3, 14, [EYE_L, EYE]))
        c.drawCircle(x, 0, 7.6, P_(INK)); c.drawCircle(x - 3, -3.5, 2.8, P_((1, 1, 1)))
        if bl > 0:
            lid = skia.Path(); lid.addCircle(x, 0, 14.6); yl = -15 + 27 * bl       # curved upper eyelid + lash line
            c.save(); c.clipPath(lid, skia.ClipOp.kIntersect, True)
            q = skia.Path(); q.moveTo(x - 17, -17); q.lineTo(x + 17, -17); q.lineTo(x + 17, yl - 4); q.quadTo(x, yl + 6, x - 17, yl - 4); q.close()
            c.drawPath(q, P_(BR_L)); c.drawPath(q, S_(INK, .95, 3)); c.restore(); c.drawCircle(x, 0, 14.2, S_(INK, .95, 2.4))
    k = skia.Path(); k.moveTo(-7, 7); k.quadTo(0, 2, 7, 7); k.quadTo(4, 18, 0, 23); k.quadTo(-4, 18, -7, 7); k.close()
    c.drawPath(k, S_(INK, .95, 3)); c.drawPath(k, P_((1, .50, .14)))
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
        for g in G:
            fl, fu = flap(g, t)
            c.save(); c.translate(g["cx"], g["cy"] + 3); c.translate(0, PERCH); c.scale(.94, .94); c.translate(0, -PERCH); draw_owl(c, angle(g, t), fl, fu, blink(g, t)); c.restore()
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
def hoot(f0):
    n = int(.42 * SR); t = np.arange(n) / SR
    f = f0 * (1 + .06 * np.exp(-t * 14) - .05 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .15 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return s * np.sin(np.pi * t / .42) ** 1.2 * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 523.25)
        for m_ in g["mv"]:
            evs.append(((m_["t0"] + m_["t1"]) / 2, round(f0 * (1.06 if m_["spin"] else 1), 2), g["cx"], .55))
        for f_ in g["flap"]: evs.append((f_ + .1, -round(f0 / 2, 2), g["cx"], .30))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key) if key > 0 else hoot(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless night breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "owls; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_owls.mp4"))
