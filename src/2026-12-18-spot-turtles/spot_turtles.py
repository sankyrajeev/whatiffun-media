"""SPOT IT v3 (15:00, 2026-12-18): WHICH TURTLE / LEAVES ITS SHELL?
63 identical cartoon turtles, 7 columns A-G x 9 rows on a chequered mown lawn. Every turtle walks a few steps, tucks
into its shell, rocks, pops out and walks back the other way (6 or 8 tucks per 12 s loop, random phase, jittered).
Legal DECOYS: the whole shell hops into the air while tucked (the turtle stays inside), several at the odd one's moments.
ONE (ODD) twice per loop jumps right OUT of its shell (spotty underpants), hangs, and drops back in (~0.6 s).
Rule type: LEAVES ITS SHELL (comes apart, new).  Accent: TANGERINE.  Family: turtles (new, a CHARACTER).
Sound: a hollow wooden clack per tuck, a soft bloop per pop (pentatonic by row, panned by x), light breeze.
Reproduce: python3 spot_turtles.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tu"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 146.0, 964.0
YTOP, YBOT = 528.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "4.4"))
SEED = int(os.environ.get("SEED", "1918"))
NDEC = int(os.environ.get("NDEC", "6"))
SC = 1.06
TUCK, POP, LEAP = .16, .20, .60
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 13))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 6.2]

def build(ev, kind):
    """n tucks; tc = start of the tuck, hid = hidden time, kind: None / hop / leap. Cycles nearest to ev get `kind`."""
    n = int(rng.choice([6, 8])); per = LOOP / n; off = rng.uniform(0, per)
    cs = [dict(t=off + k * per + rng.uniform(-.14, .14) * per, hid=float(rng.uniform(.34, .62)),
               kind="hop" if rng.random() < .30 else None, hh=float(rng.uniform(20, 34))) for k in range(n)]
    if ev:
        for c in cs: 
            if kind == "leap": c["kind"] = None
        for e in ev:
            c = min(cs, key=lambda c: abs((c["t"] + .3 - e + 6) % 12 - 6))
            c["t"] = e - .3; c["kind"] = kind; c["hh"] = 36.
            if kind == "leap": c["hid"] = LEAP + .22
            else: c["hid"] = .62
    cs.sort(key=lambda c: c["t"])
    sg = float(rng.choice([-1, 1]))
    for k, c in enumerate(cs):                       # x after walk into tuck k; walk direction alternates
        c["x"] = sg * (1 if k % 2 else -1) * float(rng.uniform(4, 6.5)); c["t"] = float(c["t"])
    for p, q in zip(cs, cs[1:] + [dict(cs[0], t=cs[0]["t"] + LOOP)]):
        if q["t"] - (p["t"] + TUCK + p["hid"] + POP) < .35: return build(ev, kind)
    return cs

ODDG["cs"] = build(EV, "leap")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["cs"] = build([x + rng.uniform(-.2, .2) for x in EV], "hop"); DEC.append("%s%d" % g["lab"])
for g in G:
    if "cs" not in g: g["cs"] = build(None, None)
    g["blink"] = [float(x) for x in rng.uniform(0, LOOP, 4)]

def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def state(g, t):
    cs = g["cs"]; n = len(cs)
    k = min(range(n), key=lambda k: (t - cs[k]["t"]) % LOOP)
    c = cs[k]; q = cs[(k + 1) % n]; d = (t - c["t"]) % LOOP
    s = dict(x=c["x"], dir=1 if c["x"] > 0 else -1, e=1.0, hop=0.0, leap=0.0, rot=0.0, ph=0.0, lu=0.0)
    T2 = TUCK + c["hid"]
    if d < TUCK: s["e"] = 1 - ease(d / TUCK); return s
    nd = 1 if q["x"] > 0 else -1
    if d < T2:
        u = (d - TUCK) / c["hid"]; s["e"] = 0.0
        if u > .5: s["dir"] = nd
        if c["kind"] == "hop":
            v = min(1, max(0, (u - .12) / .8)); s["hop"] = c["hh"] * 4 * v * (1 - v); s["rot"] = 13 * math.sin(2 * math.pi * v)
        elif c["kind"] == "leap":
            v = min(1, max(0, (d - TUCK - .10) / LEAP)); s["dir"] = nd
            s["leap"] = (4 * v * (1 - v)) ** .62 if 0 < v < 1 else 0.0; s["lu"] = v
            s["rot"] = 4 * math.sin(9 * math.pi * v) * (1 - v)
        else: s["rot"] = 9 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u)
        return s
    s["dir"] = nd
    if d < T2 + POP:
        u = (d - T2) / POP; s["e"] = ease(u) + .22 * math.sin(math.pi * u); return s
    w0 = T2 + POP; w1 = (q["t"] - c["t"]) % LOOP
    u = (d - w0) / max(.05, w1 - w0)
    s["x"] = c["x"] + (q["x"] - c["x"]) * ease(u); s["ph"] = (d - w0) * 2 * math.pi * 2.3
    s["ph"] *= 1; s["amp"] = min(1, (d - w0) / .12, (w1 - d) / .12)
    return s
def blink(g, t):
    return max(max(0, 1 - abs((t - b + 6) % 12 - 6) / .1) for b in g["blink"])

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
L1, L2 = os.environ.get("L1", "WHICH TURTLE"), os.environ.get("L2", "LEAVES ITS SHELL?")
FQ = float(os.environ.get("FQ", "96"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .56, .20)                          # tangerine
INK = (.07, .10, .10)
SK, SK_L, SK_D = (.62, .84, .34), (.82, .96, .52), (.40, .62, .24)
SH, SH_L, SH_D = (.98, .50, .14), (1.0, .76, .36), (.74, .28, .08)
CRM, CRM_D = (1.0, .94, .80), (.92, .78, .56)
BOARD = skia.Rect(X0 - 16, YTOP - 4, X1 + 16, YBOT + 4)

def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [(.12, .43, .40), (.10, .36, .34)]))
        for r in range(NR):
            for i in range(NC):
                if (r + i) % 2: c.drawRect(skia.Rect(X0 + i * CWD - 16 * (i == 0), YTOP + r * RH, X0 + (i + 1) * CWD + 16 * (i == NC - 1), YTOP + (r + 1) * RH), P_((.20, .55, .49), .75))
        for _ in range(900):
            x, y = q.uniform(R_.left(), R_.right()), q.uniform(R_.top(), R_.bottom())
            h = q.uniform(5, 11); k = P_((.45, .78, .64), q.uniform(.10, .30), Style=skia.Paint.kStroke_Style, StrokeWidth=2)
            c.drawLine(x, y, x + q.uniform(-3, 3), y - h, k)
        c.drawRect(R_, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((430, YTOP + 150), 1000,
            [c4((1, .96, .7), .20).toColor(), c4((1, .96, .7), 0).toColor(), c4((0, .05, .08), .28).toColor()], [0, .5, 1])))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_(ACC, .35, 2))
    return base.makeImageSnapshot()

def leg(c, x, y, a, dark, L=19):
    c.save(); c.translate(x, y); c.rotate(a)
    b = rr(-7.5, -8, 7.5, L, 7)
    c.drawRRect(b, S_(INK, .95, 4)); c.drawRRect(b, P_(SK_D if dark else SK)); 
    if not dark: c.drawRRect(rr(-4.5, -6, -1, L - 7, 2), P_(SK_L, .7))
    c.restore()

def head(c, x, y, bl, oh=0.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    o = skia.Rect(-14, -15, 17, 13)
    c.drawOval(o, S_(INK, .95, 4)); c.drawOval(o, rad(0, -8, 26, [SK_L, SK, SK_D], [0, .55, 1]))
    c.drawOval(skia.Rect(8, 1, 14, 6), P_((1, .55, .45), .55))
    c.drawCircle(4, -5, 6.6, P_((1, 1, 1))); c.drawCircle(4, -5, 6.6, S_(INK, .9, 1.8))
    c.drawCircle(5.6, -4.6, 3.5 - oh, P_(INK)); c.drawCircle(4.4, -6, 1.2, P_((1, 1, 1)))
    if bl > .3: c.drawCircle(4, -5, 6.6, P_(SK)); c.drawLine(-2, -4, 10, -4, S_(INK, .9, 2.2))
    if oh: c.drawOval(skia.Rect(8, 2, 15, 11), P_((.45, .10, .10)))
    else:
        p = skia.Path(); p.moveTo(4, 5); p.quadTo(10, 9, 15, 3); c.drawPath(p, S_(INK, .85, 2.2))
    c.restore()

def neck(c, x0, y0, x1, y1):
    c.drawLine(x0, y0, x1, y1, S_(INK, .95, 18)); c.drawLine(x0, y0, x1, y1, S_(SK, 1, 14))

def shell(c, dark_holes):
    """origin = bottom centre of the shell"""
    rim = rr(-39, -13, 39, 1, 7)
    d = skia.Path(); d.moveTo(-35, -9); d.cubicTo(-34, -60, 34, -60, 35, -9); d.close()
    c.drawPath(d, S_(INK, .95, 4.6)); c.drawPath(d, rad(-10, -42, 62, [SH_L, SH, SH_D], [0, .5, 1]))
    c.save(); c.clipPath(d, skia.ClipOp.kIntersect, True)
    k = S_(SH_D, .95, 3)
    h = skia.Path(); h.moveTo(-12, -39); h.lineTo(12, -39); h.lineTo(17, -24); h.lineTo(9, -12); h.lineTo(-9, -12); h.lineTo(-17, -24); h.close()
    c.drawPath(h, P_(SH_L, .55)); c.drawPath(h, k)
    for s_ in (-1, 1):
        c.drawLine(s_ * 12, -39, s_ * 17, -50, k); c.drawLine(s_ * 17, -24, s_ * 37, -27, k)
    c.drawOval(skia.Rect(-24, -45, -6, -37), P_((1, 1, 1), .42))
    c.restore()
    c.drawRRect(rim, S_(INK, .95, 4)); c.drawRRect(rim, lin(0, -13, 0, 1, [CRM, CRM_D]))
    if dark_holes > .3:
        for s_ in (-1, 1): c.drawOval(skia.Rect(s_ * 27 - 8, -10, s_ * 27 + 8, -1), P_(INK, .85 * dark_holes))

def naked(c, u, bl):
    """the turtle without its shell; origin = body centre"""
    fl = math.sin(u * math.pi * 7) * 22
    leg(c, -13, 8, 34 + fl, True, 17); leg(c, 13, 8, -34 - fl, True, 17)
    neck(c, 14, -6, 24, -16)
    c.drawLine(-20, 2, -33, -4, S_(INK, .95, 10)); c.drawLine(-20, 2, -33, -4, S_(SK, 1, 6))
    o = skia.Rect(-25, -16, 25, 16)
    c.drawOval(o, S_(INK, .95, 4.4)); c.drawOval(o, rad(-4, -8, 34, [SK_L, SK, SK_D], [0, .6, 1]))
    c.save(); p = skia.Path(); p.addOval(o); c.clipPath(p, skia.ClipOp.kIntersect, True)
    c.drawRect(skia.Rect(-26, -17, 1, 17), P_(CRM))
    for x, y in ((-19, -4), (-10, -10), (-11, 2), (-18, 8), (-4, -4), (-4, 9)): c.drawCircle(x, y, 2.6, P_(SH))
    c.drawLine(1, -17, 1, 17, S_(SH, 1, 3)); c.restore()
    leg(c, -14, 10, 50 - fl, False, 17); leg(c, 14, 6, -60 + fl, False, 17)
    head(c, 27, -22, 0, .6, -8)

def draw_turtle(c, s, bl):
    """origin = ground under the shell centre"""
    e, d, up = s["e"], s["dir"], s["hop"]
    sw = 1 - .006 * up
    c.drawOval(skia.Rect(-42 * sw, -5, 42 * sw, 7), P_((0, .06, .08), .38 * (1 - .012 * up)))
    if s["leap"] > 0:
        c.save(); c.translate(0, -16 - 54 * s["leap"]); c.scale(d, 1); c.rotate(-10 + 20 * s["lu"]); naked(c, s["lu"], bl); c.restore()
    lift = 14 * min(1.15, e); a = s.get("amp", 0)
    c.save(); c.translate(0, -up - lift); c.rotate(s["rot"] + a * 3 * math.sin(s["ph"])); c.scale(d, 1)
    if e > .03:
        sn = a * math.sin(s["ph"]); y = -4 - 16 * (1 - min(1, e))
        leg(c, -17, y, 30 * -sn, True); leg(c, 25, y, 30 * sn, True)
        c.drawLine(-30, -8, -30 - 11 * e, -3 + 2 * sn, S_(INK, .95, 10)); c.drawLine(-30, -8, -30 - 11 * e, -3 + 2 * sn, S_(SK, 1, 6))
        hx, hy = 20 + 19 * e, -10 - 13 * e + 2.5 * a * math.cos(s["ph"])
        neck(c, 20, -8, hx - 5, hy + 5); head(c, hx, hy, bl)
        leg(c, -25, y, 30 * sn, False); leg(c, 17, y, 30 * -sn, False)
    shell(c, 1 - min(1, e * 2))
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
            s = state(g, t)
            c.save(); c.translate(g["cx"] + s["x"], g["gy"]); c.scale(SC, SC); draw_turtle(c, s, blink(g, t)); c.restore()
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
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 392.0)
        for c_ in g["cs"]:
            evs.append((c_["t"] + TUCK * .8, round(f0, 2), g["cx"], .50))
            evs.append((c_["t"] + TUCK + c_["hid"], -round(f0, 2), g["cx"], .34))
            if c_["kind"] == "hop": evs.append((c_["t"] + TUCK + c_["hid"] * .92, round(f0 * .75, 2), g["cx"], .45))
            if c_["kind"] == "leap": evs.append((c_["t"] + TUCK + .10, -round(f0 * 1.12, 2), g["cx"], .50))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = clack(key) if key > 0 else bloop(-key)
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
    print(len(G), "turtles; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_turtles.mp4"))
