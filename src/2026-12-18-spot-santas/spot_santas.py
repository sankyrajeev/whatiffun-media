"""SPOT IT v3 (18:00, 2026-12-18): WHICH SANTA / USES THE DOOR?
63 identical gingerbread houses, 7 columns A-G x 9 snowy streets. Every Santa keeps popping up out of his chimney (waves,
hops, spins) and drops back in; green ELVES use the front doors (legal decoys, 2 per house per loop).
ONE (ODD) twice per loop comes bouncing out of the FRONT DOOR instead (~0.6 s), then goes back in.
Rule type: WRONG EXIT (new).  Accent: CANDY RED.  Family: Santas + gingerbread houses (new, a CHARACTER + object).
Sound: a soft sleigh-bell tick per chimney pop, a wooden knock per door (pentatonic by row, panned by x), winter breeze.
Reproduce: python3 spot_santas.py render x <outdir>"""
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
YTOP, YBOT = 562.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "4.9"))
SEED = int(os.environ.get("SEED", "1800"))
NDEC = int(os.environ.get("NDEC", "6"))
UP, DN, OUTT = .20, .16, float(os.environ.get("OUTT", ".54"))
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 9))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 5.9]                          # centre of each door visit

def dist(a, b): return abs((a - b + 6) % 12 - 6)
def build(g, clear):
    """chimney pops pc (t0, dur, kind) and elf visits el (t0, dur); clear = times with no chimney pop within reach"""
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        pc = [dict(t=off + k * per + rng.uniform(-.12, .12) * per, d=float(rng.uniform(.62, .80) * per),
                   kind=str(rng.choice(["wave", "hop", "spin"], p=[.45, .35, .2])), s=float(rng.choice([-1, 1]))) for k in range(n)]
        for e in clear: pc = [c for c in pc if dist(c["t"] + c["d"] / 2, e) > c["d"] / 2 + OUTT / 2 + .12]
        if len(pc) < n - len(clear) * 2: continue
        pc.sort(key=lambda c: c["t"])
        if all(q["t"] - p["t"] - p["d"] > .16 for p, q in zip(pc, pc[1:] + [dict(pc[0], t=pc[0]["t"] + LOOP)])): return pc
def elves(avoid, at=()):
    while True:
        a = rng.uniform(0, 12); ts = list(at) if at else [a, a + 6 + rng.uniform(-1.6, 1.6)]
        el = [dict(t=float(x), d=float(rng.uniform(.62, .95))) for x in ts]
        if all(dist(c["t"], e) > 1.3 for c in el for e in avoid): return el      # t = centre

ODDG["pc"] = build(ODDG, EV); ODDG["el"] = elves(EV); ODDG["sd"] = [dict(t=e, d=OUTT) for e in EV]
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    at = [x + float(rng.uniform(-.3, .3)) for x in EV]
    g["pc"] = build(g, at); g["el"] = elves([], at); DEC.append("%s%d" % g["lab"])
for g in G:
    if "pc" not in g:                             # the house right below stays quiet so the door Santa reads as its own house
        below = g["i"] == ODDG["i"] and g["r"] == ODDG["r"] + 1
        g["pc"] = build(g, EV if below else []); g["el"] = elves([])
    g.setdefault("sd", [])

def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def chim(g, t):
    """-> None or dict(h 0..1 height, rot, dir, arm, u)"""
    for c in g["pc"]:
        d = (t - c["t"]) % LOOP
        if d < c["d"]:
            h = ease(d / UP) + .12 * math.sin(math.pi * min(1, d / UP / 1.5)) if d < c["d"] - DN else ease((c["d"] - d) / DN)
            v = min(1, max(0, (d - UP) / max(.1, c["d"] - UP - DN))); s = dict(h=h, rot=0., dir=c["s"], arm=0., hop=0.)
            env = math.sin(math.pi * v)
            s["rot"] = 13 * c["s"] * math.sin(2 * math.pi * (2 if c["kind"] == "wave" else 1) * v)
            s["arm"] = (.6 + .4 * math.sin(d * 19)) * min(1, 3 * env)
            if c["kind"] == "hop": s["hop"] = 9 * abs(math.sin(2 * math.pi * v)); s["arm"] = min(1, 3 * env)
            if c["kind"] == "spin": s["dir"] = c["s"] * (1 if math.cos(4 * math.pi * v) >= 0 else -1)
            return s
    return None
def door(g, t):
    """-> (open 0..1, who, out 0..1, wiggle u)"""
    for who, L in (("santa", g["sd"]), ("elf", g["el"])):
        for c in L:
            d = (t - c["t"] + c["d"] / 2 + .10) % LOOP; D = c["d"] + .20
            if d < D:
                op = min(1, d / .10, (D - d) / .10); v = min(1, max(0, (d - .05) / (c["d"] + .10)))
                return op, who, min(1, math.sin(math.pi * v) * 2.2), v
    return 0., None, 0., 0.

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
L1, L2 = os.environ.get("L1", "WHICH SANTA"), os.environ.get("L2", "USES THE DOOR?")
FQ = float(os.environ.get("FQ", "96"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .36, .32)                          # candy red
INK = (.13, .06, .07)
RED, RED_L, RED_D = (.90, .13, .13), (1.0, .36, .30), (.62, .05, .08)
GRN, GRN_L, GRN_D = (.22, .66, .24), (.50, .88, .40), (.09, .42, .16)
WHT, WHT_D = (1.0, .98, .95), (.82, .86, .93)
SKIN = (1.0, .80, .66)
GB, GB_L, GB_D = (.74, .45, .22), (.86, .58, .32), (.54, .29, .12)
BOARD = skia.Rect(X0 - 16, 524, X1 + 16, YBOT + 4)
CHX, CHY = -24.0, -66.0                        # chimney mouth (house origin = ground centre)
DRX = 26.0

def house(c):
    b = rr(-52, -38, 52, 2, 4); c.drawRRect(b, S_(INK, .9, 4)); c.drawRRect(b, lin(0, -38, 0, 2, [GB_L, GB]))
    # roof
    p = skia.Path(); p.moveTo(-55, -36); p.lineTo(-47, -55); p.lineTo(47, -55); p.lineTo(59, -36); p.close()
    c.save(); c.drawPath(p, S_(INK, .9, 4)); c.drawPath(p, lin(0, -55, 0, -36, [WHT, WHT_D]))
    c.restore()
    for x in range(-52, 60, 15): c.drawCircle(x, -36, 7, P_(WHT_D)); c.drawCircle(x, -37.5, 6.5, P_(WHT))
    for k, x in enumerate(range(10, 46, 12)): c.drawCircle(x, -49, 3.4, P_([RED_L, GRN_L, (1, .8, .3)][k % 3]))
    # window
    w = rr(CHX - 14, -27, CHX + 14, -6, 4); c.drawRRect(w, S_(WHT, 1, 5)); c.drawRRect(w, P_((1, .80, .36)))
    c.drawLine(CHX, -27, CHX, -6, S_(WHT, 1, 3)); c.drawLine(CHX - 14, -17, CHX + 14, -17, S_(WHT, 1, 3))
    # brick chimney in front of the roof
    ch = rr(CHX - 18, CHY + 4, CHX + 18, -43, 3); c.drawRRect(ch, S_(INK, .9, 4)); c.drawRRect(ch, lin(CHX - 18, 0, CHX + 18, 0, [(.62, .68, .80), (.40, .46, .60)]))
    for y, o in ((CHY + 15, 0), (CHY + 23, 9)):
        c.drawLine(CHX - 17, y, CHX + 17, y, S_((.22, .27, .40), .7, 1.8))
        for x in (-9 + o, 9 - o * .1): c.drawLine(CHX + x, y, CHX + x, y + 8, S_((.22, .27, .40), .7, 1.8))
    # chimney cap
    q = rr(CHX - 23, CHY - 1, CHX + 23, CHY + 9, 5); c.drawRRect(q, S_(INK, .9, 3.6)); c.drawRRect(q, lin(0, CHY, 0, CHY + 9, [WHT, WHT_D]))
    # door frame + dark inside
    d = rr(DRX - 15, -33, DRX + 15, 1, 5); c.drawRRect(d, S_(WHT, 1, 5)); c.drawRRect(d, P_((.99, .74, .30)))

def door_leaf(c, op):
    w = 30 * (1 - .82 * op)
    d = rr(DRX - 15, -33 - 2 * op, DRX - 15 + w, 1 + 2 * op, 4)
    c.drawRRect(d, P_((.20, .58, .78) if op < .5 else (.12, .38, .56))); c.drawRRect(d, S_(INK, .8, 2))
    if op < .4:
        c.drawCircle(DRX - 15 + w / 2, -20, 6.4 , S_(GRN_D, 1, 4)); c.drawCircle(DRX - 15 + w / 2, -14, 2, P_(RED_L))
        c.drawCircle(DRX - 15 + w - 5, -11, 2, P_((1, .85, .4)))

def figure(c, who, arm, full=True):
    """chunky little person, origin = feet centre, ~46 high x 36 wide"""
    C, CL, CD = (RED, RED_L, RED_D) if who == "santa" else (GRN, GRN_L, GRN_D)
    for s in (-1, 1): c.drawRRect(rr(s * 8 - 6, -7, s * 8 + 6, 1, 3), P_(INK))
    for s, a in ((-1, .25 + .2 * arm), (1, arm)):                  # arms
        x1, y1 = s * (17 + 4 * a), -15 - 17 * a
        c.drawLine(s * 11, -17, x1, y1, S_(INK, .95, 12)); c.drawLine(s * 11, -17, x1, y1, S_(C, 1, 8)); c.drawCircle(x1, y1, 4.6, P_(WHT))
    o = skia.Rect(-16, -25, 16, -2)
    c.drawOval(o, S_(INK, .95, 4)); c.drawOval(o, rad(-4, -18, 26, [CL, C, CD], [0, .5, 1]))
    c.drawLine(-15, -11, 15, -11, S_(INK, 1, 4)); c.drawRect(skia.Rect(-4, -14, 4, -8), P_((1, .82, .3)))
    # head
    c.drawCircle(0, -29, 12.5, S_(INK, .95, 4)); c.drawCircle(0, -29, 12.5, P_(SKIN))
    if who == "santa":
        for x, y, r in ((-10, -25, 5), (10, -25, 5), (-6, -20, 6), (6, -20, 6), (0, -18, 6.5)): c.drawCircle(x, y, r, P_(WHT))
        c.drawCircle(0, -25, 3, P_((1, .50, .44)))
    else:
        for s in (-1, 1):
            e = skia.Path(); e.moveTo(s * 10, -32); e.lineTo(s * 20, -34); e.lineTo(s * 11, -25); e.close(); c.drawPath(e, P_(SKIN)); 
        c.drawOval(skia.Rect(-4, -25, 4, -20), P_((.55, .12, .12)))
    for s in (-1, 1): c.drawCircle(s * 4.6, -30.5, 2, P_(INK))
    h = skia.Path(); h.moveTo(-12, -35); h.cubicTo(-10, -54, 6, -56, 17, -42); h.cubicTo(13, -44, 10, -42, 12, -35); h.close()
    if who == "elf": h = skia.Path(); h.moveTo(-12, -35); h.lineTo(2, -57); h.lineTo(12, -35); h.close()
    c.drawPath(h, S_(INK, .95, 4)); c.drawPath(h, P_(C))
    c.drawRRect(rr(-14, -39, 14, -32, 3.5), P_(WHT))
    px, py = (17, -41) if who == "santa" else (2, -57); c.drawCircle(px, py, 4.4, P_(WHT))

HOUSE = None
def static_layers():
    base = skia.Surface.MakeRaster(INFO); q = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 512, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 26, YTOP + (r + .5) * RH + 14, F_AX, ACC, .95, align="right")
        R_ = BOARD
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 22, 22), skia.ClipOp.kIntersect, True)
        c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [(.10, .17, .38), (.16, .30, .52)]))
        for r in range(NR):                                    # nine snowy streets, each with a shaded far edge
            y = YTOP + (r + 1) * RH - 9; p = skia.Path(); p.moveTo(R_.left(), y - 14)
            for k in range(8):
                x = R_.left() + (k + 1) * R_.width() / 8; p.quadTo(x - R_.width() / 16, y - 14 - 12 * (1 if k % 2 else -.2), x, y - 14)
            p.lineTo(R_.right(), y + 12); p.lineTo(R_.left(), y + 12); p.close()
            c.drawPath(p, lin(0, y - 22, 0, y + 12, [(.62, .74, .92), (.84, .91, 1.0)]))
            c.drawRect(skia.Rect(R_.left(), y + 10, R_.right(), y + 30), lin(0, y + 10, 0, y + 30, [(.07, .12, .30), (.12, .22, .44)], alphas=[.55, 0]))
        for g in G:
            c.save(); c.translate(g["cx"], g["gy"]); c.drawOval(skia.Rect(-58, -5, 58, 8), P_((.20, .30, .55), .45)); house(c); c.restore()
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(R_, 22, 22), S_(ACC, .35, 2))
    return base.makeImageSnapshot()

_f = np.random.default_rng(77)
FLK = [(float(_f.uniform(BOARD.left(), BOARD.right())), float(_f.uniform(0, 1)), int(_f.integers(1, 4)), float(_f.uniform(1.6, 3.6)), float(_f.uniform(0, 6.28))) for _ in range(150)]
def snow(c, t):
    H_ = BOARD.height() + 20
    for x, y0, k, r, ph in FLK:
        y = BOARD.top() - 10 + ((y0 + k * t / LOOP) % 1) * H_
        c.drawCircle(x + 10 * math.sin(2 * math.pi * 2 * t / LOOP + ph), y, r, P_((1, 1, 1), .55))

def draw_house(c, g, t):
    op, who, out, v = door(g, t)
    door_leaf(c, op)
    if who:
        c.save(); c.translate(DRX, 3 * out - 8 * abs(math.sin(2 * math.pi * v)) * out); k = .72 + .28 * out
        if out < .5: c.clipRect(skia.Rect(-15, -60, 15, 2))
        c.scale(k, k); c.rotate(7 * math.sin(2 * math.pi * 1.5 * v)); figure(c, who, out); c.restore()
    s = chim(g, t)
    if s:
        c.save(); c.clipRect(skia.Rect(CHX - 60, CHY - 90, CHX + 60, CHY), skia.ClipOp.kIntersect, True)
        c.translate(CHX, CHY + 54 - 45 * s["h"] - .5 * s["hop"]); c.rotate(s["rot"]); c.scale(s["dir"], 1); figure(c, "santa", s["arm"]); c.restore()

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
            c.save(); c.translate(g["cx"], g["gy"]); draw_house(c, g, t); c.restore()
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
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 392.0)
        for c_ in g["pc"]: evs.append((c_["t"] + .08, round(f0, 2), g["cx"], .42))
        for c_ in g["el"]: evs.append((c_["t"] - c_["d"] / 2, -round(f0 * .5, 2), g["cx"], .55))
        for c_ in g["sd"]: evs.append((c_["t"] - c_["d"] / 2, -round(f0 * .5 * 1.12, 2), g["cx"], .62))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = jingle(key) if key > 0 else clack(-key)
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
    print(len(G), "santas; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_santas.mp4"))
