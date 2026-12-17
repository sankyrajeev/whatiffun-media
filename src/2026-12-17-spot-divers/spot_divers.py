"""SPOT IT v3 (13:00, 2026-12-17): WHICH DIVER / FALLS UPWARDS?
63 identical cartoon divers, 7 columns A-G x 9 rows. Each cell is a little evening pool: a tiled tower with a
springboard, a pool ladder and turquoise water. Towers alternate left/right in a checkerboard.
Every diver bounces on the board end, dives in head first (splash), surfaces, swims to the ladder, climbs up, walks
out and goes again: 3-4 dives per 12 s loop, random phase, +-25% timing, so arcs fly everywhere all the time.
Legal DECOYS at the odd one's moments: DASH (climbs the ladder out of the water very fast), HOP (a big spring on the
board, straight up and back down), SOM (somersault dive).
ONE (ODD) twice per loop dives in and then FLIES BACK UP out of the water, feet first, along its arc, and lands on
the board - like a rewind (~0.55 s).
Rule type: UP vs DOWN (falls upwards).  Accent: MAGENTA.  Family: divers (new, a CHARACTER).
Arrangement: POOL TILES with checkerboard-mirrored towers (7 x 9).
Sound: a soft board 'boing' per take-off, a pitched 'plop' per entry (pentatonic by row, panned by x); the odd
one's exit plop is a touch higher.
Reproduce: python3 spot_divers.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/dv"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "4.7"))
GAP = float(os.environ.get("GAP", "6.1"))
SEED = int(os.environ.get("SEED", "1712"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", "1.22"))
JAY = float(os.environ.get("JAY", ".55"))      # duration of the odd one's flight back up
rng = np.random.default_rng(SEED)

WY = 42.0                    # water surface (cell-local, +y down)
BY = 12.0                    # board top (feet level)
LADX = -37.0                 # ladder x (for tower on the left)
TIPX = -14.0                 # board tip where the diver stands
HIP = 18.0 * KS                   # hip height above feet
ENTRY = 30.0                 # entry x

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, s=1 if (i + r) % 2 == 0 else -1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

def wrap(t): return t % LOOP

# ---------------- timelines ----------------
FLEX = {"BOUNCE", "SWIM", "CLIMB", "WALK"}
def cycle(kind="N"):
    """one dive cycle: list of [kind, dur]; ends standing on the board tip"""
    jt = rng.uniform(.85, 1.15)
    dive = {"SOM": "SOM", "BALL": "BALL"}.get(kind, "DIVE")
    seq = [["HOP" if kind == "HOP" else "BOUNCE", (.75 if kind == "HOP" else rng.uniform(.45, .9))],
           [dive, .78 * jt], ["UNDER", rng.uniform(.25, .4)]]
    if kind == "REV":
        seq[0][1] = .7; seq[1][1] = .78; seq[2][1] = .28
        seq += [["REV", JAY]]
        return seq
    seq += [["SWIM", rng.uniform(.8, 1.15)], ["CLIMB", .45 if kind == "DASH" else rng.uniform(.65, .9)],
            ["WALK", rng.uniform(.3, .42)]]
    return seq

def fill(L, first):
    """cycles whose total is exactly L; `first` is the kind of the first cycle"""
    for _ in range(500):
        seq = cycle(first)
        n = 1
        while sum(d for _, d in seq) < L - 2.2 and n < 8:
            seq += cycle(rng.choice(["N", "N", "N", "N", "SOM", "HOP", "DASH"]) if rng.random() < .25 else "N"); n += 1
        tot = sum(d for _, d in seq)
        fl = sum(d for k, d in seq if k in FLEX and not (first == "DASH" and k == "CLIMB" and d == .45))
        if fl <= 0: continue
        sc = (fl + L - tot) / fl
        if .7 <= sc <= 1.45:
            for s_ in seq:
                if s_[0] in FLEX and not (first == "DASH" and s_[0] == "CLIMB" and s_[1] == .45): s_[1] *= sc
            return seq
    raise RuntimeError("fill")

def mark(seq, kind):
    t = 0
    for k, d in seq:
        if k == kind: return t
        t += d
    return None

def set_tl(g, seq, off):
    segs = []; t = off
    for k, d in seq:
        segs.append((t, t + d, k)); t += d
    assert abs(t - off - LOOP) < 1e-6
    g["off"] = off; g["segs"] = segs; g["s0"] = [a for a, _, _ in segs]
    g["phase"] = rng.uniform(0, 6.28)

def seg_at(g, t):
    tt = g["off"] + (t - g["off"]) % LOOP
    k = bisect.bisect_right(g["s0"], tt) - 1
    a, b, kind = g["segs"][k]
    return kind, tt - a, b - a

# odd one: two halves, each starting with a REV cycle
EV = [EV0, wrap(EV0 + GAP)]
h1 = fill(GAP, "REV"); h2 = fill(LOOP - GAP, "REV")
r1 = mark(h1, "REV")
set_tl(ODDG, h1 + h2, EV0 - r1)
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 2 and abs(g["i"] - ODDG["i"]) <= 2]
rng.shuffle(cand)
DEC = []
KINDS = ["DASH", "HOP", "DASH", "SOM", "HOP", "SOM"]
SEGK = {"DASH": "CLIMB", "HOP": "HOP", "SOM": "SOM", "BALL": "BALL"}
for k in range(NDEC):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.15, .2); kind = KINDS[k]
    seq = fill(LOOP, kind)
    m = mark(seq, SEGK[kind])
    set_tl(g, seq, e - m)
    DEC.append(("%s%d" % g["lab"], kind, round(wrap(e), 2)))
for g in G:
    if "segs" not in g:
        seq = fill(LOOP, "N")
        set_tl(g, seq, rng.uniform(0, LOOP))

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def bez(u, P0, P1, P2):
    return ((1 - u) ** 2 * P0[0] + 2 * u * (1 - u) * P1[0] + u * u * P2[0],
            (1 - u) ** 2 * P0[1] + 2 * u * (1 - u) * P1[1] + u * u * P2[1])
D0, D1, D2 = (TIPX, BY - HIP), (4.0, BY - 66.0), (ENTRY, WY + 16)

def diver_state(g, t):
    """-> hip x, hip y, angle (deg, 0 = upright, + = rotating toward +x), pose, board flex, phase"""
    kind, dt, du = seg_at(g, t)
    u = dt / du
    ph = g["phase"]
    if kind == "BOUNCE":
        nb = 2 if du > .6 else 1
        b = abs(math.sin(math.pi * nb * u))
        return TIPX, BY - HIP - 2 * b, 0, "arms_up", 3.5 * (1 - b), 0
    if kind == "HOP":
        b = math.sin(math.pi * u)
        return TIPX, BY - HIP - 8 * b, 0, "arms_up", 4.5 * max(0, 1 - 4 * b), 0
    if kind in ("DIVE", "SOM", "BALL"):
        x, y = bez(u, D0, D1, D2)
        if kind == "DIVE": ang = 180 * sm(u * 1.12)
        elif kind == "SOM": ang = 540 * sm(u * 1.08)
        else: ang = 400 * u
        return x, y, ang, "ball" if kind == "BALL" else "dive", 0, 0
    if kind == "REV":
        uu = 1 - u
        x, y = bez(uu, D0, D1, D2)
        ang = 180 * sm(uu * 1.12)
        return x, y, ang, "dive", 0, 0
    if kind == "UNDER":
        return ENTRY, WY + 40, 180, "dive", 0, 0
    if kind == "SWIM":
        x = ENTRY + (LADX + 10 - ENTRY) * sm(u)
        return x, WY + 1 + 1.5 * math.sin(dt * 9), -90, "swim", 0, dt * 3.2
    if kind == "CLIMB":
        y = (WY + 6) + (BY - HIP - (WY + 6)) * sm(u)
        return LADX, y, 0, "climb", 0, u * 4
    if kind == "WALK":
        return LADX + (TIPX - LADX) * sm(u), BY - HIP - 1.2 * abs(math.sin(u * math.pi * 3)), 0, "walk", 0, u * 3
    raise ValueError(kind)

def splashes(g):
    """(time, kind) of water entries ('in') and the odd one's exits ('out')"""
    out = []
    for a, b, k in g["segs"]:
        if k in ("DIVE", "SOM", "BALL"): out.append((wrap(a + .74 * (b - a)), "big" if k == "BALL" else "in"))
        if k == "REV": out.append((wrap(a), "out"))
        if k == "SWIM": out.append((wrap(a), "surf"))
    return out
for g in G: g["spl"] = splashes(g)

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
L1, L2 = os.environ.get("L1", "WHICH DIVER"), os.environ.get("L2", "FALLS UPWARDS?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.95, .33, .74)                          # magenta
SKY_T, SKY_B = (.10, .09, .17), (.20, .15, .24)
WAT_T, WAT_B = (.22, .74, .86), (.07, .36, .55)
TILE = (.80, .76, .70); TILE_D = (.58, .54, .50)
BOARD = (.97, .93, .84)
SKIN = (.97, .74, .56); SKIN_D = (.80, .52, .38)
SUIT = ACC
INK = (.07, .05, .07)

def cell_rect(g):
    return skia.Rect(g["cx"] - CWD / 2 + 3, g["cy"] - RH / 2 + 3, g["cx"] + CWD / 2 - 3, g["cy"] + RH / 2 - 3)

def draw_cell_static(c, g):
    """cell-local, mirrored by g['s']; tower on the left (-x)"""
    hw, hh = CWD / 2 - 3, RH / 2 - 3
    c.drawRect(skia.Rect(-hw, -hh, hw, WY), lin(0, -hh, 0, WY, [SKY_T, SKY_B]))
    # far-side pool deck + string of flags
    c.drawRect(skia.Rect(-hw, WY - 6, hw, WY), P_((.33, .28, .30)))
    for k in range(9):
        fx = -hw + 8 + k * (2 * hw - 16) / 8
        c.drawCircle(fx, -hh + 10 + 3 * math.sin(k * 1.3), 1.3, P_((1, .9, .6), .55))
    # tower (tiles)
    c.drawRect(skia.Rect(-hw, BY + 4, -42, hh), P_(TILE))
    for yy in np.arange(BY + 10, hh, 7):
        c.drawLine(-hw, yy, -42, yy, S_(TILE_D, .7, 1))
    c.drawLine(-50, BY + 4, -50, hh, S_(TILE_D, .7, 1))
    # ladder
    for lx in (LADX - 6, LADX + 6):
        c.drawLine(lx, BY + 2, lx, WY + 18, S_((.75, .78, .82), 1, 2.4))
    for yy in np.arange(BY + 10, WY + 18, 7.5):
        c.drawLine(LADX - 6, yy, LADX + 6, yy, S_((.75, .78, .82), .9, 1.6))

def draw_board(c, flex):
    p = skia.Path(); p.moveTo(-48, BY); p.quadTo(-30, BY, TIPX + 9, BY + flex)
    p.lineTo(TIPX + 9, BY + flex + 4); p.quadTo(-30, BY + 4, -48, BY + 4); p.close()
    c.drawPath(p, P_(BOARD)); c.drawPath(p, S_(INK, .6, 1.2))
    c.drawRect(skia.Rect(-46, BY + 4, -40, BY + 10), P_((.45, .42, .40)))

def draw_water(c, t, g):
    hw, hh = CWD / 2 - 3, RH / 2 - 3
    w = .9 * math.sin(t * 2.4 + g["phase"])
    p = skia.Path(); p.moveTo(-hw, WY)
    for k in range(13):
        x = -hw + k * 2 * hw / 12
        p.lineTo(x, WY + 1.2 * math.sin(x * .15 + t * 3 + g["phase"]) + w * .3)
    p.lineTo(hw, hh); p.lineTo(-hw, hh); p.close()
    c.drawPath(p, lin(0, WY, 0, hh, [WAT_T, WAT_B], alphas=[.9, .97]))
    # lane line
    c.drawLine(-hw, WY + 13, hw, WY + 13, S_((1, 1, 1), .10, 1.2))

def draw_splash(c, g, t):
    for ts, kind in g["spl"]:
        dt = (t - ts) % LOOP
        if kind == "surf":
            if dt < .9:
                a = 1 - dt / .9
                c.drawOval(skia.Rect(ENTRY - 8 - 22 * dt, WY - 2 - 2 * dt, ENTRY + 8 + 22 * dt, WY + 2 + 2 * dt),
                           S_((1, 1, 1), .35 * a, 1.4))
            continue
        dur = .55 if kind != "big" else .7
        if dt > dur + .6: continue
        big = 1.5 if kind == "big" else 1.0
        # ripples
        for d0 in (0, .18):
            d = dt - d0
            if 0 < d < 1.0:
                rr_ = (6 + 30 * d) * big
                c.drawOval(skia.Rect(ENTRY - rr_, WY - rr_ * .14, ENTRY + rr_, WY + rr_ * .14), S_((1, 1, 1), .45 * (1 - d), 1.5))
        if dt < dur:
            u = dt / dur
            for k in range(9):
                vx = (k - 4) * 9 * big
                vy = (-58 - 10 * (k % 3)) * big
                x = ENTRY + vx * u
                y = WY + vy * u + 150 * u * u * big
                if y > WY: continue
                c.drawCircle(x, y, 2.6 * (1 - .5 * u) * big ** .5, P_((.85, .97, 1), .9 * (1 - u)))
            # crown
            hgt = 16 * math.sin(math.pi * u) * big
            c.drawOval(skia.Rect(ENTRY - 7 * big, WY - hgt, ENTRY + 7 * big, WY + 2), P_((.85, .97, 1), .55 * (1 - u)))

def draw_diver(c, pose, ph):
    """origin = hip; upright faces +x"""
    c.save(); c.scale(KS, KS)
    if pose == "ball":
        c.drawCircle(0, 0, 11, S_(INK, .9, 2.4)); c.drawCircle(0, 0, 11, P_(SKIN))
        c.drawOval(skia.Rect(-9, -3, 9, 10), P_(SUIT))
        c.drawCircle(4, -8, 6.5, S_(INK, .9, 2)); c.drawCircle(4, -8, 6.5, P_(SKIN))
        c.drawArc(skia.Rect(-2.5, -14.5, 10.5, -1.5), 180, 180, True, P_(SUIT))
        c.restore(); return
    # legs
    if pose in ("walk", "climb"):
        sw = math.sin(ph * math.pi) * 22
    elif pose == "swim":
        sw = math.sin(ph * math.pi * 2) * 14
    else:
        sw = 0
    for s in (1, -1):
        a = math.radians(sw * s)
        c.drawLine(0, 0, 18 * math.sin(a), 18 * math.cos(a), S_(INK, .9, 7.2))
        c.drawLine(0, 0, 18 * math.sin(a), 18 * math.cos(a), S_(SKIN_D if s < 0 else SKIN, 1, 5.0))
    # torso
    c.drawRRect(rr(-6, -16, 6, 3, 5), S_(INK, .95, 2.4)); c.drawRRect(rr(-6, -16, 6, 3, 5), P_(SKIN))
    c.drawRRect(rr(-6, -7, 6, 4, 4), P_(SUIT))
    # arms
    if pose in ("dive", "arms_up"):
        c.drawLine(0, -14, 0, -38, S_(INK, .9, 8.4))
        c.drawLine(-1.5, -14, -1.5, -37, S_(SKIN, 1, 4.2)); c.drawLine(1.5, -14, 1.5, -37, S_(SKIN_D, 1, 4.2))
    else:
        for s in (1, -1):
            a = math.radians((math.sin(ph * math.pi * 2 + (0 if s > 0 else math.pi)) * (150 if pose == "swim" else 30)) + 180 * (pose == "climb"))
            ex, ey = 15 * math.sin(a), -14 + 15 * math.cos(a)
            c.drawLine(0, -14, ex, ey, S_(INK, .9, 6.0)); c.drawLine(0, -14, ex, ey, S_(SKIN if s > 0 else SKIN_D, 1, 4.0))
    # head + cap + goggles
    c.drawCircle(1, -22, 7.6, S_(INK, .95, 2.4)); c.drawCircle(1, -22, 7.6, P_(SKIN))
    c.drawArc(skia.Rect(-6.6, -29.6, 8.6, -14.4), 165, 210, True, P_(SUIT))
    c.drawCircle(5.0, -21.5, 2.3, P_((.15, .15, .2))); c.drawCircle(5.6, -22.1, .8, P_((1, 1, 1), .8))
    c.restore()

BASE = None
CELLIMG = {}
def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = cell_rect(g)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 11, 11), skia.ClipOp.kIntersect, True)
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
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 11, 11), skia.ClipOp.kIntersect, True)
            c.translate(g["cx"], g["cy"]); c.scale(g["s"], 1)
            x, y, ang, pose, flex, ph = diver_state(g, t)
            draw_board(c, flex)
            c.save(); c.translate(x, y); c.rotate(ang); draw_diver(c, pose, ph); c.restore()
            draw_water(c, t, g)
            draw_splash(c, g, t)
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 11, 11), S_((.9, .85, .7), .2, 1.4))
        yb = 1564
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
def plop(f0, big=1.0):
    n = int(.22 * SR); t = np.arange(n) / SR
    fr = f0 * (1 + .9 * np.exp(-t * 40))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22)
    s += bp(_cr.standard_normal(n), 900, 5000) * np.exp(-t * 28) * .35 * big
    return s * np.minimum(1, t * 800) * .6
def boing(f0):
    n = int(.2 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t * (1 + .06 * np.sin(2 * np.pi * 18 * t))) * np.exp(-t * 20)
    return s * np.minimum(1, t * 900) * .35
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 262.0)
        for a, b, k in g["segs"]:
            if k in ("DIVE", "SOM", "BALL"):
                evs.append((a, ("b", round(f0 * .5, 2)), g["cx"], .28))
                evs.append((a + .74 * (b - a), ("p", round(f0, 2), 1.4 if k == "BALL" else 1.0), g["cx"], .5))
            if k == "REV":
                evs.append((a, ("p", round(f0 * 1.06, 2), 1.0), g["cx"], .5))
    allt = np.sort([wrap(e[0]) for e in evs])
    for (t0, key, x, gain) in evs:
        t0 = wrap(t0)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = boing(key[1]) if key[0] == "b" else plop(key[1], key[2])
        m.add(SND[key], t0, gain * .45 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft pool-water bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 900) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .022
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "divers; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_divers.mp4"))
