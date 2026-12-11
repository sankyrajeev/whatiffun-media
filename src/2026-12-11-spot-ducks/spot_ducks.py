"""SPOT IT v3 (13:00, 2026-12-11): WHICH DUCK / SINKS?
64 identical yellow RUBBER DUCKS riding travelling waves in 8 wave rows (8 columns A-H x 8 rows).  Every duck bobs and
rocks on its row's waves, sways side to side and DUNKS its head under the water 3-5 times per 12 s loop (random phase,
+-25% timing jitter) - so ducks are dipping all over the grid all the time.
Decoys at the odd one's moments: DEEP DUNKS (tips 95-110 deg, tail straight up) and HOPS (pops up out of the water and
splashes down) - legal, they always float.
ONE (ODD) twice per loop goes fully UNDER the water (~0.5 s), then bobs back up.
Rule type: UP vs DOWN (goes under instead of floating).  Accent: YELLOW.  Family: rubber ducks (new).
Arrangement: WAVE ROWS (each row one long water channel with its own travelling waves; rows alternate facing).
Sound: soft water 'bloop' per dunk, small plop per hop landing, pentatonic by row, panned by x, density-normalised;
the odd one's sink bloop is ~6% lower with a tiny bubble trail.
Reproduce: python3 spot_ducks.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/ducks"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 140.0, 972.0
YTOP, YBOT = 530.0, 1500.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
NDEEP = int(os.environ.get("NDEEP", "3"))
NHOP = int(os.environ.get("NHOP", "2"))
EV = [float(x) for x in os.environ.get("EV", "3.7,9.9").split(",")]
SINK = float(os.environ.get("SINK", "0.62"))    # whole sink episode (s)
SEED = int(os.environ.get("SEED", "1211"))
rng = np.random.default_rng(SEED)

SURF = 26.0          # water surface y relative to the cell centre (rest)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH, face=1 if r % 2 == 0 else -1))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- waves (per row, seamless: integer cycles per loop) ----------------
ROWW = []
for r in range(NR):
    ROWW.append(dict(l1=rng.uniform(230, 300), k1=int(rng.choice([2, 3])) * (1 if r % 2 == 0 else -1),
                     p1=rng.uniform(0, 6.28), l2=rng.uniform(120, 170), k2=int(rng.choice([4, 5])) * (-1 if r % 2 == 0 else 1),
                     p2=rng.uniform(0, 6.28)))
def surf(r, x, t):
    w = ROWW[r]
    return (6.5 * np.sin(2 * np.pi * (x / w["l1"] - w["k1"] * t / LOOP) + w["p1"])
            + 3.5 * np.sin(2 * np.pi * (x / w["l2"] - w["k2"] * t / LOOP) + w["p2"]))
def slope(r, x, t):
    w = ROWW[r]
    return (6.5 * 2 * np.pi / w["l1"] * np.cos(2 * np.pi * (x / w["l1"] - w["k1"] * t / LOOP) + w["p1"])
            + 3.5 * 2 * np.pi / w["l2"] * np.cos(2 * np.pi * (x / w["l2"] - w["k2"] * t / LOOP) + w["p2"]))

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def cdist(a, b): d = abs(a - b) % LOOP; return min(d, LOOP - d)
def plateau(u, T, e=.3):
    u = np.mod(u + T / 2, LOOP)
    x = np.clip(u / T, 0, 1)
    up = np.clip(x / e, 0, 1); dn = np.clip((1 - x) / e, 0, 1)
    v = np.minimum(up, dn)
    return np.where(u < T, v * v * (3 - 2 * v), 0.0)
def bump(u, T):
    u = np.mod(u + T / 2, LOOP)
    return np.where(u < T, np.sin(np.pi * np.clip(u / T, 0, 1)) ** 2, 0.0)

DUNK_T = .95
def schedule(g, avoid=()):
    n = int(rng.choice([3, 4, 4, 5]))
    off = rng.uniform(0, LOOP)
    out = []
    for k in range(n):
        tc = (off + k * LOOP / n + rng.uniform(-.25, .25) * LOOP / n) % LOOP
        if any(cdist(tc, a) < 1.25 for a in avoid): continue
        if any(cdist(tc, o) < 1.4 for o in out): continue
        out.append(tc)
    return out

# decoys: near the odd one (within 3 cells) but never in the 8 cells around it
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
k = 0
for e in EV:
    for kind, cnt in (("deep", NDEEP), ("hop", NHOP)):
        for _ in range(cnt):
            g = cand[k]; k += 1
            g.setdefault("dec", []).append((kind, e + rng.uniform(-.18, .18)))
DEC = [(g["lab"], [d[0] for d in g["dec"]]) for g in G if g.get("dec")]

for g in G:
    avoid = list(EV) if g["odd"] else [d[1] for d in g.get("dec", [])]
    for _try in range(200):
        dunks = schedule(g, avoid)
        ds = sorted(dunks)
        gaps = [(ds[(q + 1) % len(ds)] - ds[q]) % LOOP for q in range(len(ds))] if len(ds) > 1 else [LOOP]
        if len(ds) >= 3 and max(gaps) <= 4.6: break
    g["dunks"] = dunks
    ang = np.zeros_like(TT); dy = np.zeros_like(TT)
    for tc in dunks:
        A = rng.uniform(52, 72)
        ang += A * plateau(TT - tc, DUNK_T, .32)
        dy += 6 * plateau(TT - tc, DUNK_T, .32)
    g["deep"] = []; g["hop"] = []
    for kind, te in g.get("dec", []):
        if kind == "deep":
            ang += rng.uniform(95, 110) * plateau(TT - te, 1.0, .3)
            dy += 12 * plateau(TT - te, 1.0, .3); g["deep"].append(te)
        else:
            dy -= 34 * bump(TT - te, .55); g["hop"].append(te)
    sink = np.zeros_like(TT)
    if g["odd"]:
        for e in EV: sink += plateau(TT - e, SINK, .27)
    g["sink"] = sink
    m = int(rng.choice([1, 2, 3])); ph = rng.uniform(0, 6.28)
    g["dx"] = 7 * np.sin(2 * np.pi * m * TT / LOOP + ph)
    j = int(rng.choice([2, 3, 4])); ph2 = rng.uniform(0, 6.28)
    g["bob"] = 3.5 * np.sin(2 * np.pi * j * TT / LOOP + ph2)
    g["rock"] = 6 * np.sin(2 * np.pi * (j + 1) * TT / LOOP + ph2 * 1.3)
    g["ang"] = ang; g["dy"] = dy

def at(g, key, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    return g[key][k0] * (1 - w) + g[key][k1] * w

def pose(g, t):
    x = g["cx"] + at(g, "dx", t)
    s = surf(g["r"], x, t)
    sl = slope(g["r"], x, t)
    sk = at(g, "sink", t)
    y = g["cy"] + SURF + s + at(g, "bob", t) + at(g, "dy", t) + sk * 92
    a = g["face"] * (at(g, "ang", t) + at(g, "rock", t)) + math.degrees(math.atan(sl)) * .9
    a += g["face"] * 8 * math.sin(math.pi * sk)
    return x, y, a, sk

# ripple events (time, kind) per duck
for g in G:
    ev = []
    for tc in g["dunks"]: ev.append((tc - DUNK_T * .25, .8))
    for te in g["deep"]: ev.append((te - .2, 1.0))
    for te in g["hop"]: ev.append((te + .2, 1.0))
    if g["odd"]:
        for e in EV: ev += [(e - SINK * .35, 1.1), (e + SINK * .35, 1.0)]
    g["rip"] = ev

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
L1, L2 = os.environ.get("L1", "WHICH DUCK"), os.environ.get("L2", "SINKS?")
FQ = float(os.environ.get("FQ", "96"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

Y_HI, Y_MID, Y_LO = (1.0, .97, .62), (1.0, .82, .16), (.78, .50, .04)
ACC = (1.0, .84, .22)
BILL_HI, BILL, BILL_LO = (1.0, .72, .35), (1.0, .48, .10), (.70, .25, .04)
W_HI, W_MID, W_LO = (.42, .66, .74), (.12, .27, .33), (.04, .09, .12)

S = 1.0   # duck scale (duck ~94 px wide, ~74 px tall)
def duck_paths():
    body = skia.Path()
    body.moveTo(-44, -30)
    body.cubicTo(-36, -16, -22, -15, -6, -15)
    body.lineTo(10, -17)
    body.cubicTo(34, -19, 44, -2, 33, 12)
    body.cubicTo(18, 22, -22, 22, -36, 10)
    body.cubicTo(-44, 2, -47, -14, -44, -30)
    body.close()
    bill = skia.Path()
    bill.moveTo(31, -43); bill.cubicTo(43, -46, 53, -41, 51, -35)
    bill.cubicTo(48, -30, 39, -29, 31, -31); bill.close()
    wing = skia.Path()
    wing.moveTo(-22, -6); wing.cubicTo(-8, -15, 9, -9, 8, 2); wing.cubicTo(-2, 8, -16, 6, -22, -6); wing.close()
    return body, bill, wing
BODY, BILL_P, WING = duck_paths()

def draw_duck(c):
    c.drawPath(BODY, lin(0, -30, 0, 22, [Y_HI, Y_MID, Y_LO], [0, .45, 1]))
    c.drawCircle(18, -37, 18.5, lin(4, -55, 30, -18, [Y_HI, Y_MID, Y_LO], [0, .5, 1]))
    c.drawPath(BILL_P, lin(31, -46, 45, -29, [BILL_HI, BILL, BILL_LO], [0, .5, 1]))
    c.drawLine(33, -36, 49, -37, S_(BILL_LO, .7, 1.4))
    c.drawPath(WING, lin(-20, -14, 6, 8, [Y_MID, Y_LO], None, [.9, .9]))
    c.drawPath(WING, S_(Y_LO, .55, 1.4))
    c.drawCircle(25, -42, 3.6, P_((.08, .05, .03)))
    c.drawCircle(26.2, -43.4, 1.3, P_((1, 1, 1), .9))
    c.drawCircle(10, -47, 6, P_((1, 1, .95), .45))     # head shine
    c.drawOval(skia.Rect(-20, -16, 6, -10), P_((1, 1, .95), .30))  # back shine

DSPR = None
def duck_sprite():
    global DSPR
    if DSPR is None:
        sc = 4
        s = skia.Surface(140 * sc, 120 * sc)
        with s as c:
            c.clear(skia.ColorTRANSPARENT); c.scale(sc, sc); c.translate(70, 70); draw_duck(c)
        DSPR = s.makeImageSnapshot()
    return DSPR

def blit_duck(c, face):
    spr = duck_sprite()
    c.save(); c.scale(face * .25 * DS, .25 * DS)
    c.drawImageRect(spr, skia.Rect(-70 * 4, -70 * 4, 70 * 4, 50 * 4), SAMP)
    c.restore()

WBOT = 64.0
DS = float(os.environ.get("DS", "0.92"))   # water band bottom relative to cell centre

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 506, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

XS = np.arange(X0 - 8, X1 + 9, 6.0)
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
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for r in range(NR):
            cy = YTOP + (r + .5) * RH
            row = [g for g in G if g["r"] == r]
            sy = cy + SURF + surf(r, XS, t)
            # back water (behind ducks): faint
            p = skia.Path(); p.moveTo(XS[0], sy[0])
            for x, y in zip(XS[1:], sy[1:]): p.lineTo(x, y)
            p.lineTo(XS[-1], cy + WBOT); p.lineTo(XS[0], cy + WBOT); p.close()
            # ducks (clipped to this row's band)
            c.save(); c.clipRect(skia.Rect(X0 - 30, cy - RH * .75, X1 + 30, cy + WBOT))
            for g in row:
                x, y, a, sk = pose(g, t)
                c.save(); c.translate(x, y); c.rotate(a); c.translate(0, -6)
                blit_duck(c, g["face"]); c.restore()
            c.restore()
            # front water over the submerged parts
            c.drawPath(p, lin(0, cy + SURF - 8, 0, cy + WBOT, [W_MID, W_LO], [0, 1], [.80, .96]))
            ln = skia.Path(); ln.moveTo(XS[0], sy[0])
            for x, y in zip(XS[1:], sy[1:]): ln.lineTo(x, y)
            c.drawPath(ln, S_(W_HI, .85, 2.6))
            c.drawPath(ln, S_((.85, .95, 1.0), .25, 1.0))
            # ripples
            for g in row:
                for te, sc in g["rip"]:
                    d = (t - te) % LOOP
                    if d < 1.0:
                        x = g["cx"] + at(g, "dx", te) + g["face"] * 13
                        y = cy + SURF + surf(r, x, t) + 3
                        rr_ = (14 + 46 * d) * sc
                        al = .55 * (1 - d) ** 1.5
                        c.drawOval(skia.Rect(x - rr_, y - rr_ * .22, x + rr_, y + rr_ * .22), S_((.85, .95, 1.0), al, 2.0))
                        if d < .3:
                            for kk in range(5):
                                ang = math.pi * (.15 + .7 * kk / 4)
                                h = 60 * d - 120 * d * d
                                c.drawCircle(x + math.cos(ang) * (10 + 50 * d) * (1 if kk % 2 else -1) * .8,
                                             y - h * math.sin(ang) * 1.4, 2.4, P_((.85, .95, 1.0), .7 * (1 - d / .3)))
            # sink bubbles for the odd one
            for g in row:
                if g["odd"]:
                    sk = at(g, "sink", t)
                    if sk > .05:
                        x = g["cx"] + at(g, "dx", t)
                        for kk in range(4):
                            bb = (t * 3 + kk * .25) % 1
                            c.drawCircle(x + 8 * math.sin(kk * 2.1 + t * 9), cy + SURF + 30 - 30 * bb, 2.6,
                                         S_((.85, .95, 1.0), .6 * sk, 1.4))
        yb = 1562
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
def bloop(f0, odd=False):
    f = f0 * (.94 if odd else 1.0)
    n = int(.45 * SR); t = np.arange(n) / SR
    fr = f * (1.0 + .6 * np.exp(-t * 30))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) * np.exp(-t * 14) * .8
    s += bp(_cr.standard_normal(n), 600, 3500) * np.exp(-t * 60) * .18
    if odd:
        for kk in range(3):
            d = int((.12 + .07 * kk) * SR)
            tb = t[:n - d]
            s[d:] += .25 * np.sin(2 * np.pi * f * 2.2 * (1 + 2 * tb) * tb) * np.exp(-tb * 40)
    return s * np.minimum(1, t * 600)
def plop(f0):
    n = int(.25 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 1.5 * (1 + .8 * np.exp(-t * 50)) * t) * np.exp(-t * 28)
    return s * np.minimum(1, t * 900) * .6
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (7 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        for tc in g["dunks"]: evs.append((tc - DUNK_T * .25, f0, "b", g["cx"]))
        for te in g["deep"]: evs.append((te - .2, f0, "b", g["cx"]))
        for te in g["hop"]: evs.append((te + .2, f0, "p", g["cx"]))
        if g["odd"]:
            for e in EV: evs.append((e - SINK * .35, f0, "o", g["cx"]))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, p, kind, x) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        key = (round(p, 2), kind)
        if key not in SND:
            SND[key] = plop(p) if kind == "p" else bloop(p, kind == "o")
        m.add(SND[key], t0, .28 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft water bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 900) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .03
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "ducks; odd", ODD, "EV", EV, "odd dunks", [round(x, 2) for x in ODDG["dunks"]], "decoys", DEC)
    for e in EV:
        busy = sum(1 for g in G if at(g, "ang", e) > 20 or abs(at(g, "dy", e)) > 8)
        print(f"  at {e}: {busy}/{len(G)} dunking/hopping")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_ducks.mp4"))
