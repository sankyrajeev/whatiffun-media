"""SPOT IT v3 (18:00, 2026-12-22): WHICH SUBMARINE / FLIPS UPSIDE DOWN?
60 identical cartoon submarines (big, one bold orange), 6 columns A-F x 10 rows on one plain navy deep sea; rows
cruise in staggered lanes (alternate rows drift opposite ways). Every sub glides to and fro, bobs and pitches all the
time, and 6-8 times per loop it dives nose-down, turns round, or dashes forward in a burst of bubbles.
ONE (ODD) twice per loop rolls over and cruises upside down (tower underneath), ~0.6 s.
Decoys: neighbours turn round (edge-on squash) or dive steeply at those moments.
Rule type: UPSIDE DOWN.  Accent: SUBMARINE ORANGE.  Family: submarines.
Reproduce: python3 spot_subs.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/subs"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = (6, 10)
X0, X1 = 150.0, 962.0
YTOP, YBOT = 530.0, 1506.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "6.4"))
SEED = int(os.environ.get("SEED", "1822"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".84"))
OD = float(os.environ.get("OD", ".6"))
MOVES = ["dive", "turn", "dash"]
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 6.0]

def build(at=(), kind=None):
    while True:
        n = int(rng.choice([5, 6, 7])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.65, .9)),
                   k=str(rng.choice(MOVES, p=[.5, .5, 0] if kind == "odd" else [.36, .34, .30])), sg=1 if rng.random() < .5 else -1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else str(rng.choice(["turn", "turn", "dive"])), sg=1 if rng.random() < .5 else -1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "flip")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
def ss_(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([2, 3, 3, 4]))                     # glide cycles per loop (speed jitter, seamless)
    g["ph"] = float(rng.uniform(0, 6.28)); g["A"] = float(rng.uniform(6, 10))
    g["fl"] = 1 if g["r"] % 2 == 0 else -1                     # staggered lanes: even rows face right, odd rows left
    if rng.random() < .12: g["fl"] *= -1

def _active(t):
    return sum(1 for g in G for e in g["ev"] if (t - e["t"]) % LOOP < e["d"] + .1)
T0 = min([t for t in np.arange(0, LOOP, 1 / FPS) if 5.0 <= (EV0 - t) % LOOP <= 6.0], key=_active)   # calm opening, first flip after 5 s

def pose(g, t):
    w = 2 * math.pi * g["k"] / LOOP
    ph = w * t + g["ph"]
    s = dict(x=g["cx"] + g["A"] * math.sin(ph), y=g["cy"] + 5 * math.sin(2 * ph + 1.1), rot=5 * math.cos(ph) * g["fl"],
             sx=g["fl"], sy=1., bub=0., prop=t * 14 * g["k"] + g["ph"])
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u)
            hold = ss_(min(1, 3.2 * min(u, 1 - u)))
            if e["k"] == "dive":
                s["rot"] += 34 * hold * s["sx"]; s["y"] += 10 * b
            elif e["k"] == "turn":
                s["sx"] *= math.cos(math.pi * ss_(u)) if u < .5 else -math.cos(math.pi * ss_(u))
                s["sx"] = math.copysign(max(.32, abs(s["sx"])), s["sx"])   # never a sliver
            elif e["k"] == "dash":
                s["x"] += 16 * b * s["sx"]; s["bub"] = b
            elif e["k"] == "flip":                              # rolls over fast, then cruises level, tower down
                h2 = ss_(min(1, 5.0 * min(u, 1 - u)))
                s["sy"] = math.cos(math.pi * h2); s["rot"] *= 1 - h2; s["x"] += 6 * b * s["sx"]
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
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH SUBMARINE"), os.environ.get("L2", "FLIPS UPSIDE DOWN?")
FQ = float(os.environ.get("FQ", "108"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (1.0, .58, .16)
INK = (.07, .06, .12)
OR, OR_D, OR_L = (1.0, .56, .10), (.86, .36, .04), (1.0, .74, .36)
GLASS = (.70, .90, 1.0)
PANEL = (.06, .14, .38)
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT)

HULL = skia.RRect.MakeRectXY(skia.Rect(-56, -22, 54, 24), 23, 23)
TOWER = skia.RRect.MakeRectXY(skia.Rect(-14, -44, 18, -16), 8, 8)
def sub(c, s):
    """centre (0,0), faces +x, ~120 px long."""
    ol = S_(INK, 1, 5.5)
    # periscope + tower
    c.drawLine(10, -44, 10, -58, S_(INK, 1, 6)); c.drawLine(10, -58, 22, -58, S_(INK, 1, 6))
    c.drawRRect(TOWER, ol); c.drawRRect(TOWER, lin(0, -44, 0, -16, [OR_L, OR_D]))
    # propeller (spinning: blade height wobbles)
    pb = 13 * abs(math.cos(s["prop"]))
    c.drawRRect(rr(-70, -pb - 3, -61, pb + 3, 4), ol); c.drawRRect(rr(-70, -pb - 3, -61, pb + 3, 4), P_(OR_D))
    c.drawRect(skia.Rect(-62, -4, -54, 4), P_(INK))
    # hull
    c.drawRRect(HULL, ol); c.drawRRect(HULL, lin(0, -22, 0, 24, [OR_L, OR, OR_D], [0, .55, 1]))
    c.drawLine(-40, 14, 38, 14, S_(OR_D, .8, 3))
    for k in (-28, -4, 20):
        c.drawCircle(k, 0, 8.5, S_(INK, 1, 4)); c.drawCircle(k, 0, 8.5, P_(GLASS)); c.drawCircle(k - 2.5, -2.5, 2.6, P_((1, 1, 1), .9))
    if s["bub"] > .05:
        for j in range(3):
            c.drawCircle(-74 - 9 * j - 6 * s["bub"], -6 + 7 * math.sin(j * 2.1 + s["prop"] * .3), 4.5 - j * .6, S_(GLASS, .8 * s["bub"], 2.2))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(PANEL))
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), lin(0, YTOP, 0, YBOT, [(.10, .22, .50), PANEL, (.04, .09, .27)]))
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS + T0) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        for ln, y0, col in ((L1, 262, CREAM), (L2, 360, ACC)):
            fq = FQ
            while sum(font(TF_BOLD, fq).measureText(ch) for ch in ln) + len(ln) > 884: fq -= 1
            text(c, ln, W / 2, y0, font(TF_BOLD, fq), col, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        for g in G:
            s = pose(g, t)
            c.save(); c.translate(s["x"], s["y"] + 8); c.rotate(s["rot"])
            c.scale(KS * s["sx"], KS * s["sy"]); sub(c, s); c.restore()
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
def boing(f0):                                           # soft rubbery hop: a little pitch bend
    n = int(.22 * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .35 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22) * np.minimum(1, t * 600) * .4
def tick(f0):                                            # soft glassy tick, pitched by row
    n = int(.12 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 38) + .3 * np.sin(2 * np.pi * f0 * 5.1 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t * 900) * .45
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 330.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "flip" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .42)); evs.append((e["t"] + .05, -round(f * .35, 2), g["cx"], .4))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key) if key > 0 else boing(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless soft room bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("T0", round(float(T0), 3), "active", _active(T0)); print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_subs.mp4"))
