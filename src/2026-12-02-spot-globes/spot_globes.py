"""SPOT IT v3 (18:00, 2026-12-02): WHICH SNOW GLOBE / BREAKS PHYSICS?
60 identical snow globes (glass dome, little cream cottage with a lit amber window, a dark pine, a walnut
base with a brass name plaque) on CHRISTMAS-TREE SHELVES: 9 walnut shelves 3,4,5,...,9,9,9 wide,
each globe's own label (letter = place on its shelf from the left, number = shelf) on its plaque.
Every globe gets flipped over (a full tumble, lifted a little, landing with a glass tink) 3-4 times per loop
(+-25% timing, random phase, either way round); after each flip its snow drifts down for ~2-3 s and settles.
DECOYS: at each of the odd one's moments 5 globes are mid-flip and 5 have just landed with their snow up top.
ONE globe (ODD) breaks physics: twice per loop, while it sits perfectly still, its snow FALLS UP from the
ground and packs against the top of the glass (0.55 s), then drifts down as normal.
Rule type: BREAKS PHYSICS (gravity reversed).  Sound: water slosh during each flip + a glass tink and a soft
thud on landing (pentatonic by shelf, panned by x, density-normalised); the odd globe's tinks are 4% brighter
and it tinks once (no slosh) as its snow rises.  12 s seamless loop.
Reproduce: python3 spot_globes.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/globes"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGHI"
WID = [int(x) for x in os.environ.get("WID", "3,4,5,6,7,8,9,9,9").split(",")]
NR = len(WID)
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "6")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.7,10.1").split(",")]
SP = float(os.environ.get("SP", "97"))       # horizontal pitch
RP = float(os.environ.get("RP", "108"))      # shelf pitch
Y0 = float(os.environ.get("Y0", "612"))      # shelf line of row 1 (base bottom)
RG = float(os.environ.get("RG", "40"))       # globe radius
NF = int(os.environ.get("NF", "38"))         # flakes per globe
rng = np.random.default_rng(int(os.environ.get("SEED", "12021800")))

BASE_B = RG + 18                             # base bottom below the sphere centre
def shelf_y(r): return Y0 + r * RP
def gx(i, r): return W / 2 + (i - (WID[r] - 1) / 2) * SP

G = []
for r in range(NR):
    for i in range(WID[r]):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=gx(i, r), y=shelf_y(r) - BASE_B))
ODDG = [g for g in G if g["odd"]][0]
near = lambda g: abs(g["r"] - ODDG["r"]) <= 1 and abs(g["x"] - ODDG["x"]) < SP * 1.6
cand = [g for g in G if not g["odd"] and not near(g)]
perm = list(rng.permutation(len(cand)))
dec_mid = [cand[j] for j in perm[:NDEC * len(EV)]]
dec_top = [cand[j] for j in perm[NDEC * len(EV):2 * NDEC * len(EV)]]

# ---------------- flakes (local coords: sphere centre = 0, y down) ----------------
def mound_y(x): return 27 - 9 * max(0, 1 - (x / (RG - 3)) ** 2)
def flakes_for():
    rest, top, ceil, size, sway = [], [], [], [], []
    for k in range(NF):
        x = rng.uniform(-RG + 8, RG - 8)
        rest.append((x, mound_y(x) - rng.uniform(.5, 2.5)))
        while True:
            tx, ty = rng.uniform(-RG + 6, RG - 6), rng.uniform(-RG + 6, 6)
            if tx * tx + ty * ty < (RG - 6) ** 2: break
        top.append((tx, ty))
        a = math.radians(rng.uniform(-158, -22))
        rr = RG - rng.uniform(3.2, 7.5)
        ceil.append((rr * math.cos(a), rr * math.sin(a)))
        size.append(rng.uniform(1.6, 2.7))
        sway.append((rng.uniform(2, 4.5), rng.uniform(.5, 1.1), rng.uniform(0, 6.3), rng.uniform(.75, 1.0)))
    return dict(rest=np.array(rest), top=np.array(top), ceil=np.array(ceil), size=np.array(size),
                sway=np.array(sway))

def schedule(g, anchor=None, kind=None):
    jit = rng.uniform(.8, 1.25)
    if g["odd"]:
        ev = [(1.5, "flip"), (EV[0], "rise"), (7.35, "flip"), (EV[1], "rise")]
    else:
        n = int(rng.choice([3, 4], p=[.5, .5]))
        gaps = rng.dirichlet([7] * n) * LOOP
        gaps = np.maximum(gaps, 2.55); gaps = gaps / gaps.sum() * LOOP
        off = rng.uniform(0, LOOP)
        ev = []
        t = 0
        for k in range(n): ev.append([t, "flip"]); t += gaps[k]
        D0 = .7 * jit
        if kind == "mid": off = anchor - D0 * rng.uniform(.3, .65)
        if kind == "top": off = anchor - D0 - rng.uniform(.0, .35)
        ev = [((a + off) % LOOP, k) for a, k in ev]
    ev.sort()
    out = []
    for j, (t0, k) in enumerate(ev):
        gap = (ev[(j + 1) % len(ev)][0] - t0) % LOOP or LOOP
        if k == "flip":
            D = .7 * jit * rng.uniform(.92, 1.08)
            if g in dec_mid or g in dec_top: D = .7 * jit
        else:
            D = .55
        F = min(rng.uniform(2.0, 2.8) * jit, gap - D - .25)
        out.append(dict(t0=t0, kind=k, D=D, F=F, sgn=rng.choice([-1, 1])))
    g["ev"] = out
    g["fl"] = flakes_for()

for g in G:
    if g in dec_mid: schedule(g, EV[dec_mid.index(g) % len(EV)], "mid"); g["dec"] = "mid-flip"
    elif g in dec_top: schedule(g, EV[dec_top.index(g) % len(EV)], "top"); g["dec"] = "snow up top"
    else: schedule(g)

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def state(g, t):
    """returns (rotation, lift, flake positions (NF,2), kind) at time t"""
    best = None
    for e in g["ev"]:
        tau = (t - e["t0"]) % LOOP
        if best is None or tau < best[0]: best = (tau, e)
    tau, e = best
    fl = g["fl"]
    R, T, C = fl["rest"], fl["top"], fl["ceil"]
    if e["kind"] == "flip" and tau < e["D"]:
        p = tau / e["D"]
        rot = e["sgn"] * 2 * math.pi * sm(p)
        lift = 9 * math.sin(math.pi * min(1, p * 1.05))
        w = sm((p - .22) / .45)
        return rot, lift, R + (T - R) * w, "flip"
    if e["kind"] == "rise" and tau < e["D"]:
        u = min(1, tau / .36)
        w = u * u
        return 0.0, 0.0, R + (C - R) * w, "rise"
    S = T if e["kind"] == "flip" else C
    tf = tau - e["D"]
    u = min(1, tf / e["F"])
    eu = u ** 1.08
    P = S + (R - S) * eu[..., None] if np.ndim(eu) else S + (R - S) * eu
    A, f, ph, _ = fl["sway"].T
    P = P.copy()
    P[:, 0] += A * np.sin(2 * math.pi * f * tf + ph) * (1 - u) * min(1, tf / .25)
    # keep inside the glass
    rr = np.hypot(P[:, 0], P[:, 1])
    lim = RG - 3.5
    k = rr > lim
    P[k] *= (lim / rr[k])[:, None]
    # landing bump right after a flip
    lift = 0.0
    if e["kind"] == "flip" and tf < .18: lift = -1.5 * math.sin(math.pi * tf / .18)
    return 0.0, lift, P, "fall" if u < 1 else "rest"

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
def rad(x, y, r, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [skia.Color4f(*cc).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH SNOW GLOBE", "BREAKS PHYSICS?"
QS = 84
while font(TF_BOLD, QS).measureText(max(L1, L2, key=len)) + 16 > 880: QS -= 1
F_Q = font(TF_BOLD, QS)
F_PCT = font(TF_BOLD, 38); F_LAB = font(TF_BOLD, 17)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .9), (.95, .89, .77), (.70, .62, .48)
WAL_HI, WAL, WAL_LO = (.42, .27, .15), (.27, .17, .09), (.14, .085, .045)
BR_HI, BR, BR_LO = (1, .86, .55), (.82, .62, .30), (.48, .33, .14)
SNOW = (.98, .96, .92)
ROOF = (.46, .17, .12)
PINE, PINE_LO = (.17, .31, .23), (.09, .18, .13)

def scene_image():
    """the inside of a globe (mound, cottage, pine), drawn once, local coords offset by S"""
    S = 4; n = int(2 * RG * S)
    surf = skia.Surface(n, n)
    with surf as c:
        c.scale(S, S); c.translate(RG, RG)
        clip = skia.Path(); clip.addCircle(0, 0, RG - 1.2)
        c.clipPath(clip, True)
        c.drawCircle(0, 0, RG, rad(-12, -16, RG * 1.5, [(.24, .19, .17, 1), (.11, .09, .095, 1), (.05, .04, .045, 1)], [0, .6, 1]))
        c.drawCircle(-8, 6, 26, rad(-8, 6, 26, [(1, .7, .35, .16), (1, .7, .35, 0)]))   # warm window glow
        # pine
        for k, (yb, hw) in enumerate([(20, 10), (11, 8), (3, 6)]):
            p = skia.Path(); p.moveTo(23 - hw, yb); p.lineTo(23, yb - 13); p.lineTo(23 + hw, yb); p.close()
            c.drawPath(p, lin(23 - hw, 0, 23 + hw, 0, [PINE, PINE_LO]))
            c.drawLine(23 - hw * .7, yb - 2, 23 + hw * .1, yb - 6, S_(SNOW, .8, 1.6))
        c.drawRect(skia.Rect(21.5, 20, 24.5, 24), P_(WAL))
        # cottage
        c.drawRect(skia.Rect(-17, 3, 6, 23), lin(-17, 0, 6, 0, [CRM_HI, CRM, CRM_LO]))
        roof = skia.Path(); roof.moveTo(-21, 5); roof.lineTo(-5.5, -11); roof.lineTo(10, 5); roof.close()
        c.drawPath(roof, lin(-21, 0, 10, 0, [ROOF, (ROOF[0] * .7, ROOF[1] * .7, ROOF[2] * .7)]))
        c.drawLine(-19, 3, -5.5, -9.5, S_(SNOW, .95, 2.6)); c.drawLine(-5.5, -9.5, 8, 3, S_(SNOW, .95, 2.6))
        c.drawRect(skia.Rect(2, -9, 6, 0), P_(WAL_HI))
        c.drawRect(skia.Rect(1.4, -10.5, 6.6, -8.5), P_(SNOW))
        c.drawRect(skia.Rect(-13, 8, -6, 15), lin(0, 8, 0, 15, [(1, .86, .5), (.95, .6, .2)]))
        c.drawLine(-9.5, 8, -9.5, 15, S_(WAL, .8, 1)); c.drawLine(-13, 11.5, -6, 11.5, S_(WAL, .8, 1))
        c.drawRect(skia.Rect(-2, 12, 3, 23), P_(WAL))
        # snow mound
        m = skia.Path(); m.moveTo(-RG - 2, mound_y(-RG + 3))
        for k in range(41):
            x = -RG + 3 + (2 * RG - 6) * k / 40
            m.lineTo(x, mound_y(x))
        m.lineTo(RG + 2, mound_y(RG - 3)); m.lineTo(RG + 2, RG + 2); m.lineTo(-RG - 2, RG + 2); m.close()
        c.drawPath(m, lin(0, 16, 0, RG, [SNOW, (.80, .78, .76)]))
    return surf.makeImageSnapshot()
SCENE = None

def draw_base(c, lab):
    yt, yb = RG - 6, BASE_B
    p = skia.Path(); p.moveTo(-30, yt); p.lineTo(30, yt); p.lineTo(38, yb); p.lineTo(-38, yb); p.close()
    c.drawPath(p, lin(-38, 0, 38, 0, [WAL_LO, WAL_HI, WAL, WAL_LO], [0, .3, .65, 1]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-31, yt - 2, 31, yt + 4), 2, 2), lin(-31, 0, 31, 0, [BR_LO, BR_HI, BR, BR_LO], [0, .3, .65, 1]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-17, yt + 8, 17, yb - 3), 3, 3), lin(0, yt + 8, 0, yb - 3, [BR_HI, BR, BR_LO]))
    s = f"{lab[0]}{lab[1]}"
    text(c, s, 0, yb - 6.5, F_LAB, (.17, .1, .05), 1.0)

def draw_globe(c, g, t):
    global SCENE
    if SCENE is None: SCENE = scene_image()
    rot, lift, P, kind = state(g, t)
    c.save(); c.translate(g["x"], g["y"] - lift)
    c.save(); c.rotate(math.degrees(rot))
    draw_base(c, g["lab"])
    c.drawImageRect(SCENE, skia.Rect(-RG, -RG, RG, RG), SAMP)
    fl = g["fl"]
    pt = P_(SNOW, .92)
    for k in range(NF):
        c.drawCircle(float(P[k, 0]), float(P[k, 1]), float(fl["size"][k]), pt)
    c.restore()
    # glass: rim + world-fixed highlights
    c.drawCircle(0, 0, RG - .5, S_(CRM_HI, .30, 1.6))
    c.drawArc(skia.Rect(-RG + 6, -RG + 6, RG - 6, RG - 6), 198, 62, False, S_((1, 1, 1), .55, 3.2))
    c.drawArc(skia.Rect(-RG + 4, -RG + 4, RG - 4, RG - 4), 20, 40, False, S_((1, .9, .7), .22, 2))
    c.drawCircle(-RG * .42, -RG * .5, 3.2, P_((1, 1, 1), .7))
    c.restore()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # faint tree glow behind the shelves
        c.drawCircle(W / 2, 1050, 560, rad(W / 2, 1050, 560, [(.9, .6, .3, .07), (.9, .6, .3, 0)]))
        for r in range(NR):
            y = shelf_y(r)
            xa, xb = gx(0, r) - 52, gx(WID[r] - 1, r) + 52
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, y - 2, xb, y + 14), 4, 4),
                        lin(0, y - 2, 0, y + 14, [WAL_HI, WAL, WAL_LO]))
            c.drawLine(xa + 3, y - 1, xb - 3, y - 1, S_(BR_HI, .55, 1.4))
            c.drawRect(skia.Rect(xa + 10, y + 14, xb - 10, y + 24),
                       P_((0, 0, 0), .35, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
            for i in range(WID[r]):
                x = gx(i, r)
                c.drawOval(skia.Rect(x - 42, y - 6, x + 42, y + 4),
                           P_((0, 0, 0), .35, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
        # a little brass star on top of the tree
        cx, cy = W / 2, shelf_y(0) - BASE_B - RG - 22
        st = skia.Path()
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = 15 if k % 2 == 0 else 6.5
            (st.moveTo if k == 0 else st.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
        st.close()
        c.drawCircle(cx, cy, 30, rad(cx, cy, 30, [(1, .8, .4, .35), (1, .8, .4, 0)]))
        c.drawPath(st, lin(cx - 15, cy - 15, cx + 15, cy + 15, [BR_HI, BR, BR_LO]))
    return s.makeImageSnapshot()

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
        # still globes first, flipping ones on top
        flipping = []
        for g in G:
            if state(g, t)[3] == "flip": flipping.append(g)
            else: draw_globe(c, g, t)
        for g in flipping: draw_globe(c, g, t)
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1644, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def tink(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.35 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) * .5 + .22 * np.sin(2 * np.pi * 2.76 * f * t + 1) * np.exp(-t * 30)
    s += bp(rg.standard_normal(n), 2500, 8000) * np.exp(-t * 400) * .25
    return s * np.minimum(1, t * 5000)
def slosh(seed, dur):
    rg = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    x = bp(rg.standard_normal(n), 250, 1400) * env * .5
    x += np.sin(2 * np.pi * (140 + 60 * np.sin(2 * np.pi * 3 * t)) * t) * env * .05
    return x
def thump(seed):
    n = int(.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (95 * t + 20 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 22) * .5 * np.minimum(1, t * 4000)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        for e in g["ev"]:
            if e["kind"] == "flip":
                ev.append((k, e["t0"], "slosh", e["D"]))
                ev.append((k, (e["t0"] + e["D"]) % LOOP, "land", 0))
            else:
                ev.append((k, e["t0"] + .05, "rise", 0))
    et = np.array([e[1] for e in ev])
    for k, t0, kind, D in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .08) | (np.abs(et - t0) > LOOP - .08)).sum()))
        fq = note(10 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 220.0)
        if kind == "slosh":
            m.add(slosh(k * 7 + int(t0 * 101), D), t0, .30 / dens, g["x"])
        elif kind == "land":
            m.add(tink(k * 131 + int(t0 * 977), fq, g["odd"]), t0, .40 / dens, g["x"])
            m.add(thump(k), t0, .30 / dens, g["x"])
        else:
            m.add(tink(k * 131 + int(t0 * 977), fq, True), t0, .40 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 900) * .010
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "globes; odd", ODD, "headline size", QS)
    print("decoys mid-flip:", [g["lab"] for g in dec_mid], "snow up top:", [g["lab"] for g in dec_top])
    ts = np.arange(0, 12, 1 / 30)
    print("fraction flipping", [round(np.mean([state(g, t)[3] == "flip" for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("fraction at rest", [round(np.mean([state(g, t)[3] == "rest" for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("min F", round(min(e["F"] for g in G for e in g["ev"]), 2))
    for t in EV:
        print("at", t, "flipping", sum(state(g, t + .2)[3] == "flip" for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_globes.mp4"))
