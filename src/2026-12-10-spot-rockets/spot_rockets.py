"""SPOT IT v3 (13:00, 2026-12-10): WHICH ROCKET / LANDS UPSIDE DOWN?
63 identical little reusable ROCKETS (cream body, cobalt nose cone + fins + band, a porthole, a brass engine bell) on
launch pads, 9 columns A-I x 7 rows = 63.  Every rocket hops all the time: ignites, lifts off on a flame, hovers with a small
tilt, comes back down and lands upright on its pad (3-5 hops per 12 s loop, +-25% speed wobble, random phase).
Decoys at the odd one's moments: rockets that TILT hard (45-70 deg) on the way down and right themselves before landing,
and rockets that BOUNCE (land, hop up and land again) - legal, they always land engine-down.
ONE (ODD) twice per loop flips over just before touchdown, lands on its NOSE (flame pointing up), then flips back.
Rule type: LANDS WRONG (upside down).  Accent colour: COBALT.  Family: rockets (new).
Sound: a soft filtered whoosh at each lift-off and a soft wooden 'tock' at each landing (pentatonic by row, panned by x,
density-normalised); the odd one's nose-down landing tock is 5% higher with a tiny metallic tick.
Reproduce: python3 spot_rockets.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/rockets"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGHI"
NC, NR = 9, 7
X0, X1 = 138.0, 972.0
YTOP, YBOT = 526.0, 1478.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "3")))
NTILT = int(os.environ.get("NTILT", "3"))
NBOUNCE = int(os.environ.get("NBOUNCE", "3"))
EV = [float(x) for x in os.environ.get("EV", "4.15,10.15").split(",")]
FLT = float(os.environ.get("FLT", "0.80"))     # flip duration (s)
SEED = int(os.environ.get("SEED", "1210"))
rng = np.random.default_rng(SEED)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def bump(u, T):
    u = np.mod(u + T / 2, LOOP)
    return np.where(u < T, np.sin(np.pi * np.clip(u / T, 0, 1)) ** 2, 0.0)
def plateau(u, T, e=.3):
    u = np.mod(u + T / 2, LOOP)
    x = np.clip(u / T, 0, 1)
    up = np.clip(x / e, 0, 1); dn = np.clip((1 - x) / e, 0, 1)
    v = np.minimum(up, dn)
    return np.where(u < T, v * v * (3 - 2 * v), 0.0)
def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

# hop profile over one cycle u in [0,1): ignite, rise, hover, descend, rest on pad
UI, UR, UH, UD = .05, .34, .46, .88
def height(u):
    u = np.mod(u, 1.0)
    return np.where(u < UI, 0.0, np.where(u < UR, sm((u - UI) / (UR - UI)),
           np.where(u < UH, 1.0, np.where(u < UD, 1 - sm((u - UH) / (UD - UH)), 0.0))))
def thrust(u):
    u = np.mod(u, 1.0)
    on = np.where(u < UI, u / UI, np.where(u < UR, 1.0, np.where(u < UH, .30, np.where(u < UD, .40, 0.0))))
    off = np.clip((UD + .03 - u) / .03, 0, 1)
    return on * np.where(u > UD - .03, off, 1.0)

def build(g):
    if g["odd"]:
        n, m, a = 4, 2, .14
    else:
        n = int(rng.choice([3, 4, 4, 5])); m = int(rng.choice([1, 2, 3])); a = rng.uniform(.12, .25)
    ph = rng.uniform(0, 2 * math.pi)
    w = n / LOOP
    v = w * (1 + a * np.sin(2 * math.pi * m * TT / LOOP + ph))
    v = v * (n / (v.sum() * DT))
    u = np.cumsum(v) * DT
    kind = g.get("dec", "")
    if g["odd"]:
        u += (UD - .005) - np.interp(EV[0], TT, u)         # touches down right at the event
    elif kind:
        u += (UD - .06) - np.interp(g["te"], TT, u)
    else:
        u += rng.uniform(0, 1)
    uu = np.mod(u, 1.0)
    h = height(uu)
    # gentle flight sway (+-10 deg) while airborne
    sway = 9 * np.sin(2 * math.pi * (u * 1.0) + rng.uniform(0, 6.28)) * np.clip(h * 3, 0, 1)
    ang = sway
    if g["odd"]:
        for e in EV:
            ang = ang * (1 - plateau(TT - e, FLT, .25)) + 180 * plateau(TT - e, FLT, .25)
        # the second event must also be a touchdown; enforce by checking later
    if kind == "tilt":
        s = rng.choice([-1, 1]) * rng.uniform(48, 70)
        ang = ang + s * bump(TT - (g["te"] - .1), .8)
    if kind == "bounce":
        h = h + .45 * bump(TT - (g["te"] + .32), .42)
    g["h"] = h; g["ang"] = ang; g["thr"] = thrust(uu); g["u"] = uu

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
k = 0
for e in EV:
    for kind, cnt in (("tilt", NTILT), ("bounce", NBOUNCE)):
        for _ in range(cnt):
            g = cand[k]; k += 1
            g["dec"] = kind; g["te"] = e + rng.uniform(-.15, .15)
DEC = [(g["lab"], g["dec"]) for g in G if g.get("dec")]
for g in G: build(g)

def at(g, key, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    return g[key][k0] * (1 - w) + g[key][k1] * w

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
L1, L2 = os.environ.get("L1", "WHICH ROCKET"), os.environ.get("L2", "LANDS UPSIDE DOWN?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.90, .85, .74), (.52, .47, .40)
COB_HI, COB, COB_LO = (.55, .72, 1.0), (.20, .42, .95), (.08, .16, .45)
ACC = (.45, .65, 1.0)
BRASS_HI, BRASS, BRASS_LO = (1.0, .88, .55), (.80, .60, .28), (.40, .27, .10)
FL_HI, FL, FL_LO = (1.0, .97, .80), (1.0, .70, .25), (.95, .30, .10)

# rocket local frame: origin at the rocket's middle, nose up; total length 2*HL
HL = 40.0
BW = 15.0          # body half width
PADY = 58.0        # pad top relative to the cell centre
LIFT = 60.0        # hop height (px)
REST = PADY - HL   # rocket centre y at rest

def nose_path():
    p = skia.Path(); p.moveTo(0, -HL)
    p.cubicTo(BW * .75, -HL + 4, BW, -HL + 14, BW, -HL + 20)
    p.lineTo(-BW, -HL + 20)
    p.cubicTo(-BW, -HL + 14, -BW * .75, -HL + 4, 0, -HL)
    p.close(); return p
NOSE = nose_path()
def fin_path(sx):
    p = skia.Path(); p.moveTo(sx * BW, HL - 30); p.cubicTo(sx * (BW + 10), HL - 22, sx * (BW + 14), HL - 10, sx * (BW + 14), HL - 1)
    p.lineTo(sx * BW, HL - 9); p.close(); return p
FINS = [fin_path(-1), fin_path(1)]

def draw_flame(c, thr, t, seed):
    if thr < .02: return
    fl = (6 + 36 * thr) * (1 + .12 * math.sin(t * 47 + seed) + .08 * math.sin(t * 83 + seed * 2))
    y0 = HL - 1
    p = skia.Path(); p.moveTo(-9, y0); p.cubicTo(-10, y0 + fl * .45, -3, y0 + fl * .8, 0, y0 + fl)
    p.cubicTo(3, y0 + fl * .8, 10, y0 + fl * .45, 9, y0); p.close()
    c.drawPath(p, lin(0, y0, 0, y0 + fl, [FL_HI, FL, FL_LO], [0, .45, 1], [1, .95, .0]))
    q = skia.Path(); q.moveTo(-4.5, y0); q.cubicTo(-5, y0 + fl * .3, -1, y0 + fl * .5, 0, y0 + fl * .6)
    q.cubicTo(1, y0 + fl * .5, 5, y0 + fl * .3, 4.5, y0); q.close()
    c.drawPath(q, P_((1, 1, .95), .9))

def draw_rocket(c, thr, t, seed):
    c.drawCircle(0, 6, 30, rad(0, 6, 30, [FL, FL], [.18 * thr, 0]) if thr > .02 else P_((0, 0, 0), 0))
    draw_flame(c, thr, t, seed)
    # engine bell
    b = skia.Path(); b.moveTo(-6, HL - 9); b.lineTo(6, HL - 9); b.lineTo(10, HL); b.lineTo(-10, HL); b.close()
    c.drawPath(b, lin(-10, 0, 10, 0, [BRASS_LO, BRASS_HI, BRASS, BRASS_LO], [0, .35, .7, 1]))
    for f in FINS:
        c.drawPath(f, lin(-BW - 14, 0, BW + 14, 0, [COB_LO, COB, COB_HI, COB, COB_LO], [0, .2, .5, .8, 1]))
    # body
    c.drawRRect(rr(-BW, -HL + 18, BW, HL - 8, 4),
                lin(-BW, 0, BW, 0, [CRM_LO, CRM, CRM_HI, CRM, CRM_LO], [0, .2, .42, .7, 1]))
    c.drawRect(skia.Rect(-BW, HL - 22, BW, HL - 15), lin(-BW, 0, BW, 0, [COB_LO, COB, COB_HI, COB_LO], [0, .3, .5, 1]))
    c.drawPath(NOSE, lin(-BW, 0, BW, 0, [COB_LO, COB, COB_HI, COB, COB_LO], [0, .2, .45, .7, 1]))
    c.drawLine(-BW + 1, -HL + 20, BW - 1, -HL + 20, S_(BRASS_HI, .9, 2.0))
    # porthole
    c.drawCircle(0, -6, 7.5, lin(-7, 0, 7, 0, [BRASS_LO, BRASS_HI, BRASS]))
    c.drawCircle(0, -6, 5.2, lin(0, -11, 0, -1, [(.55, .78, .95), (.12, .25, .38)]))
    c.drawCircle(-1.8, -8, 1.6, P_((1, 1, 1), .85))
    c.drawLine(-BW + 4, -HL + 24, -BW + 4, HL - 26, S_((1, 1, 1), .35, 2.2))

def draw_pad(c):
    c.drawRRect(rr(-30, PADY, 30, PADY + 7, 2), lin(0, PADY, 0, PADY + 7, [(.55, .52, .48), (.25, .23, .21)]))
    c.drawLine(-28, PADY + .8, 28, PADY + .8, S_(CRM_HI, .45, 1.2))
    for x in (-22, 22):
        c.drawLine(x, PADY + 7, x * 1.2, PADY + 15, S_((.45, .42, .38), 1, 2.4))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        rs = np.random.default_rng(3)
        for _ in range(170):     # faint stars behind the grid
            x, y = rs.uniform(110, 970), rs.uniform(500, 1520)
            c.drawCircle(x, y, rs.uniform(.6, 1.5), P_(CRM_HI, rs.uniform(.08, .3)))
        for r in range(NR):
            y = YTOP + (r + .5) * RH + PADY + 15
            c.drawRect(skia.Rect(X0 - 6, y, X1 + 6, y + 3), lin(X0, 0, X1, 0, [(.3, .27, .24), (.42, .38, .33), (.3, .27, .24)], None, [.0, .7, .0]))
        for g in G:
            c.save(); c.translate(g["cx"], g["cy"]); draw_pad(c); c.restore()
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 500, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 20, F_AX, ACC, .95, align="right")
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
        st = [(g, at(g, "h", t), at(g, "ang", t), at(g, "thr", t)) for g in G]
        # pad glow / exhaust wash under hovering rockets
        for g, h, a, thr in st:
            if thr > .05:
                c.drawOval(skia.Rect(g["cx"] - 34, g["cy"] + PADY - 6, g["cx"] + 34, g["cy"] + PADY + 8),
                           rad(g["cx"], g["cy"] + PADY, 34, [FL, FL], [.35 * thr * (1 - .6 * h), 0]))
        for g, h, a, thr in st:
            c.save(); c.translate(g["cx"], g["cy"] + REST - h * LIFT); c.rotate(a)
            draw_rocket(c, thr, t, g["i"] * 1.7 + g["r"] * 2.3)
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
def tock(f0, odd=False):
    f = f0 * (1.05 if odd else 1.0)
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 22) + .4 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 40)
    s += bp(_cr.standard_normal(n), 500, 3000) * np.exp(-t * 120) * .25
    if odd: s += bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 180) * .15
    return s * np.minimum(1, t * 800)
def whoosh():
    n = int(.7 * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / .08) * np.exp(-t * 5)
    return bp(_cr.standard_normal(n), 250, 1400) * env * .5
WH = whoosh()
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (7 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        thr = g["thr"]; h = g["h"]
        lift = np.nonzero((thr[:-1] < .5) & (thr[1:] >= .5) & (h[1:] < .05))[0]
        land = np.nonzero((h[:-1] > .004) & (h[1:] <= .004))[0]
        for j in lift: evs.append((TT[j + 1], None, False, g["cx"]))
        for j in land:
            t0 = TT[j + 1]
            od = bool(g["odd"] and min(abs(t0 - e) for e in EV) < .5)
            evs.append((t0, f0, od, g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, od, x) in evs:
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if p is None:
            m.add(WH, t0 % LOOP, .10 / math.sqrt(max(1, dens)), x)
        else:
            key = (round(p, 2), od)
            if key not in SND: SND[key] = tock(p, od)
            m.add(SND[key], t0 % LOOP, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft engine bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 220) ** 2)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .025
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "rockets; odd", ODD, "EV", EV, "decoys", DEC)
    for e in EV:
        ts = np.arange(e - .6, e + .6, 1 / 30.)
        inv = [round(x, 2) for x in ts if abs(at(ODDG, "ang", x)) > 120]
        hs = [round(float(at(ODDG, "h", x)), 2) for x in (e - .3, e - .15, e, e + .15, e + .3)]
        print(f"odd inverted {inv[:1]}..{inv[-1:]}  h around event {hs}")
        print("  airborne at event:", sum(1 for g in G if at(g, "h", e) > .03), "/", len(G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_rockets.mp4"))
