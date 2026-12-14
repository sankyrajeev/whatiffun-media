"""SPOT IT v3 (15:00, 2026-12-14): WHICH TRAIN / GOES OVER THE HILL?
60 identical cartoon STEAM TRAINS (side view), each shuttling through the tunnel in its own little hill, on
12 RAILWAY ROWS (5 columns A-E).  Every train turns round at the end of its track, runs through the tunnel
(vanishes into the portal, comes out the other side) and turns round again, 6-8 runs per 12 s loop,
random phase, +-25% timing, chimney puffs all the way.
Legal DECOYS at the odd one's moments: PUFF (a big smoke cloud rolls up over the hilltop while the train is
inside), PEEK (goes in, backs out the same side, then goes through), DASH (a fast run).
ONE (ODD) twice per loop goes OVER the hill instead of through the tunnel (0.6 s above the hill).
Rule type: UP vs DOWN (over instead of through).  Accent: VIOLET.  Family: trains + tunnels (new, a VEHICLE).
Arrangement: RAILWAY ROWS with a hill per cell (5 x 12).
Sound: soft chuff at each start + a low tunnel 'whump' on entry (pentatonic by row, panned by x,
density-normalised); the odd one's whump is a touch higher.
Reproduce: python3 spot_trains.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/trains"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDE"
NC, NR = 5, 12
X0, X1 = 132.0, 980.0
YTOP, YBOT = 532.0, 1516.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "11")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "1415"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "1.0"))
RAND_SPECIAL = float(os.environ.get("RS", "0.5"))
rng = np.random.default_rng(SEED)

SC = float(os.environ.get("SC", "1.3"))
TL = 27.0 * SC          # half train length
HW = float(os.environ.get("HW", "23"))     # hill half width
HH = 38.0                # hill height
HX = CWD / 2 - TL - 2    # end-of-track position
GY = 27.0                # rail level rel. cell centre
LIFT_W = HW + 18

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
RANGE = dict(E=(.42, .68), R=(1.0, 1.35), PUFF=(1.05, 1.3), PEEK=(1.7, 2.0), DASH=(.68, .82))
FIXED = ("OVER",)

def compile_seq(seq):
    tf = sum(d for d, k, _ in seq if k in FIXED)
    tv = sum(d for d, k, _ in seq if k not in FIXED)
    sc = (LOOP - tf) / tv
    segs = []; t = 0.0
    for d, k, dr in seq:
        d2 = d if k in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, kind=k, dr=dr)); t += d2
    segs[-1]["t1"] = LOOP
    return segs, sc

def mk(nrun, repl):
    """nrun even; run j goes from side +1 to -1 if j even (times g['s']); repl: {run index: kind}"""
    seq = []
    for j in range(nrun):
        dr = 1 if j % 2 == 0 else -1
        seq.append([rng.uniform(*RANGE["E"]), "E", dr])
        k = repl.get(j, "R")
        seq.append([XDUR if k == "OVER" else rng.uniform(*RANGE[k]), k, dr])
    return seq

def build(specials=()):
    for _ in range(400):
        n = int(rng.choice([6, 6, 8]))
        js = rng.choice(n, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(n, {int(j): sp for j, sp in zip(js, specials)}))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(3000):
        n = int(rng.choice([6, 8]))
        a = int(rng.integers(0, n)); b = (a + n // 2 + int(rng.integers(-1, 2))) % n
        if a == b: continue
        segs, sc = compile_seq(mk(n, {a: "OVER", b: "OVER"}))
        xs = [s for s in segs if s["kind"] == "OVER"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.2 <= gap <= 5.8: return segs
    raise RuntimeError("odd")

MOMENT = dict(OVER=.5, PUFF=.5, PEEK=.45, DASH=.5)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "OVER")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "OVER")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 2
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["PUFF", "PUFF", "PEEK", "PUFF", "DASH", "PEEK"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .15)
    segs = build([kind])
    g["segs"] = roll(segs, e - moments(segs, kind)[0])
    DEC.append((g["lab"], kind, round(e, 2)))
SPK = ["PUFF", "PUFF", "PEEK", "DASH"]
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
    g["s"] = -1 if rng.random() < .5 else 1
    g["ph"] = rng.uniform(0, 2 * math.pi)
    g["st"] = []; g["en"] = []; g["bp"] = []
    for s in g["segs"]:
        d = s["t1"] - s["t0"]; k = s["kind"]
        if k == "E": continue
        g["st"].append(s["t0"])
        if k in ("R", "DASH", "PUFF"): g["en"].append((s["t0"] + .28 * d, 1.0))
        if k == "PEEK": g["en"] += [(s["t0"] + .22 * d, .8), (s["t0"] + .72 * d, 1.0)]
        if k == "OVER": g["en"].append((s["t0"] + .28 * d, .0))
        if k == "PUFF": g["bp"].append(s["t0"] + .5 * d)

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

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

def lift(x):
    """height of the over-the-hill path above the rail (train bottom), and slope"""
    q = x / LIFT_W
    if abs(q) >= 1: return 0.0, 0.0
    h = (HH + 1) * math.cos(q * math.pi / 2) ** 1.4
    dq = 1e-3
    h2 = (HH + 1) * math.cos(min(1, abs(q + dq)) * math.pi / 2) ** 1.4 if abs(q + dq) < 1 else 0
    return h, (h2 - h) / (dq * LIFT_W)

def state(g, t):
    """-> x (rel cell centre), lift, face (+1 right), pitch deg, kind, moving"""
    s, u, d = seg_at(g, t)
    sd = g["s"] * s["dr"]; k = s["kind"]
    if k == "E":       # at side sd, facing outward (-sd... arrived from the previous run) -> turn to face -sd
        return sd * HX, 0.0, sd * (1 - 2 * ss_((u - .1) / .6)), 0.0, k, False
    if k in ("R", "DASH", "PUFF"):
        return sd * HX - sd * 2 * HX * ss_(u), 0.0, -sd, 0.0, k, True
    if k == "PEEK":
        if u < .4: x = sd * HX * (1 - ss_(u / .4))                 # into the tunnel, stops in the middle
        elif u < .6: x = sd * HX * .62 * ss_((u - .4) / .2)       # backs out the same side
        else: x = sd * HX * .62 - sd * HX * 1.62 * ss_((u - .6) / .4)
        return x, 0.0, -sd, 0.0, k, True
    if k == "OVER":
        x = sd * HX - sd * 2 * HX * ss_(u)
        h, sl = lift(x)
        pitch = -math.degrees(math.atan(sl))
        return x, h, -sd, pitch, k, True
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
L1, L2 = os.environ.get("L1", "WHICH TRAIN"), os.environ.get("L2", "GOES OVER THE HILL?")
FQ = float(os.environ.get("FQ", "90"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.70, .55, 1.0)                         # violet
V_HI, V, V_LO = (.92, .84, 1.0), (.72, .58, 1.0), (.46, .32, .80)
DARK = (.13, .12, .15)
BRASS = (.92, .72, .36)
GR_HI, GR, GR_LO = (.26, .44, .25), (.16, .31, .18), (.09, .19, .11)
STONE = (.62, .57, .50)

def hill_path(cx, ry):
    p = skia.Path(); n = 40
    p.moveTo(cx - HW, ry)
    for k in range(n + 1):
        x = -HW + 2 * HW * k / n
        h = HH * max(0, 1 - (abs(x) / HW) ** 3.2) ** .55
        p.lineTo(cx + x, ry - h)
    p.lineTo(cx + HW, ry); p.close()
    return p

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 506, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:      # one panel per cell, so every train clearly belongs to one cell
            c.drawRRect(rr(g["cx"] - CWD / 2 + 4, g["cy"] - RH / 2 + 4, g["cx"] + CWD / 2 - 4, g["cy"] + GY + 10, 10),
                        P_((.25, .23, .21), .75))
        for r in range(NR):
            y = YTOP + (r + .5) * RH + GY
            c.drawRRect(rr(X0 - 6, y + 1, X1 + 6, y + 9, 3), P_((.16, .14, .13), .95))      # ballast
            for xx in np.arange(X0, X1, 11):
                c.drawRect(skia.Rect(xx, y + 1.5, xx + 5, y + 6), P_((.32, .24, .18), .9))     # sleepers
            c.drawLine(X0 - 4, y + 1.2, X1 + 4, y + 1.2, S_((.70, .70, .74), .9, 1.8))       # rail
            for i in range(NC + 1):     # buffer stops between stretches
                bx = X0 + i * CWD
                c.drawRRect(rr(bx - 3, y - 11, bx + 3, y + 1, 1.5), P_(STONE, .75))
                c.drawCircle(bx, y - 13, 2.6, P_((1, .35, .3), .8))
    fg = skia.Surface.MakeRaster(INFO)
    with fg as c:
        c.clear(skia.ColorTRANSPARENT)
        for g in G:
            cx, ry = g["cx"], g["cy"] + GY
            p = hill_path(cx, ry)
            c.drawPath(p, lin(0, ry - HH, 0, ry, [GR_HI, GR, GR_LO], [0, .4, 1]))
            # grass tufts + a little tree on top
            c.drawPath(hill_path(cx, ry), S_((.48, .72, .40), .55, 1.6))
            for sd in (-1, 1):   # tunnel portals
                px = cx + sd * (HW - 3)
                o = skia.Path(); o.addRRect(rr(px - 8, ry - 32, px + 8, ry + 1, 8))
                c.drawPath(o, P_(STONE))
                o = skia.Path(); o.addRRect(rr(px - 5, ry - 28, px + 5, ry + 1, 5))
                c.drawPath(o, P_((.04, .04, .05)))
            c.drawLine(cx + 3, ry - HH + 1, cx + 3, ry - HH - 6, S_((.35, .24, .16), 1, 2.2))
            c.drawCircle(cx + 3, ry - HH - 9, 6, P_((.30, .52, .28)))
            c.drawCircle(cx + 1, ry - HH - 11, 3, P_((.45, .68, .38), .8))
    return base.makeImageSnapshot(), fg.makeImageSnapshot()

# train in local coords: origin = middle of the train at rail level, front to +x, length ~54
def draw_train(c, ph):
    # cab (back)
    c.drawRRect(rr(-27, -27, -9, -5, 2.5), lin(0, -27, 0, -5, [V_HI, V, V_LO]))
    c.drawRRect(rr(-29, -30, -7, -26, 2), P_(DARK))                       # roof
    c.drawRRect(rr(-24, -23, -13, -15, 2), P_((1, .86, .55)))              # warm window
    # boiler
    c.drawRRect(rr(-10, -20, 22, -6, 7), lin(0, -20, 0, -6, [V_HI, V, V_LO], [0, .45, 1]))
    c.drawLine(0, -20, 0, -6, S_(BRASS, .9, 1.6)); c.drawLine(12, -20, 12, -6, S_(BRASS, .9, 1.6))
    c.drawRRect(rr(19, -19, 25, -7, 3), P_(DARK))                          # smokebox front
    c.drawCircle(23.5, -13, 2.2, P_((1, .9, .6)))                          # lamp
    # chimney + dome
    c.drawRRect(rr(13, -29, 19, -19, 1.5), P_(DARK)); c.drawRRect(rr(11.5, -31, 20.5, -28, 1.5), P_(DARK))
    c.drawOval(skia.Rect(2, -24, 9, -18), P_(BRASS))
    # chassis + cowcatcher
    c.drawRect(skia.Rect(-28, -7, 24, -4), P_(DARK))
    p = skia.Path(); p.moveTo(24, -7); p.lineTo(29, -1); p.lineTo(22, -1); p.close(); c.drawPath(p, P_(BRASS, .9))
    # wheels + rod
    for wx, wr in ((-18, 5.5), (-3, 6.2), (11, 6.2)):
        c.drawCircle(wx, -wr + .5, wr, P_(DARK))
        c.drawCircle(wx, -wr + .5, wr - 2, P_((.75, .2, .2)))
        c.drawCircle(wx, -wr + .5, 1.4, P_(BRASS))
    a = ph
    c.drawLine(-3 + 3 * math.cos(a), -5.7 + 3 * math.sin(a), 11 + 3 * math.cos(a), -5.7 + 3 * math.sin(a),
               S_((.85, .85, .9), 1, 1.8))

def smoke(c, x, y, age, life, big=1.0, a0=.5):
    q = age / life
    a = (1 - q) ** 1.3 * a0
    for dx, dy, r in ((0, 0, 4.5), (4, -2, 3.5), (-3, -3, 3.2)):
        c.drawCircle(x + dx * (1 + q) * big, y + dy * big - 9 * q * big, r * big * (1 + 1.3 * q), P_((.90, .89, .88), a))

BASE = FG = None
def frame(f):
    global BASE, FG
    if BASE is None: BASE, FG = static_layers()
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
        overs = []
        for g in G:
            cx, ry = g["cx"], g["cy"] + GY
            # chimney puffs: every ~0.22 s while moving, at the chimney position then
            for k in range(6):
                te = (math.floor(t / .2) - k) * .2 + (g["ph"] % .2)
                age = t - te
                if age < 0 or age > 1.1: continue
                x, h, face, pitch, kind, mv = state(g, te)
                if not mv: continue
                smoke(c, cx + x + face * 16 * SC, ry - h - 31 * SC, age, 1.1, .85, .32)
            x, h, face, pitch, kind, mv = state(g, t)
            if h > .5:
                overs.append((g, x, h, face, pitch)); continue
            fs = face if abs(face) > .55 else .55 * (1 if face >= 0 else -1)
            c.drawOval(skia.Rect(cx + x - 26, ry - 2, cx + x + 26, ry + 3), P_((0, 0, 0), .3))
            c.save(); c.translate(cx + x, ry); c.scale(fs * SC, SC)
            phw = -(cx + x) / 6.2 * (1 if face >= 0 else -1)
            draw_train(c, phw); c.restore()
        c.drawImage(FG, 0, 0)
        for g in G:     # big smoke clouds rolling over the hilltop (decoys)
            cx, ry = g["cx"], g["cy"] + GY
            for te in g["bp"]:
                age = (t - te) % LOOP
                if age < 1.0:
                    smoke(c, cx + 6 * math.sin(age * 4), ry - HH - 4, age, 1.0, 2.0, .62)
        for (g, x, h, face, pitch) in overs:
            cx, ry = g["cx"], g["cy"] + GY
            c.save(); c.translate(cx + x, ry - h); c.rotate(pitch); c.scale(face * SC, SC)
            draw_train(c, -(cx + x) / 6.2 * face); c.restore()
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
def whump(f0):
    n = int(.28 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 16) * .6
    s += np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 30) * .2
    s += bp(_cr.standard_normal(n), 200, 900) * np.exp(-t * 25) * .25
    return s * np.minimum(1, t * 600) * .6
def chuff():
    n = int(.5 * SR); t = np.arange(n) / SR
    env = sum(np.exp(-((t - c0) / .025) ** 2) for c0 in (.03, .15, .27, .39))
    return bp(_cr.standard_normal(n), 900, 3800) * env * .12
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (11 - g["r"]) // 2 + (g["i"] % 3), 98.0)
        for te in g["st"]:
            evs.append((te, ("c", 0), g["cx"], .5))
        for (te, st) in g["en"]:
            ff = f0 * (1.07 if g["odd"] else 1.0)
            evs.append((te, ("w", round(ff, 2)), g["cx"], .8 * max(st, .9 if g["odd"] else 0)))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        if gain <= 0: continue
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = chuff() if key[0] == "c" else whump(key[1])
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft countryside-air bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 500) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "OVER"]
    print(len(G), "trains; odd", ODD, "EV", [round(e, 2) for e in EV], "durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC, "HX", round(HX, 1))
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[5])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_trains.mp4"))
