"""SPOT IT v3 (18:00, 2026-12-04): WHICH CLAW MACHINE / LETS YOU WIN?
63 identical arcade claw machines (cream cabinet, amber marquee with bulbs, a glass box full of plush teddies, a brass
claw on a rail, an acrylic prize chute in one corner) in ARCADE BANKS: 7 columns A-G x 9 rows, grouped as three
carpeted banks of three rows.  Every claw glides out over the pile, drops, grabs a teddy, lifts it and carries it back
towards the chute - and the teddy always slips out: on the way up, halfway across, or (the near misses) right at the
chute's rim, where it bounces back onto the pile.  The claw opens over the chute with nothing in it.  +-25% speed,
random phase, chutes on random sides.
ONE machine (ODD) LETS YOU WIN: twice per loop its claw carries the teddy all the way and drops it INTO the chute.
At those moments 5 nearby decoys have a near miss at the rim.  Rule type: LETS YOU WIN (never drops it).
Sound: a claw clack on every grab, a soft plush thup on every landing, a plastic tok on every rim hit; the odd one's
chute drop is the same tok + thup a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_claws.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/claws"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "118"))
RP = float(os.environ.get("RP", "104"))
GAP = float(os.environ.get("GAP", "10"))
SC = float(os.environ.get("SC", "1.0"))
Y0 = float(os.environ.get("Y0", "583"))
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.7,10.3").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1804")))

def col_x(i): return 560 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP + (r // 3) * GAP

# ---- cabinet geometry (local units; x right, y down; scaled by SC)
IX0, IX1, IY0, IY1 = -50.0, 50.0, -39.0, 36.0       # glass interior
RAIL = -35.0
YT, YB = -26.0, 1.0                                  # hub height top / bottom
HOLD = 15.0                                          # prize centre below the hub
PR = 10.3                                            # prize (teddy head) radius
TK = PR / 7.2                                        # teddy drawing scale
SURF = 16.0                                          # loose prize centre height on the pile
WALLX, RIMY = 18.0, 8.0                              # chute wall |x| and rim height
XH = 34.0                                            # home |x| over the chute
GRAV = 980.0
DROP, GRAB, LIFT, OPEN = .30, .18, .30, .22

RES = 240
NS = int(LOOP * RES)

def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def inv_ease(v):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ease(mid) < v: lo = mid
        else: hi = mid
    return (lo + hi) / 2

PCOLS = [((1.0, .95, .86), (.80, .70, .55)), ((.96, .66, .30), (.62, .36, .12)), ((.80, .30, .22), (.48, .14, .10))]

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]

# ---------- fall simulation (circle vs pile floor, chute wall + rim, cabinet walls) ----------
def simulate(x0, y0, vx, vy, s):
    """returns list of (t, x, y, rot), list of (t, kind) sound events; prize lands on the pile side"""
    dt = 1 / RES; x, y, rot, w = x0, y0, 0.0, rng.uniform(-6, 6)
    out, ev = [], []; landed = 0; t = 0.0
    while t < 1.2:
        vy += GRAV * dt; x += vx * dt; y += vy * dt; rot += w * dt
        # rim point (s*WALLX, RIMY)
        dx, dy = x - s * WALLX, y - RIMY
        d = math.hypot(dx, dy)
        if d < PR and vy * dy + vx * dx < 0:
            nx, ny = dx / d, dy / d
            vn = vx * nx + vy * ny
            vx -= 1.5 * vn * nx; vy -= 1.5 * vn * ny
            vx -= s * 25; w = -s * 9
            ev.append((t, "tok"))
            x, y = s * WALLX + nx * PR, RIMY + ny * PR
        # chute wall (pile side): keep s*x <= WALLX - PR when below rim
        if y > RIMY and s * x > WALLX - PR:
            x = s * (WALLX - PR); vx = -abs(vx) * .4 * s
        lim = IX1 - PR
        if abs(x) > lim: x = math.copysign(lim, x); vx = -vx * .3
        if y > SURF:
            y = SURF
            if abs(vy) > 50:
                if landed == 0: ev.append((t, "thup"))
                vy = -vy * .28; vx *= .55; w *= .5; landed += 1
            else:
                vy = 0; vx *= .8; w *= .7
                landed += 1
        out.append((t, x, y, rot))
        t += dt
        if landed > 3 and abs(vx) < 2 and vy == 0: break
    # settle a little extra
    return out, ev

# ---------- cycle planning ----------
def plan_cycles(g, n, starts_open=None):
    """random (m, c, r) per cycle scaled so the total is LOOP"""
    sp = g["sp"]
    m = rng.uniform(.5, .8, n) * sp
    c = rng.uniform(.55, .85, n) * sp
    fixed = n * (DROP + GRAB + LIFT + OPEN)
    r = rng.uniform(.25, .7, n) * sp
    free = LOOP - fixed
    k = free / (m.sum() + c.sum() + r.sum())
    return list(m * k), list(c * k), list(r * k)

def cyc_times(T, m, c, r):
    t_d = T + m; t_g = t_d + DROP; t_l = t_g + GRAB; t_c = t_l + LIFT; t_o = t_c + c; t_r = t_o + OPEN
    return dict(t_m=T, t_d=t_d, t_g=t_g, t_l=t_l, t_c=t_c, t_o=t_o, t_r=t_r, end=t_r + r, m=m, c=c, r=r)

def build(g, T0, m, c, r, kinds, pinned=None):
    s = g["s"]; xh = s * XH; n = len(m)
    cyc = []; T = T0
    for j in range(n):
        ct = cyc_times(T, m[j], c[j], r[j]); ct["kind"] = kinds[j]; ct["col"] = int(rng.integers(0, 3))
        cyc.append(ct); T = ct["end"]
    # targets: next target = previous landing (fixed point around the loop)
    xt = [s * rng.uniform(-42, 4) for _ in range(n)]
    for ct in cyc: ct["r1"], ct["r2"] = rng.uniform(.06, .24), rng.uniform(0, 1)
    for it in range(6):
        for j in range(n):
            ct = cyc[j]; ct["xt"] = xt[j]
            if ct["kind"] == "win": ct["ts"] = None; continue
            ct["ts"] = pick_ts(ct, s)
            ct["slip"] = state_at(ct, ct["ts"], s)
        # landings
        for j in range(n):
            ct = cyc[j]
            if ct["ts"] is None: ct["land"] = None; continue
            (cx_, hy_, vx_, vy_) = ct["slip"]
            path, ev = simulate(cx_, hy_ + HOLD, vx_, vy_, s)
            ct["path"], ct["fev"] = path, ev
            ct["land"] = path[-1][1]
        newxt = []
        for j in range(n):
            prev = cyc[j - 1]
            newxt.append(prev["land"] if prev["land"] is not None else s * rng.uniform(-42, 4))
        xt = newxt
    for j in range(n):   # final recompute of slip states with converged targets
        ct = cyc[j]; ct["xt"] = xt[j]
        if ct["ts"] is not None:
            ct["ts"] = pick_ts(ct, s)
            ct["slip"] = state_at(ct, ct["ts"], s)
            path, ev = simulate(ct["slip"][0], ct["slip"][1] + HOLD, ct["slip"][2], ct["slip"][3], s)
            ct["path"], ct["fev"] = path, ev; ct["land"] = path[-1][1]
    # the loose prize a cycle grabs is the previous cycle's landed prize: copy colours forward
    for j in range(n):
        prev = cyc[j - 1]
        if prev["land"] is not None: cyc[j]["col"] = prev["col"]
    for j in range(n):
        prev = cyc[j - 1]
        if prev["land"] is not None: cyc[j]["col"] = prev["col"]
    g["cyc"] = cyc

def pick_ts(ct, s):
    xt, kind = ct["xt"], ct["kind"]
    if kind == "near": sg = WALLX - PR + 2.6
    else:
        hi = WALLX - PR - 3
        lo = s * xt + 4
        if kind == "lift" or lo >= hi: return ct["t_l"] + ct["r1"]
        sg = lo + (hi - lo) * ct["r2"]
    v = (sg - s * xt) / (XH - s * xt)
    return ct["t_c"] + ct["c"] * inv_ease(min(max(v, .02), .98))

def claw_xy(ct, t, s):
    xh = s * XH; xt = ct["xt"]
    if t < ct["t_d"]: x = xh + (xt - xh) * ease((t - ct["t_m"]) / ct["m"])
    elif t < ct["t_c"]: x = xt
    elif t < ct["t_o"]: x = xt + (xh - xt) * ease((t - ct["t_c"]) / ct["c"])
    else: x = xh
    if t < ct["t_d"]: y = YT
    elif t < ct["t_g"]: y = YT + (YB - YT) * ease((t - ct["t_d"]) / DROP)
    elif t < ct["t_l"]: y = YB
    elif t < ct["t_c"]: y = YB + (YT - YB) * ease((t - ct["t_l"]) / LIFT)
    else: y = YT
    if t < ct["t_g"]: o = 1.0
    elif t < ct["t_l"]: o = 1 - ease((t - ct["t_g"]) / GRAB)
    elif t < ct["t_o"]: o = 0.0
    elif t < ct["t_r"]: o = ease((t - ct["t_o"]) / OPEN)
    else: o = 1.0
    return x, y, o

def state_at(ct, t, s):
    e = 1e-3
    x0, y0, _ = claw_xy(ct, t - e, s); x1, y1, _ = claw_xy(ct, t + e, s)
    x, y, _ = claw_xy(ct, t, s)
    return (x, y, (x1 - x0) / (2 * e), (y1 - y0) / (2 * e))

# ---------- assign machines ----------
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec = cand[:NDEC * len(EV)]
for g in G:
    g["sp"] = rng.uniform(.8, 1.2)
    g["s"] = 1 if rng.uniform() < .5 else -1
    g["hue"] = rng.uniform(0, 1)

def random_kinds(n):
    return list(rng.choice(["lift", "carry", "near"], n, p=[.40, .49, .11]))

for g in G:
    n = 4 if rng.uniform() < .6 else 5
    if g["odd"]:
        n = 4
        m, c, r = plan_cycles(g, n)
        # cycle 0 opens at EV[0], cycle 2 opens at EV[1]
        d01 = EV[1] - EV[0]
        base01 = sum(m[:2]) + sum(c[:2]) + 2 * (DROP + GRAB + LIFT + OPEN)
        rr0 = (d01 - base01) / 2
        base23 = sum(m[2:]) + sum(c[2:]) + 2 * (DROP + GRAB + LIFT + OPEN)
        rr2 = (LOOP - d01 - base23) / 2
        assert rr0 > .1 and rr2 > .1, (rr0, rr2)
        r = [rr0, rr0, rr2, rr2]
        kinds = ["win", random_kinds(1)[0] if True else "carry", "win", "lift"]
        kinds[1] = "carry"
        T0 = EV[0] - (m[0] + DROP + GRAB + LIFT + c[0])
        build(g, T0, m, c, r, kinds)
        continue
    m, c, r = plan_cycles(g, n)
    kinds = random_kinds(n)
    if g in dec:
        e = EV[dec.index(g) % len(EV)] + rng.uniform(-.12, .1)
        kinds[0] = "near"
        # rim hit happens ~0.1 s after the slip: place cycle 0 so its slip is at e - 0.1
        build(g, 0.0, m, c, r, kinds)
        ts = g["cyc"][0]["ts"]
        hit = next((tt for (tt, k) in g["cyc"][0]["fev"] if k == "tok"), .1)
        shift = (e - (ts + hit))
        for ct in g["cyc"]:
            for k in ("t_m", "t_d", "t_g", "t_l", "t_c", "t_o", "t_r", "end", "ts"):
                if ct.get(k) is not None: ct[k] += shift
        g["dec"] = True
        continue
    build(g, rng.uniform(0, LOOP), m, c, r, kinds)

# ---------- per-frame state ----------
def find_cycle(g, t):
    for ct in g["cyc"]:
        for k in (-1, 0, 1, 2):
            tt = t + k * LOOP
            if ct["t_m"] <= tt < ct["end"]: return ct, tt
    return g["cyc"][0], t

def prize_draws(g, t):
    """list of (x, y, rot, colour index, alpha)"""
    out = []
    s = g["s"]
    for j, ct in enumerate(g["cyc"]):
        for k in (-1, 0, 1):
            tt = t + k * LOOP
            if not (ct["t_m"] - 1.5 <= tt < ct["end"] + 4): continue
            # held prize
            if ct["t_g"] <= tt:
                tend = ct["ts"] if ct["ts"] is not None else ct["t_o"] + .04
                if tt < tend:
                    x, y, _ = claw_xy(ct, tt, s)
                    a = 1.0 if ct.get("from_loose") else min(1, (tt - ct["t_g"]) / GRAB + .35)
                    out.append((x, y + HOLD, 0.0, ct["col"], a, "held"))
            # falling / landed prize until the next cycle's grab
            if ct["ts"] is not None and tt >= ct["ts"]:
                nxt = g["cyc"][(j + 1) % len(g["cyc"])]
                tg = nxt["t_g"] + (LOOP if j == len(g["cyc"]) - 1 else 0)
                if tt < tg:
                    p = ct["path"]; idx = int((tt - ct["ts"]) * RES)
                    _, x, y, rot = p[min(idx, len(p) - 1)]
                    out.append((x, y, rot, ct["col"], 1.0, "loose"))
            # win: drops into the chute
            if ct["ts"] is None and ct["t_o"] + .04 <= tt < ct["t_o"] + .8:
                u = tt - (ct["t_o"] + .04)
                y = YT + HOLD + .5 * GRAV * u * u
                out.append((s * XH, y, .8 * u * s, ct["col"], 1.0, "win"))
    return out

# mark grabs that pick up a previously landed prize (no fade-in)
for g in G:
    n = len(g["cyc"])
    for j, ct in enumerate(g["cyc"]):
        ct["from_loose"] = g["cyc"][j - 1]["ts"] is not None

# ---------- drawing helpers ----------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def radp(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CLAW MACHINE"), os.environ.get("L2", "LETS YOU WIN?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
RED = (.72, .20, .13)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
DARK = (.07, .05, .04)

def teddy(c, x, y, rot, ci, a=1.0):
    col, lo = PCOLS[ci]
    c.save(); c.translate(x, y); c.rotate(math.degrees(rot)); c.scale(TK, TK)
    for ex in (-5.6, 5.6):
        c.drawCircle(ex, -5.4, 3.3, P_(lo, a)); c.drawCircle(ex, -5.4, 1.7, P_(mixc(lo, (0, 0, 0), .3), a))
    c.drawCircle(0, 0, 7.2, radp(-2.5, -3, 7.2 * 1.5, [mixc(col, (1, 1, 1), .35), col, lo], [a, a, a], [0, .55, 1]))
    c.drawOval(skia.Rect(-3.6, .6, 3.6, 5.6), P_(mixc(col, (1, 1, 1), .55) if ci != 0 else (.98, .9, .78), a))
    c.drawCircle(0, 1.9, 1.2, P_(DARK, a))
    for ex in (-2.7, 2.7): c.drawCircle(ex, -1.6, 1.05, P_(DARK, a))
    c.restore()

# static pile per machine (local, before mirroring)
for g in G:
    pr = np.random.default_rng(int(g["i"] * 31 + g["r"] * 7 + 3))
    pile = []
    for layer, (yy, n) in enumerate(((29.0, 5), (21.0, 4))):
        xs = np.linspace(IX0 + 9 + 6 * layer, WALLX - 12 - 6 * layer, n) + pr.uniform(-2, 2, n)
        for xx in xs:
            pile.append((xx, yy + pr.uniform(-1.5, 1.5), pr.uniform(-.6, .6), int(pr.choice(3, p=[.45, .38, .17]))))
    g["pile"] = pile

def cabinet_static(c, g):
    s = g["s"]
    c.save(); c.translate(g["x"], g["y"]); c.scale(SC, SC)
    c.drawOval(skia.Rect(-56, 42, 56, 52), P_((0, 0, 0), .45))
    c.drawRRect(rr(-54, -44, 54, 48, 5), lin(-54, 0, 54, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .3, .7, 1]))
    c.drawRRect(rr(-55, -51, 55, -41, 6), lin(0, -51, 0, -41, [AMB_HI, AMB, AMB_LO]))
    c.drawRect(skia.Rect(IX0, IY0, IX1, IY1), lin(0, IY0, 0, IY1, [(.30, .20, .12), (.14, .10, .06), (.08, .06, .04)]))
    c.drawRect(skia.Rect(IX0, IY0, IX1, IY1), radp(0, IY0, 60, [(1, .8, .45), (1, .8, .45)], [.22, 0]))
    cx0, cx1 = sorted((s * WALLX, s * IX1))
    c.drawRect(skia.Rect(cx0, RIMY, cx1, IY1), lin(0, RIMY, 0, IY1, [(.10, .07, .05), (.02, .015, .01)]))
    c.save(); c.clipRect(skia.Rect(IX0, IY0, IX1, IY1))
    for (xx, yy, ro, ci) in g["pile"]:
        teddy(c, s * xx, yy, ro, ci)
    c.restore()
    c.drawRect(skia.Rect(IX0, RAIL - 2.5, IX1, RAIL + 2), lin(0, RAIL - 2.5, 0, RAIL + 2, [BRASS_HI, BRASS, BRASS_LO]))
    c.drawRect(skia.Rect(-54, IY1 + 1, 54, IY1 + 3.5), P_(AMB, .9))
    c.drawRRect(rr(s * XH - 14, 39.5, s * XH + 14, 46, 2), P_(DARK))
    c.drawRRect(rr(s * XH - 14, 39.5, s * XH + 14, 46, 2), S_(BRASS, .9, 1.4))
    c.restore()

def cabinet_over(c, g):
    s = g["s"]
    c.save(); c.translate(g["x"], g["y"]); c.scale(SC, SC)
    cx0, cx1 = sorted((s * WALLX, s * IX1))
    c.drawRect(skia.Rect(cx0, RIMY, cx1, IY1), P_((.9, .95, 1), .08))
    c.drawLine(s * WALLX, RIMY, s * WALLX, IY1, S_((.92, .96, 1), .6, 2.0))
    c.drawLine(s * WALLX, RIMY, s * IX1, RIMY, S_(BRASS_HI, .95, 2.4))
    p = skia.Path(); p.moveTo(-42, IY0); p.lineTo(-28, IY0); p.lineTo(-50, IY0 + 36); p.lineTo(-50, IY0 + 14); p.close()
    c.drawPath(p, P_((1, 1, 1), .06))
    c.drawRect(skia.Rect(IX0, IY0, IX1, IY1), S_(CRM_HI, .9, 2.4))
    c.restore()

def bulbs(c, g, t):
    c.save(); c.translate(g["x"], g["y"]); c.scale(SC, SC)
    for k in range(9):
        xx = -48 + k * 12
        on = .5 + .5 * math.sin(2 * math.pi * (t / 1.5 + k / 7 * g["s"]) + g["hue"] * 6.28)
        c.drawCircle(xx, -46, 2.6, P_(mixc((.55, .35, .2), (1, .97, .85), on)))
    c.restore()

def claw(c, g, t):
    s = g["s"]
    ct, tt = find_cycle(g, t)
    x, y, o = claw_xy(ct, tt, s)
    v = state_at(ct, tt, s)[2]
    c.save(); c.translate(g["x"], g["y"]); c.scale(SC, SC)
    c.save(); c.clipRect(skia.Rect(IX0, IY0, IX1, IY1))
    # carriage + cable
    c.drawRRect(rr(x - 8, RAIL - 4.5, x + 8, RAIL + 4, 2), lin(x - 8, 0, x + 8, 0, [BRASS_HI, BRASS, BRASS_LO]))
    c.drawLine(x, RAIL + 4, x, y - 3, S_((.8, .77, .7), .95, 1.5))
    # prizes (behind prongs)
    PD = prize_draws(g, t)
    for (px, py, ro, ci, a, kind) in PD:
        if kind != "held": teddy(c, px, py, ro, ci, a)
    # claw: hub + 3 prongs
    c.drawRRect(rr(x - 7, y - 4.5, x + 7, y + 4.5, 2.5), lin(x - 7, 0, x + 7, 0, [BRASS_HI, BRASS, BRASS_LO]))
    ang = .10 + .62 * o
    for sd in (-1, 1):
        ex, ey = x + sd * (4 + 13 * math.sin(ang)), y + 3 + 13 * math.cos(ang)
        tx, ty = ex - sd * 7.5 * math.cos(ang) * .8 + sd * 1.0, ey + 10.5
        p = skia.Path(); p.moveTo(x + sd * 4, y + 3); p.lineTo(ex, ey); p.lineTo(tx, ty)
        c.drawPath(p, S_(BRASS_LO, 1, 4.6)); c.drawPath(p, S_(BRASS_HI, .9, 2.0))
    for (px, py, ro, ci, a, kind) in PD:
        if kind == "held": teddy(c, px, py, ro, ci, a)
    for sd in (-1, 1):   # prong tips in front of a held teddy
        ex, ey = x + sd * (4 + 13 * math.sin(ang)), y + 3 + 13 * math.cos(ang)
        tx, ty = ex - sd * 7.5 * math.cos(ang) * .8 + sd * 1.0, ey + 10.5
        p = skia.Path(); p.moveTo(ex, ey); p.lineTo(tx, ty)
        c.drawPath(p, S_(BRASS_LO, 1, 4.2)); c.drawPath(p, S_(BRASS_HI, .9, 1.8))
    c.restore()
    c.restore()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        for b in range(3):
            y0 = row_y(b * 3) - RP / 2 - 2; y1 = row_y(b * 3 + 2) + RP / 2 + 2
            c.drawRRect(rr(x0 - 4, y0, x1 + 4, y1, 9), lin(0, y0, 0, y1, [(.13, .07, .06), (.09, .05, .045), (.06, .035, .03)]))
            # carpet pattern
            pr = np.random.default_rng(b)
            for k in range(70):
                xx, yy = pr.uniform(x0, x1), pr.uniform(y0 + 4, y1 - 4)
                c.drawCircle(xx, yy, 2.2, P_(AMB, .06))
            for r in range(b * 3, b * 3 + 3):
                yy = row_y(r) + 48 * SC - 1
                c.drawRect(skia.Rect(x0 + 2, yy - 4, x1 - 2, yy + 3), P_((0, 0, 0), .22))
            c.drawRRect(rr(x0 - 4, y0, x1 + 4, y1, 9), S_(BRASS_LO, .8, 2))
        for r in range(NR):
            text(c, str(r + 1), x0 - 14, row_y(r) + 11, F_AX, AMBER, .9, align="right")
        for g in G: cabinet_static(c, g)
    return s.makeImageSnapshot()

def over_layer():
    info = skia.ImageInfo.MakeN32Premul(W, H)
    s = skia.Surface.MakeRaster(info)
    with s as c:
        c.clear(skia.Color4f(0, 0, 0, 0))
        for g in G: cabinet_over(c, g)
    return s.makeImageSnapshot()

BASE = OVER = None
def frame(f):
    global BASE, OVER
    if BASE is None: BASE, OVER = static_layer(), over_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 512, F_AX, AMBER, .9)
        for g in G:
            bulbs(c, g, t)
            claw(c, g, t)
        c.drawImage(OVER, 0, 0)
        yb = 1552
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 34, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 32, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def clack(f0):
    n = int(.25 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 40) * .5 + .3 * np.sin(2 * np.pi * f0 * 2.4 * t) * np.exp(-t * 60)
    s += bp(_cr.standard_normal(n), 2500, 8000) * np.exp(-t * 160) * .6
    return s * np.minimum(1, t * 4000)
def thup(f0):
    n = int(.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 22) * .9
    s += bp(_cr.standard_normal(n), 200, 1200) * np.exp(-t * 45) * .55
    return s * np.minimum(1, t * 1500)
def tok(bright=1.0):
    n = int(.18 * SR); t = np.arange(n) / SR
    f = 1250 * bright
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 55) + .3 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 90)
    return s * np.minimum(1, t * 5000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(5 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 130.81)
        for ct in g["cyc"]:
            evs.append(((ct["t_g"] + GRAB * .8) % LOOP, "clack", round(1800 * (1 + .03 * (g["i"] % 3)))))
            evs[-1] += (g["x"],)
            if ct["ts"] is not None:
                for (dt, k) in ct["fev"]:
                    evs.append(((ct["ts"] + dt) % LOOP, k, f0 if k == "thup" else 1.0, g["x"]))
            else:
                t0 = ct["t_o"] + .04
                evs.append(((t0 + .05) % LOOP, "tok", 1.04, g["x"]))
                evs.append(((t0 + .14) % LOOP, "thup", f0 * 1.04, g["x"]))
    allt = {k: np.sort([e[0] for e in evs if e[1] == k]) for k in ("clack", "thup", "tok")}
    for (t0, kind, p, x) in evs:
        key = (kind, p)
        if key not in SND:
            SND[key] = {"clack": lambda: clack(p), "thup": lambda: thup(p), "tok": lambda: tok(p)}[kind]()
        a = allt[kind]
        dens = np.searchsorted(a, t0 + .1) - np.searchsorted(a, t0 - .1)
        gain = {"clack": .10, "thup": .32, "tok": .16}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 250, 900) * .008 + .004 * np.sin(2 * np.pi * 98 * tt)
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "machines; odd", ODD, "EV", EV)
    print("decoys:", [g["lab"] for g in dec])
    for g in dec + [ODDG]:
        print(g["lab"], [(ct["kind"], round(ct["t_o"] % LOOP, 2), None if ct["ts"] is None else round((ct["ts"] + next((tt for tt, k in ct["fev"] if k == 'tok'), 0)) % LOOP, 2)) for ct in g["cyc"]])
    nk = {}
    for g in G:
        for ct in g["cyc"]: nk[ct["kind"]] = nk.get(ct["kind"], 0) + 1
    print(nk)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_claws.mp4"))
