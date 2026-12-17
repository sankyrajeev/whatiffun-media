"""SPOT IT v3 (18:00, 2026-12-17): WHICH RUNNER / FALSE STARTS?
60 identical cartoon sprinters, 5 columns A-E x 12 rows. Each row is a strip of running track (terracotta lanes,
white lines, a dark stadium with a crowd above); rows run left-to-right and right-to-left in turn.
Every runner crouches in its starting blocks, its own little starter's pistol fires (yellow flash + white smoke
puff), it sprints to the finish line, stops, jogs back, crouches down again: 3-4 races per 12 s loop, random phase,
+-25% timing, so runners are bolting, sprinting and jogging everywhere all the time.
Legal DECOYS at the odd one's moments: FLINCH (rocks forward in the blocks and settles back), LATE (the gun fires
and it reacts slowly), QUICK (an explosive start, very fast race).
ONE (ODD) twice per loop leaves the blocks with NO shot; its pistol only fires ~0.5 s later, when it is already
half-way down the track. Rule type: MOVES WHEN IT SHOULD STAY STILL (false start).  Accent: EMERALD.
Family: sprinters (new, a CHARACTER).  Arrangement: TRACK-LANE ROWS, alternating direction (5 x 12).
Sound: a soft 'pop' per shot + light footstep taps per sprint (pentatonic by row, panned by x); the odd one's
late pop is a touch higher.
Reproduce: python3 spot_runners.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/rn"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 132.0, 980.0
YTOP, YBOT = 516.0, 1524.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
EV = [float(os.environ.get("EV1", "4.5")), float(os.environ.get("EV2", "10.4"))]
SEED = int(os.environ.get("SEED", "1718"))
KS = float(os.environ.get("KS", "1.8"))
LAG = float(os.environ.get("LAG", ".45"))       # how long before its heat's gun the odd one leaves
rng = np.random.default_rng(SEED)

GY = 45.0                     # ground (feet) y, cell-local, +y down
XS = -46.0                    # start-line x (runner faces +x)
XF = 52.0                     # finish-line x
TRK = -4.0                     # top of the track
HIPH = 20.0                   # standing hip height (figure units)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, s=1 if r % 2 == 0 else -1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]
R0 = ODDG["r"]

def wrap(t): return t % LOOP

# ---------------- timelines: each ROW is one heat with one starter's gun ----------------
def guns_for(r):
    """the row's gun times (sorted, in [0, LOOP)), 2-3 heats per loop, gaps >= 3.5 s"""
    if r == R0: return sorted(wrap(e + LAG) for e in EV)
    fixed = {R0 + 1: [EV[0] + .05], R0 - 1: [EV[0] - .4], R0 + 2: [EV[1] - .4], R0 - 2: [EV[1] + .05], R0 + 3: [EV[0] - .3]}.get(r)
    for _ in range(2000):
        n = 3 if rng.random() < .6 else 2
        gaps = rng.uniform(3.8, 6.5, n)
        if abs(gaps.sum() - LOOP) > .01:
            gaps = gaps / gaps.sum() * LOOP
        if gaps.min() < 3.8 or gaps.max() > 6.5: continue
        t0 = fixed[0] if fixed else rng.uniform(0, LOOP)
        gs = sorted(wrap(t0 + x) for x in np.concatenate([[0], np.cumsum(gaps)[:-1]]))
        return gs
    raise RuntimeError("guns")
ROWGUNS = [guns_for(r) for r in range(NR)]
HOLD = [[rng.uniform(.95, 1.25) for _ in gs] for gs in ROWGUNS]

def in_set(gs, t, react=.12, margin=.55):
    """True if at time t a runner of this heat is surely crouched waiting (race done, next gun > margin away)"""
    nxt = min((g - t) % LOOP for g in gs)
    prv = min((t - g) % LOOP for g in gs)
    return nxt > margin and prv > 3.15

def build(g, kind_at=None):
    """segments for runner g; kind_at = list of (kind, time) decoys: FLINCH at time / LATE at that gun"""
    gs = ROWGUNS[g["r"]]
    kind_at = kind_at or []
    races = []
    for G_ in gs:
        late = any(k == "LATE" and abs(wrap(t - G_)) < .3 for k, t in kind_at)
        if g["odd"]:
            races.append((G_ - LAG, "FRUN", 1.15))
        else:
            races.append((G_ + (rng.uniform(.33, .4) if late else rng.uniform(.02, .1)), "RUN", rng.uniform(.74, 1.0)))
    segs = []
    n = len(races)
    for k in range(n):
        st, rk, rd = races[k]
        nxt = races[(k + 1) % n][0] + (LOOP if k == n - 1 else 0)
        gn = gs[(k + 1) % n] + (LOOP if k == n - 1 else 0)          # the heat's next gun
        crouched = gn - HOLD[g["r"]][(k + 1) % n] + rng.uniform(-.05, .05)   # the whole heat is down together
        t = st
        for kk, d in [(rk, rd), ("STOP", .28)]:
            segs.append((t, t + d, kk)); t += d
        avail = crouched - .36 - t
        jog = min(1.5, avail)
        assert jog > .7, (g["lab"], avail)
        segs.append((t, t + jog, "JOG")); t += jog
        if crouched - .36 - t > .01:
            segs.append((t, crouched - .36, "IDLE")); t = crouched - .36
        segs.append((t, t + .36, "DOWN")); t += .36
        wait = nxt - t
        assert wait > .1, (g["lab"], wait)
        fl = [tt for k_, tt in kind_at if k_ == "FLINCH" and 0 < (tt - t) % LOOP < wait - .52]
        if fl:
            tf = t + (fl[0] - t) % LOOP
            segs += [(t, tf, "SET"), (tf, tf + .5, "FLN"), (tf + .5, nxt, "SET")]
        else:
            segs.append((t, nxt, "SET"))
    g["off"] = segs[0][0]; g["segs"] = segs; g["s0"] = [a for a, _, _ in segs]
    g["phase"] = rng.uniform(0, 6.28)

def seg_at(g, t):
    tt = g["off"] + (t - g["off"]) % LOOP
    k = bisect.bisect_right(g["s0"], tt) - 1
    a, b, kind = g["segs"][k]
    return kind, tt - a, b - a, k

def cell(lab):
    return [g for g in G if "%s%d" % g["lab"] == lab][0]
DEC = []
def deco(g, kind, t):
    g["dec"] = (kind, t); DEC.append(("%s%d" % g["lab"], kind, round(wrap(t), 2)))
# legal decoys around the odd one's two false starts
row = lambda r: [g for g in G if g["r"] == r and not g["odd"]]
oi = ODDG["i"]
near = lambda r: sorted(row(r), key=lambda g: abs(g["i"] - oi) + rng.uniform(0, 1.5))
cands = [("FLINCH", R0, wrap(e - .4)) for e in EV]
for e in EV:
    for r in (R0, R0 - 1, R0 + 1, R0 + 2, R0 - 2):
        if 0 <= r < NR and in_set(ROWGUNS[r], wrap(e)): cands.append(("FLINCH", r, wrap(e + rng.uniform(-.1, .15))))
for r, e in ((R0 + 1, EV[0] + .05), (R0 - 2, EV[1] + .05)):
    cands.append(("LATE", r, wrap(e)))
used = set()
for kind, r, t in cands:
    if len(DEC) >= 6: break
    for g in near(r):
        if id(g) in used: continue
        used.add(id(g)); deco(g, kind, t); break
for g in G:
    d = g.get("dec")
    extra = []
    if not g["odd"] and not d and rng.random() < .2:   # random legal flinches / slow reactions everywhere
        gs = ROWGUNS[g["r"]]
        if rng.random() < .5:
            tt = rng.uniform(0, LOOP)
            if in_set(gs, tt): extra = [("FLINCH", tt)]
        else:
            extra = [("LATE", rng.choice(gs))]
    build(g, ([d] if d else []) + extra)

def flash_times(r): return ROWGUNS[r]

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

# ---------------- poses ----------------
# a pose = facing f, hip (x, y) cell-local, lean (deg, + = forward), feet[2], hands[2] relative to hip (figure units,
# in the facing frame, +x = forward)
def set_pose(fl=0.0):
    return dict(f=1, hip=(XS + 6 + 5 * fl, GY - 15 * KS + 1.5 * fl), lean=70 - 8 * fl,
                feet=[(4 - 5 * fl, 15), (-7 - 5 * fl, 15)], hands=[(15 - 3 * fl, 15), (14 - 3 * fl, 15)])
def stand_pose(x, f):
    return dict(f=f, hip=(x, GY - HIPH * KS), lean=3, feet=[(3, HIPH), (-3, HIPH)], hands=[(3, 3), (-2, 3)])
def run_rel(ph, stride, lift, lean, arm):
    feet, hands = [], []
    for k in (0, 1):
        p = ph + k * math.pi
        fx = stride * math.sin(p)
        fy = HIPH - 1 - lift * max(0.0, math.cos(p))
        feet.append((fx, fy))
        hands.append((-arm * math.sin(p) + 3, 4 + 2 * math.cos(p)))
    return dict(lean=lean, feet=feet, hands=hands)

def lerp(a, b, u):
    if isinstance(a, tuple): return tuple(x + (y - x) * u for x, y in zip(a, b))
    if isinstance(a, list): return [lerp(x, y, u) for x, y in zip(a, b)]
    return a + (b - a) * u
def blend(P, Q, u):
    return dict(f=Q["f"] if u > .5 else P["f"], hip=lerp(P["hip"], Q["hip"], u), lean=lerp(P["lean"], Q["lean"], u),
                feet=lerp(P["feet"], Q["feet"], u), hands=lerp(P["hands"], Q["hands"], u))

def sprint(dt, du, ph0):
    """runner in a sprint of length du, dt in: hip x eased, run cycle"""
    u = dt / du
    x = (XS + 6) + (XF - 4 - (XS + 6)) * (u * u * (2 - u) * .55 + .45 * sm(u))
    om = 2 * math.pi * (3.4 if du > .7 else 4.2)
    rel = run_rel(ph0 + dt * om, 12, 9, 22, 10)
    P = dict(f=1, hip=(x, GY - HIPH * KS + 2 - 1.8 * abs(math.sin(ph0 + dt * om))), **rel)
    if dt < .22:                    # drive out of the blocks
        P = blend(set_pose(), P, sm(dt / .22))
    return P

def state(g, t):
    kind, dt, du, k = seg_at(g, t)
    u = dt / du
    ph = g["phase"]
    if kind == "SET":
        P = set_pose(); P["hip"] = (P["hip"][0], P["hip"][1] - .6 * math.sin(t * 5 + ph)); return P
    if kind == "FLN":
        return set_pose(math.sin(math.pi * min(1, u * 1.25)) ** .7)
    if kind in ("RUN", "FRUN"):
        return sprint(dt, du, ph)
    if kind == "STOP":
        a = sprint(du * .999, du, ph) if False else None
        end = sprint(.849, .85, ph)
        end["hip"] = (XF - 4, end["hip"][1])
        S = stand_pose(XF - 4 + 6 * sm(u) * (1 - u) * 4 * .25, 1)
        return blend(end, S, sm(u))
    if kind == "JOG":
        x = (XF - 4) + ((XS + 6) - (XF - 4)) * (.12 * sm(u) + .88 * u if u < 1 else 1)
        x = (XF - 4) + ((XS + 6) - (XF - 4)) * sm(u * .6 + .4 * u)
        om = 2 * math.pi * 2.3
        rel = run_rel(ph + dt * om, 7, 6, 8, 6)
        P = dict(f=-1, hip=(x, GY - HIPH * KS + 1 - 1.2 * abs(math.sin(ph + dt * om))), **rel)
        if u > .85: P = blend(P, stand_pose(XS + 6, -1), sm((u - .85) / .15))
        if u > .97: P["f"] = 1
        return P
    if kind == "IDLE":
        om = 2 * math.pi * 2.2
        rel = run_rel(ph + dt * om, 2.5, 11, 2, 7)
        P = dict(f=1, hip=(XS + 4, GY - HIPH * KS - 2.5 * abs(math.sin(ph + dt * om))), **rel)
        e = min(1, dt / .25, (du - dt) / .25)
        return blend(stand_pose(XS + 4, 1), P, sm(e))
    if kind == "DOWN":
        return blend(stand_pose(XS + 6, 1), set_pose(), sm(u))
    raise ValueError(kind)

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH RUNNER"), os.environ.get("L2", "FALSE STARTS?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.24, .86, .55)                          # emerald
STAND_T, STAND_B = (.36, .55, .80), (.62, .76, .90)
TRACK_T, TRACK_B = (.78, .38, .27), (.64, .29, .21)
SKIN = (.93, .70, .52); SKIN_D = (.74, .50, .36)
VEST = ACC; VEST_D = (.13, .55, .34)
SHORTS = (.12, .14, .22)
INK = (.07, .05, .07)

def cell_rect(g):
    return skia.Rect(g["cx"] - CWD / 2 + 3, g["cy"] - RH / 2 + 3, g["cx"] + CWD / 2 - 3, g["cy"] + RH / 2 - 3)

def draw_cell_static(c, g):
    hw, hh = CWD / 2 - 3, RH / 2 - 3
    c.drawRect(skia.Rect(-hw, -hh, hw, TRK), lin(0, -hh, 0, TRK, [STAND_T, STAND_B]))
    # crowd dots in the stands
    rs = np.random.default_rng(g["i"] * 31 + g["r"] * 7)
    for k in range(26):
        x = rs.uniform(-hw + 3, hw - 3); y = rs.uniform(-hh + 4, TRK - 6)
        col = [(.9, .85, .7), (.5, .6, .8), (.8, .45, .4), (.6, .75, .6)][k % 4]
        c.drawCircle(x, y, 1.6, P_(col, .0))
    # stadium stand band with a crowd + a white rail
    c.drawRect(skia.Rect(-hw, TRK - 22, hw, TRK - 3), P_((.20, .27, .42)))
    for k in range(34):
        x = rs.uniform(-hw + 2, hw - 2); y = rs.uniform(TRK - 20, TRK - 6)
        col = [(.98, .9, .75), (.95, .55, .45), (.98, .85, .4), (.7, .85, 1)][k % 4]
        c.drawCircle(x, y, 2.0, P_(col, .75))
    c.drawRect(skia.Rect(-hw, TRK - 3, hw, TRK), P_((1, 1, 1), .9))
    c.drawRect(skia.Rect(-hw, TRK, hw, hh), lin(0, TRK, 0, hh, [TRACK_T, TRACK_B]))
    c.drawLine(-hw, hh - 1, hw, hh - 1, S_((1, 1, 1), .75, 2))
    c.drawLine(-hw, TRK + 1, hw, TRK + 1, S_((1, 1, 1), .75, 2))
    # start line + finish line (checkered)
    c.drawLine(XS - 4, TRK + 2, XS - 4, hh - 2, S_((1, 1, 1), .85, 2.4))
    for k in range(int((hh - TRK) / 5)):
        for j in range(2):
            col = (1, 1, 1) if (k + j) % 2 == 0 else (.1, .1, .1)
            c.drawRect(skia.Rect(XF + 3 + j * 4, TRK + 2 + k * 5, XF + 7 + j * 4, TRK + 7 + k * 5), P_(col, .9))
    # starting blocks
    p = skia.Path(); p.moveTo(XS - 2, GY + 1); p.lineTo(XS + 12, GY + 1); p.lineTo(XS + 12, GY - 4); p.close()
    c.drawPath(p, P_((.55, .58, .64))); c.drawPath(p, S_(INK, .5, 1))
    # the heat's starter lamp (above the start line, in the stands)
    c.drawCircle(XS + 2, -RH / 2 + 15, 7, P_((.30, .30, .34)))
    c.drawCircle(XS + 2, -RH / 2 + 15, 7, S_(INK, .6, 1.2))
LAMP = (XS + 2, -RH / 2 + 15)

def draw_shot(c, g, t, hw, hh):
    """the whole heat (row) flashes when its gun fires"""
    for ts in ROWGUNS[g["r"]]:
        dt = (t - ts) % LOOP
        if dt > .45: continue
        a = (1 - dt / .45) ** 1.5
        c.drawRect(skia.Rect(-hw, -hh, hw, hh), P_((1, .97, .8), .5 * a))
        c.drawCircle(*LAMP, 7, P_((1, .92, .4), a))
        c.drawCircle(*LAMP, 9 + 30 * dt, P_((1, .75, .2), .6 * a))
        if dt < .16:
            rad = 12 + 60 * dt; p = skia.Path()
            for k in range(10):
                ang = k * math.pi / 5; rr_ = rad if k % 2 == 0 else rad * .42
                (p.moveTo if k == 0 else p.lineTo)(LAMP[0] + rr_ * math.cos(ang), LAMP[1] + rr_ * math.sin(ang))
            p.close(); c.drawPath(p, P_((1, .8, .2), .95 * (1 - dt / .16))); c.drawPath(p, S_((.6, .3, .05), .8 * (1 - dt / .16), 1.5))

def ik(R, T, l1, l2, bend):
    dx, dy = T[0] - R[0], T[1] - R[1]
    d = max(1e-3, min(l1 + l2 - .01, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    al = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    return (R[0] + l1 * math.cos(a + bend * al), R[1] + l1 * math.sin(a + bend * al))

def limb(c, R, T, l1, l2, bend, col, w):
    J = ik(R, T, l1, l2, bend)
    dx, dy = T[0] - R[0], T[1] - R[1]
    d = math.hypot(dx, dy)
    if d > l1 + l2:
        T = (R[0] + dx / d * (l1 + l2), R[1] + dy / d * (l1 + l2))
    p = skia.Path(); p.moveTo(*R); p.lineTo(*J); p.lineTo(*T)
    c.drawPath(p, S_(INK, .9, w + 2.6)); c.drawPath(p, S_(col, 1, w))

def draw_runner(c, P):
    """origin at hip, figure units, facing +x"""
    c.save(); c.scale(KS, KS)
    ln = math.radians(P["lean"])
    sh = (13 * math.sin(ln), -13 * math.cos(ln))
    hd = (sh[0] + 7.5 * math.sin(ln + .15), sh[1] - 7.5 * math.cos(ln + .15))
    # far limbs
    limb(c, (0, 0), P["feet"][1], 10.5, 10.5, -1, SKIN_D, 5.8)
    limb(c, sh, (sh[0] + P["hands"][1][0], sh[1] + P["hands"][1][1]), 8.5, 8.5, 1, SKIN_D, 4.6)
    # torso
    p = skia.Path(); p.moveTo(0, 0); p.lineTo(*sh)
    c.drawPath(p, S_(INK, .95, 14)); c.drawPath(p, S_(VEST, 1, 11.4))
    c.drawCircle(0, 0, 6.8, P_(SHORTS))
    # near limbs
    limb(c, (0, 0), P["feet"][0], 10.5, 10.5, -1, SKIN, 6.0)
    limb(c, sh, (sh[0] + P["hands"][0][0], sh[1] + P["hands"][0][1]), 8.5, 8.5, 1, SKIN, 4.8)
    # head + hair band
    c.drawCircle(*hd, 6.4, S_(INK, .95, 2.4)); c.drawCircle(*hd, 6.4, P_(SKIN))
    c.drawArc(skia.Rect(hd[0] - 6.4, hd[1] - 6.4, hd[0] + 6.4, hd[1] + 6.4), 180, 180, True, P_((.25, .17, .12)))
    c.drawLine(hd[0] - 6, hd[1] - 1.5, hd[0] + 6, hd[1] - 1.5, S_(VEST, 1, 2))
    c.drawCircle(hd[0] + 3.4, hd[1] + 1, 1.1, P_(INK))
    c.restore()

BASE = None
def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 506, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = cell_rect(g)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 10, 10), skia.ClipOp.kIntersect, True)
            c.translate(g["cx"], g["cy"]); c.scale(g["s"], 1)
            draw_cell_static(c, g)
            c.restore()
    return base.makeImageSnapshot()

def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 880: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 360, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for g in G:
            R_ = cell_rect(g)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 10, 10), skia.ClipOp.kIntersect, True)
            c.translate(g["cx"], g["cy"]); c.scale(g["s"], 1)
            draw_shot(c, g, t, CWD / 2 - 3, RH / 2 - 3)
            P = state(g, t)
            c.save(); c.translate(*P["hip"]); c.scale(P["f"], 1); draw_runner(c, P); c.restore()
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 10, 10), S_((.9, .85, .7), .2, 1.4))
        yb = 1574
        text(c, "Comment its letter + number", W / 2, yb - 4, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def pop(f0):
    n = int(.2 * SR); t = np.arange(n) / SR
    s = bp(_cr.standard_normal(n), f0 * 2, f0 * 9) * np.exp(-t * 45) * .8
    s += np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 30) * .5
    return s * np.minimum(1, t * 1500) * .5
def tap(f0):
    n = int(.06 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 90) + bp(_cr.standard_normal(n), 1500, 6000) * np.exp(-t * 120) * .3
    return s * np.minimum(1, t * 2000) * .3
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 262.0)
        if g["i"] == 0:
            for ts in ROWGUNS[g["r"]]:
                evs.append((ts, ("p", round(note(g["r"] % 5, 196.0), 2)), W / 2, .9))
        for a, b, k in g["segs"]:
            if k in ("RUN", "FRUN"):
                n = 5
                for j in range(n):
                    evs.append((a + .1 + j * (b - a - .1) / n, ("t", round(f0 * 2 * (1.06 if g["odd"] else 1), 2)), g["cx"], .22))
    allt = np.sort([wrap(e[0]) for e in evs])
    for (t0, key, x, gain) in evs:
        t0 = wrap(t0)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = pop(key[1]) if key[0] == "p" else tap(key[1])
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft stadium murmur
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "runners; odd", ODD, "EV", EV, "decoys", DEC); print("row guns", [[round(x, 2) for x in gs] for gs in ROWGUNS])
    print("odd segs", [(round(wrap(a), 2), round(b - a, 2), k) for a, b, k in ODDG["segs"]])
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        for f in range(TOTAL):
            w.p.stdin.write(frame(f).makeImageSnapshot().toarray().tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_runners.mp4"))
