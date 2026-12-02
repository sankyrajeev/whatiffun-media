"""SPOT IT v3 (15:00, 2026-12-02): WHICH OFFICE CHAIR / NEVER STOPS?
63 identical office swivel chairs (cognac leather seat + backrest, charcoal shell, chrome 5-star base)
on a PERSPECTIVE OFFICE FLOOR: 9 columns A-I x 7 rows, back rows a little smaller and closer together.
Every chair gets a push (a swoosh + a little hop), spins 1-2 turns, slows and SITS STILL for 0.8-1.5 s,
3 or 4 pushes per loop (+-25% jitter, random phase, either direction).
DECOYS: at each of the odd one's moments ~5 chairs are pushed right after a rest, ~5 creep to a stop.
ONE chair (ODD) never stops: twice per loop, just as its spin has died to a slow creep, it speeds straight
back up to a full spin in ~0.35 s with NO push.  It never sits still in the whole loop.
Rule type: NEVER STOPS.  Sound: a soft swivel tick each time a backrest swings past the front
(pentatonic by row, panned by x, density-normalised) + a soft thump per push; the odd chair's ticks are
a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_chairs.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/chairs"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGHI"
NC, NR = 9, 7
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.3,10.4").split(",")]
SCALE0, SCALE1 = float(os.environ.get("S0", ".86")), float(os.environ.get("S1", "1.0"))
CP1 = float(os.environ.get("CP", "104"))
YF0 = float(os.environ.get("YF0", "690"))    # floor line of row 1
RP1 = float(os.environ.get("RP", "142"))
rng = np.random.default_rng(int(os.environ.get("SEED", "12021500")))

def rscale(r): return SCALE0 + (SCALE1 - SCALE0) * r / (NR - 1)
def col_x(i, r): return W / 2 + (i - (NC - 1) / 2) * CP1 * rscale(r) / SCALE1
YF = [YF0]
for r in range(1, NR): YF.append(YF[-1] + RP1 * (rscale(r - 1) + rscale(r)) / (2 * SCALE1))
def row_y(r): return YF[r]

NS = 3600
TT = np.arange(NS) / NS * LOOP
DT = LOOP / NS

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i, r), y=row_y(r), s=rscale(r)))
ODDG = [g for g in G if g["odd"]][0]
near = lambda g: abs(g["i"] - ODDG["i"]) <= 1 and abs(g["r"] - ODDG["r"]) <= 1
cand = [g for g in G if not g["odd"] and not near(g)]
perm = list(rng.permutation(len(cand)))
dec_re = [cand[j] for j in perm[:NDEC * len(EV)]]
dec_tail = [cand[j] for j in perm[NDEC * len(EV):2 * NDEC * len(EV)]]

def ease_spin(u):           # angle fraction: fast start, long slow creep to a stop
    return 1 - (1 - u) ** 2.5

def build(g, anchor=None, kind=None):
    jit = rng.uniform(.8, 1.25)
    phi = np.zeros(NS)
    g["pushes"] = []
    if g["odd"]:
        a = rng.uniform(-.5, .5)
        sgn = rng.choice([-1, 1])
        segs = []
        for k in range(len(EV)):
            s0, s1 = EV[k], EV[(k + 1) % len(EV)]
            D = (s1 - s0) % LOOP
            n = int(round(D / DT))
            tau = np.arange(n) * DT
            tail = .075
            up = np.clip(tau / .35, 0, 1); up = up * up * (3 - 2 * up)
            dec = tail + (1 - tail) * np.clip(1 - (tau - .3) / 2.3, 0, 1) ** 2
            om = tail * (1 - up) + up * dec
            segs.append((s0, n, om))
        # scale so each segment turns ~1.7 turns and the loop total is a whole number of turns
        tot = [om.sum() * DT for (_, _, om) in segs]
        k_turns = 5
        scale = k_turns * 2 * math.pi / sum(tot)
        for (s0, n, om) in segs:
            ang = a + sgn * np.cumsum(om) * DT * scale
            idx = (int(round(s0 / DT)) + np.arange(n)) % NS
            phi[idx] = np.concatenate([[a], ang[:-1]])
            a = ang[-1]
        g["peak"] = scale / (2 * math.pi)
    else:
        n = int(rng.choice([3, 4], p=[.45, .55]))
        seg = LOOP / n
        rests = [rng.uniform(.8, 1.5) for _ in range(n)]
        ra = [rng.uniform(-.75, .75) + (math.pi if rng.random() < .12 else 0) for _ in range(n)]
        off = rng.uniform(0, LOOP)
        if kind == "re": off = anchor + rng.uniform(-.12, .1)
        starts = [off + k * seg for k in range(n)]
        if kind == "tail":
            D0 = seg - rests[0]
            st = anchor - D0 + rng.uniform(-.05, .3)
            starts = [st + k * seg for k in range(n)]
        # fill rests first (constant angle), then spins from previous rest to the next
        for k in range(n):
            prev = ra[k - 1]
            D = (seg - rests[k]) / jit ** .3
            D = min(D, seg - .6)
            turns = 1 if D < 2.0 else rng.choice([1, 2], p=[.6, .4])
            sgn = rng.choice([-1, 1])
            d = (ra[k] - prev) % (2 * math.pi)
            if sgn < 0: d = d - 2 * math.pi
            delta = d + sgn * 2 * math.pi * round(turns)
            if abs(delta) < 2 * math.pi * .9: delta += sgn * 2 * math.pi
            nn = int(round(D / DT))
            u = np.arange(nn) / nn
            idx = (int(round((starts[k] % LOOP) / DT)) + np.arange(nn)) % NS
            phi[idx] = prev + delta * ease_spin(u)
            # rest until the next push
            nr = int(round((seg - D) / DT))
            idx2 = (idx[-1] + 1 + np.arange(nr)) % NS
            phi[idx2] = ra[k]
            g["pushes"].append((starts[k] % LOOP, sgn))
    g["phi"] = phi

for g in G:
    if g in dec_re: build(g, EV[dec_re.index(g) % len(EV)], "re"); g["dec"] = "pushed"
    elif g in dec_tail: build(g, EV[dec_tail.index(g) % len(EV)], "tail"); g["dec"] = "settling"
    else: build(g)

def angle(g, t):
    s = (t % LOOP) / DT
    k = int(s) % NS; f = s - int(s)
    a0, a1 = g["phi"][k], g["phi"][(k + 1) % NS]
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    return a0 + d * f

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH OFFICE CHAIR", "NEVER STOPS?"
QS = 84
while font(TF_BOLD, QS).measureText(L1) + len(L1) > 880: QS -= 1
F_Q = font(TF_BOLD, QS)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .9), (.95, .89, .77), (.70, .62, .48)
LEA_HI, LEA, LEA_LO, LEA_DK = (.98, .70, .38), (.84, .50, .22), (.58, .31, .12), (.36, .18, .07)
SH_HI, SH, SH_LO = (.30, .27, .25), (.17, .155, .145), (.08, .07, .065)
CHR_HI, CHR, CHR_LO = (.92, .90, .86), (.62, .60, .57), (.30, .29, .27)

# chair geometry (scale 1, origin = floor under the swivel, y up negative)
SEAT_Y, SEAT_W, SEAT_H = -58, 64, 15
BACK_D, BACK_W, BACK_B, BACK_T, BACK_TH = 24, 58, -68, -124, 9
ARM_A, ARM_L, ARM_Y = 33, 30, -76

def draw_base(c):
    # 5-star base (does not swivel) + casters
    for k in range(5):
        a = math.radians(90 + k * 72 + 18)
        ex, ey = 31 * math.cos(a), 8 * math.sin(a) + 2
        c.drawLine(0, -4, ex, ey - 3, S_(CHR_LO, 1, 6))
        c.drawLine(0, -5, ex, ey - 4, S_(CHR, 1, 3))
    for k in range(5):
        a = math.radians(90 + k * 72 + 18)
        ex, ey = 31 * math.cos(a), 8 * math.sin(a) + 2
        c.drawCircle(ex, ey + 1, 4.2, P_(SH_LO))
        c.drawCircle(ex - 1, ey, 1.6, P_(SH_HI, .9))
    c.drawOval(skia.Rect(-7, -10, 7, -1), P_(CHR_LO))
    # gas lift
    c.drawRect(skia.Rect(-4.5, -48, 4.5, -6), lin(-4.5, 0, 4.5, 0, [CHR_LO, CHR_HI, CHR, CHR_LO], [0, .35, .6, 1]))
    c.drawRect(skia.Rect(-6.5, -30, 6.5, -6), lin(-6.5, 0, 6.5, 0, [SH_LO, SH_HI, SH, SH_LO], [0, .35, .6, 1]))

def draw_back(c, th):
    cs, sn = math.cos(th), math.sin(th)
    xb = -BACK_D * sn
    w = BACK_W * abs(cs) + BACK_TH * abs(sn)
    front = cs > 0
    # stem from under the seat to the backrest
    c.drawLine(0, SEAT_Y + 4, xb, BACK_B + 6, S_(SH_LO, 1, 7))
    c.drawLine(0, SEAT_Y + 3, xb, BACK_B + 5, S_(SH_HI, .7, 2.5))
    r = skia.Rect(xb - w / 2, BACK_T, xb + w / 2, BACK_B)
    rad = min(14, w / 2)
    face = abs(cs)
    if front:
        cols = [mixc(SH, LEA_LO, face), mixc(SH_HI, LEA_HI, face), mixc(SH, LEA, face), mixc(SH_LO, LEA_DK, face)]
    else:
        cols = [SH_LO, SH_HI, SH, SH_LO]
    # light comes from the left: shade by facing direction
    c.drawRRect(skia.RRect.MakeRectXY(r, rad, rad), lin(r.left(), 0, r.right(), 0, cols, [0, .3, .62, 1]))
    if front and face > .25:
        # cushion seams: 3 horizontal channels
        for k in range(1, 4):
            y = BACK_T + (BACK_B - BACK_T) * k / 4
            c.drawLine(r.left() + 5, y, r.right() - 5, y, S_(LEA_DK, .45 * face, 1.4))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(r.left() + w * .14, BACK_T + 8, r.left() + w * .26, BACK_B - 10), 3, 3),
                    P_((1, .9, .75), .18 * face))
    elif not front and face > .3:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(r.left() + 6, BACK_T + 8, r.right() - 6, BACK_B - 8), 8, 8),
                    S_(SH_HI, .5 * face, 1.2))
    # thickness rim on the edge
    c.drawRRect(skia.RRect.MakeRectXY(r, rad, rad), S_(SH_LO, .9, 1.4))

def draw_seat(c, th):
    cs, sn = math.cos(th), math.sin(th)
    w = SEAT_W * (abs(cs) * .9 + abs(sn) * .8) + 4
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2, SEAT_Y + 9, w / 2, SEAT_Y + 15), 3, 3), P_(SH_LO))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2, SEAT_Y - 6, w / 2, SEAT_Y + 11), 9, 8),
                lin(-w / 2, 0, w / 2, 0, [LEA_LO, LEA_HI, LEA, LEA_DK], [0, .3, .65, 1]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 + 6, SEAT_Y - 5, w / 2 - 6, SEAT_Y - 1), 3, 3), P_((1, .88, .7), .2))

def draw_arm(c, th, side):
    cs, sn = math.cos(th), math.sin(th)
    ax = side * ARM_A * cs
    L = ARM_L * abs(sn) + 7
    fx = sn * 4   # arm pad shifts a little towards the chair's front
    c.drawLine(ax, SEAT_Y, ax, ARM_Y + 4, S_(SH_LO, 1, 5))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(ax + fx - L / 2, ARM_Y - 4, ax + fx + L / 2, ARM_Y + 4), 4, 4),
                lin(0, ARM_Y - 4, 0, ARM_Y + 4, [SH_HI, SH, SH_LO]))

def draw_chair_body(c, th):
    cs, sn = math.cos(th), math.sin(th)
    back_behind = cs > 0        # backrest is behind the seat when the chair faces us
    arms = [(-1, sn * ARM_A * -1 * -1), (1, 0)]
    # arm depth: right-vector r=(cos, -sin) in (x,z); arm side s at z = -s*ARM_A*sin
    arm_z = {s: -s * ARM_A * sn for s in (-1, 1)}
    draw_base(c)
    if back_behind: draw_back(c, th)
    for s in (-1, 1):
        if arm_z[s] < 0: draw_arm(c, th, s)
    draw_seat(c, th)
    for s in (-1, 1):
        if arm_z[s] >= 0: draw_arm(c, th, s)
    if not back_behind: draw_back(c, th)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # perspective office floor: a warm walnut trapezoid with converging board lines
        ytop, ybot = row_y(0) - 40, row_y(NR - 1) + 34
        xl0, xr0 = col_x(0, 0) - 60, col_x(NC - 1, 0) + 60
        xl1, xr1 = col_x(0, NR - 1) - 66, col_x(NC - 1, NR - 1) + 66
        fl = skia.Path(); fl.moveTo(xl0, ytop); fl.lineTo(xr0, ytop); fl.lineTo(xr1, ybot); fl.lineTo(xl1, ybot); fl.close()
        c.drawPath(fl, lin(0, ytop, 0, ybot, [(.10, .075, .055), (.17, .115, .075)]))
        c.save(); c.clipPath(fl, True)
        for k in range(17):
            u = k / 16
            c.drawLine(xl0 + (xr0 - xl0) * u, ytop, xl1 + (xr1 - xl1) * u, ybot, S_((.05, .035, .025), .55, 1.2))
        c.restore()
        c.drawPath(fl, S_((.55, .42, .25), .35, 1.5))
        for r in range(NR):
            y, sc = row_y(r), rscale(r)
            xa, xb = col_x(0, r) - 58 * sc, col_x(NC - 1, r) + 58 * sc
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, y - 14 * sc, xb, y + 16 * sc), 8, 8),
                        lin(0, y - 14 * sc, 0, y + 16 * sc, [(.26, .18, .11), (.19, .13, .08)]))
            c.drawLine(xa + 6, y + 16 * sc, xb - 6, y + 16 * sc, S_((.75, .58, .32), .35, 1.4))
        for r in range(NR):
            for i in range(NC):
                x, y, sc = col_x(i, r), row_y(r), rscale(r)
                c.drawOval(skia.Rect(x - 44 * sc, y - 9 * sc, x + 44 * sc, y + 14 * sc),
                           P_((0, 0, 0), .35, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    return s.makeImageSnapshot()

def draw_chair(c, g, t):
    th = angle(g, t)
    x, y, sc = g["x"], g["y"], g["s"]
    hop = 0
    hit = None
    for (p, sgn) in g["pushes"]:
        dt = (t - p) % LOOP
        if dt < .3: hit = (dt, sgn)
    if hit: hop = 5 * math.sin(math.pi * min(1, hit[0] / .22))
    c.save(); c.translate(x, y); c.scale(sc, sc)
    draw_base(c) if False else None
    c.save(); c.translate(0, -hop * (1 if hit else 0))
    draw_chair_body(c, th)
    c.restore()
    if hit:
        dt, sgn = hit
        a = max(0, 1 - dt / .3)
        # swoosh arcs around the seat in the spin direction
        for k in range(3):
            rr = 44 + k * 7 + dt * 30
            oval = skia.Rect(-rr, SEAT_Y - 14 - rr * .22, rr, SEAT_Y - 14 + rr * .22)
            start = 20 if sgn > 0 else 200
            c.drawArc(oval, start + k * 10 + dt * 200 * sgn, 70, False, S_(CRM_HI, .75 * a * (1 - k * .25), 2.6))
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
            text(c, LET[i], col_x(i, 0), 512, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), col_x(0, r) - 62 * rscale(r) - 14, row_y(r) - 52 * rscale(r), F_AX, AMBER, .9)
        for g in G: draw_chair(c, g, t)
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
def tick(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.09 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 55) * .45 + .25 * np.sin(2 * np.pi * 2.76 * f * t + 1) * np.exp(-t * 80))
    s += bp(rg.standard_normal(n), 1800 * (1.08 if bright else 1), 6000) * np.exp(-t * 260) * .3
    return s * np.minimum(1, t * 4000)
def push(seed):
    rg = np.random.default_rng(seed)
    n = int(.3 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (85 * t + 30 * (1 - np.exp(-t * 25)) / 25)) * np.exp(-t * 18) * .55
    sw = bp(rg.standard_normal(n), 500, 3000) * np.exp(-((t - .08) / .06) ** 2) * .35
    return (body + sw) * np.minimum(1, t * 3000)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        ph = g["phi"]
        # a tick each time the backrest swings past the front (angle crosses a multiple of 2*pi)
        q = np.floor((ph + math.pi) / (2 * math.pi))
        qq = np.concatenate([q, q[:1]])
        cr = np.nonzero(np.diff(qq) != 0)[0]
        for j in cr: ev.append((k, TT[j], 1.0, "tick"))
        for (p, _) in g["pushes"]: ev.append((k, p, 1.0, "push"))
    et = np.array([e[1] for e in ev])
    for k, t0, lv, kind in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .05) | (np.abs(et - t0) > LOOP - .05)).sum()))
        if kind == "tick":
            s = tick(k * 131 + int(t0 * 977), note(9 + (8 - g["r"]) // 2 + (g["i"] % 3), 220.0), g["odd"])
            m.add(s, t0, .42 / dens, g["x"])
        else:
            m.add(push(k * 17 + int(t0 * 31)), t0, .40 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 800) * .010
    return m.save(path, fade_in=.0, fade_out=.01)

def speed(g, t): return abs((angle(g, t + .05) - angle(g, t) + math.pi) % (2 * math.pi) - math.pi) / .05

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "chairs; odd", ODD, "headline size", QS, "rows y", [round(y) for y in YF])
    print("decoys pushed:", [g["lab"] for g in dec_re], "settling:", [g["lab"] for g in dec_tail])
    still = lambda g, t: speed(g, t) < .05 and speed(g, t + .1) < .05
    print("fraction still", [round(np.mean([still(g, t) for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("odd ever still?", any(still(ODDG, t) for t in np.arange(0, 12, 1 / 30)))
    print("odd min speed rad/s", round(min(speed(ODDG, t) for t in np.arange(0, 12, 1 / 30)), 2),
          "max", round(max(speed(ODDG, t) for t in np.arange(0, 12, 1 / 30)), 2))
    print("others max speed", round(max(speed(g, t) for g in G[:20] for t in np.arange(0, 12, 1 / 30)), 2))
    print("seam", max(abs(((g["phi"][0] - g["phi"][-1]) + math.pi) % (2 * math.pi) - math.pi) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_chairs.mp4"))
