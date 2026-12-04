"""SPOT IT v3 (10:00, 2026-12-04): WHICH CASH DRAWER / OPENS TWICE?
64 identical vintage cash registers (cream key deck with amber keys, a display tower with a pop-up amber price tab,
a brass base whose cash drawer springs out to the right, full of green notes and brass coins), seen side-on, laid out
on WAVY CHECKOUT COUNTERS: 8 columns A-H x 8 rows, every counter (walnut top, dark front) follows the same gentle
wave. Letters on top, numbers on the left.
Every register runs non-stop: three keys light up one by one (soft key ticks), the drawer SPRINGS OUT (0.1 s, a
little overshoot, the register recoils, the price tab pops up, a bell), hangs open 0.45-0.85 s, is pushed shut
(0.2 s, a thunk) with a small bounce and rests; 3-4 sales per 12 s loop, random phase, +-25% speed.
DECOYS are pushed shut at the odd one's moments with a big legal rebound (the drawer bounces 45-60% back out and
closes again: one opening).
ONE register (ODD) opens twice: twice per loop, right after its drawer springs out, it snaps shut and springs fully
out AGAIN (0.28 s extra, the price tab and the bell both go twice). Rule type: TWICE.
Sound: a small bell + drawer rattle + coin jingle per opening (pentatonic by row, panned by x, density-normalised), a
thunk per shut, soft key ticks; the odd one's second bell is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_tills.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tills"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
CP = 104.0
RP = 124.0
X0 = float(os.environ.get("X0", "184"))
Y0 = float(os.environ.get("Y0", "642"))        # counter line of row 1
WAVE = float(os.environ.get("WAVE", "9"))
SC = float(os.environ.get("SC", "0.95"))
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.1,9.1").split(",")]
XH = float(os.environ.get("XH", "0.08")); XC = float(os.environ.get("XC", "0.10"))
DOUT = 36.0                                     # drawer travel (units)
rng = np.random.default_rng(int(os.environ.get("SEED", "1204")))

def col_x(i): return X0 + i * CP
def wave(x): return WAVE * math.sin(2 * math.pi * (x - X0) / 470.0 + .6)
def row_y(r): return Y0 + r * RP

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4, 4]))
        P = LOOP / k
        sp = rng.uniform(.8, 1.25)
        To = .10 * sp
        H = rng.uniform(.35, .6) * sp
        x = col_x(i)
        G.append(dict(lab=lab, odd=lab == ODD, x=x, y=row_y(r) + wave(x), r=r, i=i, k=k, P=P, To=To, H=H,
                      Tc=.2 * sp, B=.2, ph=rng.uniform(0, LOOP), extra=set(), dec=False,
                      amp={c: (rng.uniform(.18, .28) if rng.random() < .12 else rng.uniform(.05, .12)) for c in range(k)}))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=3, P=4.0, To=.10, H=.45, Tc=.2, B=.2)
ODDG["amp"] = {c: .08 for c in range(3)}
ODDG["ph"] = (EV[0] - 0.0) % LOOP              # the pop starts at EV
for c in range(ODDG["k"]):
    st = (ODDG["ph"] + c * ODDG["P"]) % LOOP
    if any(min(abs(st - e), LOOP - abs(st - e)) < .05 for e in EV): ODDG["extra"].add(c)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 0 and abs(g["i"] - ODDG["i"]) <= 0)]
for n, j in enumerate(rng.permutation(len(cand))[:2 * NDEC]):
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.15, .25)
    g["ph"] = (e - (g["To"] + g["H"]) - g["Tc"]) % LOOP          # its SHUT lands at e, then the rebound
    g["amp"][0] = rng.uniform(.45, .6); g["B"] = .30
    g["dec"] = True

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def eout(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3

def state(g, t):
    """(drawer out 0..1+, recoil px, keys lit 0..3). Seamless over LOOP."""
    v = (t - g["ph"]) % LOOP
    c = int(v // g["P"]); u = v - c * g["P"]
    To, H, Tc, B = g["To"], g["H"], g["Tc"], g["B"]
    pre = g["P"] - u                                   # time to the next pop (key presses)
    keys = 0 if pre > .6 else (1 if pre > .4 else (2 if pre > .2 else 3))
    if u < To:
        return 1.06 * eout(u / To), 0.0, 3
    s = u - To
    rc = -3.0 * math.exp(-s * 11) * math.sin(s * 55)
    if c in g["extra"]:
        if s < XH: return 1 + .06 * math.cos(s * 30), rc, 3
        if s < XH + XC: return 1 - ((s - XH) / XC) ** 2, rc, 3
        if s < XH + XC + To: return 1.06 * eout((s - XH - XC) / To), 0.0, 3
        s -= XH + XC + To
        rc = -3.0 * math.exp(-s * 11) * math.sin(s * 55)
    if s < H: return 1 + .06 * math.exp(-s * 10) * math.cos(s * 30), rc, 0
    s2 = s - H
    if s2 < Tc: return 1 - (s2 / Tc) ** 2, 0.0, 0
    s3 = s2 - Tc
    sh = 2.2 * math.exp(-s3 * 12) * math.sin(s3 * 60)
    A = g["amp"][c]
    if s3 < B: return A * math.sin(math.pi * s3 / B), sh, keys
    return 0.0, sh, keys

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, a=1.0):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH CASH DRAWER", "OPENS TWICE?"
def fit(s, size):
    while size > 60:
        f = font(TF_BOLD, size)
        if sum(f.measureText(ch) for ch in s) + len(s) < 860: return f
        size -= 2
    return font(TF_BOLD, size)
F_Q1 = fit(L1, 84); F_Q2 = F_Q1
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .90), (.92, .86, .74), (.60, .53, .42)
WAL_HI, WAL, WAL_LO = (.80, .52, .28), (.58, .34, .16), (.32, .18, .08)
BRASS, BRASS_HI, BRASS_LO = (.84, .66, .34), (1, .90, .62), (.46, .34, .16)
NOTE, NOTE_HI = (.36, .55, .36), (.62, .78, .58)
DARK = (.10, .09, .08)

def path(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 4: p.quadTo(*q)
        else: p.lineTo(*q)
    if close: p.close()
    return p

# canonical register facing right; origin = counter top under its centre; units before SC
DECK = path([(-36, -36), (30, -36), (16, -64), (-36, -68)])
TOWER = skia.RRect.MakeRectXY(skia.Rect(-33, -88, -8, -66), 4, 4)
WIN = skia.Rect(-29, -83, -12, -72)
KEYS = [(-24 + 13 * j + 4 * rr, -45 - 11 * rr) for rr in range(2) for j in range(3)]
KEY_ORDER = [4, 0, 2]
NOTES = [(0, 13), (10, 15), (20, 12)]

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xl, xr = 104, 976
        xs = np.linspace(xl, xr, 120)
        for r in range(NR):
            top = path([(x, row_y(r) + wave(x)) for x in xs] + [(xr, row_y(r) + wave(xr) + 15), (xl, row_y(r) + wave(xl) + 15)])
            c.drawPath(top, lin(0, row_y(r) - 10, 0, row_y(r) + 30, [(.20, .16, .13), (.09, .08, .07)]))
            band = path([(x, row_y(r) + wave(x)) for x in xs] + [(x, row_y(r) + wave(x) + 7) for x in xs[::-1]])
            c.drawPath(band, P_(WAL))
            p = skia.Path(); p.moveTo(xs[0], row_y(r) + wave(xs[0]))
            for x in xs[1:]: p.lineTo(x, row_y(r) + wave(x))
            c.drawPath(p, S_(WAL_HI, .8, 1.4))
            p = skia.Path(); p.moveTo(xs[0], row_y(r) + wave(xs[0]) + 7)
            for x in xs[1:]: p.lineTo(x, row_y(r) + wave(x) + 7)
            c.drawPath(p, S_(BRASS, .45, 1.2))
    return s.makeImageSnapshot()

def draw_drawer(c, d, ghost=None):
    xo = 30 + DOUT * d                                # drawer front x
    if ghost is not None:
        c.drawRect(skia.Rect(30, -40, xo + 6, -2), P_(BRASS_HI, ghost)); return
    if d > .02:
        c.save(); c.clipRect(skia.Rect(30, -60, xo, 0))
        for k_, (dx, h) in enumerate(NOTES):          # banknotes standing up in the tray
            x = xo - 33 + dx
            c.drawRect(skia.Rect(x, -34 - h, x + 10, -30), P_(NOTE if k_ % 2 else NOTE_HI))
            c.drawOval(skia.Rect(x + 2.5, -31 - h * .75, x + 7.5, -33 - h * .25), P_((.85, .95, .80), .55))
        c.drawRect(skia.Rect(30, -36, xo, -2), lin(0, -36, 0, -2, [BRASS_HI, BRASS, BRASS_LO]))
        for k_ in range(3):
            c.drawCircle(xo - 28 + 10 * k_, -37, 3.6, P_((1, .86, .45)))
        c.restore()
    c.drawRect(skia.Rect(xo, -38, xo + 6, -2), lin(xo, 0, xo + 6, 0, [BRASS_HI, BRASS]))
    c.drawCircle(xo + 8, -20, 3.6, P_(BRASS_HI))

def draw_till(c, g, t, ghost=None):
    d, rc, keys = state(g, t)
    c.save()
    c.translate(g["x"] - 17 + rc, g["y"])
    c.scale(SC, SC)
    if ghost is not None:
        draw_drawer(c, d, ghost); c.restore(); return
    c.drawOval(skia.Rect(-40, -3, 40 + DOUT * max(0, d), 4), P_((0, 0, 0), .45))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-36, -38, 31, 0), 3, 3), lin(-36, 0, 31, 0, [WAL_LO, WAL, WAL_HI, WAL], [0, .3, .8, 1]))
    draw_drawer(c, d)
    c.drawPath(DECK, lin(-36, -68, 30, -36, [CRM_HI, CRM, CRM_LO]))
    c.drawPath(DECK, S_(BRASS_LO, .5, 1))
    lit = KEY_ORDER[:keys]
    for k_, (kx, ky) in enumerate(KEYS):
        on = k_ in lit
        c.drawCircle(kx, ky + (1.5 if on else 0), 5.0, P_(AMBER if on else (.50, .38, .22)))
        if on: c.drawCircle(kx, ky + 1.5, 8, P_(AMBER, .25))
    tab = min(1.0, max(0.0, d * 1.25))
    ty = -88 - 18 * tab
    c.drawRect(skia.Rect(-28, ty, -13, -86), lin(0, ty, 0, -86, [AMBER, (.70, .42, .16)]))
    c.drawRect(skia.Rect(-28, ty, -13, ty + 3), P_((1, .85, .55)))
    c.drawRRect(TOWER, lin(-33, 0, -8, 0, [CRM_LO, CRM_HI, CRM]))
    c.drawRect(WIN, P_(DARK))
    glow_ = .35 + .65 * tab
    for k_ in range(3):
        c.drawRect(skia.Rect(-27 + 5.3 * k_, -80, -23.5 + 5.3 * k_, -75), P_(AMBER, glow_))
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q1, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q2, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i) - 17, 512, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 117, row_y(r) + wave(X0) - 42, F_AX, AMBER, .9)
        for g in sorted(G, key=lambda g: (g["r"], -g["i"])):
            d0 = state(g, t)[0]; d1 = state(g, t - .5 / FPS)[0]
            if abs(d0 - d1) > .16:
                for k_, al in ((.66, .14), (.33, .26)):
                    draw_till(c, g, t - k_ / FPS, ghost=al)
            draw_till(c, g, t)
        yb = 1574
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 35, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 33, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1642, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def ding(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.9 * SR); t = np.arange(n) / SR
    b = 1.03 if bright else 1.0
    bell = (np.sin(2 * np.pi * f0 * 2 * b * t) + .4 * np.sin(2 * np.pi * f0 * 5.4 * b * t) * np.exp(-t * 6)) * np.exp(-t * 4.5) * .16
    slide = bp(rg.standard_normal(n), 900, 4000) * np.exp(-t * 28) * .22
    jingle = np.zeros(n)
    for k in range(4):
        o = int(rg.uniform(.02, .16) * SR)
        m = n - o
        jingle[o:] += np.sin(2 * np.pi * rg.uniform(3800, 6200) * t[:m]) * np.exp(-t[:m] * 40) * .05
    return (bell + slide + jingle) * np.minimum(1, t * 3000)
def thunk(seed):
    rg = np.random.default_rng(seed)
    n = int(.3 * SR); t = np.arange(n) / SR
    return (bp(rg.standard_normal(n), 400, 2200) * np.exp(-t * 60) * .4 + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 28) * .5) * np.minimum(1, t * 3000)
def tick(seed):
    rg = np.random.default_rng(seed)
    n = int(.05 * SR); t = np.arange(n) / SR
    return bp(rg.standard_normal(n), 2500, 7000) * np.exp(-t * 160) * .25

def events(g):
    ev = []
    for c_ in range(g["k"]):
        t0 = g["ph"] + c_ * g["P"]
        for kk in (.6, .4, .2): ev.append(("tick", (t0 - kk) % LOOP))
        ev.append(("ding", t0 % LOOP))
        sh = 0.0
        if c_ in g["extra"]:
            sh = XH + XC + g["To"]
            ev.append(("thunk", (t0 + g["To"] + XH + XC) % LOOP))
            ev.append(("ding2", (t0 + g["To"] + XH + XC) % LOOP))
        ev.append(("thunk", (t0 + g["To"] + sh + g["H"] + g["Tc"]) % LOOP))
        if g["amp"][c_] > .3:
            ev.append(("thunk_s", (t0 + g["To"] + sh + g["H"] + g["Tc"] + g["B"]) % LOOP))
    return ev

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, e) for k, g in enumerate(G) for e in events(g)]
    et = np.array([e[1][1] for e in ev])
    for k, (kind, t0) in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .12) | (np.abs(et - t0) > LOOP - .12)).sum()))
        f0 = 523.25 * 2 ** ((PENTA[g["r"] % 5] + 12 * (g["r"] // 5)) / 12)
        sd = k * 131 + int(t0 * 977)
        if kind == "ding": m.add(ding(sd, f0), t0, .55 / dens, g["x"])
        elif kind == "ding2": m.add(ding(sd, f0, bright=True), t0, .55 / dens, g["x"])
        elif kind == "thunk": m.add(thunk(sd), t0, .45 / dens, g["x"])
        elif kind == "thunk_s": m.add(thunk(sd) * .4, t0, .45 / dens, g["x"])
        else: m.add(tick(sd), t0, .25 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 60, 400) * .008
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "tills; odd", ODD, "extra cycles", ODDG["extra"])
    print("decoys:", sorted((g["lab"], round((g["ph"] + g["To"] + g["H"] + g["Tc"]) % LOOP, 2)) for g in G if g["dec"]))
    mv = [np.mean([abs(state(g, t)[0] - state(g, t + 1 / 30)[0]) > .01 or state(g, t)[0] > .5 for g in G]) for t in np.arange(0, 12, .25)]
    print("fraction moving/open", round(min(mv), 2), round(max(mv), 2))
    print("seam", max(abs(state(g, 0)[0] - state(g, LOOP)[0]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_tills.mp4"))
