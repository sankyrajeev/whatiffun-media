"""SPOT IT v3 (13:00, 2026-12-07): WHICH LIGHTHOUSE / SPINS BACKWARDS?
72 identical LIGHTHOUSES (cream towers with two green bands, green gallery + dome, glowing lantern) on little rock
islands in a night sea, laid out in CURVED HARBOUR ROWS (8 columns A-H x 9 rows; every row bows like a bay).
Every lamp turns all the time: its beam sweeps across the front LEFT -> RIGHT (long beam on the left, a glint as it
faces you, long beam on the right), then turns away behind the tower (7-10 turns per loop, +-25% speed wobble,
random phase).  Decoys: at the odd one's moments 6 lighthouses nearby STALL mid-sweep or WHIP fast through the front
(legal - still left -> right).  ONE (ODD, F7) twice per loop sweeps a single front pass RIGHT -> LEFT (~0.5 s).
Rule type: WRONG WAY (spins backwards).  Accent colour: GREEN.
Sound: a soft glass 'ting' as each beam faces you (pentatonic by row, panned by x, density-normalised) over a quiet
sea bed; the odd one's reversed ting is 5% higher with a tiny click.  12 s seamless loop.
Reproduce: python3 spot_lighthouses.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lighthouses"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 9
X0, X1 = 150.0, 958.0
YTOP, YBOT = 560.0, 1490.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
BOW = float(os.environ.get("BOW", "26"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
NSTALL = int(os.environ.get("NSTALL", "3"))
NWHIP = int(os.environ.get("NWHIP", "3"))
EV = [float(x) for x in os.environ.get("EV", "4.6,10.6").split(",")]
BL = float(os.environ.get("BL", "62"))
SC = float(os.environ.get("SC", "1.3"))
WX = float(os.environ.get("WX", "1.18"))   # extra width for the tower        # beam reach (px)
rng = np.random.default_rng(int(os.environ.get("SEED", "1207")))
XC = (X0 + X1) / 2

def bowy(x): return -BOW * ((x - XC) / ((X1 - X0) / 2)) ** 2

G = []
for r in range(NR):
    for i in range(NC):
        cx = X0 + (i + .5) * CWD
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=cx, cy=YTOP + (r + .5) * RH + bowy(cx) + 4))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def bump(u, T):
    u = np.mod(u + T / 2, LOOP)
    return np.where(u < T, np.sin(np.pi * np.clip(u / T, 0, 1)) ** 2, 0.0)

def build(g):
    if g["odd"]:
        n, m, a = 10, 2, .18
        ph = math.pi / 2 - 2 * math.pi * m * EV[0] / LOOP          # fastest at the events
    else:
        n = int(rng.choice([7, 8, 8, 9, 9, 10])); m = int(rng.choice([1, 2, 3])); a = rng.uniform(.10, .25)
        ph = rng.uniform(0, 2 * math.pi)
    w = 2 * math.pi * n / LOOP
    v = w * (1 + a * np.sin(2 * math.pi * m * TT / LOOP + ph))
    kind = g.get("dec", "")
    if kind in ("stall", "whip"):
        te = g["te"]
        if kind == "stall":
            v = v * (1 - .93 * bump(TT - (te - .14), .42))
        else:
            v = v * (1 + 1.3 * bump(TT - te, .40))
        v = v * (2 * math.pi * n / (v.sum() * DT))
    th = np.cumsum(v) * DT
    if g["odd"]:
        th -= np.interp(EV[0], TT, th)
    elif kind:
        th -= np.interp(g["te"] + g["toff"], TT, th)
    else:
        th += rng.uniform(0, 2 * math.pi)
    g["th"] = th
    g["n"] = n

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
k = 0
for e in EV:
    for kind, cnt in (("stall", NSTALL), ("whip", NWHIP)):
        for _ in range(cnt):
            g = cand[k]; k += 1
            g["dec"] = kind; g["te"] = e + rng.uniform(-.12, .12)
            g["toff"] = .12 if kind == "stall" else rng.uniform(-.05, .05)
DEC = [(g["lab"], g["dec"]) for g in G if g.get("dec")]
for g in G: build(g)
ODD_K = [round(np.interp(e, TT, ODDG["th"]) / (2 * math.pi)) for e in EV]

def theta(g, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    th1 = g["th"][k1] + (2 * math.pi * g["n"] if k1 < k0 else 0)
    return g["th"][k0] * (1 - w) + th1 * w

def state(g, t):
    th = theta(g, t)
    c, s = math.cos(th), math.sin(th)
    mir = 1.0
    if g["odd"] and c > 0 and round(th / (2 * math.pi)) in ODD_K:
        mir = -1.0
    return c, s * mir, mir < 0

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
L1, L2 = os.environ.get("L1", "WHICH LIGHTHOUSE"), os.environ.get("L2", "SPINS BACKWARDS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.90, .85, .74), (.48, .43, .36)
GRN_HI, GRN, GRN_LO = (.45, .92, .62), (.16, .66, .40), (.05, .26, .15)
ACC = (.40, .90, .58)
LAMP = (1.0, .93, .66)
ROCK_HI, ROCK, ROCK_LO = (.34, .30, .27), (.20, .18, .16), (.09, .08, .07)

def tower_path():
    p = skia.Path()
    p.moveTo(-12.5, 30); p.lineTo(-8.5, -15); p.lineTo(8.5, -15); p.lineTo(12.5, 30); p.close()
    return p
TOWER = tower_path()
def band(y0, y1):
    def hwid(y): return 8.5 + (12.5 - 8.5) * (y + 15) / 45
    p = skia.Path(); p.moveTo(-hwid(y0), y0); p.lineTo(hwid(y0), y0); p.lineTo(hwid(y1), y1); p.lineTo(-hwid(y1), y1)
    p.close(); return p
BANDS = [band(-6, 3), band(13, 22)]
DOME = skia.Path(); DOME.moveTo(-10, -31); DOME.cubicTo(-9, -40, 9, -40, 10, -31); DOME.close()

def draw_tower(c, glow):
    # island
    c.drawOval(skia.Rect(-33, 27, 33, 42), lin(0, 25, 0, 43, [ROCK_HI, ROCK, ROCK_LO]))
    c.drawOval(skia.Rect(-33, 27, 33, 42), S_(CRM, .22, 1.2))
    for (x, y, rx) in ((-22, 30, 9), (19, 31, 8)):
        c.drawOval(skia.Rect(x - rx, y - 5, x + rx, y + 4), P_(ROCK_HI, .9))
    # tower
    c.save(); c.scale(WX, 1)
    c.drawPath(TOWER, lin(-12.5, 0, 12.5, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .7, 1]))
    for b in BANDS:
        c.drawPath(b, lin(-12.5, 0, 12.5, 0, [GRN_LO, GRN_HI, GRN, GRN_LO], [0, .35, .7, 1]))
    c.drawRRect(rr(-3.2, 21, 3.2, 30, 2.5), P_((.10, .08, .07), 1))
    c.drawRect(skia.Rect(-2, 6.5, 2, 10.5), P_(LAMP, .35 + .4 * glow))
    # gallery
    c.drawRRect(rr(-13, -19, 13, -15, 1.2), lin(-13, 0, 13, 0, [GRN_LO, GRN_HI, GRN_LO]))
    for x in range(-12, 13, 4): c.drawLine(x, -19, x, -22, S_(GRN_LO, .9, 1))
    c.drawLine(-12.5, -22, 12.5, -22, S_(GRN, 1, 1.3))
    # lantern
    c.drawRect(skia.Rect(-7.5, -31, 7.5, -19), P_((.15, .13, .10), 1))
    c.drawRect(skia.Rect(-6, -30, 6, -20), P_(LAMP, .45 + .55 * glow))
    for x in (-2.5, 2.5): c.drawLine(x, -30, x, -20, S_((.15, .13, .10), .8, 1))
    c.drawPath(DOME, lin(-10, 0, 10, 0, [GRN_LO, GRN_HI, GRN, GRN_LO], [0, .35, .7, 1]))
    c.drawLine(0, -38, 0, -44, S_(GRN_HI, 1, 1.6))
    c.restore()

OY = -25.0
BEAM_PAINT_MODE = skia.BlendMode.kScreen
def draw_beam(c, cc, s):
    if cc <= 0: return
    vis = min(1.0, cc * 3.2)
    tx, ty = BL * s, OY + 7 + 13 * cc
    L = math.hypot(tx, ty - OY)
    hw_ = 6 + 12 * cc
    if L > 6:
        nx, ny = -(ty - OY) / L, tx / L
        p = skia.Path()
        p.moveTo(nx * 2.5, OY + ny * 2.5); p.lineTo(tx + nx * hw_, ty + ny * hw_)
        p.quadTo(tx + (tx / L) * hw_ * .8, ty + ((ty - OY) / L) * hw_ * .8, tx - nx * hw_, ty - ny * hw_)
        p.lineTo(-nx * 2.5, OY - ny * 2.5); p.close()
        pt = lin(0, OY, tx, ty, [LAMP, LAMP, LAMP], [0, .55, 1], [1.0 * vis, .75 * vis, .05 * vis])
        pt.setBlendMode(BEAM_PAINT_MODE)
        c.drawPath(p, pt)
    gl = cc ** 10
    if gl > .02:
        R = 8 + 26 * gl
        pt = rad(0, OY, R, [(1, 1, .95), LAMP, LAMP], [.95 * gl, .55 * gl, 0], [0, .35, 1])
        pt.setBlendMode(BEAM_PAINT_MODE)
        c.drawCircle(0, OY, R, pt)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # faint sea bands following each bowed row
        for r in range(NR):
            p = skia.Path()
            for j, x in enumerate(np.linspace(110, 970, 44)):
                y = YTOP + (r + .5) * RH + bowy(x) + 8 + 34
                (p.moveTo if j == 0 else p.lineTo)(x, y)
            c.drawPath(p, S_((.30, .55, .62), .10, 14))
            c.drawPath(p, S_((.55, .75, .80), .08, 1.2))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 500, F_AX, ACC, .95)
        for r in range(NR):
            yy = YTOP + (r + .5) * RH + bowy(X0 + CWD / 2) + 8 + 12
            text(c, str(r + 1), X0 - 16, yy, F_AX, ACC, .95, align="right")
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
        st = [state(g, t) for g in G]
        # small moving wavelets around each island
        for g in G:
            ph = (t / LOOP * 4 + g["i"] * .37 + g["r"] * .21) % 1
            c.save(); c.translate(g["cx"], g["cy"])
            rx = 36 + 14 * ph
            c.drawOval(skia.Rect(-rx, 34 - 9 - 5 * ph, rx, 34 + 9 + 5 * ph), S_((.55, .78, .85), .22 * (1 - ph), 1.1))
            c.restore()
        for g, (cc, s, _) in zip(G, st):
            c.save(); c.translate(g["cx"], g["cy"]); c.scale(SC, SC)
            draw_tower(c, max(0, cc) ** 3)
            c.restore()
        for g, (cc, s, _) in zip(G, st):
            c.save(); c.translate(g["cx"], g["cy"]); c.scale(SC, SC)
            draw_beam(c, cc, s)
            c.restore()
        yb = 1574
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
def ting(f0, odd=False):
    f = f0 * (1.05 if odd else 1.0)
    n = int(.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16) \
        + .12 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 30)
    if odd:
        s += bp(_cr.standard_normal(n), 2500, 6000) * np.exp(-t * 170) * .18
    return s * np.minimum(1, t * 400)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    tt = np.arange(0, LOOP, 1 / 600.)
    for g in G:
        f0 = note(5 + (8 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        th = np.array([theta(g, x) for x in tt])
        ks = np.floor(th / (2 * math.pi))
        for j in np.nonzero(np.diff(ks) > 0)[0]:
            t0 = tt[j + 1]
            evs.append((t0, f0, bool(g["odd"] and state(g, t0)[2]), g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, od, x) in evs:
        key = (round(p, 2), od)
        if key not in SND: SND[key] = ting(p, od)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        m.add(SND[key], t0 % LOOP, .26 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    # circular (seamless) sea bed
    for ch, seed in ((m.L, 1), (m.R, 2)):
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 380) ** 2)
        sea = np.fft.irfft(X, n)
        swell = 1 + .35 * np.sin(2 * np.pi * 3 * np.arange(n) / n + seed)
        ch += sea / np.abs(sea).max() * .035 * swell
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "lighthouses; odd", ODD, "EV", EV, "ODD_K", ODD_K, "decoys", DEC)
    for e in EV:
        ts = np.arange(e - .6, e + .6, 1 / 30.)
        rev = [round(x, 2) for x in ts if state(ODDG, x)[2]]
        print(f"odd reversed window around {e}: {rev[0] if rev else None} .. {rev[-1] if rev else None}")
        print("  front-facing at event:", sum(1 for g in G if state(g, e)[0] > 0), "/", len(G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_lighthouses.mp4"))
