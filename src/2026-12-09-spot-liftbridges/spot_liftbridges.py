"""SPOT IT v3 (13:00, 2026-12-09): WHICH BRIDGE LIFTS / THROUGH THE TOP?
70 identical VERTICAL-LIFT BRIDGES (two cream towers joined by a top gantry with brass pulleys, a violet road deck
hung on cables, brass counterweights that drop as the deck rises) over a dark canal, laid out in ZIGZAG ROAD ROWS
(7 columns A-G x 10 rows; odd rows slope down to the right, even rows down to the left; one road runs along each row).
Every deck lifts all the time: rises to its stop just under the gantry, holds, lowers to the road, holds (3-5 lifts per
loop, +-25% speed wobble, random phase).  Decoys at the odd one's moments: decks that RUSH up fast and decks that JOLT
(hit the stop and bounce down a little) - legal.  ONE (ODD) twice per loop keeps rising and passes straight THROUGH
the top gantry (~0.6 s), then drops back to its stop.
Rule type: PASSES THROUGH.  Accent colour: VIOLET.  Family re-run: bridges (No. 108 drawbridges 49.7k, the week's
one deliberate re-run of a 50k-class hit) with a new rule and arrangement.
Sound: a soft wooden clunk when a deck reaches its stop (pentatonic by row, panned by x, density-normalised) and a
lower soft thud when it lands on the road; the odd one's pass-through clunk is 5% higher with a tiny click.
Reproduce: python3 spot_liftbridges.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/liftbridges"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 138.0, 966.0
YTOP, YBOT = 556.0, 1508.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
SLANT = float(os.environ.get("SLANT", "12"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
NRUSH = int(os.environ.get("NRUSH", "3"))
NJOLT = int(os.environ.get("NJOLT", "3"))
EV = [float(x) for x in os.environ.get("EV", "3.9,9.9").split(",")]
OVR = float(os.environ.get("OVR", "0.90"))     # overshoot amplitude (deck heights)
OVT = float(os.environ.get("OVT", "0.6"))      # overshoot duration (s)
SC = float(os.environ.get("SC", "1.0"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1209")))
XC = (X0 + X1) / 2

def slant(r, x): return SLANT * (x - XC) / ((X1 - X0) / 2)

G = []
for r in range(NR):
    for i in range(NC):
        cx = X0 + (i + .5) * CWD
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=cx, cy=YTOP + (r + .5) * RH + slant(r, cx) + 6))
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
# lift profile over one cycle u in [0,1): rise, hold top, lower, hold road
UR, UH, UL = .34, .50, .84
def profile(u):
    u = np.mod(u, 1.0)
    return np.where(u < UR, sm(u / UR), np.where(u < UH, 1.0, np.where(u < UL, 1 - sm((u - UH) / (UL - UH)), 0.0)))
UMID = (UR + UH) / 2
OVE = float(os.environ.get("OVE", ".25"))

def build(g):
    if g["odd"]:
        n, m, a = 4, 2, .16
        ph = rng.uniform(0, 2 * math.pi)
    else:
        n = int(rng.choice([3, 4, 4, 5, 5])); m = int(rng.choice([1, 2, 3])); a = rng.uniform(.12, .25)
        ph = rng.uniform(0, 2 * math.pi)
    w = n / LOOP
    v = w * (1 + a * np.sin(2 * math.pi * m * TT / LOOP + ph))
    kind = g.get("dec", "")
    if kind == "rush":
        v = v * (1 + 1.6 * bump(TT - (g["te"] - .25), .55))
    v = v * (n / (v.sum() * DT))
    u = np.cumsum(v) * DT
    if g["odd"]:
        u += UMID - np.interp(EV[0], TT, u)
    elif kind == "rush":
        u += (UR + .01) - np.interp(g["te"], TT, u)         # arrives at the stop right at the event
    elif kind == "jolt":
        u += (UR + .03) - np.interp(g["te"], TT, u)
    else:
        u += rng.uniform(0, 1)
    h = profile(u)
    if g["odd"]:
        for e in EV:
            h = h + OVR * plateau(TT - e, OVT, OVE)
    if kind == "jolt":
        h = h - .22 * bump(TT - (g["te"] + .1), .38)
    g["h"] = h
    g["u"] = np.mod(u, 1.0)

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
k = 0
for e in EV:
    for kind, cnt in (("rush", NRUSH), ("jolt", NJOLT)):
        for _ in range(cnt):
            g = cand[k]; k += 1
            g["dec"] = kind; g["te"] = e + rng.uniform(-.15, .15)
DEC = [(g["lab"], g["dec"]) for g in G if g.get("dec")]
for g in G: build(g)

def hval(g, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    return g["h"][k0] * (1 - w) + g["h"][k1] * w

def uval(g, t):
    t = t % LOOP
    return g["u"][int(t / DT) % len(TT)]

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
L1, L2 = os.environ.get("L1", "WHICH BRIDGE LIFTS"), os.environ.get("L2", "THROUGH THE TOP?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.90, .85, .74), (.50, .45, .38)
VIO_HI, VIO, VIO_LO = (.82, .68, 1.0), (.58, .38, .95), (.26, .14, .48)
ACC = (.74, .58, 1.0)
BRASS_HI, BRASS, BRASS_LO = (1.0, .88, .55), (.80, .60, .28), (.40, .27, .10)
ROAD, ROAD_LO = (.22, .20, .19), (.12, .11, .10)
WAT_HI, WAT = (.26, .55, .66), (.10, .26, .33)
LAMP = (1.0, .78, .40)

# local geometry (px): towers at +-TX, deck between, road level y=ROADY
TX, TW = 52.0, 17.0          # tower centre x, tower width
TTOP, TBOT = -42.0, 38.0      # tower top / bottom
GB0, GB1 = -40.0, -31.0       # gantry beam top / bottom
ROADY = 12.0                   # deck top at rest
DTH = 16.0                     # deck thickness
LIFT = 36.0                   # rest -> stop travel (deck top at stop = -26, 6 px under the gantry)
DHW = TX - TW / 2 - 1         # deck half width
WL = 29.0                     # water line

def draw_towers(c, h):
    # canal water under the span
    c.drawRect(skia.Rect(-TX, WL, TX, TBOT), lin(0, WL, 0, TBOT, [WAT_HI, WAT]))
    for sx in (-1, 1):
        x = sx * TX
        # pier
        c.drawRRect(rr(x - TW / 2 - 3, ROADY + 6, x + TW / 2 + 3, TBOT + 2, 2),
                    lin(x - 9, 0, x + 9, 0, [CRM_LO, CRM, CRM_LO]))
        # tower (frame with a dark slot for the counterweight)
        c.drawRRect(rr(x - TW / 2, TTOP, x + TW / 2, ROADY + 8, 2.5),
                    lin(x - TW / 2, 0, x + TW / 2, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .7, 1]))
        c.drawRRect(rr(x - 4.5, GB1 + 3, x + 4.5, ROADY + 2, 2), P_((.10, .09, .08), 1))
        # counterweight: drops as the deck rises
        cwy = GB1 + 4 + min(1.0, max(0.0, h)) * 28
        c.drawRect(skia.Rect(x - 4, cwy, x + 4, cwy + 12), lin(x - 3, 0, x + 3, 0, [BRASS_LO, BRASS_HI, BRASS]))
        # pulley
        c.drawCircle(x, GB0 - 3, 8, lin(x - 6, 0, x + 6, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))
        c.drawCircle(x, GB0 - 3, 2, P_((.15, .12, .08), 1))

B0, B1 = UR - .10, UH + .10
def draw_boat(c, u):
    if not (B0 < u < B1): return
    x = -DHW - 32 + (2 * DHW + 64) * (u - B0) / (B1 - B0)
    c.save(); c.clipRect(skia.Rect(-TX + TW / 2, -60, TX - TW / 2, TBOT))
    c.translate(x, WL); c.scale(1.5, 1.5)
    hull = skia.Path(); hull.moveTo(-17, -6); hull.lineTo(17, -6); hull.lineTo(12, 2); hull.lineTo(-14, 2); hull.close()
    c.drawPath(hull, lin(0, -6, 0, 2, [(.80, .28, .22), (.45, .12, .10)]))
    c.drawLine(-16, -6, 16, -6, S_(CRM_HI, .9, 1.6))
    c.drawRRect(rr(-9, -14, 6, -6, 1.5), lin(0, -14, 0, -6, [CRM_HI, CRM]))
    for wx in (-6, -2, 2): c.drawRect(skia.Rect(wx, -12, wx + 2.4, -9.5), P_((.15, .2, .25), 1))
    c.drawRect(skia.Rect(1, -21, 5, -14), lin(1, 0, 5, 0, [BRASS_LO, BRASS_HI, BRASS]))
    c.drawLine(-20, 1, -28, 1, S_((.85, .95, 1), .5, 1.4))
    c.restore()

def draw_gantry(c):
    c.drawRRect(rr(-TX - TW / 2, GB0, TX + TW / 2, GB1, 2), lin(0, GB0, 0, GB1, [CRM_HI, CRM, CRM_LO]))
    c.drawLine(-TX, GB0 + 2, TX, GB0 + 2, S_(CRM_HI, .8, 1.5))
    for x in (-TX, TX):
        c.drawCircle(x, GB0 - 3, 8, lin(x - 6, 0, x + 6, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))
        c.drawCircle(x, GB0 - 3, 2, P_((.15, .12, .08), 1))

def draw_deck(c, h):
    yt = ROADY - h * LIFT
    for sx in (-1, 1):
        c.drawLine(sx * (TX - 5), GB0 - 3, sx * (DHW - 4), yt, S_(CRM_HI, .85, 2.0))
    c.drawRRect(rr(-DHW, yt, DHW, yt + DTH, 3), lin(0, yt, 0, yt + DTH, [VIO_HI, VIO, VIO_LO]))
    c.drawLine(-DHW + 3, yt + 1.5, DHW - 3, yt + 1.5, S_((1, .97, 1), .9, 2.0))
    for x in np.linspace(-DHW + 12, DHW - 12, 4):
        c.drawLine(x - 4, yt + DTH / 2 + 1, x + 4, yt + DTH / 2 + 1, S_(CRM_HI, .75, 2.0))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # one road + canal band per row, joining the bridges
        for r in range(NR):
            cells = [g for g in G if g["r"] == r]
            for a, b in zip(cells[:-1], cells[1:]):
                xa, ya = a["cx"] + TX + TW / 2, a["cy"]
                xb, yb = b["cx"] - TX - TW / 2, b["cy"]
                p = skia.Path(); p.moveTo(xa, ya + ROADY); p.lineTo(xb, yb + ROADY)
                p.lineTo(xb, yb + ROADY + DTH); p.lineTo(xa, ya + ROADY + DTH); p.close()
                c.drawPath(p, lin(0, ya + ROADY, 0, ya + ROADY + DTH, [(.40, .37, .34), (.20, .18, .17)]))
                c.drawLine(xa, ya + ROADY + .8, xb, yb + ROADY + .8, S_(CRM_HI, .55, 1.4))
                q = skia.Path(); q.moveTo(xa, ya + ROADY + DTH); q.lineTo(xb, yb + ROADY + DTH)
                q.lineTo(xb, yb + TBOT + 2); q.lineTo(xa, ya + TBOT + 2); q.close()
                c.drawPath(q, lin(0, ya + ROADY + DTH, 0, ya + TBOT, [WAT_HI, WAT]))
            for g, xe in ((cells[0], cells[0]["cx"] - TX - TW / 2 - 14), (cells[-1], cells[-1]["cx"] + TX + TW / 2 + 14)):
                xs = g["cx"] + (-1 if xe < g["cx"] else 1) * (TX + TW / 2)
                c.drawRect(skia.Rect(min(xs, xe), g["cy"] + ROADY, max(xs, xe), g["cy"] + ROADY + DTH),
                           lin(0, g["cy"] + ROADY, 0, g["cy"] + ROADY + DTH, [(.40, .37, .34), (.20, .18, .17)]))
                c.drawRect(skia.Rect(min(xs, xe), g["cy"] + ROADY + DTH, max(xs, xe), g["cy"] + TBOT + 2),
                           lin(0, g["cy"] + ROADY, 0, g["cy"] + TBOT, [WAT_HI, WAT]))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 500, F_AX, ACC, .95)
        for r in range(NR):
            g = [g for g in G if g["r"] == r][0]
            text(c, str(r + 1), X0 - 18, g["cy"] + 12, F_AX, ACC, .95, align="right")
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
        hs = [hval(g, t) for g in G]
        # wavelets on the canal under each span
        for g in G:
            ph = (t / LOOP * 6 + g["i"] * .37 + g["r"] * .21) % 1
            c.save(); c.translate(g["cx"], g["cy"])
            x = -TX + 8 + (2 * TX - 16) * ph
            c.drawLine(x - 7, 34, x + 7, 34, S_((.75, .92, .97), .35 * math.sin(math.pi * ph), 1.3))
            c.restore()
        for g, h in zip(G, hs):
            c.save(); c.translate(g["cx"], g["cy"]); c.scale(SC, SC)
            draw_towers(c, h)
            draw_boat(c, uval(g, t))
            draw_deck(c, h)
            draw_gantry(c)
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
def clunk(f0, odd=False, soft=False):
    f = f0 * (1.05 if odd else 1.0) * (.5 if soft else 1.0)
    n = int(.4 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 16) + .45 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 30) \
        + .25 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 12)
    s += bp(_cr.standard_normal(n), 400, 2500) * np.exp(-t * 90) * .25
    if odd:
        s += bp(_cr.standard_normal(n), 2500, 6000) * np.exp(-t * 170) * .18
    return s * np.minimum(1, t * 600) * (.6 if soft else 1.0)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    tt = np.arange(0, LOOP, 1 / 600.)
    for g in G:
        f0 = note(3 + (9 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        hh = np.array([hval(g, x) for x in tt])
        up = np.nonzero((hh[:-1] < .985) & (hh[1:] >= .985))[0]
        dn = np.nonzero((hh[:-1] > .015) & (hh[1:] <= .015))[0]
        for j in up:
            t0 = tt[j + 1]
            od = bool(g["odd"] and min(abs(t0 - e) for e in EV) < .6)
            evs.append((t0, f0, od, False, g["cx"]))
        for j in dn:
            evs.append((tt[j + 1], f0, False, True, g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, od, soft, x) in evs:
        key = (round(p, 2), od, soft)
        if key not in SND: SND[key] = clunk(p, od, soft)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        m.add(SND[key], t0 % LOOP, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless canal water bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 300) ** 2)
        sea = np.fft.irfft(X, n)
        swell = 1 + .3 * np.sin(2 * np.pi * 3 * np.arange(n) / n + seed)
        ch += sea / np.abs(sea).max() * .03 * swell
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "bridges; odd", ODD, "EV", EV, "decoys", DEC)
    for e in EV:
        ts = np.arange(e - .6, e + .6, 1 / 30.)
        above = [round(x, 2) for x in ts if hval(ODDG, x) > 1.05]
        clear = [round(x, 2) for x in ts if hval(ODDG, x) > (ROADY + DTH - GB0) / LIFT]
        print(f"odd above stop {above[0]}..{above[-1]}; fully above gantry {clear[:1]}..{clear[-1:]}")
        print("  moving at event:", sum(1 for g in G if 0.02 < hval(g, e) < .98), "/", len(G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_liftbridges.mp4"))
