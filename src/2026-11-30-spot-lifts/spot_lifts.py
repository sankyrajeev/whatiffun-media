"""SPOT IT v3 (10:00, 2026-11-30): WHICH LIFT / OPENS TWICE?
72 identical lifts (brass frame, champagne-steel sliding doors, a warm amber cabin behind them, a little amber
arrow lamp above) on the floors of a HOTEL LIFT TOWER: 8 columns A-H in four banks of two shafts, 9 floors (rows);
letters on top, numbers on the left.
Every lift runs non-stop: the doors slide open, hold, slide shut and rest shut, 3-4 times per 12 s loop, random
phase and ±25% speed. A few DECOYS shut with a little safety-edge rebound (the doors bounce ~20% open and close
again: legal, they never open fully).
ONE lift (ODD) opens twice: twice per loop it shuts and immediately slides FULLY open again for a split second.
Rule type: TWICE.  Sound: a soft lift ding when doors open (pentatonic by floor, panned by x, density-normalised),
a soft rubber thunk on every close, a faint door hiss, a quiet lobby hum; the odd lift's ding is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_lifts.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lifts"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 9
CP = float(os.environ.get("CP", "96"))     # column pitch inside a bank
BG = float(os.environ.get("BG", "16"))     # extra gap between banks
RP = float(os.environ.get("RP", "105"))    # floor pitch
FW, FH = 88.0, 91.0                        # frame size
DW, DH = 74.0, 77.0                        # door opening
Y0 = 548.0                                 # top of floor 1 cell
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "6"))
EV = [float(x) for x in os.environ.get("EV", "5.2,9.2").split(",")]   # odd's double-open moments (close end)
XO = float(os.environ.get("XO", "0.24")); XC = float(os.environ.get("XC", "0.30"))  # odd extra open / close
rng = np.random.default_rng(int(os.environ.get("SEED", "3011")))

TW = NC * CP + (NC // 2 - 1) * BG
X0 = 552 - TW / 2 + CP / 2
def col_x(i): return X0 + i * CP + (i // 2) * BG
def row_y(r): return Y0 + r * RP + RP / 2   # centre of the cell

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4]))
        P = LOOP / k
        rest = rng.uniform(.85, 1.35); hold = rng.uniform(.35, .85)
        T = (P - rest - hold) / 2
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i, k=k, P=P, T=T, hold=hold,
                      ph=rng.uniform(0, LOOP), extra=set(), bounce=set()))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=3, P=4.0, T=.72, hold=.7)
ODDG["ph"] = (EV[0] - (2 * ODDG["T"] + ODDG["hold"])) % LOOP

def cyc_end(g, c): return (g["ph"] + c * g["P"] + 2 * g["T"] + g["hold"]) % LOOP
for c in range(ODDG["k"]):
    if any(abs(cyc_end(ODDG, c) - e) < .05 for e in EV): ODDG["extra"].add(c)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
for n, j in enumerate(rng.permutation(len(cand))[:NDEC]):     # decoys: safety bounce at the odd one's moments
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.25, .25)
    g["ph"] = (e - (2 * g["T"] + g["hold"])) % LOOP
    g["bounce"].add(0)
    if rng.random() < .5: g["bounce"].add(int(rng.integers(1, g["k"])))
    g["dec"] = True

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)

def opening(g, t):
    """0 = shut, 1 = fully open. Seamless over LOOP."""
    v = (t - g["ph"]) % LOOP
    c = int(v // g["P"]); u = v - c * g["P"]
    T, hold = g["T"], g["hold"]
    if u < T: return ease(u / T)
    if u < T + hold: return 1.0
    if u < 2 * T + hold: return 1 - ease((u - T - hold) / T)
    s = u - (2 * T + hold)
    if c in g["extra"]:
        if s < XO: return .96 * ease(s / XO)
        if s < XO + XC: return .96 * (1 - ease((s - XO) / XC))
    if c in g["bounce"] and s < .42:
        return .21 * math.sin(math.pi * s / .42) ** 2
    return 0.0

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH LIFT", "OPENS TWICE?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

AMB_HI, AMB, AMB_LO = (1.0, .82, .50), (.90, .58, .20), (.55, .30, .09)
CRM = (.96, .91, .82)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
STEEL = [(.50, .46, .40), (.80, .75, .66), (.93, .89, .81), (.70, .65, .57), (.46, .42, .37)]

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for b in range(NC // 2):
            xa = col_x(2 * b) - CP / 2 + 3; xb = col_x(2 * b + 1) + CP / 2 - 3
            # tower face: dark warm stone with a soft vertical sheen
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, Y0 - 4, xb, Y0 + NR * RP + 4), 6, 6),
                        lin(xa, 0, xb, 0, [(.09, .07, .055), (.15, .115, .085), (.09, .07, .055)]))
            for r in range(NR):
                yb = Y0 + (r + 1) * RP
                c.drawRect(skia.Rect(xa, yb - 9, xb, yb - 1), lin(0, yb - 9, 0, yb - 1, [(.40, .25, .14), (.22, .13, .07)]))
                c.drawLine(xa, yb - 9, xb, yb - 9, S_((.70, .48, .30), .5, 1.0))
            for r in range(NR):
                for i in (2 * b, 2 * b + 1):
                    x, y = col_x(i), row_y(r) - 2
                    fr = skia.Rect(x - FW / 2, y - FH / 2 + 6, x + FW / 2, y + FH / 2 - 2)
                    c.drawRRect(skia.RRect.MakeRectXY(fr.makeOffset(0, 2), 4, 4), P_((0, 0, 0), .35))
                    c.drawRRect(skia.RRect.MakeRectXY(fr, 4, 4), lin(fr.left(), fr.top(), fr.right(), fr.bottom(),
                                                                      [BRASS_HI, BRASS, BRASS_LO]))
                    # indicator plate
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 13, fr.top() - 15, x + 13, fr.top() - 3), 3, 3),
                                P_((.07, .05, .04)))
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 13, fr.top() - 15, x + 13, fr.top() - 3), 3, 3),
                                S_(BRASS_LO, 1, 1.2))
    return s.makeImageSnapshot()

def door_rect(g):
    x, y = g["x"], g["y"] - 2
    return skia.Rect(x - DW / 2, y - FH / 2 + 6 + (FH - 4 - DH) / 2 + 2, x + DW / 2, y + FH / 2 - 2 - 4)

def draw_lift(c, g, t):
    o = opening(g, t)
    R = door_rect(g); x = g["x"]
    # cabin (seen through the opening)
    c.drawRect(R, lin(0, R.top(), 0, R.bottom(), [(.22, .13, .06), (.30, .18, .08)]))
    if o > .01:
        c.save(); c.clipRect(R)
        gw = R.width() * o
        lit = skia.Rect(x - gw / 2 - 6, R.top(), x + gw / 2 + 6, R.bottom())
        c.drawRect(lit, lin(0, R.top(), 0, R.bottom(), [(1, .86, .56), AMB, (.62, .34, .12)], [0, .55, 1]))
        c.drawRect(skia.Rect(R.left(), R.bottom() - 12, R.right(), R.bottom()), P_((.35, .2, .09), .9))   # floor
        c.drawLine(R.left() + 6, R.centerY() + 6, R.right() - 6, R.centerY() + 6, S_(BRASS_HI, .85, 2.4))   # handrail
        c.drawRect(skia.Rect(x - 16, R.top() + 8, x + 16, R.centerY() - 2), P_((1, .95, .82), .22))           # mirror
        c.restore()
        # light spilling onto the floor slab
        c.drawOval(skia.Rect(x - 6 - 30 * o, R.bottom() + 1, x + 6 + 30 * o, R.bottom() + 9),
                   rad(x, R.bottom() + 5, 40, [(1, .8, .45), (1, .7, .3)], [.45 * o, 0]))
    # doors
    hw = R.width() / 2
    dw = hw * (1 - o)
    c.save(); c.clipRect(R)
    for sx in (-1, 1):
        if sx < 0: d = skia.Rect(R.left() - (hw - dw) + 0, R.top(), x - (hw - dw), R.bottom())
        else: d = skia.Rect(x + (hw - dw), R.top(), R.right() + (hw - dw), R.bottom())
        c.drawRect(d, lin(d.left(), 0, d.right(), 0, STEEL))
        for k in range(1, 4):
            xx = d.left() + d.width() * k / 4
            c.drawLine(xx, d.top() + 3, xx, d.bottom() - 3, S_((1, 1, 1), .07, 1))
        ex = d.right() if sx < 0 else d.left()
        c.drawLine(ex, d.top(), ex, d.bottom(), S_((.25, .2, .15), .9, 1.6))
    c.restore()
    c.drawRect(R, S_((.30, .22, .12), 1, 1.5))
    # arrow lamp: lit while the doors are open
    lamp = min(1.0, o * 2.2)
    yy = R.top() - 15
    p = skia.Path(); p.moveTo(x, yy - 5); p.lineTo(x + 6, yy + 3); p.lineTo(x - 6, yy + 3); p.close()
    c.drawPath(p, P_((.35, .24, .12)))
    if lamp > 0:
        c.drawCircle(x, yy, 14, rad(x, yy, 14, [(1, .75, .35), (1, .6, .2)], [.5 * lamp, 0]))
        c.drawPath(p, P_((1, .84, .5), lamp))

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
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 530, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), col_x(0) - CP / 2 - 22, row_y(r) + 10, F_AX, AMBER, .9)
        for g in G: draw_lift(c, g, t)
        yb = 1558
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 40, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 38, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def ding(f0, bright=False):
    n = int(.9 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 6)
         + .18 * np.sin(2 * np.pi * 4.07 * f * t) * np.exp(-t * 10))
    return s * np.exp(-t * 4.5) * np.minimum(1, t * 600) * .32
def thunk(seed):
    rg = np.random.default_rng(seed)
    n = int(.1 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 45) * .6 + bp(rg.standard_normal(n), 200, 1200) * np.exp(-t * 80) * .3
    return s * np.minimum(1, t * 3000)
def hiss(seed, d):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rg.standard_normal(n), 1500, 5000) * np.sin(np.pi * t / d) ** 2 * .035

def events(g):
    ev = []
    for c_ in range(g["k"]):
        t0 = g["ph"] + c_ * g["P"]
        ev.append(("open", t0 % LOOP, g["T"]))
        ev.append(("shut", (t0 + 2 * g["T"] + g["hold"]) % LOOP, g["T"]))
        if c_ in g["extra"]:
            ev.append(("reshut", (t0 + 2 * g["T"] + g["hold"] + XO + XC) % LOOP, XC))
        if c_ in g["bounce"]:
            ev.append(("reshut", (t0 + 2 * g["T"] + g["hold"] + .42) % LOOP, .2))
    return ev

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, e) for k, g in enumerate(G) for e in events(g)]
    et = np.array([e[1][1] for e in ev])
    for k, (kind, t0, d) in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .12) | (np.abs(et - t0) > LOOP - .12)).sum()))
        if kind == "open":
            if g["odd"] or rng.random() < .55:
                m.add(ding(note(4 + (8 - g["r"]) // 2 + (g["i"] % 3), 220.0), g["odd"]), t0, .5 / dens, g["x"])
            m.add(hiss(k * 17 + int(t0 * 31), d), t0, .6 / dens, g["x"])
        elif kind == "shut":
            m.add(hiss(k * 19 + int(t0 * 37), d), (t0 - d) % LOOP, .5 / dens, g["x"])
            m.add(thunk(k * 131 + int(t0 * 977)), t0, .55 / dens, g["x"])
        else:
            m.add(thunk(k * 7 + int(t0 * 97)), t0, .4 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    tt = np.arange(n) / SR
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 80, 400) * .010 + np.sin(2 * np.pi * 60 * tt) * .004   # lobby hum
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "lifts; odd", ODD, "extra cycles", ODDG["extra"])
    print("decoys:", [(g["lab"], sorted(g["bounce"])) for g in G if g.get("dec")])
    print("T range", round(min(g["T"] for g in G), 2), round(max(g["T"] for g in G), 2))
    mv = [np.mean([abs(opening(g, t) - opening(g, t + 1 / 30)) > .004 for g in G]) for t in np.arange(0, 12, .25)]
    print("fraction moving", round(min(mv), 2), round(max(mv), 2))
    for e in EV:
        print("at", e, "moving", round(np.mean([abs(opening(g, e + .1) - opening(g, e + .13)) > .004 for g in G]), 2))
    print("seam", max(abs(opening(g, 0) - opening(g, LOOP)) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_lifts.mp4"))
