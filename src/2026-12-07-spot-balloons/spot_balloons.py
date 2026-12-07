"""SPOT IT v3 (10:00, 2026-12-07): WHICH BALLOON / SINKS WHEN IT BURNS?
64 identical HOT-AIR BALLOONS (cream + pink gores, wicker basket, burner) floating in STAGGERED rows (8 columns A-H,
rows 1-8; odd rows nudged left, even rows nudged right like a balloon festival sky).
Every balloon fires its burner all the time: the flame flares (~0.5 s) and the balloon RISES ~45 px, then it slowly
sinks until the next burn (5-7 burns per loop, +-25% speed jitter, random phase).  Some balloons VENT: they drop fast
with the burner OFF (legal - pulling the parachute vent).  ONE balloon (ODD, G6) BREAKS PHYSICS: twice per loop its
flame flares and it DROPS instead of rising.  At those two moments 4 decoys vent-drop (no flame) and 3 decoys burn
and rise, while ~15 others are mid-burn.  Rule type: BREAKS PHYSICS (up vs down).  Accent colour: PINK.
Sound: a soft burner 'whump' per burn (pentatonic by row, panned by x, density-normalised); the odd one's burn is 6%
brighter with a tiny click.  12 s seamless loop.
Reproduce: python3 spot_balloons.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/balloons"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 152.0, 958.0
YTOP, YBOT = 556.0, 1484.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
STAG = float(os.environ.get("STAG", "0.10")) * CWD
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "6")))
NVENT = int(os.environ.get("NVENT", "4"))
NBURN = int(os.environ.get("NBURN", "3"))
EV = [float(x) for x in os.environ.get("EV", "4.4,10.2").split(",")]
ODROP = float(os.environ.get("ODROP", "62"))      # px the odd balloon drops while burning
FLAME_T = float(os.environ.get("FLAME_T", "0.55"))
YMAX = float(os.environ.get("YMAX", "84"))
rng = np.random.default_rng(int(os.environ.get("SEED", "712")))

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD + (-STAG if r % 2 == 0 else STAG),
                      cy=YTOP + (r + .5) * RH + 4))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def bump(u, T):                     # sin^2 pulse over [0, T], peak 1
    u = np.mod(u, LOOP)
    return np.where(u < T, np.sin(np.pi * np.clip(u / T, 0, 1)) ** 2, 0.0)

def build(g, sp, anchors):
    """anchors: list of (time, kind) kind in {'burn','vent','oddburn'}; returns events + y(t) table"""
    n = int(rng.choice([5, 6, 6, 7])) + (1 if any(k == "oddburn" for _, k in anchors) else 0)
    for _ in range(4000):
        ph = rng.uniform(0, LOOP)
        st = [(ph + j * LOOP / n + rng.uniform(-.35, .35)) % LOOP for j in range(n)]
        evs = [dict(t=s, kind="burn") for s in st]
        for (a, kind) in anchors:   # replace the nearest burn (or add) with the anchored event
            j = int(np.argmin([abs(((e["t"] - a + 6) % LOOP) - 6) for e in evs]))
            if kind == "vent":
                evs.append(dict(t=a % LOOP, kind=kind))
            else:
                evs[j] = dict(t=a % LOOP, kind=kind)
        evs.sort(key=lambda e: e["t"])
        ok = all(((evs[(k + 1) % len(evs)]["t"] - e["t"]) % LOOP) > .80 for k, e in enumerate(evs))
        if not ok: continue
        v = np.zeros_like(TT)
        area = 0.0
        for e in evs:
            if e["kind"] == "burn":
                Tb = 1.05 * sp; A = rng.uniform(52, 62); e["T"] = FLAME_T * sp * rng.uniform(.9, 1.1)
            elif e["kind"] == "oddburn":
                Tb = .62; A = -ODROP; e["T"] = FLAME_T
            else:   # vent: no flame, fast drop
                Tb = .62; A = -rng.uniform(52, 62); e["T"] = 0.0
            e["Tb"] = Tb
            v += (2 * A / Tb) * bump(TT - e["t"], Tb)
            area += A
        v -= area / LOOP
        y = np.cumsum(v) * DT
        y -= (y.max() + y.min()) / 2
        if y.max() - y.min() > YMAX + (18 if g["odd"] else 6): continue
        if any(e["kind"] == "burn" and e["T"] > 0 for e in evs) and area > 0:
            return evs, y
    raise RuntimeError(f"build {g['lab']} {anchors}")

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 4]
rng.shuffle(cand)
dec_v = cand[:NVENT * len(EV)]
dec_b = cand[NVENT * len(EV):NVENT * len(EV) + NBURN * len(EV)]
for g in G:
    sp = rng.uniform(.78, 1.25); g["sp"] = sp
    g["sway"] = (rng.uniform(.25, .45) * rng.choice([-1, 1]), rng.uniform(0, 6.3), rng.uniform(2.5, 4.5))
    if g["odd"]:
        anc = [(e, "oddburn") for e in EV]; g["dec"] = "odd"
    elif g in dec_v:
        e = EV[dec_v.index(g) % len(EV)]; anc = [(e + rng.uniform(-.10, .12), "vent")]; g["dec"] = "vent"
    elif g in dec_b:
        e = EV[dec_b.index(g) % len(EV)]; anc = [(e + rng.uniform(-.10, .10), "burn")]; g["dec"] = "burn"
    else:
        anc = []; g["dec"] = ""
    g["ev"], g["y"] = build(g, sp, anc)

def state(g, t):
    t = t % LOOP
    k = t / DT; k0 = int(k) % len(TT); k1 = (k0 + 1) % len(TT); w = k - int(k)
    y = g["y"][k0] * (1 - w) + g["y"][k1] * w
    fl = 0.0
    for e in g["ev"]:
        if e["T"] <= 0: continue
        u = (t - e["t"]) % LOOP
        if u < e["T"]:
            x = u / e["T"]
            fl = max(fl, min(1, x * 7) * min(1, (1 - x) * 5))
    a, ph, per = g["sway"]
    sx = 3.5 * math.sin(2 * math.pi * t / LOOP * round(per) + ph)
    return y, fl, sx

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(x, y, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BALLOON"), os.environ.get("L2", "SINKS WHEN IT BURNS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.90, .84, .72), (.50, .44, .36)
PNK_HI, PNK, PNK_LO = (1.0, .66, .78), (.93, .36, .56), (.45, .12, .26)
ACC = (1.0, .50, .68)
WIC_HI, WIC, WIC_LO = (.66, .46, .26), (.48, .32, .17), (.24, .15, .08)

# balloon in local coords: envelope top -46, widest -10 (half-width 40), mouth at +32 (half-width 10),
# basket 44..58
EY0, EYW, EYM, R0, RM = -48.0, -10.0, 32.0, 41.0, 10.0
def hw(y):
    if y <= EYW:
        u = (y - EYW) / (EYW - EY0)
        return R0 * math.sqrt(max(0, 1 - u * u))
    u = (y - EYW) / (EYM - EYW)
    return RM + (R0 - RM) * (1 - u ** 1.6) ** .9
YS = np.linspace(EY0, EYM, 60)
def _env():
    p = skia.Path(); p.moveTo(0, EY0)
    for y in YS[1:]: p.lineTo(hw(y), y)
    for y in YS[::-1]: p.lineTo(-hw(y), y)
    p.close(); return p
ENV = _env()
NG = 8
UG = [math.sin(-math.pi / 2 + math.pi * k / NG) for k in range(NG + 1)]
def _gores():
    ps = []
    for k in range(NG):
        p = skia.Path()
        ys = list(YS)
        p.moveTo(UG[k] * hw(ys[0]), ys[0])
        for y in ys[1:]: p.lineTo(UG[k] * hw(y), y)
        for y in ys[::-1]: p.lineTo(UG[k + 1] * hw(y), y)
        p.close(); ps.append(p)
    return ps
GORES = _gores()
SEAMS = []
for k in range(1, NG):
    p = skia.Path(); p.moveTo(UG[k] * hw(YS[0]), YS[0])
    for y in YS[1:]: p.lineTo(UG[k] * hw(y), y)
    SEAMS.append(p)

def draw_balloon(c, fl):
    # ropes
    for k in (-1, 1):
        c.drawLine(k * 9.5, EYM - 1, k * 9, 45, S_(CRM_LO, .9, 1.3))
        c.drawLine(k * 4, EYM, k * 4.5, 45, S_(CRM_LO, .6, .9))
    # envelope
    c.drawPath(ENV, lin(-R0, 0, R0, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .68, 1]))
    for k in range(NG):
        if k % 2 == 1:
            c.drawPath(GORES[k], lin(-R0, 0, R0, 0, [PNK_LO, PNK_HI, PNK, PNK_LO], [0, .35, .68, 1]))
    for p in SEAMS: c.drawPath(p, S_(CRM_LO, .45, .8))
    # top cap + shading
    c.drawPath(ENV, rad(-12, -28, 46, [(1, 1, 1), (1, 1, 1)], [.22, 0]))
    c.drawPath(ENV, lin(0, EYW, 0, EYM, [(0, 0, 0), (0, 0, 0)], alphas=[0, .35]))
    if fl > 0.02:   # glow inside the lower envelope from the flame
        c.save(); c.clipPath(ENV, doAntiAlias=True)
        c.drawCircle(0, EYM + 4, 48, rad(0, EYM + 4, 48, [(1, .75, .40), (1, .55, .25)], [.95 * fl, 0]))
        c.restore()
    c.drawPath(ENV, S_(CRM_LO, .8, 1.1))
    # mouth skirt
    c.drawRRect(rr(-RM - 1, EYM - 3, RM + 1, EYM + 2, 2), P_(PNK_LO, 1))
    # flame (behind the envelope mouth bottom, in front of the burner frame)
    if fl > 0.02:
        L = 10 + 36 * fl
        c.drawCircle(0, 40 - L * .4, 18 + 26 * fl, rad(0, 40 - L * .4, 18 + 26 * fl, [(1, .7, .3), (1, .5, .2)], [.75 * fl, 0]))
        p = skia.Path(); p.moveTo(-6.5, 42); p.cubicTo(-7.5, 36, -3, 42 - L * .6, 0, 42 - L)
        p.cubicTo(3, 42 - L * .6, 7.5, 36, 6.5, 42); p.close()
        c.drawPath(p, lin(0, 42, 0, 42 - L, [(1, .55, .15), (1, .78, .3), (1, .97, .75)], [0, .45, 1]))
        q = skia.Path(); q.moveTo(-3, 42); q.cubicTo(-3.5, 38, -1.5, 42 - L * .45, 0, 42 - L * .7)
        q.cubicTo(1.5, 42 - L * .45, 3.5, 38, 3, 42); q.close()
        c.drawPath(q, P_((1, 1, .9), .85))
    # burner frame
    c.drawRect(skia.Rect(-5, 41, 5, 45), P_((.25, .22, .2), 1))
    # basket
    c.drawRRect(rr(-11, 45, 11, 60, 2.5), lin(-11, 0, 11, 0, [WIC_LO, WIC_HI, WIC, WIC_LO], [0, .35, .7, 1]))
    for yy in (49.5, 54.5): c.drawLine(-10, yy, 10, yy, S_(WIC_LO, .7, .9))
    c.drawRRect(rr(-12, 44, 12, 47.5, 1.5), P_(WIC_HI, 1))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # faint distant hills at the bottom of the sky
        p = skia.Path(); p.moveTo(90, 1520)
        for x in range(90, 1000, 10):
            p.lineTo(x, 1505 - 16 * math.sin(x / 95.) - 9 * math.sin(x / 37. + 1))
        p.lineTo(990, 1530); p.lineTo(90, 1530); p.close()
        c.drawPath(p, lin(0, 1480, 0, 1530, [(.16, .12, .10), (.08, .06, .05)], alphas=[.9, 0]))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 498, F_AX, ACC, .95)
        for r in range(NR):
            yy = YTOP + (r + .5) * RH + 14
            text(c, str(r + 1), X0 - 18, yy, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            y, fl, sx = state(g, t)
            c.save(); c.translate(g["cx"] + sx, g["cy"] - y - 6)
            c.rotate(sx * .9)
            draw_balloon(c, fl)
            c.restore()
        yb = 1572
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def whump(f0, bright=False):
    f = f0 * (1.06 if bright else 1.0)
    n = int(.45 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 12) + .25 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 22) \
        + bp(_cr.standard_normal(n), 300, 1800) * np.minimum(1, t * 30) * np.exp(-t * 9) * .22
    if bright:
        s += bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 160) * .16
    return s * np.minimum(1, t * 2000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (7 - g["r"]) // 2 + (g["i"] % 2), 130.81)
        for e in g["ev"]:
            if e["T"] > 0:
                evs.append((e["t"], f0, e["kind"] == "oddburn", g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, br, x) in evs:
        key = (round(p, 2), br)
        if key not in SND: SND[key] = whump(p, br)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        m.add(SND[key], t0 % LOOP, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "balloons; odd", ODD, "EV", EV, "odd events", [(round(e["t"], 2), e["kind"]) for e in ODDG["ev"]])
    print("vent decoys:", [g["lab"] for g in dec_v], "burn decoys:", [g["lab"] for g in dec_b])
    for e in EV:
        tl = e + .3
        lit = sum(1 for g in G if state(g, tl)[1] > .1)
        print(f"t={tl:.2f}: lit {lit}/{len(G)}")
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "2"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .4 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_balloons.mp4"))
