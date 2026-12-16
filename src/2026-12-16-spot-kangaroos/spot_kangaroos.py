"""SPOT IT v3 (15:00, 2026-12-16): WHICH KANGAROO / HOPS BACKWARDS?
60 identical cartoon kangaroos, 6 columns A-F x 10 rows. Each row is one long outback horizon strip at dusk
(teal sky, amber horizon, red earth, a mesa far away), split into cells by thin fence posts.
Every kangaroo bounds back and forth across its cell: big forward hops between three spots, a quick turn-around
(the body flips through side-on) at the ends or in the middle, the odd hop on the spot, a short pause.
+-25% speed jitter, random phase, so turns and hops are everywhere all the time (natural decoys).
Legal DECOYS at the odd one's moments: TURN+HOP (turns round and immediately hops back the other way) and
HOP IN PLACE.
ONE (ODD) twice per loop does a single hop BACKWARDS: still facing forward, it hops tail first (~0.5 s).
(Real kangaroos can't hop backwards.)
Rule type: WRONG WAY.  Accent: TEAL.  Family: kangaroos (new, a CHARACTER).
Arrangement: OUTBACK HORIZON STRIPS (one panorama per row, fence posts between columns).
Sound: a soft padded thud on every landing (pentatonic by row, panned by x); the odd one's backwards landing is
a touch higher.
Reproduce: python3 spot_kangaroos.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/kg"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "8")))
EV0 = float(os.environ.get("EV0", "4.6"))
SEED = int(os.environ.get("SEED", "1615"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", "1.0"))        # kangaroo scale
rng = np.random.default_rng(SEED)

GY = 37.0                     # ground line (cell-local, from the row centre)
SP = [-34.0, 0.0, 34.0]       # the three spots a kangaroo hops between
HOPH = 17.0
DUR = dict(H=.50, B=.50, I=.46, T=.30, P=.30)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
def walk(n, force=None):
    """random closed walk on (spot, facing). force = {index: kind}. -> list of (kind, s0, s1, d0, d1)"""
    force = force or {}
    for _ in range(4000):
        s = int(rng.integers(0, 3)); d = int(rng.choice([-1, 1]))
        st = (s, d); acts = []; ok = True
        for j in range(n):
            k = force.get(j)
            if k is None:
                can = 0 <= s + d <= 2
                if not can: k = "T"
                else:
                    k = str(rng.choice(["H", "T", "I", "P"], p=[.64, .2, .06, .10]))
            if k == "TH":
                if not (0 <= s - d <= 2): ok = False; break
                acts.append(("T", s, s, d, -d)); d = -d
                acts.append(("H", s, s + d, d, d)); s = s + d; continue
            if k == "H":
                if not (0 <= s + d <= 2): ok = False; break
                acts.append(("H", s, s + d, d, d)); s += d
            elif k == "B":
                if not (0 <= s - d <= 2): ok = False; break
                acts.append(("B", s, s - d, d, d)); s -= d
            elif k == "T":
                acts.append(("T", s, s, d, -d)); d = -d
            else:
                acts.append((k, s, s, d, d))
        if ok and (s, d) == st:
            tot = sum(DUR[a[0]] for a in acts)
            sc = LOOP / tot
            if .78 <= sc <= 1.25:
                segs = []; t = 0.0
                for a in acts:
                    du = DUR[a[0]] * sc
                    segs.append(dict(kind=a[0], s0=a[1], s1=a[2], d0=a[3], d1=a[4], t0=t, t1=t + du)); t += du
                segs[-1]["t1"] = LOOP
                return segs
    raise RuntimeError("walk")

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]

def mid(segs, kind, after=None):
    out = []
    for j, s in enumerate(segs):
        if s["kind"] != kind: continue
        if after and segs[(j + 1) % len(segs)]["kind"] != after: continue
        out.append(s["t1"] if after else (s["t0"] + s["t1"]) / 2)
    return out

# odd: two backwards hops, 5-7 s apart
for _ in range(5000):
    n = int(rng.integers(24, 29)); a = int(rng.integers(2, n - 2)); b = a + int(rng.integers(8, 13))
    if b >= n: continue
    try: segs = walk(n, {a: "B", b: "B"})
    except RuntimeError: continue
    ms = mid(segs, "B")
    gap = (ms[1] - ms[0]) % LOOP
    if 5.0 <= gap <= 7.0 and all(s["t1"] - s["t0"] <= .58 for s in segs if s["kind"] == "B"): break
ODDG["segs"] = roll(segs, EV0 - mid(segs, "B")[0])
EV = sorted([m % LOOP for m in mid(ODDG["segs"], "B")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
DEC = []
for k in range(NDEC):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    kind = "TH" if k % 3 != 2 else "I"
    for _ in range(200):
        n = int(rng.integers(24, 29))
        try: segs = walk(n, {int(rng.integers(1, n - 2)): kind}); break
        except RuntimeError: continue
    m = mid(segs, "T", after="H")[0] if kind == "TH" else mid(segs, "I")[0]
    g["segs"] = roll(segs, e - m)
    DEC.append(("%s%d" % g["lab"], kind, round(e % LOOP, 2)))
for g in G:
    if "segs" in g: continue
    g["segs"] = roll(walk(int(rng.integers(24, 29))), rng.uniform(0, LOOP))
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["lands"] = [(s["t1"] % LOOP, s["kind"]) for s in g["segs"] if s["kind"] in ("H", "B", "I")]

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        k = (k - 1) % len(g["segs"]); s = g["segs"][k]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d))

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def roo_state(g, t):
    """-> x, lift, facing-scale (-1..1), pose u (0 = crouch/stand, 1 = stretched mid-air)"""
    s, u = seg_at(g, t); k = s["kind"]
    xa, xb = SP[s["s0"]], SP[s["s1"]]
    if k in ("H", "B"):
        v = min(1, max(0, (u - .12) / .80))           # a short crouch, flight, a short landing
        x = xa + (xb - xa) * sm(v)
        lift = HOPH * math.sin(math.pi * v)
        sq = -.18 * math.sin(math.pi * min(1, u / .12)) if u < .12 else (-.15 * math.sin(math.pi * (u - .92) / .08) if u > .92 else 0)
        return x, lift, s["d0"], math.sin(math.pi * v), sq
    if k == "I":
        v = min(1, max(0, (u - .12) / .80))
        lift = HOPH * .85 * math.sin(math.pi * v)
        return xa, lift, s["d0"], .8 * math.sin(math.pi * v), 0
    if k == "T":
        fs = s["d0"] * math.cos(math.pi * sm(u))       # flips through side-on
        if abs(fs) < .12: fs = .12 * (1 if fs >= 0 else -1)
        return xa, 7 * math.sin(math.pi * u), fs, .3 * math.sin(math.pi * u), 0
    return xa, 1.2 * abs(math.sin(u * math.pi * 2)), s["d0"], 0, 0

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
L1, L2 = os.environ.get("L1", "WHICH KANGAROO"), os.environ.get("L2", "HOPS BACKWARDS?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.22, .84, .78)                          # teal
SKY_T, SKY_M, SKY_B = (.07, .17, .22), (.20, .30, .34), (.86, .52, .26)
EARTH_T, EARTH_B = (.62, .27, .14), (.36, .14, .08)
FUR, FUR_D, FUR_L = (.80, .50, .30), (.55, .31, .17), (.96, .84, .66)
INK = (.06, .05, .05)

def strip(r):
    y0 = YTOP + r * RH + 4; y1 = YTOP + (r + 1) * RH - 4
    return skia.Rect(X0 + 2, y0, X1 - 2, y1)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    srng = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for r in range(NR):
            R_ = strip(r); cy = YTOP + (r + .5) * RH
            hz = cy + GY - 10
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 12, 12), skia.ClipOp.kIntersect, True)
            c.drawRect(R_, lin(0, R_.top(), 0, hz, [SKY_T, SKY_M, SKY_B], [0, .55, 1]))
            for _ in range(10):
                c.drawCircle(srng.uniform(X0, X1), srng.uniform(R_.top() + 4, R_.top() + 34), srng.uniform(.6, 1.3),
                             P_((1, 1, 1), srng.uniform(.25, .6)))
            # low sun glow + a mesa far away
            sx = srng.uniform(X0 + 100, X1 - 100)
            c.drawCircle(sx, hz, 26, P_((1, .74, .38), .55))
            c.drawCircle(sx, hz, 44, P_((1, .70, .35), .12))
            mx = srng.uniform(X0 + 60, X1 - 200)
            p = skia.Path(); p.moveTo(mx, hz); p.lineTo(mx + 18, hz - 14); p.lineTo(mx + 120, hz - 14)
            p.lineTo(mx + 140, hz); p.close(); c.drawPath(p, P_((.30, .14, .12), .75))
            # red earth
            c.drawRect(skia.Rect(X0, hz, X1, R_.bottom()), lin(0, hz, 0, R_.bottom(), [EARTH_T, EARTH_B]))
            c.drawLine(X0, hz, X1, hz, S_((.95, .62, .36), .55, 1.4))
            for _ in range(22):
                tx = srng.uniform(X0 + 8, X1 - 8); ty = srng.uniform(hz + 4, R_.bottom() - 3)
                for a in (-30, 0, 30):
                    aa = math.radians(a)
                    c.drawLine(tx, ty, tx + 5 * math.sin(aa), ty - 6 * math.cos(aa), S_((.62, .62, .30), .55, 1.3))
            # fence posts between columns
            for i in range(1, NC):
                px = X0 + i * CWD
                c.drawLine(px, hz - 20, px, R_.bottom(), S_((.20, .11, .07), .95, 5))
                c.drawLine(px, hz - 20, px, R_.bottom(), S_((.62, .44, .28), .9, 2.6))
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 12, 12), S_((.9, .85, .7), .22, 1.6))
    return base.makeImageSnapshot()

def draw_roo(c, pose, sq, t):
    """origin = ground under the feet; faces +x. pose 0 = sitting upright, 1 = stretched in flight."""
    c.save(); c.scale(KS * (1 - sq * .4), KS * (1 + sq))
    lean = 10 + 38 * pose                     # body leans forward in flight
    # tail (stretches straight back in flight)
    ta = math.radians(8 + 14 * pose)
    tp = skia.Path(); tp.moveTo(-6, -14)
    tp.cubicTo(-18, -12, -30, -6 - 4 * pose, -40 * math.cos(ta) - 2, -2 - 18 * math.sin(ta) * pose)
    c.drawPath(tp, S_(INK, .95, 9.5)); c.drawPath(tp, S_(FUR_D, 1, 7))
    # big hind foot
    fa = -35 * pose
    c.save(); c.translate(-2, -4); c.rotate(fa)
    c.drawRRect(rr(-12, -3.5, 14, 3.5, 3.5), S_(INK, .95, 2.4)); c.drawRRect(rr(-12, -3.5, 14, 3.5, 3.5), P_(FUR_D))
    c.restore()
    # haunch
    c.drawOval(skia.Rect(-18, -30, 6, -6), S_(INK, .95, 2.6))
    c.drawOval(skia.Rect(-18, -30, 6, -6), lin(0, -30, 0, -6, [FUR, FUR_D]))
    # body + chest, leaning
    c.save(); c.translate(-4, -20); c.rotate(lean)
    body = skia.Rect(-10, -30, 10, 4)
    c.drawOval(body, S_(INK, .95, 2.6)); c.drawOval(body, lin(-10, 0, 10, 0, [FUR_D, FUR]))
    c.drawOval(skia.Rect(1, -24, 9, 0), P_(FUR_L, .9))
    # arm
    c.drawLine(6, -20, 12, -12, S_(INK, .95, 5.5)); c.drawLine(6, -20, 12, -12, S_(FUR, 1, 3.4))
    # head on top of the body
    c.save(); c.translate(1, -32); c.rotate(-lean * .75)
    for ex, ea in ((-4, -18), (1, -6)):
        c.save(); c.translate(ex, -6); c.rotate(ea)
        c.drawOval(skia.Rect(-3.5, -15, 3.5, 0), S_(INK, .95, 2.2)); c.drawOval(skia.Rect(-3.5, -15, 3.5, 0), P_(FUR))
        c.drawOval(skia.Rect(-1.6, -12, 1.6, -2), P_(FUR_L, .8))
        c.restore()
    hp = skia.Path(); hp.moveTo(-7, -2); hp.cubicTo(-8, -10, 4, -11, 8, -5); hp.lineTo(16, -1)
    hp.cubicTo(18, 1, 17, 4, 14, 4); hp.cubicTo(6, 6, -6, 6, -7, -2); hp.close()
    c.drawPath(hp, S_(INK, .95, 2.4)); c.drawPath(hp, P_(FUR))
    c.drawCircle(15.5, 0.5, 2.0, P_(INK))
    c.drawCircle(3, -4, 1.9, P_(INK)); c.drawCircle(3.6, -4.6, .65, P_((1, 1, 1)))
    c.restore()
    c.restore()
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
        for r in range(NR):
            R_ = strip(r)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 12, 12), skia.ClipOp.kIntersect, True)
            for g in G[r * NC:(r + 1) * NC]:
                x, lift, fs, pose, sq = roo_state(g, t)
                c.save(); c.translate(g["cx"], g["cy"])
                c.clipRect(skia.Rect(-CWD / 2 + 3, -RH, CWD / 2 - 3, RH), skia.ClipOp.kIntersect, True)
                c.drawOval(skia.Rect(x - 20, GY - 3, x + 20, GY + 3), P_(INK, .35 * (1 - min(.7, lift / 30))))
                c.translate(x, GY - lift); c.scale(fs, 1)
                draw_roo(c, pose, sq, t)
                c.restore()
            c.restore()
        yb = 1564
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
def thump(f0):
    n = int(.28 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 26) + .3 * np.sin(2 * np.pi * 2.0 * f0 * t) * np.exp(-t * 38)
    s += bp(_cr.standard_normal(n), 300, 1800) * np.exp(-t * 70) * .5
    return s * np.minimum(1, t * 700) * .7
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for te, k in g["lands"]:
            mul = 1.06 if k == "B" else 1.0
            evs.append((te - .01, round(f0 * mul, 2), g["cx"], .6 if k != "I" else .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = thump(key)
        m.add(SND[key], t0, gain * .45 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft outback evening air
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 900) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "kangaroos; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_kangaroos.mp4"))
