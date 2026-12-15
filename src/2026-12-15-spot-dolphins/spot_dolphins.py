"""SPOT IT v3 (13:00, 2026-12-15): WHICH DOLPHIN / DIVES IN TAIL FIRST?
66 identical cartoon DOLPHINS, each in its own brass pill porthole over a dusk sea, 6 columns A-F x 11 rows.
Every dolphin leaps out of the water in a big arc and dives back in NOSE first, U-turns under the surface
(a faint silhouette) and leaps back the other way; 4 or 6 leaps per 12 s loop, random phase, +-25% timing.
Legal DECOYS at the odd one's moments: SPIN (a full forward somersault at the top, still nose first),
HIGH (an extra-high leap).
ONE (ODD) twice per loop does a backward half-flip at the top and splashes in TAIL first.
Rule type: WRONG WAY / LANDS WRONG.  Accent: ROSE.  Family: dolphins (new, a CHARACTER/animal).
Arrangement: PORTHOLES (brass-rimmed pill windows).
Sound: a soft 'plop' as each dolphin dives in (pentatonic by row, panned by x, density-normalised) + a light
whoosh as it leaps out; the odd one's plop is a touch higher.
Reproduce: python3 spot_dolphins.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/dolphins"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 11
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "4.4"))
SEED = int(os.environ.get("SEED", "1512"))
NDEC = int(os.environ.get("NDEC", "6"))
RAND_SPECIAL = float(os.environ.get("RS", "0.5"))
FLIP0, FLIP1 = float(os.environ.get("F0", ".40")), float(os.environ.get("F1", ".54"))
rng = np.random.default_rng(SEED)

SC = float(os.environ.get("SC", "1.08"))
WL = 14.0          # water line rel. cell centre
S = 45.0           # half leap span
H = 27.0           # leap height above WL (centre)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH, ph=rng.uniform(0, 6.28)))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
LEAPS = ("J", "SP", "HI", "TL")
FIXED = ("SP", "HI", "TL")
FIXD = dict(SP=1.55, HI=1.6, TL=1.45)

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

def mk(nrun, repl):
    seq = []
    for j in range(nrun):
        seq.append((rng.uniform(.3, .65), "U"))
        k = repl.get(j)
        seq.append((FIXD[k], k) if k else (rng.uniform(1.3, 1.7), "J"))
    return seq

def build(specials=()):
    for _ in range(800):
        n = int(rng.choice([4, 4, 6]))
        js = rng.choice(n, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(n, {int(j): sp for j, sp in zip(js, specials)}))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(4000):
        n = 6
        a = int(rng.integers(0, n)); b = (a + 3) % n
        segs, sc = compile_seq(mk(n, {a: "TL", b: "TL"}))
        xs = [s for s in segs if s["kind"] == "TL"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .8 <= sc <= 1.25 and 5.3 <= gap <= 6.7: return segs
    raise RuntimeError("odd")

MOMENT = dict(TL=.8, SP=.6, HI=.6)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "TL")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "TL")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["SP", "SP", "HI", "SP", "HI", "SP"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e % LOOP, 2)))
SPK = ["SP", "HI"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("SP", "HI") for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    # direction alternates leap by leap (even number of leaps -> seamless)
    d = 1 if rng.random() < .5 else -1
    for s in g["segs"]:
        if s["kind"] in LEAPS:
            s["dir"] = d; d = -d
    nl = len(g["segs"])
    for j, s in enumerate(g["segs"]):
        if s["kind"] == "U":
            nxt = g["segs"][(j + 1) % nl]
            s["dir"] = -nxt["dir"]          # it surfaced from the previous leap going this way
    g["exits"] = [(s["t0"], -s["dir"] * S) for s in g["segs"] if s["kind"] in LEAPS]
    g["entries"] = [(s["t1"], 0.0 if s["kind"] == "TL" else s["dir"] * S, s["kind"]) for s in g["segs"] if s["kind"] in LEAPS]
    for j, s in enumerate(g["segs"]):
        if s["kind"] == "U" and g["segs"][j - 1]["kind"] == "TL": s["from0"] = True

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

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def state(g, t):
    """-> x, y (cell-local), facing (+1/-1 or fractional during U-turn), pitch deg (in facing space), underwater"""
    s, u, d = seg_at(g, t); k = s["kind"]; dr = s["dir"]
    if k == "U":
        # under the surface: dip, U-turn, rise back to the same spot
        x = (dr * S * ss_(u) if s.get("from0") else dr * S) - dr * 14 * math.sin(math.pi * u)
        y = WL + 6 + 12 * math.sin(math.pi * u)
        face = dr * math.cos(math.pi * ss_(u))
        pitch = 25 * math.cos(math.pi * u)      # nose down, then up
        return x, y, face, pitch, True
    hh = H * (1.3 if k == "HI" else 1.0)
    if k == "TL" and u > .5:
        # stops at the top, swings upright (nose to the sky) and drops straight down TAIL first
        ya = WL + 6 - (hh + 6)
        if u < .62:
            v = ss_((u - .5) / .12)
            return 0.0, ya + (4 - ya) * v, dr, -90 * v, False
        v = (u - .62) / .38
        return 0.0, 4 + (WL + 26 - 4) * v * v, dr, -90.0, False
    x = dr * (-S + 2 * S * u)
    y = WL + 6 - (hh + 6) * 4 * u * (1 - u)
    dx = 2 * S; dy = -(hh + 6) * 4 * (1 - 2 * u)
    pitch = .72 * math.degrees(math.atan2(dy, dx))
    if k == "SP": pitch += 360 * ss_((u - .3) / .45)
    return x, y, dr, pitch, False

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
L1, L2 = os.environ.get("L1", "WHICH DOLPHIN"), os.environ.get("L2", "DIVES IN TAIL FIRST?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)

ACC = (1.0, .50, .64)                          # rose
SKY_T, SKY_B = (.13, .12, .22), (.50, .26, .36)
SEA_T, SEA_B = (.10, .30, .40), (.03, .10, .17)
D_TOP, D_MID, D_BEL = (.42, .58, .74), (.70, .82, .92), (.97, .97, .98)
BRASS = (.80, .64, .40)
WHITE = (.97, .97, .98)

def pill(g):
    return skia.Rect(g["cx"] - CWD / 2 + 5, g["cy"] - RH / 2 + 4, g["cx"] + CWD / 2 - 5, g["cy"] + RH / 2 - 4)
PR = (RH - 8) / 2

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = pill(g); sy = g["cy"] + WL
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, PR, PR), skia.ClipOp.kIntersect, True)
            c.drawRect(R_, lin(0, R_.top(), 0, sy, [SKY_T, SKY_B]))
            c.restore()
    return base.makeImageSnapshot()

def bez_path(pts):
    """closed Catmull-Rom through pts"""
    p = skia.Path(); n = len(pts)
    p.moveTo(*pts[0])
    for k in range(n):
        p0, p1, p2, p3 = pts[k - 1], pts[k], pts[(k + 1) % n], pts[(k + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(*c1, *c2, *p2)
    p.close(); return p

BODY = bez_path([(47, 1.5), (42, -1.5), (35, -7), (22, -11.5), (2, -11), (-18, -7.5), (-33, -3.2), (-41, -1),
                 (-41, 1.6), (-33, 3.6), (-18, 6.5), (2, 9.5), (22, 8.5), (35, 5), (42, 3)])
FIN = skia.Path(); FIN.moveTo(0, -10.5); FIN.cubicTo(-4, -16, -9, -21, -15, -23); FIN.cubicTo(-12, -17, -12, -12, -13, -8.6); FIN.close()
FLUKE = skia.Path(); FLUKE.moveTo(-39, 0); FLUKE.cubicTo(-44, -4, -48, -9, -53, -12); FLUKE.cubicTo(-51, -6, -49, -2, -46, .3)
FLUKE.cubicTo(-49, 2.6, -51, 7, -53, 12.5); FLUKE.cubicTo(-48, 9, -44, 4.5, -39, 1.4); FLUKE.close()
FLIP = skia.Path(); FLIP.moveTo(17, 6.5); FLIP.cubicTo(13, 10, 9, 14, 4, 17); FLIP.cubicTo(6, 12, 7, 9, 9, 7); FLIP.close()
BELLY = bez_path([(42, 2.6), (30, 1.5), (10, 2.5), (-15, 3), (-30, 2.6), (-18, 6.5), (2, 9.5), (22, 8.5), (35, 5)])
P_BODY = lin(0, -12, 0, 9, [D_TOP, D_MID, D_MID], [0, .55, 1])

def draw_dolphin(c, alpha=1.0):
    if alpha < 1: c.saveLayerAlpha(None, int(alpha * 255))
    for pth in (FLUKE, FIN, BODY): c.drawPath(pth, S_((.06, .09, .16), .95, 2.6))
    c.drawPath(FLUKE, P_(D_TOP))
    c.drawPath(FIN, P_(D_TOP))
    c.drawPath(BODY, P_BODY)
    c.drawPath(BELLY, P_(D_BEL, .95))
    c.drawPath(FLIP, P_((.36, .48, .60)))
    c.drawLine(40, 2.2, 46, 1.8, S_((.18, .22, .30), .7, 1))     # mouth line
    c.drawCircle(33, -3.4, 2.1, P_((.08, .09, .12)))
    c.drawCircle(33.6, -4.0, .7, P_(WHITE))
    c.drawPath(bez_path([(30, -9), (10, -12), (-10, -10.2), (10, -10.6)]), P_(WHITE, .22))   # back sheen
    if alpha < 1: c.restore()

DROPS = np.random.default_rng(77).uniform([-1, .6], [1, 1.0], size=(9, 2))
def splash(c, x, y, age, big=1.0, dirx=0):
    if age < 0: return
    if age < .6:
        for k, (vx, vy) in enumerate(DROPS):
            vx = vx * 55 * big + dirx * 12; vy = -vy * 120 * big
            px = x + vx * age; py = y + vy * age + 330 * age * age
            if py > y + 2: continue
            c.drawCircle(px, py, 2.4 * (1 - age / .6) + .8, P_(WHITE, .85 * (1 - age / .6)))
    if age < 1.2:
        w = 8 + 40 * age; a = .55 * (1 - age / 1.2)
        c.drawOval(skia.Rect(x - w, y - w * .18, x + w, y + w * .18), S_(WHITE, a, 1.6))
        if age < .3:
            c.drawOval(skia.Rect(x - 10, y - 8 * (1 - age / .3), x + 10, y + 3), P_(WHITE, .6 * (1 - age / .3)))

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
            R_ = pill(g); cx, cy = g["cx"], g["cy"]; sy = cy + WL
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, PR, PR), skia.ClipOp.kIntersect, True)
            x, y, face, pitch, under = state(g, t)
            # sea (wavy surface) drawn first as backdrop for the underwater part
            wave = skia.Path(); xs = np.linspace(R_.left() - 2, R_.right() + 2, 18)
            ys = sy + 2.2 * np.sin(.075 * xs + 2.4 * t * 2 * math.pi / LOOP * 5 + g["ph"])
            wave.moveTo(xs[0], R_.bottom() + 2)
            for a, b in zip(xs, ys): wave.lineTo(a, b)
            wave.lineTo(xs[-1], R_.bottom() + 2); wave.close()
            c.drawPath(wave, lin(0, sy, 0, R_.bottom(), [SEA_T, SEA_B]))
            # dolphin
            def dd():
                c.save(); c.translate(cx + x, cy + y); c.scale(face * SC if abs(face) > .05 else .05 * SC, SC)
                c.rotate(pitch); draw_dolphin(c, .42 if under else 1.0); c.restore()
            if not under: dd()
            # water in front (only lower part covers a diving / surfacing body)
            front = skia.Path(); front.moveTo(xs[0], R_.bottom() + 2)
            for a, b in zip(xs, ys): front.lineTo(a, b + 3)
            front.lineTo(xs[-1], R_.bottom() + 2); front.close()
            c.drawPath(front, lin(0, sy, 0, R_.bottom(), [SEA_T, SEA_B], alphas=[.72, .9]))
            if under: dd()
            hl = skia.Path(); hl.moveTo(xs[0], ys[0])
            for a, b in zip(xs[1:], ys[1:]): hl.lineTo(a, b)
            c.drawPath(hl, S_((.75, .85, .95), .45, 1.4))
            c.drawLine(cx - 30, sy + 12, cx + 30, sy + 12, S_((1, .7, .6), .12, 2))   # glow reflection
            for (te, ex) in g["exits"]:
                splash(c, cx + ex, sy, (t - te) % LOOP, .6)
            for (te, ex, kd) in g["entries"]:
                splash(c, cx + ex, sy, (t - te) % LOOP, 1.35 if kd == "TL" else 1.0)
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, PR, PR), S_(BRASS, .9, 3.2))
            c.drawRRect(skia.RRect.MakeRectXY(R_.makeInset(2.6, 2.6), PR - 2.6, PR - 2.6), S_((1, .9, .7), .25, 1))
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
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def plop(f0):
    n = int(.35 * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .6 * np.minimum(1, t / .06))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 18)
    nz = bp(_cr.standard_normal(n), 900, 4000) * np.exp(-t * 30) * .25
    return (s + nz) * np.minimum(1, t * 1500) * .6
def whoosh():
    n = int(.4 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / .4) ** 2
    return bp(_cr.standard_normal(n), 1500, 6000) * env * .07
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (10 - g["r"]) // 2 + (g["i"] % 3), 261.63) * (1.06 if g["odd"] else 1.0)
        for (te, ex, kd) in g["entries"]:
            evs.append((te - .02, ("p", round(f0, 2)), g["cx"] + ex, .6))
        for (te, ex) in g["exits"]:
            evs.append((te - .05, ("w", 0), g["cx"] + ex, .5))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = whoosh() if key[0] == "w" else plop(key[1])
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft sea bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 600) ** 2) * (fr > 60) * (1 + .5 * np.sin(fr / 40))
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .03
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "dolphins; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if not state(g, e)[4])
        print(f"  at {e:.2f}: {busy}/{len(G)} in the air")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_dolphins.mp4"))
