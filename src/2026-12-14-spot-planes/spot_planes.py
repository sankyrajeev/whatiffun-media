"""SPOT IT v3 (13:00, 2026-12-14): WHICH PLANE / LANDS ON ITS ROOF?
60 identical cartoon JET PLANES (side view), each doing touch-and-goes over its own stretch of runway, on
10 AIRFIELD RUNWAY ROWS (6 columns A-F).  Every plane sits on its wheels, turns round, rolls and takes off,
climbs, turns round in the air and comes in to land on its wheels with a puff of tyre smoke, 4-5 times per
12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: ROLL (a barrel roll high in the air), LROLL (a barrel roll while
climbing away), BOUNCE (bounces once on landing), STEEP (steep dive landing), FLOAT (floats low, lands late).
ONE (ODD) twice per loop rolls over on final approach and lands ON ITS ROOF (skids upside down, flips back).
Rule type: LANDS WRONG.  Accent: TURQUOISE.  Family: planes (new, a VEHICLE).  Arrangement: AIRFIELD RUNWAY
ROWS (6 x 10).
Sound: soft jet whoosh per take-off + tyre 'chirp' per touchdown (pentatonic by row, panned by x,
density-normalised); the odd one's chirp is a touch higher.
Reproduce: python3 spot_planes.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/planes"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 150.0, 962.0
YTOP, YBOT = 532.0, 1516.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "9")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "1412"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "0.60"))
RAND_SPECIAL = float(os.environ.get("RS", "0.5"))
rng = np.random.default_rng(SEED)

HX = float(os.environ.get("HX", "16"))     # half horizontal travel
SC = float(os.environ.get("SC", "1.2"))
GY = 37.0            # runway top rel. to cell centre
YG = GY - 22.0       # plane centre when on its wheels
YGI = GY - 9.5       # plane centre when on its roof
YT = -15.0           # cruising height (centre)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# cycle: GROUND (turn round on the runway) -> TO (take-off + climb) -> AIR (turn round) -> LD (landing)
RANGE = dict(G=(.45, .70), TO=(.55, .75), A=(.30, .45), LD=(.62, .78),
             ROLL=(.72, .86), LROLL=(.68, .82), BNC=(.82, .96), STEEP=(.60, .74), FLOAT=(.84, .98))
SLOT = dict(ROLL="A", LROLL="TO", BNC="LD", STEEP="LD", FLOAT="LD", LX="LD")
FIXED = ("LX",)

def compile_seq(seq):
    tf = sum(d for d, k in seq if k in FIXED)
    tv = sum(d for d, k in seq if k not in FIXED)
    sc = (LOOP - tf) / tv
    segs = []; t = 0.0
    for d, k in seq:
        d2 = d if k in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, kind=k)); t += d2
    segs[-1]["t1"] = LOOP
    return segs, sc

def mk(ncyc, repl):
    """repl: {(cycle, slot): kind}"""
    seq = []
    for c in range(ncyc):
        for slot in ("G", "TO", "A", "LD"):
            k = repl.get((c, slot), slot)
            d = XDUR if k == "LX" else rng.uniform(*RANGE[k])
            seq.append([d, k])
    return seq

def build(specials=()):
    for _ in range(400):
        n = int(rng.choice([5, 5, 6]))
        repl = {}
        cyc = rng.choice(n, size=len(specials), replace=False)
        for c, sp in zip(cyc, specials): repl[(int(c), SLOT[sp])] = sp
        segs, sc = compile_seq(mk(n, repl))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(3000):
        n = int(rng.choice([5, 6]))
        a = int(rng.integers(0, n)); b = (a + n // 2) % n
        segs, sc = compile_seq(mk(n, {(a, "LD"): "LX", (b, "LD"): "LX"}))
        xs = [s for s in segs if s["kind"] == "LX"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 4.6 <= gap <= 7.2: return segs
    raise RuntimeError("odd")

MOMENT = dict(LX=.55, ROLL=.3, LROLL=.55, BNC=.55, STEEP=.5, FLOAT=.6)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "LX")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "LX")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["LROLL", "LROLL", "ROLL", "LROLL", "BNC", "STEEP"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e, 2)))
SPK = ["ROLL", "LROLL", "LROLL", "BNC", "STEEP", "FLOAT"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in SPK for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["s"] = -1 if rng.random() < .5 else 1      # ground side
    g["wf"] = rng.uniform(.75, 1.25); g["ph"] = rng.uniform(0, 2 * math.pi)
    # touchdown + take-off times
    g["td"] = []; g["tk"] = []
    for s in g["segs"]:
        d = s["t1"] - s["t0"]; k = s["kind"]
        if k in ("TO", "LROLL"): g["tk"].append(s["t0"] + .3 * d)
        if k == "LD": g["td"].append((s["t0"] + .62 * d, 1))
        if k == "STEEP": g["td"].append((s["t0"] + .62 * d, 1))
        if k == "FLOAT": g["td"].append((s["t0"] + .80 * d, 1))
        if k == "BNC": g["td"] += [(s["t0"] + .45 * d, 1), (s["t0"] + .74 * d, .6)]
        if k == "LX": g["td"].append((s["t0"] + .30 * d, 1))

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def dec_(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 2

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d)), d

def state(g, t):
    """-> x, y (rel. cell centre), face (+1 right), roll (+1 upright .. -1 on its back), pitch deg, kind"""
    s, u, d = seg_at(g, t)
    sd = g["s"]; k = s["kind"]
    if k == "G":
        return sd * HX, YG, sd * (1 - 2 * ss_((u - .1) / .5)), 1.0, 0.0, k
    if k in ("TO", "LROLL"):
        x = sd * HX - sd * 2 * HX * ss_(u)
        v = ss_((u - .35) / .65)
        y = YG + (YT - YG) * v
        pitch = -13 * math.sin(math.pi * min(1, max(0, (u - .3) / .7)))
        rl = 1.0
        if k == "LROLL": rl = math.cos(2 * math.pi * ss_((u - .30) / .50))
        return x, y, -sd, rl, pitch, k
    if k in ("A", "ROLL"):
        x = -sd * HX; y = YT + 2.5 * math.sin(math.pi * u)
        if k == "A":
            return x, y, -sd * (1 - 2 * ss_(u)), 1.0, 0.0, k
        rl = math.cos(2 * math.pi * ss_(u / .6))
        return x, y, -sd * (1 - 2 * ss_((u - .6) / .4)), rl, 0.0, k
    x = -sd * HX + sd * 2 * HX * dec_(u)
    if k == "LD":
        y = YT + (YG - YT) * ss_(u / .62)
        pitch = 6 * math.sin(math.pi * min(1, u / .45)) if u < .45 else -6 * math.sin(math.pi * min(1, (u - .45) / .2))
        return x, y, sd, 1.0, pitch, k
    if k == "STEEP":
        y = YT + (YG - YT) * ss_((u - .25) / .37)
        pitch = 15 * math.sin(math.pi * min(1, max(0, (u - .2) / .35))) if u < .55 else -6 * math.sin(math.pi * min(1, (u - .55) / .12))
        return x, y, sd, 1.0, pitch, k
    if k == "FLOAT":
        y = YT + (YG - 7 - YT) * ss_(u / .45) + 7 * ss_((u - .5) / .3)
        pitch = 5 * math.sin(math.pi * min(1, u / .4)) if u < .4 else -5 * (1 if u < .8 else 0)
        return x, y, sd, 1.0, pitch, k
    if k == "BNC":
        if u < .45: y = YT + (YG - YT) * ss_(u / .45)
        elif u < .74: y = YG - 15 * math.sin(math.pi * (u - .45) / .29)
        else: y = YG
        pitch = 6 * math.sin(math.pi * min(1, u / .35)) if u < .35 else (-5 if u < .74 else 0)
        return x, y, sd, 1.0, pitch, k
    if k == "LX":
        # rolls over on final, lands ON ITS ROOF, skids, hops and rolls back onto its wheels
        if u < .08: rl = math.cos(math.pi * u / .08)
        elif u < .86: rl = -1.0
        else: rl = math.cos(math.pi * (1 + (u - .86) / .14))
        if u < .30: y = YT + (YGI - YT) * ss_(u / .30)
        elif u < .86: y = YGI + .8 * math.sin(u * 90)
        else:
            v = (u - .86) / .14
            y = YGI + (YG - YGI) * ss_(v) - 13 * math.sin(math.pi * v)
        return x, y, sd, rl, 0.0, k
    raise KeyError(k)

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

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH PLANE"), os.environ.get("L2", "LANDS ON ITS ROOF?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.22, .84, .80)                         # turquoise
ACC_LO = (.08, .52, .52)
BODY_HI, BODY, BODY_LO = (1.0, .99, .96), (.92, .90, .86), (.66, .64, .62)
WIN = (.10, .16, .24)
GREY = (.52, .54, .58)
TAR_HI, TAR, TAR_LO = (.30, .30, .33), (.20, .20, .23), (.12, .12, .14)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 506, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 22, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for r in range(NR):
            y = YTOP + (r + .5) * RH + GY
            c.drawRRect(rr(X0 - 12, y, X1 + 12, y + 12, 3), lin(0, y, 0, y + 12, [TAR_HI, TAR, TAR_LO]))
            c.drawLine(X0 - 10, y + .8, X1 + 10, y + .8, S_((.55, .55, .58), .5, 1.4))
            for i in range(NC):          # dashed centre marks + edge lights per stretch
                cx = X0 + (i + .5) * CWD
                for dx in (-36, -12, 12, 36):
                    c.drawRect(skia.Rect(cx + dx - 6, y + 5, cx + dx + 6, y + 7.5), P_((.9, .88, .82), .55))
                for dx in (-CWD / 2 + 3, CWD / 2 - 3):
                    c.drawCircle(cx + dx, y - 1.5, 3.2, P_(ACC, .85))
                    c.drawCircle(cx + dx, y - 1.5, 7, P_(ACC, .12))
    return base.makeImageSnapshot()

# plane in local coords: origin = fuselage centre, nose to +x, length ~80
def draw_plane(c, blink):
    # far wing (behind)
    p = skia.Path(); p.moveTo(-2, -2); p.lineTo(-16, -12); p.lineTo(-10, -12); p.lineTo(10, -2); p.close()
    c.drawPath(p, P_(BODY_LO, .9))
    # tail fin
    p = skia.Path(); p.moveTo(-36, -6); p.lineTo(-44, -25); p.lineTo(-35, -25); p.lineTo(-20, -6); p.close()
    c.drawPath(p, lin(0, -25, 0, -6, [ACC, ACC_LO]))
    # tailplane
    p = skia.Path(); p.moveTo(-33, 1); p.lineTo(-45, -2); p.lineTo(-41, 3); p.lineTo(-28, 4); p.close()
    c.drawPath(p, P_(BODY_LO))
    # landing gear
    for gx, gl in ((-6, 9), (26, 8)):
        c.drawLine(gx, 5, gx, 5 + gl, S_((.35, .36, .40), 1, 2.4))
        c.drawCircle(gx, 5 + gl + 1, 4.4, P_((.10, .10, .12)))
        c.drawCircle(gx, 5 + gl + 1, 1.6, P_((.55, .55, .6)))
    # fuselage
    p = skia.Path()
    p.moveTo(-40, -6); p.lineTo(26, -8); p.cubicTo(36, -8, 43, -3, 43, 1); p.cubicTo(43, 5, 36, 8, 26, 8)
    p.lineTo(-22, 8); p.cubicTo(-30, 8, -36, 4, -40, -1); p.close()
    c.drawPath(p, lin(0, -8, 0, 8, [BODY_HI, BODY, BODY_LO], [0, .55, 1]))
    c.drawPath(p, S_(BODY_LO, .6, 1.1))
    # cheat line (accent stripe)
    c.drawLine(-36, 1.5, 38, 1.5, S_(ACC, .95, 2.6))
    # windows + cockpit
    for wx in range(-26, 22, 6):
        c.drawCircle(wx, -3, 1.6, P_(WIN))
    p = skia.Path(); p.moveTo(30, -5.5); p.cubicTo(35, -6, 38, -4, 39.5, -2); p.lineTo(31, -2); p.close()
    c.drawPath(p, P_(WIN))
    # engine + near wing
    c.drawRRect(rr(-4, 5, 14, 12, 3.5), lin(0, 5, 0, 12, [BODY, GREY]))
    c.drawOval(skia.Rect(12, 5.5, 15, 11.5), P_((.15, .15, .18)))
    p = skia.Path(); p.moveTo(-4, 2); p.lineTo(-20, 9); p.lineTo(-13, 10); p.lineTo(12, 3); p.close()
    c.drawPath(p, lin(0, 2, 0, 10, [BODY_HI, BODY_LO]))
    # beacon
    c.drawCircle(-6, -8.5, 1.8, P_((1, .3, .25), .9 if blink else .35))

def puff(c, x, y, age, strength):
    q = age / .45
    a = (1 - q) * .45 * strength
    for k, (dx, dy, r) in enumerate(((-6, -3, 6), (2, -5, 7), (9, -2, 5), (-12, -1, 4))):
        c.drawCircle(x + dx * (1 + q), y + dy * (1 + .6 * q), r * (1 + 1.2 * q), P_((.85, .85, .85), a))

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
        for g in G:
            cx, cy = g["cx"], g["cy"]
            for (te, st) in g["td"]:
                age = (t - te) % LOOP
                if age < .45:
                    s, u, d = seg_at(g, te)
                    xx = state(g, te)[0]
                    puff(c, cx + xx - g["s"] * 8, cy + GY - 2, age, st)
        for g in G:
            x, y, face, rl, pitch, kind = state(g, t)
            cx, cy = g["cx"], g["cy"]
            fs = face if abs(face) > .55 else .55 * (1 if face >= 0 else -1)
            rs = rl if abs(rl) > .3 else .3 * (1 if rl >= 0 else -1)
            # soft ground shadow
            h = (YG - y) / (YG - YT)
            c.drawOval(skia.Rect(cx + x - 36, cy + GY - 3, cx + x + 36, cy + GY + 3), P_((0, 0, 0), .32 * (1 - .6 * max(0, min(1, h)))))
            c.save()
            c.translate(cx + x, cy + y)
            c.rotate(pitch * (1 if face >= 0 else -1))
            c.scale(fs * SC, rs * SC)
            blink = ((t * g["wf"] + g["ph"]) % 1.0) < .5
            draw_plane(c, blink)
            c.restore()
        yb = 1566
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
def chirp(f0):
    n = int(.11 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 45) * .5
    s += bp(_cr.standard_normal(n), 1500, 4000) * np.exp(-t * 80) * .25
    s += np.sin(2 * np.pi * 70 * t) * np.exp(-t * 30) * .3
    return s * np.minimum(1, t * 900) * .55
def whoosh(f0):
    n = int(.42 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / .42) ** 2
    s = bp(_cr.standard_normal(n), 300, 2200) * env * .35
    s += np.sin(2 * np.pi * np.cumsum(f0 * (1 + .5 * t / .42)) / SR) * env * .04
    return s * .3
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (9 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for te in g["tk"]:
            evs.append((te, ("w", round(f0, 2)), g["cx"], .6))
        for (te, st) in g["td"]:
            ff = f0 * (1.07 if g["odd"] else 1.0)
            evs.append((te, ("c", round(ff, 2)), g["cx"], .8 * st))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = whoosh(key[1]) if key[0] == "w" else chirp(key[1])
        m.add(SND[key], t0, gain * .34 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft airfield-air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 500) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "LX"]
    print(len(G), "planes; odd", ODD, "EV", [round(e, 2) for e in EV], "durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[5] != "G")
        print(f"  at {e:.2f}: {busy}/{len(G)} moving")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_planes.mp4"))
