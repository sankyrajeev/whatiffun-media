"""SPOT IT v3 (13:00, 2026-12-22): WHICH LADYBUG / WALKS BACKWARDS?
63 identical red ladybugs, top-down, 7 columns A-G x 9 rows on a plain mint panel. Every ladybug crawls head first round
its own little oval track all the time (legs paddling), and 6-8 times per loop it dashes ahead, spins on the spot or
pops its wing cases and flutters.
ONE (ODD) twice per loop scuttles BACKWARDS (tail first, its head still facing the other way) for ~0.6 s.
Decoys: neighbours dash or spin at those moments.
Rule type: WRONG WAY.  Accent: MINT GREEN.  Family: ladybugs.
spot_bats.py (same folder) is the other opening-frame idea, WHICH BAT / ISN'T UPSIDE DOWN? (ranked 2nd).
Reproduce: python3 spot_ladybugs.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bugs"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = (7, 9)
X0, X1 = 150.0, 962.0
YTOP, YBOT = 532.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
EV0 = float(os.environ.get("EV0", "5.4"))
SEED = int(os.environ.get("SEED", "2212"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".78"))
OD = float(os.environ.get("OD", ".6"))
AMP = float(os.environ.get("AMP", "15"))                    # half the length of each bug's straight pacing track
TW = .15                                                   # turn width, in half-cycles
MOVES = ["dash", "spin", "fly"]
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
                   k=str(rng.choice(MOVES, p=[0, .5, .5] if kind == "odd" else [.40, .30, .30])), sg=1 if rng.random() < .5 else -1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else str(rng.choice(["dash", "dash", "spin"])), sg=1 if rng.random() < .5 else -1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "odd")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
def ss_(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
for g in G:
    if "ev" not in g: g["ev"] = build()
    g["sg"] = 1 if rng.random() < .5 else -1                # which way it turns round at each end
    g["tilt"] = float(rng.uniform(0, 180))                    # track orientation
    nd = sum(e["k"] in ("dash", "odd") for e in g["ev"])
    k = max(4, round((math.pi * LOOP * float(rng.uniform(.8, 1.2)) + math.pi * nd) / (2 * math.pi)))
    g["w"] = (2 * math.pi * k - math.pi * nd) / LOOP           # closed, so the loop is seamless
    g["ph"] = float(rng.uniform(0, 6.28)); g["amp"] = AMP * float(rng.uniform(.85, 1.3))
ODDG["amp"] = AMP * 1.3
ODDG["ph"] = math.pi * (5 - TW) - ODDG["w"] * EV0              # its reverse starts just before an end of its track

def contrib(e, t):                                              # 0 -> 1 progress of a dash, seamless over the loop point
    if t >= e["t"]: return ss_((t - e["t"]) / e["d"])
    if e["t"] + e["d"] > LOOP: return ss_((t + LOOP - e["t"]) / e["d"]) - 1
    return 0.0

def theta(g, t):                                               # pacing phase: x = AMP cos(theta); a dash = a quick half-cycle
    p = g["ph"] + g["w"] * t
    for e in g["ev"]:
        if e["k"] in ("dash", "odd"): p += math.pi * contrib(e, t)
    return p

def turns(y):                                                  # smooth staircase: +1 at each end of the track
    n = round(y); r = y - n
    return n - .5 + ss_((r + TW) / (2 * TW))

def pose(g, t):
    th = theta(g, t); y = th / math.pi
    heading = g["sg"] * 180 * turns(y)
    for e in g["ev"]:                                          # the odd one: heading frozen, so it runs back tail first
        if e["k"] == "odd":
            d = (t - e["t"]) % LOOP
            if d < e["d"]: heading = g["sg"] * 180 * turns(theta(g, e["t"]) / math.pi)
    a = math.radians(g["tilt"]); xx = g["amp"] * math.cos(th)
    x = g["cx"] + xx * math.cos(a); yy = g["cy"] + xx * math.sin(a)
    rot = g["tilt"] - 90 + heading - g["sg"] * 90              # head first along the track
    sp = abs(math.sin(th))
    s = dict(x=x, y=yy, rot=rot, wing=0., sc=1., gait=th * 4.0, run=1. + sp)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u); arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            if e["k"] == "spin": s["rot"] += e["sg"] * 360 * ss_(u)
            elif e["k"] == "fly": s["wing"] = arc; s["sc"] = 1 + .16 * arc; s["gait"] += 30 * u
            else: s["run"] = 1.5 + 2 * b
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
def path(*ops):
    p = skia.Path()
    for o in ops:
        n = len(o)
        if o == "z": p.close()
        elif n == 3: p.moveTo(o[1], o[2])
        elif n == 2: p.lineTo(*o)
        elif n == 4: p.quadTo(*o)
        else: p.cubicTo(*o)
    return p

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH LADYBUG"), os.environ.get("L2", "WALKS BACKWARDS?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.40, .92, .55)
INK = (.08, .05, .07)
RED, RED_D = (1, .35, .25), (.85, .08, .08)
PANEL = (.62, .90, .74)
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT)
SPOTS_L = ((-20, -14, 8), (-24, 16, 9), (-12, 32, 6))
ELY = path(("m", 0, -38), (-24, -40, -42, -22, -42, 4), (-42, 32, -22, 46, 0, 46), "z")      # left wing case

def bug(c, s):
    c.rotate(s["rot"]); c.scale(s["sc"], s["sc"])
    g = s["gait"]; amp = 9 * min(1.6, s["run"])
    for k in (-1, 0, 1):
        for sd in (-1, 1):
            a = amp * math.sin(g + k * 2.1 + (sd > 0) * math.pi)
            c.save(); c.translate(sd * 20, k * 18); c.rotate(sd * a)
            c.drawPath(path(("m", 0, 0), (sd * 16, k * 4 - 4), (sd * 30, k * 8 - 4 + 3 * k)), S_(INK, 1, 6))
            c.restore()
    for sd in (-1, 1):
        a = 6 * math.sin(g * .7 + sd)
        c.drawPath(path(("m", sd * 7, -54), (sd * (13 + a * .3), -66, sd * (16 + a * .6), -78)), S_(INK, 1, 4))
        c.drawCircle(sd * (16 + a * .6), -78, 3.5, P_(INK))
    c.drawCircle(0, -44, 19, P_(INK)); c.drawCircle(-8, -51, 6.5, P_((1, 1, 1))); c.drawCircle(8, -51, 6.5, P_((1, 1, 1))); c.drawCircle(-8, -53, 3, P_(INK)); c.drawCircle(8, -53, 3, P_(INK))
    w = s["wing"]
    c.drawOval(skia.Rect(-22, -30, 22, 36), P_((.16, .08, .08)))
    if w > .02:                                                     # flight wings flutter under the opened cases
        fl = .7 + .3 * math.sin(s["gait"] * 9)
        for sd in (-1, 1):
            c.save(); c.translate(sd * 6, -30); c.rotate(-sd * (10 + 16 * w * fl))
            mp = path(("m", 0, 0), (sd * 46, 12, sd * 30 * w + sd * 8, 96 * w + 10), (sd * 2, 60, 0, 0), "z")
            c.drawPath(mp, P_((.93, .97, 1), .75 * w)); c.drawPath(mp, S_((.45, .5, .62), .8 * w, 2.5)); c.restore()
    for sd in (-1, 1):
        c.save(); c.translate(0, -36); c.rotate(-sd * 24 * w); c.translate(0, 36); c.scale(sd * -1, 1) if sd > 0 else None
        c.drawPath(ELY, S_(INK, 1, 6)); c.drawPath(ELY, lin(-42, -40, 30, 46, [RED, RED_D]))
        c.save(); c.clipPath(ELY, doAntiAlias=True)
        for x, y, r in SPOTS_L: c.drawCircle(x, y, r, P_(INK))
        c.drawCircle(-1, -30, 9, P_(INK))
        c.restore()
        if sd < 0: c.drawOval(skia.Rect(-30, -30, -15, -20), P_((1, 1, 1), .45))
        c.restore()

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
    t = (f / FPS) % LOOP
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
        ps = [pose(g, t) for g in G]
        for k in sorted(range(len(G)), key=lambda k: ps[k]["sc"]):
            s = ps[k]
            c.save(); c.translate(s["x"], s["y"]); c.scale(KS, KS); c.translate(0, -4); bug(c, s); c.restore()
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
def scuttle(f0):                                         # tiny dry patter of feet
    n = int(.22 * SR); t = np.arange(n) / SR
    env = sum(np.exp(-((t - c) / .006) ** 2) * a for c, a in ((.01, 1), (.045, .7), (.08, .8), (.115, .5), (.15, .4)))
    return bp(_cr.standard_normal(n), f0 * 3, f0 * 9) * env * .5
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
            f = f0 * (.92 if e["k"] == "odd" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .42)); evs.append((e["t"] + .06, -round(f * .5, 2), g["cx"], .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key) if key > 0 else scuttle(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless garden breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_ladybugs.mp4"))
