"""SPOT IT v3 (15:00, 2026-12-09): WHICH CABLE CAR / LOOPS THE LOOP?
63 identical CABLE CARS (teal cabin with cream window band and warm-lit windows, brass grip + hanger on a cable strung
between two cream pylons, a snowy ridge behind) laid out in STAGGERED MOUNTAIN ROWS (7 columns A-G x 9 rows, odd one F4; odd rows
shifted right, even rows left; one ridge line per row).  Every cabin glides from pylon to pylon and back all the time
(6 trips per loop, +-25% timing jitter, random phase) and swings on its hanger as it starts and stops.  Decoys at the
odd one's moments: cabins that brake hard and swing up to ~80 deg (nearly over) - legal.  ONE (ODD) twice per loop
swings all the way OVER the cable (a full 360 loop in ~0.55 s) as it arrives.
Rule type: OVER THE TOP.  Accent colour: TEAL.
Sound: a soft wooden-metal clack when a grip arrives at a pylon (pentatonic by row, panned by x, density-normalised),
over a seamless wind bed; the odd one's looping arrival clack is 5% higher with a tiny click.
Reproduce: python3 spot_cablecars.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cablecars"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 144.0, 958.0
YTOP, YBOT = 462.0, 1522.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
STAG = float(os.environ.get("STAG", "11"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "4")))
NDEC = int(os.environ.get("NDEC", "5"))
E1 = float(os.environ.get("E1", "4.1"))
LT = float(os.environ.get("LT", "0.55"))       # loop duration (s)
KB = float(os.environ.get("KB", "0.18"))        # normal swing drive
KD = float(os.environ.get("KD", "0.25"))        # decoy swing drive
rng = np.random.default_rng(int(os.environ.get("SEED", "1509")))

G = []
for r in range(NR):
    sh = STAG if r % 2 == 0 else -STAG
    for i in range(NC):
        cx = X0 + (i + .5) * CWD + sh
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, cx=cx, cy=YTOP + r * RH))
ODDG = [g for g in G if g["odd"]][0]

# local geometry: cable at y=CY (cell top = 0), pylons at +-PX, cabin travel +-TRV
CY = 58.0
PX = CWD / 2
TRV = 25.0
HL = 18.0            # hanger length (grip -> roof)
CW, CH = 46.0, 36.0  # cabin

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

def schedule(n):
    """n trips (even): durations of travel and dwell, jittered, summing to LOOP"""
    tr = rng.uniform(.75, 1.25, n) * 1.15
    dw = rng.uniform(.75, 1.25, n) * .65
    s = LOOP / (tr.sum() + dw.sum())
    return tr * s, dw * s

def track(tr, dw):
    """position in [-1,1] over one loop starting at t=0 at -1 (dwell first)"""
    x = np.zeros_like(TT); arr = []
    t = 0.0; side = -1
    for a, d in zip(tr, dw):
        m = (TT >= t) & (TT < t + d); x[m] = side
        t += d
        m = (TT >= t) & (TT < t + a)
        x[m] = side * (1 - 2 * sm((TT[m] - t) / a))
        t += a; side = -side
        arr.append(t)
    x[TT >= t] = side
    return x, np.array(arr)

def simulate(x, K):
    a = np.gradient(np.gradient(x * TRV, DT), DT)
    a = a / 120.0
    w0 = 2 * math.pi / 1.05
    phi = 0.0; om = 0.0; out = np.zeros_like(TT)
    for rep in range(4):
        for k in range(len(TT)):
            acc = -w0 * w0 * math.sin(phi) - 2.2 * om - K * a[k] * math.cos(phi) * 60
            om += acc * DT; phi += om * DT
            out[k] = phi
    return out

def build(g):
    n = 6
    tr, dw = schedule(n)
    x, arr = track(tr, dw)
    kind = g.get("dec", "")
    if g["odd"]:
        sh = E1 - .08 - arr[0]
    elif kind:
        sh = g["te"] - arr[int(rng.integers(0, n))]
    else:
        sh = rng.uniform(0, LOOP)
    k = int(round(sh / DT))
    x = np.roll(x, k)
    arr = np.mod(arr + k * DT, LOOP)
    K = KD if kind else KB * rng.uniform(.8, 1.2)
    phi = simulate(x, K)
    g["x"] = x; g["arr"] = arr
    if g["odd"]:
        ev = [E1]
        # second loop: the arrival nearest 9.9 s
        a2 = arr[np.argmin(np.abs(arr - 9.9))]
        ev.append(a2 + .08)
        for e in ev:
            s0 = e - LT / 2
            phi = phi + np.where((TT >= s0) & (TT < s0 + LT), 2 * math.pi * sm((TT - s0) / LT), 0.0)
        g["ev"] = ev
    g["phi"] = phi

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and not (abs(g["r"] - ODDG["r"]) == 1 and abs(g["i"] - ODDG["i"]) <= 1)]
rng.shuffle(cand)
EVS = [E1, 10.0]
kk = 0
for e in EVS:
    for _ in range(NDEC):
        g = cand[kk]; kk += 1
        g["dec"] = "swing"; g["te"] = e + rng.uniform(-.15, .15)
build(ODDG)
for g in G:
    if not g["odd"]: build(g)
DEC = [g["lab"] for g in G if g.get("dec")]

def val(arr, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    return arr[k0] * (1 - w) + arr[k1] * w

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CABLE CAR"), os.environ.get("L2", "LOOPS THE LOOP?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.90, .85, .74), (.50, .45, .38)
TEA_HI, TEA, TEA_LO = (.45, .95, .88), (.10, .70, .66), (.03, .30, .30)
ACC = (.30, .88, .82)
BRASS_HI, BRASS, BRASS_LO = (1.0, .88, .55), (.80, .60, .28), (.40, .27, .10)
SLATE_HI, SLATE = (.25, .27, .31), (.13, .13, .15)
LAMP = (1.0, .80, .45)

def draw_pylon(c, x):
    top = CY - 8; bot = RH - 2
    p = skia.Path(); p.moveTo(x - 3, top); p.lineTo(x + 3, top); p.lineTo(x + 7, bot); p.lineTo(x - 7, bot); p.close()
    c.drawPath(p, lin(x - 7, 0, x + 7, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .7, 1]))
    for y in np.linspace(top + 10, bot - 6, 4):
        c.drawLine(x - 5, y, x + 5, y + 9, S_((.25, .22, .2), .6, 1.2))
    c.drawRRect(rr(x - 9, top - 3, x + 9, top + 3, 2), lin(0, top - 3, 0, top + 3, [CRM_HI, CRM_LO]))
    c.drawCircle(x, CY - 1, 3.5, lin(x - 3, 0, x + 3, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))

def cable_y(x): return CY + 6 * (1 - (x / PX) ** 2)

def draw_cabin(c, x, phi):
    gy = cable_y(x)
    c.save(); c.translate(x, gy)
    # grip wheel on the cable
    c.drawCircle(0, -1, 5, lin(-4, 0, 4, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))
    c.rotate(math.degrees(phi))
    c.drawLine(0, 0, 0, HL, S_(BRASS, 1, 3.2))
    c.drawLine(-7, HL, 7, HL, S_(BRASS_HI, 1, 2.6))
    y0 = HL
    # roof
    c.drawRRect(rr(-CW / 2 - 2, y0, CW / 2 + 2, y0 + 6, 3), lin(0, y0, 0, y0 + 6, [CRM_HI, CRM_LO]))
    # body
    c.drawRRect(rr(-CW / 2, y0 + 4, CW / 2, y0 + CH, 6), lin(-CW / 2, 0, CW / 2, 0, [TEA_LO, TEA_HI, TEA, TEA_LO], [0, .3, .65, 1]))
    # window band
    c.drawRRect(rr(-CW / 2 + 3, y0 + 10, CW / 2 - 3, y0 + 23, 3), P_(CRM, 1))
    for wx in (-18, -6, 6):
        c.drawRRect(rr(wx, y0 + 12, wx + 10.5, y0 + 21, 1.8), lin(0, y0 + 12, 0, y0 + 21, [LAMP, (.75, .45, .18)]))
    c.drawLine(-CW / 2 + 5, y0 + 30, CW / 2 - 5, y0 + 30, S_(CRM_HI, .55, 1.5))
    c.restore()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        rr_ = np.random.default_rng(5)
        for r in range(NR):
            y0 = YTOP + r * RH
            # a ridge line behind each row
            xs = np.linspace(100, 980, 46)
            base = y0 + RH - 2
            hh = 40 + 16 * np.sin(xs / 61 + r * 1.7) + 10 * np.sin(xs / 23 + r) + rr_.uniform(-3, 3, len(xs))
            p = skia.Path(); p.moveTo(100, base)
            for x, h in zip(xs, hh): p.lineTo(x, base - h)
            p.lineTo(980, base); p.close()
            c.drawPath(p, lin(0, base - 50, 0, base, [SLATE_HI, SLATE], alphas=[1, .0]))
            q = skia.Path(); first = True
            for x, h in zip(xs, hh):
                if first: q.moveTo(x, base - h); first = False
                else: q.lineTo(x, base - h)
            c.drawPath(q, S_(CRM_HI, .35, 2.0))
        for r in range(NR):
            row = [g for g in G if g["r"] == r]
            for g in row:
                c.save(); c.translate(g["cx"], g["cy"])
                p = skia.Path(); p.moveTo(-PX, CY)
                for x in np.linspace(-PX, PX, 24): p.lineTo(x, cable_y(x))
                c.drawPath(p, S_((.72, .70, .66), .95, 2.0))
                c.restore()
            for g in row:
                c.save(); c.translate(g["cx"], g["cy"]); draw_pylon(c, -PX); c.restore()
            g = row[-1]; c.save(); c.translate(g["cx"], g["cy"]); draw_pylon(c, PX); c.restore()
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 456, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 18 + (STAG if r % 2 == 0 else -STAG) * 0, YTOP + r * RH + CY + 34, F_AX, ACC, .95,
                 align="right")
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
        text(c, L1, W / 2, 232, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 322, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 356, W / 2 + tw / 2 + 30, 414, 29), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 399, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            c.save(); c.translate(g["cx"], g["cy"])
            draw_cabin(c, val(g["x"], t) * TRV, val(g["phi"], t))
            c.restore()
        yb = 1580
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
def clack(f0, odd=False):
    f = f0 * (1.05 if odd else 1.0)
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 34) \
        + .3 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 14)
    s += bp(_cr.standard_normal(n), 800, 3500) * np.exp(-t * 120) * .3
    if odd:
        s += bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 180) * .16
    return s * np.minimum(1, t * 600)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (8 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        for a in g["arr"]:
            od = bool(g["odd"] and min(abs(a - e) for e in g["ev"]) < .4)
            evs.append((a % LOOP, f0, od, g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, od, x) in evs:
        key = (round(p, 2), od)
        if key not in SND: SND[key] = clack(p, od)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        m.add(SND[key], t0, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless mountain wind bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + ((fr - 500) / 250) ** 2)
        sea = np.fft.irfft(X, n)
        swell = 1 + .35 * np.sin(2 * np.pi * 2 * np.arange(n) / n + seed)
        ch += sea / np.abs(sea).max() * .025 * swell
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "cable cars; odd", ODD, "ev", [round(e, 2) for e in ODDG["ev"]], "decoys", DEC)
    def mx(g):
        ph = np.degrees(g["phi"]); return round(float(np.abs(((ph + 180) % 360) - 180).max()), 1)
    print("normal swing max: median", np.median([mx(g) for g in G if not g.get("dec") and not g["odd"]]),
          "max", max(mx(g) for g in G if not g.get("dec") and not g["odd"]))
    print("decoys:", [mx(g) for g in G if g.get("dec")])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_cablecars.mp4"))
