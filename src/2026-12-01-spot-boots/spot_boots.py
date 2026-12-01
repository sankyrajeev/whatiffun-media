"""SPOT IT v3 (10:00, 2026-12-01): WHICH CAR BOOT / SLAMS TWICE?
60 identical little hatchbacks (cream body, amber stripe, dark tinted glass, brass hubs, amber tail lamps) parked
nose to tail in a TWO-WAY TRAFFIC JAM: 5 columns A-E x 12 lanes, odd lanes face right, even lanes face left, dashed
lane lines between; letters on top, numbers on the left.
Every car runs non-stop: the tailgate swings up on its struts (a warm boot light shows inside), holds, SLAMS shut
(the car dips on its springs) and rests, 3-4 times per 12 s loop, random phase and +-25% speed. A few DECOYS slam
with a little rebound (the lid bounces ~25 deg up and drops again: legal, it never opens fully).
ONE car (ODD) slams twice: twice per loop it slams and the tailgate flies FULLY open again and slams a second time
(0.5 s). Rule type: TWICE.  Sound: soft strut hiss on opening, a latch click, a deep thunk on every slam (panned by
x, density-normalised), faint traffic rumble; the odd car's second thunk is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_boots.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/boots"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDE"
NC, NR = 5, 12
CP = 166.0                      # column pitch
RP = float(os.environ.get("RP", "84"))
Y0 = 518.0                      # top of lane 1
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "9")))
NDEC = int(os.environ.get("NDEC", "6"))
EV = [float(x) for x in os.environ.get("EV", "4.6,8.6").split(",")]   # odd's slam moments
XO = float(os.environ.get("XO", "0.24")); XC = float(os.environ.get("XC", "0.22"))
OPEN = 96.0                    # full open angle (deg)
rng = np.random.default_rng(int(os.environ.get("SEED", "1201")))

X0 = 560 - (NC - 1) * CP / 2
def col_x(i): return X0 + i * CP
def lane_y(r): return Y0 + r * RP + RP - 12    # road contact line of lane r

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4, 4, 5]))
        P = LOOP / k
        sp = rng.uniform(.8, 1.25)
        To = .62 * sp; hold = rng.uniform(.35, .8); Ts = .27 * sp
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=lane_y(r), r=r, i=i, d=1 if r % 2 == 0 else -1,
                      k=k, P=P, To=To, hold=hold, Ts=Ts, ph=rng.uniform(0, LOOP), extra=set(), bounce=set()))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=3, P=4.0, To=.66, hold=.6, Ts=.27)
def slam_t(g, c): return (g["ph"] + c * g["P"] + g["To"] + g["hold"] + g["Ts"]) % LOOP
ODDG["ph"] = (EV[0] - (ODDG["To"] + ODDG["hold"] + ODDG["Ts"])) % LOOP
for c in range(ODDG["k"]):
    if any(abs(slam_t(ODDG, c) - e) < .05 or abs(abs(slam_t(ODDG, c) - e) - LOOP) < .05 for e in EV):
        ODDG["extra"].add(c)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
for n, j in enumerate(rng.permutation(len(cand))[:NDEC]):     # decoys: lid rebound at the odd one's moments
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.25, .25)
    g["ph"] = (e - (g["To"] + g["hold"] + g["Ts"])) % LOOP
    g["bounce"].add(0)
    if rng.random() < .5: g["bounce"].add(int(rng.integers(1, g["k"])))
    g["dec"] = True

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def slam(u):          # accelerating fall
    u = min(1.0, max(0.0, u)); return u * u

def state(g, t):
    """(lid angle 0..1, body dip px). Seamless over LOOP."""
    v = (t - g["ph"]) % LOOP
    c = int(v // g["P"]); u = v - c * g["P"]
    To, hold, Ts = g["To"], g["hold"], g["Ts"]
    if u < To: return ease(u / To) * (1 + .04 * math.sin(math.pi * u / To)), 0.0
    if u < To + hold:
        s = u - To; return 1 + .025 * math.exp(-s * 9) * math.sin(s * 30), 0.0   # strut settle
    if u < To + hold + Ts: return 1 - slam((u - To - hold) / Ts), 0.0
    s = u - (To + hold + Ts)
    # also consider the previous cycle's slam bounce wrapping (handled by s from this cycle only)
    dip = 4.0 * math.exp(-s * 7) * math.sin(s * 26)
    if c in g["extra"]:
        if s < XO: return .97 * ease(s / XO), dip * (1 - s / XO)
        if s < XO + XC:
            return .97 * (1 - slam((s - XO) / XC)), 0.0
        s2 = s - XO - XC
        return 0.0, 4.0 * math.exp(-s2 * 7) * math.sin(s2 * 26)
    if c in g["bounce"] and s < .36:
        return .24 * math.sin(math.pi * s / .36) ** 1.5, dip
    return 0.0, dip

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
L1, L2 = "WHICH CAR BOOT", "SLAMS TWICE?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

AMB = (.90, .58, .20)
CRM_HI, CRM, CRM_LO = (1, .97, .90), (.93, .87, .76), (.70, .62, .50)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
GLASS = [(.16, .13, .11), (.30, .24, .18)]

def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xa, xb = col_x(0) - CP / 2 - 4, col_x(NC - 1) + CP / 2 + 4
        top, bot = Y0 + 4, Y0 + NR * RP + 4
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, top, xb, bot), 10, 10),
                    lin(0, top, 0, bot, [(.13, .11, .095), (.10, .085, .075), (.13, .11, .095)]))
        for r in range(NR + 1):
            yy = Y0 + r * RP + 4
            if r in (0, NR):
                c.drawLine(xa + 4, yy, xb - 4, yy, S_(CRM, .35, 2.5))
            else:
                p = S_(CRM, .22 if r % 2 else .30, 2.2)
                p.setPathEffect(skia.DashPathEffect.Make([22, 18], (r * 11) % 40))
                c.drawLine(xa + 8, yy, xb - 8, yy, p)
        for r in range(NR):   # direction chevrons at the lane end, very faint
            yy = Y0 + r * RP + RP / 2 + 4; d = 1 if r % 2 == 0 else -1
            x = xb + 10 if d > 0 else xa - 10
    return s.makeImageSnapshot()

def draw_car(c, g, t):
    a, dip = state(g, t)
    ang = OPEN * a
    c.save()
    c.translate(g["x"], g["y"])
    c.scale(1.13 * g["d"], 1.13)
    # shadow + wheels (wheels don't dip)
    c.drawOval(skia.Rect(-60, -3, 60, 5), P_((0, 0, 0), .45))
    for wx in (-34, 36):
        c.drawCircle(wx, -12, 12.5, P_((.06, .05, .045)))
        c.drawCircle(wx, -12, 6.5, lin(wx - 6, -18, wx + 6, -6, [BRASS_HI, BRASS, BRASS_LO]))
        c.drawCircle(wx, -12, 2, P_((.2, .14, .08)))
    c.translate(0, dip * .6)
    H = (-44.0, -60.0)
    # body (without the tailgate)
    body = skia.Path()
    body.moveTo(-54, -38); body.lineTo(-44, -60); body.lineTo(10, -60)
    body.quadTo(18, -59, 26, -42); body.lineTo(50, -38)
    body.quadTo(58, -36, 58, -26); body.lineTo(58, -16); body.quadTo(58, -11, 52, -11)
    body.lineTo(-52, -11); body.quadTo(-57, -11, -57, -16); body.lineTo(-57, -38); body.close()
    c.drawPath(body, lin(0, -62, 0, -10, [CRM_HI, CRM, CRM_LO]))
    # wheel arches
    for wx in (-34, 36):
        c.drawArc(skia.Rect(wx - 16, -28, wx + 16, 4), 180, 180, True, P_((.10, .085, .075)))
        c.drawCircle(wx, -12, 12.5, P_((.06, .05, .045)))
        c.drawCircle(wx, -12, 6.5, lin(wx - 6, -18, wx + 6, -6, [BRASS_HI, BRASS, BRASS_LO]))
    # side windows
    c.drawPath(poly([(-38, -56), (-8, -56), (-8, -41), (-46, -41)]), lin(0, -56, 0, -41, GLASS))
    win2 = skia.Path(); win2.moveTo(-4, -56); win2.lineTo(9, -56); win2.quadTo(15, -55, 21, -41)
    win2.lineTo(-4, -41); win2.close(); c.drawPath(win2, lin(0, -56, 0, -41, GLASS))
    c.drawLine(-6, -56, -6, -41, S_(CRM, 1, 3))
    # amber stripe + door line + handle + headlamp
    c.drawRect(skia.Rect(-57, -31, 58, -26), P_(AMB, .95))
    c.drawLine(-6, -40, -6, -14, S_(CRM_LO, .8, 1.2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-2, -36, 8, -33), 1.5, 1.5), P_(BRASS_LO))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(52, -37, 58, -31), 2, 2), P_((1, .96, .82)))
    # boot opening (visible when the lid lifts): warm lit interior
    hole = poly([H, (-55, -38), (-57, -20), (-42, -20), (-36, -50), (-34, -60)])
    if a > .02:
        lit = min(1.0, a * 2.5)
        c.drawPath(hole, lin(-57, -60, -40, -18, [(.30, .16, .07), (.18, .10, .05)]))
        c.drawPath(hole, P_((1, .78, .42), .55 * lit))
        c.drawCircle(-50, -36, 16, rad(-50, -36, 16, [(1, .85, .5), (1, .7, .3)], [.45 * lit, 0]))
    # tailgate rotating around hinge H (clockwise on screen = opens up/back)
    c.save(); c.translate(*H); c.rotate(ang)
    lid = poly([(0, 0), (-11, 22), (-13.5, 38), (-12.5, 41), (0, 41), (1, 24), (9, 1), (8, 0), (1, 0)])
    c.drawPath(lid, lin(-13, 0, 9, 41, [CRM_HI, CRM, CRM_LO]))
    c.drawPath(poly([(9, 1), (1, 24), (0, 41), (-3, 41), (-2, 24), (5, 1)]), P_((.86, .78, .64), min(1, a * 3)))  # inner trim
    c.drawPath(poly([(-1, 2), (-10, 21), (-3, 21), (5, 2)]), lin(0, 2, 0, 21, GLASS))   # rear glass
    c.drawRect(skia.Rect(-13.4, 29, -1, 34), P_(AMB, .95))
    if a > .05: c.drawPath(lid, S_((1, .9, .6), .85 * min(1, a * 3), 1.6))                # lit edge when open                               # stripe continues
    lamp = skia.Rect(-15, 22, -10, 30)
    c.drawRRect(skia.RRect.MakeRectXY(lamp, 2, 2), P_((.95, .45, .16)))
    c.drawCircle(-12, 26, 9, rad(-12, 26, 9, [(1, .55, .2), (1, .4, .1)], [.45, 0]))
    c.restore()
    # strut (visible when open)
    if a > .05:
        q = math.radians(ang)
        ex, ey = H[0] + (2 * math.cos(q) - 26 * math.sin(q)), H[1] + (2 * math.sin(q) + 26 * math.cos(q))
        c.drawLine(-46, -30, ex, ey, S_((.25, .22, .2), .9, 1.6))
    c.restore()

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
            text(c, LET[i], col_x(i), 492, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), col_x(0) - CP / 2 - 24, Y0 + r * RP + RP / 2 + 15, F_AX, AMBER, .9)
        for g in G: draw_car(c, g, t)
        yb = 1562
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 37, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 35, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def thunk(seed, f0=72, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.22 * SR); t = np.arange(n) / SR
    f = f0 * (1.06 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 28) * .8
         + np.sin(2 * np.pi * 2.3 * f * t) * np.exp(-t * 40) * .25
         + bp(rg.standard_normal(n), 250 * (1.06 if bright else 1), 1800) * np.exp(-t * 60) * .25)
    return s * np.minimum(1, t * 2500)
def click(seed):
    rg = np.random.default_rng(seed)
    n = int(.03 * SR); t = np.arange(n) / SR
    return bp(rg.standard_normal(n), 2000, 7000) * np.exp(-t * 300) * .25
def hiss(seed, d):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rg.standard_normal(n), 900, 4000) * np.sin(np.pi * t / d) ** 2 * .05

def events(g):
    ev = []
    for c_ in range(g["k"]):
        t0 = g["ph"] + c_ * g["P"]
        ev.append(("open", t0 % LOOP, g["To"]))
        ts = t0 + g["To"] + g["hold"] + g["Ts"]
        ev.append(("slam", ts % LOOP, 0))
        if c_ in g["extra"]:
            ev.append(("slam2", (ts + XO + XC) % LOOP, 0))
        if c_ in g["bounce"]:
            ev.append(("tap", (ts + .36) % LOOP, 0))
    return ev

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, e) for k, g in enumerate(G) for e in events(g)]
    et = np.array([e[1][1] for e in ev])
    for k, (kind, t0, d) in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .12) | (np.abs(et - t0) > LOOP - .12)).sum()))
        f0 = 66 + 4 * (g["r"] % 4) + 3 * (g["i"] % 3)
        if kind == "open":
            m.add(click(k * 13 + int(t0 * 29)), t0, .5 / dens, g["x"])
            m.add(hiss(k * 17 + int(t0 * 31), d), t0, .55 / dens, g["x"])
        elif kind == "slam":
            m.add(thunk(k * 131 + int(t0 * 977), f0), t0, .6 / dens, g["x"])
        elif kind == "slam2":
            m.add(thunk(k * 7 + int(t0 * 97), f0, bright=True), t0, .6 / dens, g["x"])
        else:
            m.add(thunk(k * 5 + int(t0 * 91), f0 * 1.1), t0, .3 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 50, 300) * .012   # distant traffic rumble
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "cars; odd", ODD, "extra cycles", ODDG["extra"])
    print("decoys:", [(g["lab"], sorted(g["bounce"])) for g in G if g.get("dec")])
    mv = [np.mean([abs(state(g, t)[0] - state(g, t + 1 / 30)[0]) > .004 for g in G]) for t in np.arange(0, 12, .25)]
    print("fraction moving", round(min(mv), 2), round(max(mv), 2))
    for e in EV:
        print("at", e, "moving", round(np.mean([abs(state(g, e + .1)[0] - state(g, e + .13)[0]) > .004 for g in G]), 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_boots.mp4"))
