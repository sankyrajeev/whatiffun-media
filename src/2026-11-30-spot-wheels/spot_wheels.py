"""SPOT IT v3 (13:00, 2026-11-30): WHICH PRIZE WHEEL / SPINS BACKWARDS?
68 identical carnival prize wheels (12 cream/amber segments, one red jackpot segment, brass rim with 12 pegs, a brass
flapper at the top that ticks against the pegs, a walnut hub with the wheel's own label) on a CARNIVAL BOOTH WALL:
8 columns A-H, alternate columns shifted half a step (9/8/9/8... = 68), a string of warm bulbs framing the booth.
Every wheel spins CLOCKWISE non-stop (0.45-0.95 rev/s, ±25% jitter, random angle); ~45% get a legal slow-down
(coast nearly to a stop, then pick up forwards again); at each of the odd one's moments 5 DECOYS are mid-slow-down.
ONE wheel (ODD) spins backwards: twice per loop, for ~0.6 s, it swings about half a turn ANTICLOCKWISE (its
flapper flips to the other side), then carries on clockwise.  Rule type: WRONG WAY (brief reversal).
Sound: a soft flapper tick per peg (pentatonic by row, panned by x, density-normalised) over a quiet fairground room
bed; the odd wheel's ticks are a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_wheels.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/wheels"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC = 8
CP = float(os.environ.get("CP", "108"))
RP = float(os.environ.get("RP", "104"))
RW = float(os.environ.get("RW", "44"))      # wheel radius
Y0 = 602.0                                  # centre of row 1 (unshifted columns)
NSEG = 12
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.6,10.3").split(",")]   # centres of the odd one's reversals
RD = float(os.environ.get("RD", "0.6"))     # reversal length
RT = float(os.environ.get("RT", "0.5"))     # turns backwards per reversal
rng = np.random.default_rng(int(os.environ.get("SEED", "1130")))

def col_x(i): return W / 2 + (i - (NC - 1) / 2) * CP
def nrows(i): return 9 if i % 2 == 0 else 8
def cell_y(i, r): return Y0 + r * RP + (RP / 2 if i % 2 else 0)

# ---- angular motion: sampled finely, integrated, seamless (integer turns per loop) ----
NS = 3600                                   # samples per loop (300 Hz)
TT = np.arange(NS) / NS * LOOP
def bump(t, c, w):   # smooth bump, periodic over LOOP, support |t-c| < w/2
    d = (t - c + LOOP / 2) % LOOP - LOOP / 2
    u = np.clip(np.abs(d) / (w / 2), 0, 1)
    return np.where(u < 1, np.cos(np.pi * u / 2) ** 2, 0.0)

G = []
for i in range(NC):
    for r in range(nrows(i)):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=cell_y(i, r),
                      sp=rng.uniform(.45, .95), a0=rng.uniform(0, 2 * np.pi), slows=[]))
ODDG = [g for g in G if g["odd"]][0]
for g in G:
    if not g["odd"] and rng.random() < .45:
        for _ in range(int(rng.integers(1, 3))):
            g["slows"].append((rng.uniform(0, LOOP), rng.uniform(.9, 1.5), rng.uniform(.8, .97)))
cand = [g for g in G if not g["odd"] and not (abs(g["x"] - ODDG["x"]) < 1.5 * CP and abs(g["y"] - ODDG["y"]) < 1.5 * RP)]
for n, j in enumerate(rng.permutation(len(cand))[:NDEC * len(EV)]):
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.2, .2)
    g["slows"] = [s for s in g["slows"] if min(abs(s[0] - e), LOOP - abs(s[0] - e)) > 2.5]
    g["slows"].append((e, rng.uniform(1.1, 1.5), rng.uniform(.88, .98)))
    g["dec"] = True

for g in G:
    v = np.ones(NS)
    for (c, w, dep) in g["slows"]:
        v *= 1 - dep * bump(TT, c, w)
    jit = 1 + .12 * np.sin(2 * np.pi * (int(rng.integers(1, 3)) * TT / LOOP + rng.uniform(0, 1)))
    v *= jit
    rev = np.zeros(NS)
    if g["odd"]:
        for e in EV:
            b = bump(TT, e, RD)
            v *= 1 - bump(TT, e, RD * 1.25)          # stop the forward spin around the reversal
            rev += b
    # forward turns: integer per loop; reversal area set so it goes back RT turns each time
    fwd = v / v.mean() * g["sp"]
    n_turns = max(4, round(fwd.mean() * LOOP))
    fwd *= n_turns / (fwd.mean() * LOOP)
    if g["odd"]:
        area = rev.sum() * LOOP / NS / len(EV)
        rev *= RT / area
        # keep integer net turns: add back the reversed turns to the forward part
        fwd *= (n_turns + RT * len(EV)) / (fwd.mean() * LOOP)
    vel = fwd - rev                                 # rev/s, positive = clockwise
    g["vel"] = vel
    g["ang"] = g["a0"] + 2 * np.pi * np.concatenate([[0], np.cumsum(vel[:-1])]) * LOOP / NS
    g["turns"] = vel.sum() * LOOP / NS

def ang(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    a, b = g["ang"][k], g["ang"][(k + 1) % NS] + (2 * np.pi * g["turns"] if k + 1 == NS else 0)
    return a + (b - a) * f
def velo(g, t): return g["vel"][int((t % LOOP) / LOOP * NS) % NS]

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH PRIZE WHEEL", "SPINS BACKWARDS?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30); F_HUB = font(TF_SB, 17)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM = (.96, .90, .78); CRM_LO = (.86, .76, .58)
AMB_HI, AMB, AMB_LO = (1.0, .78, .40), (.90, .58, .20), (.70, .40, .12)
RED = (.78, .20, .14)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL = (.30, .17, .09)

# wheel face sprite (rotated per frame)
S = 3
def make_face():
    R = RW * S; size = int(2 * R + 8 * S)
    surf = skia.Surface(size, size)
    with surf as c:
        c.clear(skia.ColorTRANSPARENT)
        cx = cy = size / 2
        for k in range(NSEG):
            a0 = -90 + k * 360 / NSEG
            p = skia.Path(); p.moveTo(cx, cy)
            p.arcTo(skia.Rect(cx - R * .93, cy - R * .93, cx + R * .93, cy + R * .93), a0, 360 / NSEG, False); p.close()
            col = RED if k == 0 else (CRM if k % 2 else AMB)
            lo = (.55, .12, .08) if k == 0 else (CRM_LO if k % 2 else AMB_LO)
            c.drawPath(p, rad(cx, cy, R * .93, [col, col, lo], [1, 1, 1], [0, .55, 1]))
            c.drawLine(cx, cy, cx + R * .93 * math.cos(math.radians(a0)), cy + R * .93 * math.sin(math.radians(a0)),
                       S_((.35, .2, .1), .55, 1.2 * S))
        # star on the jackpot segment
        am = math.radians(-90 + 180 / NSEG); rr = R * .66
        sx, sy = cx + rr * math.cos(am), cy + rr * math.sin(am)
        st = skia.Path()
        for q in range(10):
            rq = (7 if q % 2 == 0 else 3) * S; aq = -math.pi / 2 + q * math.pi / 5 + am + math.pi / 2
            (st.moveTo if q == 0 else st.lineTo)(sx + rq * math.cos(aq), sy + rq * math.sin(aq))
        st.close(); c.drawPath(st, P_((1, .9, .6), .95))
        # brass rim + pegs
        c.drawCircle(cx, cy, R * .965, S_(BRASS_LO, 1, R * .09))
        c.drawCircle(cx, cy, R * .965, S_(BRASS_HI, .55, R * .03))
        for k in range(NSEG):
            a0 = math.radians(-90 + k * 360 / NSEG)
            px, py = cx + R * .965 * math.cos(a0), cy + R * .965 * math.sin(a0)
            c.drawCircle(px, py, 2.6 * S, P_(BRASS_HI))
            c.drawCircle(px - .6 * S, py - .6 * S, 1.0 * S, P_((1, 1, .95), .8))
        # glossy sheen
        c.drawCircle(cx - R * .25, cy - R * .3, R * .7, rad(cx - R * .25, cy - R * .3, R * .7, [(1, 1, 1), (1, 1, 1)], [.16, 0]))
    return surf.makeImageSnapshot(), size

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # booth wall: dark walnut panel with vertical planks
        x0, x1 = col_x(0) - CP / 2 - 4, col_x(NC - 1) + CP / 2 + 4
        ya, yb = Y0 - RW - 28, cell_y(0, 8) + RW + 26
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, ya, x1, yb), 10, 10),
                    lin(x0, 0, x1, 0, [(.10, .065, .045), (.16, .10, .065), (.10, .065, .045)]))
        for i in range(NC + 1):
            xx = col_x(0) - CP / 2 + i * CP
            c.drawLine(xx, ya + 6, xx, yb - 6, S_((0, 0, 0), .25, 1.5))
        # bulb string around the booth
        per = 2 * ((x1 - x0) + (yb - ya)); nb = int(per / 34)
        for k in range(nb):
            d = k * per / nb
            if d < x1 - x0: bx, by = x0 + d, ya
            elif d < (x1 - x0) + (yb - ya): bx, by = x1, ya + d - (x1 - x0)
            elif d < 2 * (x1 - x0) + (yb - ya): bx, by = x1 - (d - (x1 - x0) - (yb - ya)), yb
            else: bx, by = x0, yb - (d - 2 * (x1 - x0) - (yb - ya))
            c.drawCircle(bx, by, 10, rad(bx, by, 10, [(1, .8, .45), (1, .7, .3)], [.35, 0]))
            c.drawCircle(bx, by, 3.2, P_((1, .9, .65), .9))
        # wall mounts behind each wheel
        for g in G:
            c.drawCircle(g["x"] + 2, g["y"] + 4, RW + 4, P_((0, 0, 0), .45))
            c.drawCircle(g["x"], g["y"], RW + 2, P_((.07, .045, .03)))
    return s.makeImageSnapshot()

FACE = None
def draw_wheel(c, g, t):
    a = ang(g, t); v = velo(g, t)
    x, y = g["x"], g["y"]
    sc = 1 / S
    c.save(); c.translate(x, y); c.rotate(math.degrees(a)); c.scale(sc, sc)
    c.drawImage(FACE[0], -FACE[1] / 2, -FACE[1] / 2, SAMP)
    c.restore()
    # motion blur hint: faint ghost of the rim when spinning fast
    # hub
    c.drawCircle(x, y, 15, P_(WAL)); c.drawCircle(x, y, 15, S_(BRASS, 1, 2.2))
    text(c, f"{g['lab'][0]}{g['lab'][1]}", x, y + 6, F_HUB, CRM, .95)
    # flapper at the top: pivot above the rim; deflected by the pegs in the spin direction
    frac = (a / (2 * np.pi) * NSEG) % 1.0                    # peg position relative to the flapper
    dirn = 1 if v >= 0 else -1
    u = frac if dirn > 0 else 1 - frac
    push = min(1.0, u / .8) if u < .8 else (1 - (u - .8) / .2) ** 2   # pushed slowly, snaps back
    amp = 26 * min(1.0, abs(v) / .35)
    th = math.radians(dirn * amp * push)
    px, py = x, y - RW - 9
    L = 17
    tip = (px + L * math.sin(th), py + L * math.cos(th))
    p = skia.Path();
    nx, ny = math.cos(th), -math.sin(th)
    p.moveTo(px + 4.5 * nx, py + 4.5 * ny); p.lineTo(tip[0], tip[1]); p.lineTo(px - 4.5 * nx, py - 4.5 * ny); p.close()
    c.drawPath(p, P_((.75, .2, .14)))
    c.drawPath(p, S_((.4, .08, .05), .8, 1))
    c.drawCircle(px, py, 4.5, P_(BRASS_HI)); c.drawCircle(px, py, 4.5, S_(BRASS_LO, 1, 1))

BASE = None
def frame(f):
    global BASE, FACE
    if BASE is None: BASE = static_layer(); FACE = make_face()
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
            text(c, LET[i], col_x(i), 510, F_AX, AMBER, .9)
        for g in G: draw_wheel(c, g, t)
        yb = 1560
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
def tick(f0, bright=False):
    n = int(.05 * SR); t = np.arange(n) / SR
    f = f0 * (1.06 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + .5 * np.sin(2 * np.pi * 2.3 * f * t) * np.exp(-t * 160)
    s += bp(_cr.standard_normal(n), 2000, 6000) * np.exp(-t * 400) * (.5 if bright else .35)
    return s * np.minimum(1, t * 4000)
TICKS = {}
def audio(path):
    m = Mix(LOOP + 1)
    allt = []
    for g in G:
        pos = (g["ang"] - g["a0"]) / (2 * np.pi) * NSEG + (g["a0"] / (2 * np.pi) * NSEG)
        fl = np.floor(pos)
        idx = np.nonzero(np.diff(fl) != 0)[0]
        for k in idx: allt.append(TT[k])
        g["tk"] = TT[idx]
    allt = np.sort(np.array(allt))
    for g in G:
        f0 = note(5 + (8 - g["r"]) // 2 + (g["i"] % 3), 330.0)
        key = (round(f0, 1), g["odd"])
        if key not in TICKS: TICKS[key] = tick(f0, g["odd"])
        for t0 in g["tk"]:
            dens = np.searchsorted(allt, t0 + .03) - np.searchsorted(allt, t0 - .03)
            m.add(TICKS[key], t0, .9 / math.sqrt(max(1, dens)), g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 90, 600) * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "wheels; odd", ODD, "turns", round(ODDG["turns"], 3), "min vel", round(ODDG["vel"].min(), 2))
    print("decoys:", [g["lab"] for g in G if g.get("dec")])
    print("turns int?", max(abs(g["turns"] - round(g["turns"])) for g in G))
    for e in EV:
        print("at", e, "slow(<.3 rev/s)", sum(1 for g in G if 0 <= velo(g, e) < .3), "reversing", [g["lab"] for g in G if velo(g, e) < 0])
    print("any other negative", [g["lab"] for g in G if not g["odd"] and g["vel"].min() < 0])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_wheels.mp4"))
