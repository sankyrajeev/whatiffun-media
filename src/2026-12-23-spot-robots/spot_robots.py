"""SPOT IT v3 (13:00, 2026-12-23): WHICH ROBOT / POPS ITS HEAD OFF?
64 identical chunky red toy robots, 8 columns A-H x 8 rows on a plain pale-aqua panel. Every robot dances all the time
(sways, bobs, swings both arms in big arcs), and 6-8 times per loop it hops, turns its head right round on its neck,
throws both arms up, or boings its antenna up on a spring.
ONE (ODD) twice per loop launches its whole HEAD off its neck (a clear gap, the head flips once in the air) and catches it.
Decoys: neighbours hop (head stays on) or boing their antenna at those moments.
Rule type: BODY GAG (a part comes off).  Accent: AQUA (red robots on a pale aqua panel).  Family: robots.
Reproduce: python3 spot_robots.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/robots"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = (8, 8)
X0, X1 = 150.0, 962.0
YTOP, YBOT = 532.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "6")))
EV0 = float(os.environ.get("EV0", "6.4"))
SEED = int(os.environ.get("SEED", "2313"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".9"))
OD = float(os.environ.get("OD", ".6"))
MOVES = ["hop", "spin", "arms", "boing"]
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
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)),
                   k=str(rng.choice(MOVES, p=[.3, .3, .4, 0] if kind == "pop" else [.28, .24, .24, .24])),
                   sg=1 if rng.random() < .5 else -1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else str(rng.choice(["hop", "hop", "boing", "boing", "spin"])),
                           sg=1 if rng.random() < .5 else -1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "pop")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
def ss_(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["k"] = int(rng.choice([3, 4, 4, 5]))                   # sway cycles per loop (speed jitter, seamless)
    g["ka"] = int(rng.choice([5, 6, 7, 8]))                  # arm swings per loop
    g["ph"] = float(rng.uniform(0, 6.28)); g["pa"] = float(rng.uniform(0, 6.28))
    g["A"] = float(rng.uniform(5, 9)); g["AA"] = float(rng.uniform(38, 55))

def _active(t):
    return sum(1 for g in G for e in g["ev"] if (t - e["t"]) % LOOP < e["d"] + .1)
T0 = min([t for t in np.arange(0, LOOP, 1 / FPS) if 4.9 <= (EV0 - t) % LOOP <= 5.6], key=_active)   # calm opening frame; first pop ~5 s in

def pose(g, t):
    w = 2 * math.pi * g["k"] / LOOP; wa = 2 * math.pi * g["ka"] / LOOP
    sw = math.sin(wa * t + g["pa"])
    s = dict(x=g["cx"], y=g["cy"] + RH * .5 - 4, rot=g["A"] * math.sin(w * t + g["ph"]), sx=1., sy=1.,
             la=g["AA"] * sw, ra=-g["AA"] * sw, hs=1., hy=0., hr=0., ant=0., pop=0.)
    s["y"] -= 4 * abs(math.sin(w * t + g["ph"]))
    s["hr"] = -.6 * s["rot"]
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u)
            if e["k"] == "hop":
                s["y"] -= 20 * b; s["rot"] *= 1 - b
                sq = math.exp(-((u - .04) / .06) ** 2) + math.exp(-((u - .96) / .06) ** 2)
                s["sy"] *= 1 - .2 * sq; s["sx"] *= 1 + .18 * sq
                s["la"] = s["la"] * (1 - b) + 140 * b; s["ra"] = s["ra"] * (1 - b) - 140 * b
            elif e["k"] == "spin":
                cs = math.cos(2 * math.pi * ss_(u)); s["hs"] = math.copysign(max(.42, abs(cs)), cs)   # never edge-on: no "missing head" look
            elif e["k"] == "arms":
                s["la"] = s["la"] * (1 - b) + (165 + 15 * math.sin(6 * math.pi * u)) * b
                s["ra"] = s["ra"] * (1 - b) - (165 + 15 * math.sin(6 * math.pi * u + 1)) * b
            elif e["k"] == "boing":
                s["ant"] = b * (1 + .25 * math.sin(5 * math.pi * u)); s["y"] -= 4 * b
            elif e["k"] == "pop":
                s["pop"] = b; s["hy"] = -68 * math.sin(math.pi * u) ** .8
                s["hr"] = e["sg"] * 360 * ss_(u)
                s["la"] = s["la"] * (1 - b) + 150 * b; s["ra"] = s["ra"] * (1 - b) - 150 * b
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
L1, L2 = os.environ.get("L1", "WHICH ROBOT"), os.environ.get("L2", "POPS ITS HEAD OFF?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.40, .88, .90)
INK = (.07, .08, .14)
TQ, TQ_D = (1.0, .36, .26), (.80, .12, .10)
VISOR = (.08, .12, .22)
PANEL = (.62, .90, .90)
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT)
OL = S_(INK, 1, 5)

def arm(c, x, y, ang, side):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.drawRRect(rr(-7, -2, 7, 34, 7), OL); c.drawRRect(rr(-7, -2, 7, 34, 7), P_(TQ_D))      # little yellow claw-hand
    c.restore()

def head(c, s):
    c.save(); c.translate(0, -66 + s["hy"]); c.rotate(s["hr"]); c.scale(s["hs"], 1)
    hp = rr(-38, -44, 38, 0, 14)
    c.drawRRect(hp, OL); c.drawRRect(hp, lin(-38, -44, 38, 0, [TQ, TQ_D]))
    # antenna (springs up on boing)
    ah = 10 + 16 * s["ant"]                                   # antenna = a short thick coil spring, clearly not a neck
    sp = skia.Path(); sp.moveTo(0, -44)
    for k in range(1, 7): sp.lineTo(5 if k % 2 else -5, -44 - ah * k / 6)
    sp.lineTo(0, -44 - ah)
    c.drawPath(sp, S_(INK, 1, 4))
    c.drawCircle(0, -46 - ah, 7, OL); c.drawCircle(0, -46 - ah, 7, P_((1, .85, .2)))
    # ear bolts
    if abs(s["hs"]) > .25 and s["hs"] > 0 or abs(s["hs"]) <= .25:
        vp = rr(-30, -36, 30, -9, 11)
        c.drawRRect(vp, P_(VISOR))
        if s["hs"] > .25:
            for sd in (-1, 1):
                c.drawCircle(sd * 13, -23, 8.5, P_((1, 1, 1))); c.drawCircle(sd * 13 + 1.5, -23, 4, P_(INK))
    else:   # back of the head: a plain vent
        for k in range(3): c.drawLine(-16, -30 + 8 * k, 16, -30 + 8 * k, S_(TQ_D, 1, 4))
    c.restore()

def robot(c, s):
    # legs
    for sd in (-1, 1):
        c.drawRRect(rr(sd * 13 - 7, -16, sd * 13 + 7, -2, 4), OL); c.drawRRect(rr(sd * 13 - 7, -16, sd * 13 + 7, -2, 4), P_(TQ_D))
        c.drawRRect(rr(sd * 13 - 11, -6, sd * 13 + 11, 2, 4), OL); c.drawRRect(rr(sd * 13 - 11, -6, sd * 13 + 11, 2, 4), P_(INK))
    # arms behind the body edge
    arm(c, -31, -54, s["la"], -1); arm(c, 31, -54, s["ra"], 1)
    # body
    bp = rr(-32, -62, 32, -14, 12)
    c.drawRRect(bp, OL); c.drawRRect(bp, lin(-32, -62, 32, -14, [TQ, TQ_D]))
    c.drawCircle(0, -38, 9, P_((1, .96, .9)))
    # neck (a dark stub: when the head pops you see it bare)
    c.drawRRect(rr(-9, -68, 9, -60, 3), OL); c.drawRRect(rr(-9, -68, 9, -60, 3), P_((.35, .38, .45)))
    if s["pop"] > .05:
        c.drawRRect(rr(-6, -70, 6, -66, 2), P_((1, .85, .3), min(1, 2 * s["pop"])))  # tiny glowing socket
    head(c, s)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(PANEL))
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
        order = sorted(G, key=lambda g: g["odd"])            # popped head flies over its neighbours
        for g in order:
            s = pose(g, t)
            c.save(); c.translate(s["x"], s["y"]); c.rotate(s["rot"]); c.scale(KS * s["sx"], KS * s["sy"])
            robot(c, s); c.restore()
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
def boing(f0):                                           # soft springy thunk
    n = int(.22 * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .35 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22) * np.minimum(1, t * 600) * .4
def tick(f0):                                            # soft metallic tick, pitched by row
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
            f = f0 * (.92 if e["k"] == "pop" else 1)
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
    print("T0", round(float(T0), 3), "active", _active(T0)); print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV],
          "video t", [round((e - T0) % LOOP, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_robots.mp4"))
