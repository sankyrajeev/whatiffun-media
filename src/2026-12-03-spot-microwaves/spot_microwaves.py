"""SPOT IT v3 (15:00, 2026-12-03): WHICH MICROWAVE / NEVER STOPS?
70 identical retro microwaves (cream body, dark glass window, brass handle + start button, a red mug on the glass
turntable) on a ZIGZAG STORE DISPLAY WALL: 7 columns A-G x 10 rows, every other column sits half a step lower, each
microwave on its own walnut shelf.  Every microwave runs (window lit amber, the mug circles on the plate), stops
(light off, the plate coasts to a stop, a soft ding), rests in the dark, then the start button flashes and it runs
again: 3-4 cycles per loop, +-25% speed, random phase.  ONE microwave (ODD) NEVER STOPS: twice per loop, just as its
run ends, its light dims and the plate slows - and then it brightens and speeds straight back up with no button press,
never going dark.  At those moments 5 decoys stop and 5 decoys restart after a short rest (button flash).
Rule type: NEVER STOPS.  Sound: soft ding at every stop (pentatonic by row, panned by x), a tiny beep at every start,
a quiet hum that follows how many are running; the odd one's dip gives a half-ding a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_microwaves.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/mw"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
CP = float(os.environ.get("CP", "120"))
RP = float(os.environ.get("RP", "96"))
SC = float(os.environ.get("SC", "0.97"))
Y0 = float(os.environ.get("Y0", "592"))
ZZ = float(os.environ.get("ZZ", "11"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.7,10.3").split(",")]
DIP = float(os.environ.get("DIP", "0.55"))     # how far the odd one's light dims (1 = dark)
rng = np.random.default_rng(int(os.environ.get("SEED", "1503")))

def col_x(i): return 566 + (i - (NC - 1) / 2) * CP
def row_y(r, i=0): return Y0 + r * RP + (ZZ if i % 2 else -ZZ)

RES = 240                       # timeline samples per second
NS = int(LOOP * RES)
TT = np.arange(NS) / RES

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r, i)))
ODDG = [g for g in G if g["odd"]][0]

def fill(L, sp):
    """run, rest, run, ..., run segments summing to L"""
    n = max(1, int(round((L + 1.1 * sp) / (3.3 * sp))))
    runs = rng.uniform(1.6, 2.8, n) * sp
    rests = rng.uniform(.8, 1.4, n - 1) * sp
    tot = runs.sum() + rests.sum()
    k = L / tot
    segs = []
    for j in range(n):
        segs.append(("run", runs[j] * k))
        if j < n - 1: segs.append(("rest", rests[j] * k))
    return segs

def build(g, t0, first_rest, sp):
    segs = [("rest", first_rest)] + fill(LOOP - first_rest, sp)
    on = np.zeros(NS); starts, stops = [], []
    t = t0
    for kind, L in segs:
        a = int(round((t % LOOP) * RES)); n = int(round(L * RES))
        idx = (a + np.arange(n)) % NS
        if kind == "run":
            on[idx] = 1.0; starts.append(t % LOOP); stops.append((t + L) % LOOP)
        t += L
    g["on"], g["starts"], g["stops"] = on, starts, stops
    g["segs"] = [(k, round(L, 2)) for k, L in segs]

def box(x, w):
    n = max(1, int(w * RES)); k = np.ones(n) / n
    X = np.concatenate([x[-n:], x, x[:n]])
    return np.convolve(X, k, "same")[n:-n]

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_stop = cand[:NDEC * len(EV)]
dec_re = cand[NDEC * len(EV):2 * NDEC * len(EV)]
for g in G:
    sp = rng.uniform(.8, 1.2); g["sp"] = sp
    if g["odd"]: continue
    if g in dec_stop:
        e = EV[dec_stop.index(g) % len(EV)] + rng.uniform(-.12, .12)
        build(g, e, rng.uniform(.9, 1.3) * sp, sp); g["dec"] = "stops"
    elif g in dec_re:
        e = EV[dec_re.index(g) % len(EV)] + rng.uniform(-.12, .12)
        build(g, e - .38, rng.uniform(.5, .62), sp); g["dec"] = "restarts"
    else:
        build(g, rng.uniform(0, LOOP), rng.uniform(.8, 1.4) * sp, sp)

def bump(t, c, w):
    d = (t - c + LOOP / 2) % LOOP - LOOP / 2
    u = np.clip(1 - np.abs(d) / w, 0, 1)
    return u * u * (3 - 2 * u)

# light level + plate speed
for g in G:
    if g["odd"]:
        b = sum(bump(TT, e + .08, .34) for e in EV)
        g["lit"] = 1 - DIP * b
        w = 1 - .88 * sum(bump(TT, e + .02, .42) for e in EV)
        g["starts"], g["stops"] = [], []
    else:
        g["lit"] = box(g["on"], .14)
        w = box(g["on"], .45)
    om = 2 * math.pi * rng.uniform(.5, .7) * (1 if rng.uniform() < .5 else -1)
    th = np.cumsum(w) / RES * om
    tot = th[-1]
    k = round(tot / (2 * math.pi)) * 2 * math.pi
    if k == 0: k = 2 * math.pi * np.sign(tot)
    th = th * (k / tot)
    g["th"] = th + rng.uniform(0, 6.28)
    g["w"] = w

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH MICROWAVE"), os.environ.get("L2", "NEVER STOPS?")
F_Q = font(TF_BOLD, float(os.environ.get("FQ", "84")))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.94, .88, .76), (.72, .63, .49)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
LIT_C, LIT_E = (1.0, .86, .55), (.86, .50, .17)
DARK_W = (.055, .047, .045)
MUG, MUG_HI, MUG_LO = (.72, .22, .15), (.92, .40, .28), (.42, .11, .07)
WAL, WAL_HI = (.30, .19, .11), (.50, .34, .20)

# microwave local coords (unit = px at SC=1), centre of the body = (0, 0)
BW, BH = 54, 32
WIN = (-48, -25, 17, 24)
TC = (-15.5, 15.5)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            text(c, str(r + 1), 132, Y0 + r * RP + 11, F_AX, AMBER, .9, align="right")
        for g in G:
            x, y = g["x"], g["y"]
            sy = y + (BH + 1) * SC
            # walnut shelf + brass brackets
            c.drawRRect(rr(x - 60 * SC, sy, x + 60 * SC, sy + 8, 2), lin(0, sy, 0, sy + 8, [WAL_HI, WAL]))
            c.drawLine(x - 60 * SC, sy + .6, x + 60 * SC, sy + .6, S_((.75, .55, .33), .6, 1))
            for bx in (-40, 40):
                c.drawPath(_bracket(x + bx * SC, sy + 8), P_(BRASS_LO, .9))
            c.drawOval(skia.Rect(x - 52 * SC, sy - 4, x + 52 * SC, sy + 3), P_((0, 0, 0), .45))
    return s.makeImageSnapshot()

def _bracket(x, y):
    p = skia.Path(); p.moveTo(x - 2, y); p.lineTo(x + 2, y); p.lineTo(x + 2, y + 9); p.lineTo(x - 2, y + 4); p.close()
    return p

def draw_mug(c, th, lit):
    k = .30 + .70 * lit
    cx, cy = TC
    ct, st = math.cos(th), math.sin(th)
    mx, my = cx + 16 * st, cy - 2.6 * ct
    s = 1 + .07 * ct
    hw, hh = 7.2 * s, 16 * s
    # handle angle: handle points along (th + 90deg) in plate coords
    ha = th + math.pi / 2
    hx = math.sin(ha); hz = math.cos(ha)
    def handle():
        ex = mx + hx * (hw + 2.5)
        c.drawOval(skia.Rect(ex - (1.2 + 3.6 * abs(hx)) * s, my - hh * .78, ex + (1.2 + 3.6 * abs(hx)) * s, my - hh * .22),
                   S_(mixc(DARK_W, MUG_LO if hz < 0 else MUG, k), 1, 2.6 * s))
    if hz < 0: handle()
    c.drawRect(skia.Rect(mx - hw, my - hh, mx + hw, my),
               lin(mx - hw, 0, mx + hw, 0, [mixc(DARK_W, MUG_LO, k), mixc(DARK_W, MUG_HI, k), mixc(DARK_W, MUG, k), mixc(DARK_W, MUG_LO, k)],
                   [0, .3 + .15 * st, .65, 1]))
    c.drawOval(skia.Rect(mx - hw, my - 2 * s, mx + hw, my + 2 * s), P_(mixc(DARK_W, MUG_LO, k)))
    c.drawOval(skia.Rect(mx - hw, my - hh - 2.2 * s, mx + hw, my - hh + 2.2 * s), P_(mixc(DARK_W, (.30, .08, .05), k)))
    c.drawOval(skia.Rect(mx - hw, my - hh - 2.2 * s, mx + hw, my - hh + 2.2 * s), S_(mixc(DARK_W, MUG_HI, k), 1, 1))
    if hz >= 0: handle()

def draw_mw(c, g, t):
    x, y = g["x"], g["y"]
    lit = samp(g["lit"], t)
    th = samp(g["th"], t)
    c.save(); c.translate(x, y); c.scale(SC, SC)
    # light spill on the wall/shelf
    if lit > .02:
        c.drawOval(skia.Rect(-50, 20, 30, 52), rad(-15, 36, 40, [LIT_E, LIT_E], [.28 * lit, 0]))
    # body
    c.drawRRect(rr(-BW, -BH, BW, BH, 7), lin(0, -BH, 0, BH, [CRM_HI, CRM, CRM_LO], [0, .45, 1]))
    c.drawRRect(rr(-BW, -BH, BW, BH, 7), S_((.36, .28, .19), .8, 1.3))
    c.drawLine(-BW + 6, -BH + 2.2, BW - 6, -BH + 2.2, S_((1, 1, 1), .6, 1.4))
    # door frame + window
    wx0, wy0, wx1, wy1 = WIN
    c.drawRRect(rr(wx0 - 3, wy0 - 3, wx1 + 3, wy1 + 3, 5), P_((.20, .17, .15)))
    wcol_c = mixc(DARK_W, LIT_C, lit); wcol_e = mixc(DARK_W, LIT_E, lit * .95)
    c.drawRRect(rr(wx0, wy0, wx1, wy1, 3), rad(-16, -2, 44, [wcol_c, wcol_e], [1, 1], [0, 1]))
    # glass turntable
    cx, cy = TC
    c.drawOval(skia.Rect(cx - 27, cy - 5, cx + 27, cy + 5), P_(mixc((.10, .08, .07), (.98, .80, .50), lit), .9))
    c.drawOval(skia.Rect(cx - 27, cy - 5, cx + 27, cy + 5), S_(mixc((.25, .22, .2), (1, .95, .8), lit), .8, 1))
    c.save(); c.clipRRect(rr(wx0, wy0, wx1, wy1, 3), True)
    draw_mug(c, th, lit)
    # glass reflection + door mesh hint
    c.drawPath(_refl(wx0, wy0, wx1, wy1), P_((1, 1, 1), .07 + .05 * (1 - lit)))
    c.restore()
    c.drawRRect(rr(wx0, wy0, wx1, wy1, 3), S_((.05, .04, .04), 1, 1.2))
    # handle
    c.drawRRect(rr(18.5, -24, 22.5, 24, 2), lin(18.5, 0, 22.5, 0, [BRASS_HI, BRASS, BRASS_LO]))
    # control panel
    c.drawRRect(rr(25, -26, 50, -13, 2), P_((.09, .07, .06)))
    if lit > .05:
        c.drawRRect(rr(28, -22, 47, -17, 1.5), P_((1, .62, .22), .25 + .7 * lit))
    for kx in (30, 37.5, 45):
        for ky in (-6, 0, 6):
            c.drawCircle(kx, ky, 2.1, P_(CRM_LO, .9))
    fl = 0.0
    for s0 in g["starts"]:
        d = (t - s0 + .12) % LOOP
        if d < .34: fl = max(fl, 1 - d / .34)
    c.drawCircle(37.5, 17, 5.2, P_(mixc(BRASS, (1, .98, .9), fl)))
    c.drawCircle(37.5, 17, 5.2, S_(BRASS_LO, 1, 1))
    if fl > 0: c.drawCircle(37.5, 17, 9, rad(37.5, 17, 10, [(1, .95, .8), (1, .95, .8)], [.7 * fl, 0]))
    c.restore()

def _refl(x0, y0, x1, y1):
    p = skia.Path(); p.moveTo(x0 + 8, y0); p.lineTo(x0 + 22, y0); p.lineTo(x0 + 4, y1); p.lineTo(x0 - 10, y1); p.close()
    return p

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 524, F_AX, AMBER, .9)
        for g in G:
            draw_mw(c, g, t)
        yb = 1568
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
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
def ding(f0, bright=False, soft=1.0):
    n = int(.9 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5)
    s += .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 11)
    s += .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 22) * (1.6 if bright else 1.0)
    s += bp(_cr.standard_normal(n), 2000, 7000) * np.exp(-t * 200) * .25
    return s * np.minimum(1, t * 3000) * soft
def beep():
    n = int(.07 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2093 * t) * np.sin(np.pi * t / .07) ** 2 * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(5 + (NR - 1 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        for s0 in g["stops"]: evs.append((s0, "ding", f0, False, g["x"]))
        for s0 in g["starts"]: evs.append(((s0 - .1) % LOOP, "beep", 0, False, g["x"]))
        if g["odd"]:
            for e in EV: evs.append((e, "half", f0, True, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] != "beep"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, p, br)
        if key not in SND:
            SND[key] = beep() if kind == "beep" else ding(p, br, .7 if kind == "half" else 1.0)
        dens = np.searchsorted(allt, t0 + .08) - np.searchsorted(allt, t0 - .08)
        gain = {"ding": .32, "half": .32, "beep": .05}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    # hum follows how many are running
    run = np.mean([g["lit"] for g in G], axis=0)
    tt = np.arange(n) / SR
    env = np.interp(tt, TT, run)
    rg = np.random.default_rng(3)
    hum = (.020 * np.sin(2 * np.pi * 100 * tt) + .010 * np.sin(2 * np.pi * 200 * tt)) * env
    for buf in (m.L, m.R):
        buf += hum + bp(rg.standard_normal(n), 80, 600) * .012 * env
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "microwaves; odd", ODD, "EV", EV)
    print("decoys stop:", [g["lab"] for g in dec_stop], "restart:", [g["lab"] for g in dec_re])
    print("cycles per mw", np.bincount([len(g["starts"]) for g in G if not g["odd"]]))
    dark = np.mean([[samp(g["lit"], f / 10) < .3 for g in G] for f in range(120)])
    print("avg fraction dark", round(dark, 2), "min odd lit", round(ODDG["lit"].min(), 2))
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_microwaves.mp4"))
