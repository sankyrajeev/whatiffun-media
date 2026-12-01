"""SPOT IT v3 (13:00, 2026-12-01): WHICH DOOR TURNS / THE WRONG WAY?
60 identical hotel revolving doors (brass drum canopy with a warm light strip and a little amber lamp, four glass
wings with brass frames and push bars, a brass floor ring, a warm amber lobby glowing behind) set in a HOTEL STREET
FRONTAGE: 6 columns A-F x 10 floors of warm stone, each floor a row of doors with its own pavement line.
Every door is pushed and coasts the SAME way (front wings sweep left -> right), 6-9 pushes per 12 s loop, each a
70-150 deg shove that coasts to a stop, random phase and +-25% speed.  At each of the odd one's moments 5 DECOYS
hit their stop hard and rock back a few degrees (legal recoil) while most others are mid-push.
ONE door (ODD) turns the wrong way: twice per loop, for 0.6 s, it sweeps ~75 deg the WRONG way (front wings right ->
left), then is pushed forwards again.  Rule type: WRONG WAY.
Sound: a soft rubber-seal swish + click each time a wing passes the drum seam, a low felt whump on each push
(pentatonic by floor, panned by x, density-normalised) over a quiet lobby bed; the odd door's clicks are a touch
brighter.  12 s seamless loop.
Reproduce: python3 spot_revdoors.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/revdoors"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
CP = float(os.environ.get("CP", "140"))
RP = float(os.environ.get("RP", "96"))
GY0 = float(os.environ.get("GY0", "622"))   # ground line of floor 1
R = float(os.environ.get("RR", "60"))       # drum radius
HH = float(os.environ.get("HH", "64"))      # glass height
KT = 0.22                                   # view tilt (depth -> screen y)
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.9,10.2").split(",")]
RD = float(os.environ.get("RD", "0.6"))
RA = float(os.environ.get("RA", "75"))      # degrees backwards per reversal
rng = np.random.default_rng(int(os.environ.get("SEED", "1213")))

def col_x(i): return W / 2 + 18 + (i - (NC - 1) / 2) * CP
def gnd_y(r): return GY0 + r * RP

NS = 3600
TT = np.arange(NS) / NS * LOOP
DT = LOOP / NS
def wrap_d(t, c): return (t - c + LOOP / 2) % LOOP - LOOP / 2

def push_shape(t, t0, d):
    """coasting push: fast rise, long decay; area normalised to 1 (deg per unit amount)."""
    u = ((t - t0) % LOOP) / d
    s = np.where(u < .14, u / .14, np.clip((1 - u) / .86, 0, 1) ** 1.7)
    s = np.where(u < 1, s, 0.0)
    return s / (s.sum() * DT + 1e-9)
def bump(t, c, w):
    d = wrap_d(t, c); u = np.clip(np.abs(d) / (w / 2), 0, 1)
    b = np.where(u < 1, np.cos(np.pi * u / 2) ** 2, 0.0)
    return b / (b.sum() * DT + 1e-9)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=gnd_y(r),
                      a0=rng.uniform(0, 90), sp=rng.uniform(.75, 1.25)))
ODDG = [g for g in G if g["odd"]][0]

def make_pushes(g, avoid=()):
    ps = []; t = rng.uniform(0, LOOP)
    start = t
    while t < start + LOOP - .5:
        d = rng.uniform(1.0, 1.7) / g["sp"]
        a = rng.uniform(70, 150)
        ps.append([t % LOOP, d, a])
        t += d * rng.uniform(.5, 1.0)
    out = []
    for p in ps:
        ok = True
        for (c, before, after) in avoid:
            s = wrap_d(p[0], c)            # push start relative to c
            if -before - p[1] * .85 < s < after: ok = False
        if ok: out.append(p)
    return out

# decoys first: chosen doors end a hard push right at the odd one's moment, then recoil
cand = [g for g in G if not g["odd"] and not (abs(g["x"] - ODDG["x"]) < 1.5 * CP and abs(g["y"] - ODDG["y"]) < 1.5 * RP)]
dec = {}
for n, j in enumerate(rng.permutation(len(cand))[:NDEC * len(EV)]):
    dec[id(cand[j])] = EV[n % len(EV)] + rng.uniform(-.15, .15)
    cand[j]["dec"] = True

for g in G:
    if g["odd"]:
        avoid = [(e, .35, .45) for e in EV]
    elif g.get("dec"):
        avoid = [(dec[id(g)], .55, .35)]
    else:
        avoid = []
    g["push"] = make_pushes(g, avoid)
    if g["odd"]:
        for e in EV:
            g["push"].append([(e - 1.45) % LOOP, 1.15, rng.uniform(90, 120)])     # coast in, stops just before
            g["push"].append([(e + .32) % LOOP, 1.3, rng.uniform(100, 140)])      # pushed on again
    if g.get("dec"):
        e = dec[id(g)]
        g["push"].append([(e - 1.0) % LOOP, 1.0, rng.uniform(110, 150)])          # ends hard right at e
        g["push"].append([(e + .45) % LOOP, 1.2, rng.uniform(90, 130)])
    v = np.zeros(NS)
    for (t0, d, a) in g["push"]:
        v += a * push_shape(TT, t0, d)
    back = np.zeros(NS)
    if g["odd"]:
        for e in EV: back += RA * bump(TT, e, RD)
    if g.get("dec"):
        e = dec[id(g)]
        back += rng.uniform(7, 11) * bump(TT, e + .12, .32)
    # net angle must be a whole number of quarter turns (four identical wings) -> scale forward part
    fwd_tot = v.sum() * DT; back_tot = back.sum() * DT
    q = max(4, round((fwd_tot - back_tot) / 90))
    v *= (q * 90 + back_tot) / fwd_tot
    vel = v - back                                  # deg/s, + = front wings sweep left->right
    g["vel"] = vel
    g["ang"] = g["a0"] + np.concatenate([[0], np.cumsum(vel[:-1])]) * DT
    g["turn"] = vel.sum() * DT

def ang(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    a = g["ang"][k]; b = g["ang"][(k + 1) % NS] + (g["turn"] if k + 1 == NS else 0)
    return a + (b - a) * f
def velo(g, t): return g["vel"][int((t % LOOP) / LOOP * NS) % NS]

# ---------------- look ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1 = os.environ.get("L1", "WHICH DOOR TURNS")
L2 = os.environ.get("L2", "THE WRONG WAY?")
F_Q = font(TF_BOLD, float(os.environ.get("QS", "84")))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30); F_LAB = font(TF_SB, 15)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM = (.96, .90, .78)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
STONE_A, STONE_B = (.17, .12, .085), (.21, .15, .10)

def P(cx, gy, x, z, h): return (cx + x, gy - h + KT * z)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2 + 4, col_x(NC - 1) + CP / 2 - 4
        for r in range(NR):
            gy = gnd_y(r)
            top, bot = gy - RP + 12, gy + 10
            col = STONE_A if r % 2 == 0 else STONE_B
            c.drawRect(skia.Rect(x0, top, x1, bot), lin(0, top, 0, bot, [tuple(v * 1.15 for v in col), col, tuple(v * .8 for v in col)]))
            c.drawLine(x0, top + 1, x1, top + 1, S_(BRASS_LO, .55, 2))       # cornice
            c.drawRect(skia.Rect(x0, gy + 2, x1, bot), P_((.30, .23, .16), .9))  # pavement
            for i in range(NC):
                cx = col_x(i)
                # alcove + warm lobby glow
                ax0, ax1, ay0 = cx - R - 7, cx + R + 7, gy - HH - 14
                c.drawRect(skia.Rect(ax0, ay0, ax1, gy + 2), P_((.07, .045, .03)))
                c.drawRect(skia.Rect(ax0 + 3, ay0, ax1 - 3, gy + 2), rad(cx, gy - HH * .45, R * 1.25,
                           [(.62, .40, .18), (.25, .14, .06), (.05, .035, .025)], [.8, .7, 1], [0, .5, 1]))
                # brass floor ring
                c.drawOval(skia.Rect(cx - R, gy - KT * R, cx + R, gy + KT * R), P_((.22, .15, .09)))
                c.drawOval(skia.Rect(cx - R, gy - KT * R, cx + R, gy + KT * R), S_(BRASS, 1, 2.4))
    return s.makeImageSnapshot()

def draw_door(c, g, t):
    cx, gy = g["x"], g["y"]
    a = ang(g, t)
    wings = []
    for k in range(4):
        ph = math.radians(a + 90 * k)
        wings.append((R * .97 * math.cos(ph), R * .97 * math.sin(ph)))   # (z, x)
    wings.sort(key=lambda w: w[0])
    def wing(z, x):
        p0 = P(cx, gy, 0, 0, 0); p1 = P(cx, gy, x, z, 0); p2 = P(cx, gy, x, z, HH); p3 = P(cx, gy, 0, 0, HH)
        path = skia.Path(); path.moveTo(*p0); path.lineTo(*p1); path.lineTo(*p2); path.lineTo(*p3); path.close()
        front = z > 0
        face = abs(z) / R          # facing the camera -> more glass reflection
        c.drawPath(path, P_((.78, .90, .95), (.30 + .25 * face) if front else .13))
        c.drawPath(path, S_(BRASS if front else BRASS_LO, 1 if front else .85, 4.5 if front else 3.0))
        # bright outer edge (reads the sweep direction at a glance)
        e0 = P(cx, gy, x, z, 0); e1 = P(cx, gy, x, z, HH)
        c.drawLine(*e0, *e1, S_((1, .95, .82) if front else BRASS, 1 if front else .7, 5.5 if front else 3.5))
        # push bar
        q0 = P(cx, gy, x * .3, z * .3, HH * .46); q1 = P(cx, gy, x * .85, z * .85, HH * .46)
        c.drawLine(*q0, *q1, S_(BRASS_HI if front else BRASS_LO, 1, 4.5 if front else 2.5))
        if front and face > .2:   # sheen stripe
            s0 = P(cx, gy, x * .55, z * .55, HH * .92); s1 = P(cx, gy, x * .75, z * .75, HH * .62)
            c.drawLine(*s0, *s1, S_((1, 1, 1), .22 * face, 2.2))
    for (z, x) in wings:
        if z <= 0: wing(z, x)
    c.drawRect(skia.Rect(cx - 3, gy - HH, cx + 3, gy), lin(cx - 3, 0, cx + 3, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))
    for (z, x) in wings:
        if z > 0: wing(z, x)
    # drum posts + faint curved front glass
    for sx in (-1, 1):
        c.drawRect(skia.Rect(cx + sx * R - 2.5, gy - HH, cx + sx * R + 2.5, gy + 1),
                   lin(cx + sx * R - 2.5, 0, cx + sx * R + 2.5, 0, [BRASS_LO, BRASS_HI, BRASS_LO]))
    c.drawLine(cx - R * .62, gy - HH * .88, cx - R * .70, gy - HH * .2, S_((1, 1, 1), .10, 3))
    # canopy drum: band + top ellipse
    ct, cb = gy - HH - 15, gy - HH
    c.drawRect(skia.Rect(cx - R - 4, ct, cx + R + 4, cb), lin(0, ct, 0, cb, [BRASS_HI, BRASS, BRASS_LO]))
    c.drawOval(skia.Rect(cx - R - 4, ct - KT * R * .7, cx + R + 4, ct + KT * R * .7), lin(0, ct - 8, 0, ct + 8, [(.62, .47, .24), BRASS]))
    c.drawLine(cx - R, cb + 1.5, cx + R, cb + 1.5, S_((1, .86, .55), .9, 2.4))            # warm light strip
    c.drawCircle(cx, (ct + cb) / 2, 4, P_((1, .82, .45))); c.drawCircle(cx, (ct + cb) / 2, 9, rad(cx, (ct + cb) / 2, 9, [(1, .8, .4), (1, .7, .3)], [.5, 0]))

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
            text(c, LET[i], col_x(i), 506, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 104, gnd_y(r) - HH * .4, F_AX, AMBER, .9, align="left")
        for g in G: draw_door(c, g, t)
        yb = 1556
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
_cr = np.random.default_rng(9)
def click(f0, bright=False):
    n = int(.09 * SR); t = np.arange(n) / SR
    f = f0 * (1.06 if bright else 1.0)
    s = .7 * np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .3 * np.sin(2 * np.pi * 2.7 * f * t) * np.exp(-t * 140)
    sw = bp(_cr.standard_normal(n), 1500, 5000) * np.exp(-((t - .03) / .025) ** 2) * (.45 if bright else .35)  # seal swish
    return (s + sw) * np.minimum(1, t * 3000)
def whump(f0=70):
    n = int(.3 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 14) + bp(_cr.standard_normal(n), 80, 400) * np.exp(-t * 30) * .4) * np.minimum(1, t * 400)
CL = {}
def audio(path):
    m = Mix(LOOP + 1)
    ev = []
    for g in G:
        q = np.floor((g["ang"] - 45) / 90)          # a wing passes the drum seam
        idx = np.nonzero(np.diff(q) != 0)[0]
        g["tk"] = TT[idx]
        ev += list(TT[idx])
    ev = np.sort(np.array(ev))
    W0 = whump()
    for g in G:
        f0 = note(5 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 294.0)
        key = (round(f0, 1), g["odd"])
        if key not in CL: CL[key] = click(f0, g["odd"])
        for t0 in g["tk"]:
            dens = np.searchsorted(ev, t0 + .03) - np.searchsorted(ev, t0 - .03)
            m.add(CL[key], t0, .8 / math.sqrt(max(1, dens)), g["x"])
        for (t0, d, a) in g["push"]:
            m.add(W0, t0, .05, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 90, 500) * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "doors; odd", ODD, "turn", round(ODDG["turn"], 2), "min vel", round(ODDG["vel"].min(), 1))
    print("decoys:", sorted((round(dec[id(g)], 2), g["lab"]) for g in G if g.get("dec")))
    print("quarter-turn ok?", max(abs(g["turn"] / 90 - round(g["turn"] / 90)) for g in G))
    for e in EV:
        mv = sum(1 for g in G if not g["odd"] and velo(g, e) > 25)
        print("at", e, "moving fwd >25deg/s:", mv, "/", len(G) - 1, " backwards:", [g["lab"] for g in G if velo(g, e) < -5])
    print("max decoy back vel", round(max(-g["vel"].min() for g in G if not g["odd"]), 1), "odd", round(-ODDG["vel"].min(), 1))
    print("hw", F_Q.measureText(L1), F_Q.measureText(L2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_revdoors.mp4"))
