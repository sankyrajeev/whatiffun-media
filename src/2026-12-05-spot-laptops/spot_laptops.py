"""SPOT IT v3 (13:00, 2026-12-05): WHICH LAPTOP / OPENS TWICE?
60 identical laptops in an OPEN-PLAN OFFICE: two desk banks (A-C | D-F) with a centre aisle, 10 desk rows.
Seen from the front, a little above: each lid swings from shut (silver back with an amber logo) to open (~105 deg,
a glowing amber-cream screen), stays open a while, swings shut with a soft clap, waits, and opens again, 4 times a
loop at random phase with +-25% timing jitter.  ~1 in 4 closes bounces (the lid rebounds 10-30 deg, then shuts) and
every opening overshoots and wobbles on its hinge - both legal.
ONE laptop (ODD) OPENS TWICE: twice per loop it flips open, slams shut and flips open again, all in ~0.55 s.
At those moments 2 nearby laptops open normally, 3 close with a big bounce and 1 flings open with a big overshoot.
Rule type: TWICE.  Sound: a soft clap on every close, a tiny pentatonic glass 'ding' when a screen lights (by row,
panned by x, density-normalised), a faint hinge tick on bounces; the odd one's second ding is 4% brighter.
12 s seamless loop.  Reproduce: python3 spot_laptops.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lap"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
CP = float(os.environ.get("CP", "132"))
AISLE = float(os.environ.get("AISLE", "36"))
RP = float(os.environ.get("RP", "97"))
SC = float(os.environ.get("SC", "1.0"))
Y0 = float(os.environ.get("Y0", "604"))
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
EV = [float(x) for x in os.environ.get("EV", "5.2,10.7").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1312")))

def col_x(i): return 572 + (i - (NC - 1) / 2) * CP + (AISLE / 2 if i >= NC // 2 else -AISLE / 2)
def row_y(r): return Y0 + r * RP

LW = 46 * SC      # half width
D = 54 * SC       # base depth
L = 54 * SC       # lid length
TH = 6 * SC       # base front edge thickness
KZ = .45          # depth -> screen Y
AOPEN = 105.0

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def open_curve(u, To, over):
    """0 -> AOPEN in To with ease-out, then damped overshoot wobble."""
    a = AOPEN * (1 - (1 - np.clip(u / To, 0, 1)) ** 2.4)
    w = np.where(u > To * .7, over * np.exp(-(u - To * .7) * 5) * np.sin((u - To * .7) * 2 * math.pi / .42), 0)
    return a + w

def build(g, pin_open=None, bounce_at=None, fling_at=None):
    """segments OPEN(To) HOLD(Ho) CLOSE(Tc[+bounce]) REST(Hc) x4, periodic."""
    n = 4
    sp = rng.uniform(.8, 1.2)
    To = rng.uniform(.30, .42, n) * sp
    Tc = rng.uniform(.26, .36, n) * sp
    Ho = rng.uniform(.9, 1.8, n) * sp
    Hc = rng.uniform(.45, 1.1, n) * sp
    bnc = np.where(rng.uniform(0, 1, n) < .25, rng.uniform(10, 30, n), 0.0)
    over = rng.uniform(4, 9, n)
    k = (LOOP - To.sum() - Tc.sum()) / (Ho.sum() + Hc.sum())
    Ho *= k; Hc *= k
    t0 = rng.uniform(0, LOOP)
    if pin_open is not None: t0 = pin_open
    if bounce_at is not None:   # the first close lands right at bounce_at (bounce follows)
        t0 = bounce_at - To[0] - Ho[0] - Tc[0]; bnc[0] = rng.uniform(26, 34)
    if fling_at is not None:
        t0 = fling_at; over[0] = 20
    a = np.zeros(NS)
    opens, closes = [], []
    t = t0
    for j in range(n):
        st = t
        # open
        for seg, Ld in (("o", To[j]), ("h", Ho[j]), ("c", Tc[j]), ("r", Hc[j])):
            idx = (int(round((t % LOOP) * RES)) + np.arange(int(round(Ld * RES)))) % NS
            u = np.arange(len(idx)) / RES
            if seg == "o":
                a[idx] = open_curve(u, To[j], over[j]); opens.append(t % LOOP)
            elif seg == "h":
                a[idx] = open_curve(u + To[j], To[j], over[j])
            elif seg == "c":
                a[idx] = AOPEN * (1 - (u / Tc[j]) ** 2); closes.append((t + Tc[j]) % LOOP)
            else:
                b = bnc[j]
                a[idx] = np.where(u < .26, b * np.sin(np.clip(u / .26, 0, 1) * math.pi), 0) if b > 0 else 0
            t += Ld
    g["a"], g["opens"], g["closes"], g["bnc"] = a, opens, closes, [c for c, b in zip(closes, bnc) if b > 0]

near = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(near)
roles = {}
k = 0
for e in EV:
    for _ in range(2): roles[id(near[k])] = ("open", e + rng.uniform(-.06, .2)); k += 1
    for _ in range(3): roles[id(near[k])] = ("bounce", e + rng.uniform(.05, .3)); k += 1
    roles[id(near[k])] = ("fling", e + rng.uniform(-.05, .15)); k += 1

def oddcurve(u):
    """flip open (0.17), slam shut (0.14), flip open again (0.2) + wobble"""
    a = np.zeros_like(u)
    m1 = u < .17; a[m1] = 100 * (1 - (1 - u[m1] / .17) ** 2)
    m2 = (u >= .17) & (u < .31); a[m2] = 100 * (1 - ((u[m2] - .17) / .14) ** 2)
    m3 = u >= .31; a[m3] = open_curve(u[m3] - .31, .2, 7)
    return a

for g in G:
    g["dec"] = None
    if g["odd"]:
        # hand-made schedule: (start, kind, length) ; kinds: D double-open, O open, H hold-open, C close, R rest
        e1, e2 = EV
        segs = [(e1, "D", .51), (e1 + .51, "H", .95), (e1 + 1.46, "C", .31), (e1 + 1.77, "R", .62),
                (e1 + 2.39, "O", .36), (e1 + 2.75, "H", 1.25), (e1 + 4.0, "C", .30), (e1 + 4.3, "R", e2 - e1 - 4.3),
                (e2, "D", .51), (e2 + .51, "H", 1.1), (e2 + 1.61, "C", .32), (e2 + 1.93, "R", .7),
                (e2 + 2.63, "O", .34), (e2 + 2.97, "H", 1.05), (e2 + 4.02, "C", .29), (e2 + 4.31, "R", LOOP + e1 - e2 - 4.31)]
        assert abs(segs[-1][0] + segs[-1][2] - (e1 + LOOP)) < 1e-6 and segs[-1][2] > .3 and segs[7][2] > .3
        a = np.zeros(NS); g["opens"], g["closes"], g["bnc"] = [], [], []
        for (t0, kd, Ld) in segs:
            idx = (int(round((t0 % LOOP) * RES)) + np.arange(int(round(Ld * RES)))) % NS
            u = np.arange(len(idx)) / RES
            if kd == "D": a[idx] = oddcurve(u); g["opens"].append(t0 % LOOP)
            elif kd == "O": a[idx] = open_curve(u, Ld, 6); g["opens"].append(t0 % LOOP)
            elif kd == "H": a[idx] = AOPEN
            elif kd == "C": a[idx] = AOPEN * (1 - (u / Ld) ** 2); g["closes"].append((t0 + Ld) % LOOP)
            else: a[idx] = 0
        g["a"] = a
        g["dec"] = "odd"
        continue
    ro = roles.get(id(g))
    if ro is None: build(g)
    elif ro[0] == "open": build(g, pin_open=ro[1]); g["dec"] = "open"
    elif ro[0] == "bounce": build(g, bounce_at=ro[1]); g["dec"] = "bounce"
    else: build(g, fling_at=ro[1]); g["dec"] = "fling"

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
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH LAPTOP"), os.environ.get("L2", "OPENS TWICE?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.88, .52, .19), (.48, .25, .08)
ALU_HI, ALU, ALU_LO = (.90, .87, .82), (.72, .69, .64), (.44, .41, .37)
WAL, WAL_HI, WAL_LO = (.36, .22, .12), (.52, .34, .19), (.18, .11, .06)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            yy = row_y(r)
            text(c, str(r + 1), col_x(0) - CP / 2 - 6, yy - 4, F_AX, AMBER, .9, align="right")
            for (ia, ib) in ((0, NC // 2 - 1), (NC // 2, NC - 1)):
                xa, xb = col_x(ia) - CP / 2 + 6, col_x(ib) + CP / 2 - 6
                dy = yy + 14 * SC
                # desk top (walnut) seen from above-front
                c.drawRRect(rr(xa, dy - 16, xb, dy + 10, 4), lin(0, dy - 16, 0, dy + 10, [WAL_LO, WAL, WAL_HI]))
                c.drawRect(skia.Rect(xa, dy + 10, xb, dy + 15), P_(WAL_LO))
                c.drawLine(xa + 3, dy - 15.5, xb - 3, dy - 15.5, S_(WAL_HI, .5, 1))
    return s.makeImageSnapshot()

def draw_laptop(c, g, t):
    cx, cy = g["x"], g["y"] + 10 * SC
    a = math.radians(samp(g["a"], t))
    yf = cy                       # front-bottom edge of the base
    yb = cy - TH - KZ * D         # hinge line (back edge of the top face)
    # shadow
    c.drawOval(skia.Rect(cx - LW - 4, yf - 4, cx + LW + 4, yf + 5), P_((0, 0, 0), .35))
    # base front edge + top face
    c.drawRRect(rr(cx - LW, yf - TH, cx + LW, yf, 2.5), lin(0, yf - TH, 0, yf, [ALU, ALU_LO]))
    c.drawRect(skia.Rect(cx - LW, yb, cx + LW, yf - TH), lin(0, yb, 0, yf - TH, [ALU_LO, ALU, ALU_HI]))
    # keyboard + trackpad
    ky0, ky1 = yb + 3, yb + (yf - TH - yb) * .62
    c.drawRect(skia.Rect(cx - LW + 7, ky0, cx + LW - 7, ky1), P_((.14, .12, .11)))
    for kr in range(4):
        yy = ky0 + 1.5 + kr * (ky1 - ky0 - 2) / 4
        c.drawLine(cx - LW + 9, yy + 1.5, cx + LW - 9, yy + 1.5, S_((.32, .29, .26), .9, 1.6))
    c.drawRect(skia.Rect(cx - 12, ky1 + 2, cx + 12, yf - TH - 2), P_(ALU_LO, .7))
    # lid: far edge Y offset relative to hinge
    dY = L * (KZ * math.cos(a) - math.sin(a))
    yt = yb + dY
    if dY > 0:
        # outer face visible (lid more or less shut)
        c.drawRRect(rr(cx - LW, yb, cx + LW + 0.0, yt, 3), lin(0, yb, 0, yt, [ALU_HI, ALU, ALU_LO]))
        if dY > 6:
            c.drawCircle(cx, (yb + yt) / 2, min(5, dY * .22), P_(AMB, .95))
        c.drawRRect(rr(cx - LW, yb, cx + LW, yt, 3), S_(ALU_LO, .8, 1))
    else:
        h = -dY
        op = min(1, h / (L * .9))
        # bezel
        c.drawRRect(rr(cx - LW, yt, cx + LW, yb, 3), lin(0, yt, 0, yb, [(.10, .09, .08), (.18, .16, .14)]))
        # glowing screen
        sx0, sx1 = cx - LW + 5, cx + LW - 5
        sy0, sy1 = yt + 4 * h / L, yb - 3 * h / L
        if sy1 - sy0 > 2:
            c.drawRect(skia.Rect(sx0, sy0, sx1, sy1),
                       lin(0, sy0, 0, sy1, [mixc((.2, .15, .1), CRM_HI, op), mixc((.15, .1, .06), AMB_HI, op)]))
            # a few 'window' lines that stretch with the screen
            for q, wq in ((.22, .7), (.42, .5), (.62, .62), (.80, .35)):
                yy = sy0 + (sy1 - sy0) * q
                c.drawLine(sx0 + 6, yy, sx0 + 6 + (sx1 - sx0 - 12) * wq, yy, S_(AMB_LO, .55 * op, max(1, 2.4 * h / L)))
        c.drawRRect(rr(cx - LW, yt, cx + LW, yb, 3), S_(ALU, .9, 1.6))
        if op > .4:
            c.drawRect(skia.Rect(cx - LW - 6, sy0 - 4, cx + LW + 6, yb + 6), P_(AMB_HI, .05 * op))
    # hinge
    c.drawLine(cx - LW + 4, yb, cx + LW - 4, yb, S_(ALU_LO, 1, 2))

def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 500, F_AX, AMBER, .9)
        for g in G:
            draw_laptop(c, g, t)
        yb = 1576
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 28, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 26, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1638, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def clap():
    n = int(.18 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 45) * .6 + bp(_cr.standard_normal(n), 900, 4000) * np.exp(-t * 90)
    return s * np.minimum(1, t * 4000)
def ding(f0, bright=False):
    n = int(.5 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .3 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 14)
    return s * np.minimum(1, t * 600)
def hinge():
    n = int(.06 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 2500, 6000) * np.exp(-t * 120)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(7 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        a = g["a"]
        # ding when the lid passes 60 deg going up; clap when it reaches ~0 going down from > 8
        up = np.nonzero((a[:-1] < 60) & (a[1:] >= 60))[0]
        for kk in up:
            tk = (kk + 1) / RES
            br = g["odd"] and any(0.25 < (tk - e) % LOOP < .7 for e in EV)
            evs.append((tk, "ding", f0, br, g["x"]))
        dn = np.nonzero((a[:-1] > .5) & (a[1:] <= .5))[0]
        for kk in dn:
            evs.append(((kk + 1) / RES, "clap", 0, False, g["x"]))
        for b in g.get("bnc", []):
            evs.append((b + .02, "hinge", 0, False, g["x"]))
    alld = np.sort([e[0] for e in evs if e[1] == "ding"])
    allc = np.sort([e[0] for e in evs if e[1] == "clap"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"ding": lambda: ding(p, br), "clap": clap, "hinge": hinge}[kind]()
        arr = alld if kind == "ding" else allc
        dens = np.searchsorted(arr, t0 + .07) - np.searchsorted(arr, t0 - .07)
        gain = {"ding": .07, "clap": .22, "hinge": .04}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 900) * .004   # faint office room tone
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "laptops; odd", ODD, "EV", EV)
    print("decoys:", [(g["lab"], g["dec"]) for g in G if g["dec"] and g["dec"] != "odd"])
    for e in EV:
        for d in (0.1, 0.25, 0.4):
            k = int((e + d) * RES)
            mov = [g["lab"] for g in G if abs(g["a"][(k + 3) % NS] - g["a"][k - 3]) > 3]
            print(f"t={e + d:.2f}: lids moving {len(mov)}")
    print("open fraction", round(float(np.mean([np.mean(g["a"] > 50) for g in G])), 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_laptops.mp4"))
