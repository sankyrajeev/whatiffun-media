"""SPOT IT v3 (15:00, 2026-11-29): WHICH CEILING FAN / SPINS BACKWARDS?
63 identical ceiling fans seen from below (three broad walnut blades, one cream-tipped, a faint air swish trailing each, on brass irons, a cream motor cap, a warm amber lamp
bowl), each centred in its own square panel of a COFFERED CEILING (7 columns A-G x 9 rows, walnut beams between the
panels); letters on top, numbers on the left.
Every fan turns clockwise non-stop, 6-10 whole turns per 12 s loop (+-25% speed jitter) from a random angle.
Now and then a fan is legally slowed (as if switched off and on): it coasts to a near stop and picks up again, forwards.
ONE fan (ODD) twice per loop SPINS BACKWARDS: it slows, swings ~a third of a turn anticlockwise for ~0.6 s, then
carries on clockwise. At each of those moments 5 decoys do the legal slow-down.
Rule type: WRONG WAY as a brief reversal.  Sound: a soft loose-blade tick once per turn (panned by x,
density-normalised), a quiet room-air bed, a soft motor sigh at every slow-down; the odd fan's sigh is a touch
brighter (subtle). 12 s seamless loop.  Reproduce: python3 spot_fans.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/fans"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "118"))           # column pitch
RP = float(os.environ.get("RP", "108"))           # row pitch
RB = float(os.environ.get("RB", "56"))            # blade tip radius
Y0 = 588.0
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
DREV = float(os.environ.get("DREV", "1.0"))       # reversal window
WR = float(os.environ.get("WR", "1.6"))           # peak backwards speed, rev/s
BT = [float(os.environ.get("B1", "5.1")), float(os.environ.get("B2", "10.4"))]
rng = np.random.default_rng(int(os.environ.get("SEED", "2915")))

X0 = 540 + 12 - 3 * CP
def col_x(i): return X0 + i * CP
def row_y(r): return Y0 + r * RP

def W_int(u):          # integral of sin^2(pi u) du from 0..u, u in [0,1]
    u = min(1.0, max(0.0, u))
    return u / 2 - math.sin(2 * math.pi * u) / (4 * math.pi)

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i, ev=[],
                      k=int(rng.integers(6, 11)), ph=rng.uniform(0, 1)))
ODDG = [g for g in G if g["odd"]][0]
ODDG["k"] = 8
for tb in BT:
    ODDG["ev"].append(("rev", tb - DREV / 2, DREV))
    cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
    for j in rng.permutation(len(cand))[:NDEC]:
        d = rng.uniform(.7, 1.0)
        cand[j]["ev"].append(("brake", tb - d / 2 + rng.uniform(-.12, .12), d))
for g in G:            # background slow-downs so a slow fan is never rare
    if g["odd"]: continue
    if rng.random() < .45:
        d = rng.uniform(.6, 1.1); ts = rng.uniform(.4, LOOP - 1.6)
        if all(abs(ts - e[1]) > 1.5 for e in g["ev"]) and all(abs(ts + d / 2 - b) > .9 for b in BT):
            g["ev"].append(("brake", ts, d))
for g in G:            # solve base speed so the loop closes on whole turns
    def_ = sum(e[2] / 2 for e in g["ev"])
    extra = sum(WR * e[2] / 2 for e in g["ev"] if e[0] == "rev")
    g["w0"] = (g["k"] + extra) / (LOOP - def_)

def turns(g, t):
    th = g["ph"] + g["w0"] * t
    for kind_, ts, d in g["ev"]:
        a = g["w0"] + (WR if kind_ == "rev" else 0.0)
        th -= a * d * W_int((t - ts) / d)
    return th

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def rad(cx, cy, r, cols, pos=None, alphas=None):
    al = alphas or [1.0] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, al)], pos))
def lin(x0, y0, x1, y1, cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols]))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH CEILING FAN", "SPINS BACKWARDS?"
def fit(s, size, maxw=860):
    f = font(TF_BOLD, size)
    while sum(f.measureText(ch) for ch in s) + (len(s) - 1) > maxw: size -= 2; f = font(TF_BOLD, size)
    return f
F_Q = fit(L1, 84); F_Q2 = fit(L2, 84)
F_Q = F_Q2 = (F_Q2 if F_Q2.getSize() < F_Q.getSize() else F_Q)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

AMB_HI, AMB, AMB_LO = (1.0, .80, .45), (.90, .58, .20), (.60, .34, .10)
CRM = (.96, .91, .82)
BRASS = (.86, .70, .40)
WAL_HI, WAL, WAL_LO = (.62, .42, .25), (.45, .29, .16), (.28, .17, .09)

def blade_path():
    p = skia.Path()               # pointing up (-y), root at r=15, tip at RB; a broad paddle, wider at the tip
    r0, r1 = 15, RB
    p.moveTo(-7, -r0)
    p.cubicTo(-12, -r0 - 10, -18, -r1 + 18, -17, -r1 + 8)
    p.quadTo(-15, -r1 - 1, 0, -r1)
    p.quadTo(15, -r1 - 1, 17, -r1 + 8)
    p.cubicTo(18, -r1 + 18, 12, -r0 - 10, 7, -r0)
    p.close()
    return p
BLADE = blade_path()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        hx, hy = CP / 2, RP / 2
        xa, xb = col_x(0) - hx - 6, col_x(NC - 1) + hx + 6
        ya, yb = row_y(0) - hy - 6, row_y(NR - 1) + hy + 6
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, ya, xb, yb), 12, 12),
                    lin(0, ya, 0, yb, [(.30, .20, .12), (.20, .13, .07)]))                  # walnut beam grid
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, ya, xb, yb), 12, 12), S_((.66, .50, .32), .45, 1.6))
        for r in range(NR):
            for i in range(NC):
                x, y = col_x(i), row_y(r)
                a, b = hx - 6, hy - 6
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - a, y - b, x + a, y + b), 5, 5),
                            P_((.10, .075, .055)))                                            # recessed panel
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - a, y - b, x + a, y + b), 5, 5),
                            rad(x, y, a * 1.15, [(1.0, .78, .45), (.6, .4, .2), (.1, .07, .05)], [0, .45, 1],
                                [.30, .12, 0]))                                               # lamp glow
                c.drawLine(x - a + 2, y - b + 1, x + a - 2, y - b + 1, S_((0, 0, 0), .45, 2.5))   # inner shadow
                c.drawLine(x - a + 2, y + b - 1, x + a - 2, y + b - 1, S_((.75, .58, .38), .25, 1.2))
    return s.makeImageSnapshot()

def draw_fan(c, g, t):
    x, y = g["x"], g["y"]
    th = (turns(g, t) % 1.0) * 360.0
    w = (turns(g, t + 1 / 60) - turns(g, t - 1 / 60)) * 30.0          # rev/s, signed
    lag = max(-45.0, min(45.0, w * 60.0))
    for rr_, wd, al in ((RB * .80, 16, .10), (RB * .93, 6, .14)):     # air swish trailing each blade
        for k in range(3):
            a0 = th + 120 * k - 90
            sw = skia.Path(); sw.addArc(skia.Rect(x - rr_, y - rr_, x + rr_, y + rr_), a0 - 12 * (1 if lag >= 0 else -1), -lag)
            c.drawPath(sw, S_(CRM, al * min(1.0, abs(lag) / 40), wd))
    # blade shadows on the ceiling (offset, soft)
    c.save(); c.translate(x + 4, y + 6); c.rotate(th)
    sp = P_((0, 0, 0), .32); sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3))
    for k in range(3):
        c.save(); c.rotate(120 * k); c.drawPath(BLADE, sp); c.restore()
    c.restore()
    c.save(); c.translate(x, y); c.rotate(th)
    for k in range(3):
        c.save(); c.rotate(120 * k)
        c.drawPath(BLADE, lin(-17, 0, 17, 0, [WAL_HI, WAL, WAL_LO]))
        if k == 0:                                                              # one cream-tipped blade
            c.save(); c.clipPath(BLADE, doAntiAlias=True)
            c.drawRect(skia.Rect(-20, -RB - 2, 20, -RB + 11), P_(CRM, .95)); c.restore()
        c.drawPath(BLADE, S_((.15, .09, .05), .8, 1.0))
        c.drawLine(-7, -RB + 22, -7, -RB + 14, S_((1, .9, .75), .18, 2))          # grain glint
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-4.5, -29, 4.5, -9), 2, 2), P_(BRASS))   # blade iron
        c.drawCircle(0, -24, 1.8, P_((.3, .22, .12)))
        c.restore()
    c.restore()
    c.drawCircle(x, y, 17, rad(x - 4, y - 5, 20, [(1, .97, .9), CRM, (.70, .62, .50)], [0, .5, 1]))   # motor cap
    c.drawCircle(x, y, 17, S_(BRASS, .9, 2))
    c.drawCircle(x, y, 9, rad(x - 2, y - 2, 11, [(1, .95, .7), AMB_HI, AMB], [0, .4, 1]))              # lamp bowl
    c.drawCircle(x - 3, y - 3, 2.4, P_((1, 1, 1), .7))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q2, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 516, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 118, row_y(r) + 11, F_AX, AMBER, .9)
        for g in G: draw_fan(c, g, t)
        yb = 1560
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1648, F_MARK, CREAM, .42)  # mark
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def tick(seed, f0):
    rg = np.random.default_rng(seed)
    n = int(.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 90) * .25 + bp(rg.standard_normal(n), 1200, 4000) * np.exp(-t * 160) * .3)
def sigh(seed, d, bright=False):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    lo, hi = (330, 1300) if bright else (260, 1000)
    env = np.sin(np.pi * t / d) ** 2
    return bp(rg.standard_normal(n), lo, hi) * env * .30

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    ts = np.arange(0, LOOP, 1 / 1000)
    for k, g in enumerate(G):
        th = np.array([turns(g, t) for t in ts])
        cr = np.nonzero(np.floor(th[1:]) != np.floor(th[:-1]))[0]
        for j in cr: ev.append((k, ts[j], "tick"))
        for kd, t0, d in g["ev"]: ev.append((k, t0 % LOOP, kd, d))
    et = np.array([e[1] for e in ev if e[2] == "tick"])
    for e in ev:
        k, t0, typ = e[0], e[1], e[2]
        g = G[k]
        if typ == "tick":
            dens = math.sqrt(max(1, (np.abs(et - t0) < .1).sum()))
            s = tick(k * 131 + int(t0 * 977), note(4 + (8 - g["r"]) // 2 + (g["i"] % 3), 220.0)); a = .55 / dens
        else:
            s = sigh(k * 71 + int(t0 * 31), e[3], typ == "rev"); a = .28
        m.add(s, t0, a, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 700) * .012        # room air from the fans
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "fans; odd", ODD, "reverses at", BT, "w0", round(ODDG["w0"], 3))
    print("loop closes:", max(abs(turns(g, LOOP) - turns(g, 0) - g["k"]) for g in G),
          "w0 range", round(min(g["w0"] for g in G), 2), round(max(g["w0"] for g in G), 2))
    print("decoys:", sorted([(g["lab"], round(e[1] + e[2] / 2, 2)) for g in G if not g["odd"] for e in g["ev"]
                             if any(abs(e[1] + e[2] / 2 - b) < .4 for b in BT)]))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_fans.mp4"))
