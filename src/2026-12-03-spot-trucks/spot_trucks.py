"""SPOT IT v3 (13:00, 2026-12-03): WHICH TRUCK DUMPS / THE WRONG WAY?
63 identical dump trucks (cream cab with a dark windscreen, amber tipper bed full of sand, dark chassis, black tyres
with brass hubs) parked on QUARRY BENCHES: 7 columns A-G x 9 terraces, rows face alternate ways (odd rows right, even
rows left) and are staggered by a few px; each truck parks under a brass loading chute and in front of a ground grate.
Every truck tips its bed BACKWARDS (hinge at the tail, the front end rises behind the cab), sand pours out of the
tail into the grate, the bed drops with a clunk, and the chute refills it: 3-4 dumps per loop, ±25% speed, random
phase.  ONE truck (ODD) twice per loop, for ~0.55 s, tips the WRONG WAY: hinge at the cab end, the tail rises and the
sand spills forward over its own cab.  At those moments 5 DECOYS per moment do a quick legal dump, many of them in
the neighbouring rows that face the other way (so their silhouette tilts the same side as the odd one's).
Rule type: WRONG WAY.  Sound: hydraulic whine on each lift, a sand hiss, a steel clunk on each landing (pentatonic by
row, panned by x, density-normalised) over quiet engine idle; the odd truck's wrong-way clunk is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_trucks.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/trucks"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "114"))
RP = float(os.environ.get("RP", "104"))
SC = float(os.environ.get("SC", "0.92"))      # truck scale
Y0 = float(os.environ.get("Y0", "600"))      # centre of row 1
STAG = 8.0
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.4,9.6").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1203")))

def col_x(i, r=0): return 554 + (i - (NC - 1) / 2) * CP + (STAG if r % 2 else -STAG)
def row_y(r): return Y0 + r * RP

def ease_out(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def ease_in(u): u = min(1, max(0, u)); return u ** 2

# event: (start, up, hold, down, max_deg, wrong)
def ev_len(e): return e[1] + e[2] + e[3] + .25
def prof(e, t):
    s, tu, h, td, amax, wr = e
    d = (t - s) % LOOP
    if d >= ev_len(e): return 0.0, d
    if d < tu: return amax * ease_out(d / tu), d
    if d < tu + h: return amax * (1 - .04 * math.sin(math.pi * (d - tu) / max(h, 1e-3))), d
    if d < tu + h + td: return amax * (1 - ease_in((d - tu - h) / td)), d
    u = (d - tu - h - td) / .25
    return 4.0 * math.sin(math.pi * u) * (1 - u), d

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i, r), y=row_y(r),
                      d=1 if r % 2 == 0 else -1, ev=[], ph=rng.uniform(0, 6.28), sh=rng.uniform(5, 9)))
ODDG = [g for g in G if g["odd"]][0]

def fits(evs, s, L):
    for e in evs:
        L2 = ev_len(e) + 1.0          # + refill time
        for a, la, b in ((s, L + 1.0, e[0]), (e[0], L2, s)):
            if (b - a) % LOOP < la + .15: return False
    return True

# decoys: quick legal dumps at the odd moments, preferring the rows facing the other way near the odd one
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 4]
cand.sort(key=lambda g: (g["d"] == ODDG["d"], rng.uniform()))
pick = cand[:NDEC * len(EV)]
rng.shuffle(pick)
for n, g in enumerate(pick):
    e = EV[n % len(EV)] + rng.uniform(-.15, .15)
    g["ev"].append((e, .17, .14, .2, rng.uniform(42, 52), False)); g["dec"] = True
for e in EV:
    ODDG["ev"].append((e, .17, .1, .2, 46.0, True))
for g in G:
    sp = rng.uniform(.75, 1.25)
    want = int(rng.integers(3, 5)) - (1 if g.get("dec") or g["odd"] else 0)
    tries = 0
    while want > 0 and tries < 600:
        tries += 1
        e = (rng.uniform(0, LOOP), .34 * sp, rng.uniform(.45, .9) * sp, .36 * sp, rng.uniform(48, 56), False)
        if g["odd"] or g.get("dec"):
            if min(min((e[0] - q) % LOOP, (q - e[0]) % LOOP) for q in EV) < 1.4 + ev_len(e): continue
        if fits(g["ev"], e[0], ev_len(e)):
            g["ev"].append(e); want -= 1

def state(g, t):
    """returns (angle, wrong, load 0..1, pour_rate 0..1, refill 0..1)"""
    best = (0.0, False, 1.0, 0.0, 0.0)
    for e in g["ev"]:
        a, d = prof(e, t)
        tot = ev_len(e)
        full = 1.0 if not e[5] and e[2] > .3 else .45
        if d < tot:
            # pour while the bed is above ~22 deg
            ps, pe = e[1] * .55, e[1] + e[2] + e[3] * .4
            u = min(1, max(0, (d - ps) / (pe - ps)))
            load = 1 - full * u
            rate = 1.0 if ps < d < pe else 0.0
            return (a, e[5], load, rate, 0.0)
        if d < tot + 1.0:                       # refill from the chute
            u = (d - tot) / 1.0
            return (0.0, e[5], 1 - full * (1 - ss(u)), 0.0, 1.0 if u < .8 else 0.0)
    return best

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH TRUCK DUMPS"), os.environ.get("L2", "THE WRONG WAY?")
F_Q = font(TF_BOLD, float(os.environ.get("FQ", "76")))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.95, .89, .77), (.74, .65, .50)
AMB_HI, AMB, AMB_LO = (1.0, .78, .36), (.93, .60, .18), (.60, .34, .09)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
SAND_HI, SAND, SAND_LO = (.98, .86, .62), (.86, .70, .45), (.62, .47, .28)
DARK = (.10, .08, .07)

# truck geometry in right-facing local coords, origin = ground under the truck centre (y up is negative)
BED = [(-52, -26), (10, -26), (13, -56), (-55, -52)]      # rear-bottom, front-bottom, front-top, rear-top
PIV_N = (-50, -25)        # legal hinge: the tail
PIV_W = (9, -25)          # wrong hinge: the cab end
HOP = (-9, 13, 2)          # hopper top-left, top-right, mouth x
CHUTE = [(0, 0), (2, -86)]

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = 132, 980
        for r in range(NR):
            gy = row_y(r) + 30 * SC
            top = gy - RP + 14
            # bench back wall (rock face) then the bench floor
            c.drawRect(skia.Rect(x0, top, x1, gy), lin(0, top, 0, gy, [(.10, .07, .05), (.20, .13, .08)], alphas=[.0, .85]))
            c.drawRect(skia.Rect(x0, gy, x1, gy + 10), lin(0, gy, 0, gy + 10, [(.58, .44, .27), (.30, .21, .12)]))
            c.drawLine(x0, gy + .5, x1, gy + .5, S_(SAND_HI, .55, 1.4))
        for r in range(NR):
            text(c, str(r + 1), 122, row_y(r) + 12, F_AX, AMBER, .9, align="right")
        for g in G:
            d, x, gy = g["d"], g["x"], g["y"] + 30 * SC
            # grate behind the tail
            gx = x - d * 66 * SC
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 13 * SC, gy - 2, gx + 13 * SC, gy + 5), 2, 2), P_(DARK, .95))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(gx - 13 * SC, gy - 2, gx + 13 * SC, gy + 5), 2, 2), S_(BRASS_LO, .9, 1.2))
            # loading hopper hanging from the bench above, over the front of the bed
            hp = [(x + d * HOP[0] * SC, gy - 104 * SC + 4), (x + d * HOP[1] * SC, gy - 104 * SC + 4),
                  (x + d * (HOP[2] + 3) * SC, gy - 86 * SC), (x + d * (HOP[2] - 3) * SC, gy - 86 * SC)]
            c.drawPath(poly(hp), lin(min(q[0] for q in hp), 0, max(q[0] for q in hp), 0, [BRASS_LO, BRASS_HI, BRASS]))
            c.drawPath(poly(hp), S_((.3, .2, .1), .8, 1))
            # shadow under the truck
            c.drawOval(skia.Rect(x - 56 * SC, gy - 4, x + 56 * SC, gy + 5), P_((0, 0, 0), .45))
    return s.makeImageSnapshot()

def bed_tf(c, ang, wrong):
    """apply the bed's rotation in local coords"""
    if ang <= 0: return
    px, py = PIV_W if wrong else PIV_N
    c.translate(px, py); c.rotate(ang if wrong else -ang); c.translate(-px, -py)

def bed_pt(p, ang, wrong):
    if ang <= 0: return p
    px, py = PIV_W if wrong else PIV_N
    a = math.radians(ang if wrong else -ang)
    x, y = p[0] - px, p[1] - py
    return (px + x * math.cos(a) - y * math.sin(a), py + x * math.sin(a) + y * math.cos(a))

def grain_xy(seed, k):
    h = (math.sin(seed * 12.9898 + k * 78.233) * 43758.5453) % 1.0
    return h

def draw_truck(c, g, t):
    x, gy, d = g["x"], g["y"] + 30 * SC, g["d"]
    ang, wrong, load, rate, refill = state(g, t)
    idle = .7 * math.sin(t * 2 * math.pi * g["sh"] + g["ph"])
    c.save()
    c.translate(x, gy); c.scale(d * SC, SC)
    # chassis
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-54, -27, 50, -18), 3, 3), P_((.16, .13, .11)))
    # tyres
    for wx in (-32, 30):
        c.drawCircle(wx, -12, 12.5, P_((.07, .06, .06)))
        c.drawCircle(wx, -12, 12.5, S_((.25, .22, .2), 1, 1.5))
        c.drawCircle(wx, -12, 5.5, P_(BRASS))
        c.drawCircle(wx - 1.2, -13.2, 2, P_(BRASS_HI, .8))
    c.save(); c.translate(0, idle)
    # cab
    cab = [(16, -64), (36, -64), (49, -44), (51, -22), (16, -22)]
    c.drawPath(poly(cab), lin(16, 0, 51, 0, [CRM_LO, CRM_HI, CRM], [0, .45, 1]))
    c.drawPath(poly(cab), S_((.35, .27, .18), .7, 1.2))
    c.drawPath(poly([(22, -60), (34, -60), (44, -45), (22, -45)]), lin(0, -60, 0, -45, [(.20, .18, .17), (.08, .07, .07)]))
    c.drawLine(37, -57, 42, -49, S_(AMB_HI, .55, 2))
    c.drawRect(skia.Rect(45, -32, 52, -26), P_(BRASS))                 # bumper / grille
    c.drawCircle(48, -38, 2.6, P_((1, .9, .6)))                       # headlight
    c.drawLine(18, -38, 27, -38, S_((.35, .27, .18), .8, 1.6))        # door handle line
    # exhaust stack
    c.drawLine(13, -66, 13, -40, S_((.25, .23, .21), 1, 3.4))
    c.restore()
    # ---- the bed ----
    c.save(); c.translate(0, idle * .6)
    bed_tf(c, ang, wrong)
    # sand load: a mound on top of the bed
    if load > .02:
        hgt = 15 * load
        pts = [(-53, -51)]
        for k in range(9):
            u = k / 8
            xx = -53 + u * 64
            yy = -52 - hgt * math.sin(math.pi * (.08 + .84 * u)) ** .8
            pts.append((xx, yy))
        pts.append((11, -54))
        c.drawPath(poly(pts), lin(0, -52 - hgt, 0, -50, [SAND_HI, SAND]))
        for k in range(7):
            gx_ = -48 + 55 * grain_xy(g["ph"], k)
            c.drawCircle(gx_, -53 - hgt * .5 * grain_xy(g["ph"], k + 9), 1.3, P_(SAND_LO, .8))
    c.drawPath(poly(BED), lin(-55, 0, 13, 0, [AMB_LO, AMB, AMB_HI, AMB], [0, .25, .6, 1]))
    c.drawPath(poly(BED), S_((.30, .17, .06), .9, 1.4))
    for rx in (-38, -22, -6):
        c.drawLine(rx, -50, rx + .6, -28, S_(AMB_LO, .8, 2.2))
    c.drawLine(-55, -52, 13, -56, S_(AMB_HI, .9, 2.0))               # top rim highlight
    c.drawLine(10, -26, 16, -62, S_((.45, .26, .08), 1, 4))         # headboard edge
    c.restore()
    # ---- sand pouring ----
    if rate > 0 or (ang > 5):
        if wrong:
            lip = bed_pt((13, -56), ang, True); lip = (lip[0] + 2, lip[1])
            land_y = -1
        else:
            lip = bed_pt((-55, -52), ang, False); lip = (lip[0] - 2, lip[1])
            land_y = 0
        if rate > 0:
            for k in range(16):
                age = ((t * 3.2 + grain_xy(g["ph"], k)) % 1.0) * .32
                vx = (-1 if not wrong else 1) * (40 + 50 * grain_xy(g["ph"], k + 30))
                if wrong: vx += 30
                xx = lip[0] + vx * age + 4 * (grain_xy(g["ph"], k + 60) - .5)
                yy = lip[1] + 900 * age * age
                if yy < land_y:
                    c.drawCircle(xx, yy, 1.7, P_(SAND_HI if k % 3 else SAND, .95))
    # ground pile (in the grate behind the tail for legal dumps; on the ground past the cab for the wrong one)
    c.restore()

def pile(c, g, t):
    x, gy, d = g["x"], g["y"] + 30 * SC, g["d"]
    # pile height follows how much sand has gone out recently; it drains into the grate after the bed drops
    for e in g["ev"]:
        a, dd = prof(e, t)
        tot = ev_len(e)
        if dd < tot + .7:
            full = 1.0 if not e[5] and e[2] > .3 else .45
            ps, pe = e[1] * .55 + .08, e[1] + e[2] + e[3] * .4 + .08
            amt = full * min(1, max(0, (dd - ps) / (pe - ps)))
            if dd > pe: amt *= max(0, 1 - (dd - pe) / .75)
            if amt <= .01: continue
            if e[5]:
                px = x + d * 62 * SC
                hh, ww = 10 * amt, 15 + 6 * amt
            else:
                px = x - d * 66 * SC
                hh, ww = 11 * amt, 13 + 5 * amt
            pth = skia.Path(); pth.moveTo(px - ww * SC, gy + 1)
            pth.quadTo(px, gy - 2 * hh * SC, px + ww * SC, gy + 1); pth.close()
            c.drawPath(pth, lin(0, gy - hh * SC, 0, gy, [SAND_HI, SAND_LO]))
            if e[5]:
                # sand over the cab roof
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + d * 18 * SC - (0 if d > 0 else 18 * SC), gy - 68 * SC,
                            x + d * 18 * SC + (18 * SC if d > 0 else 0), gy - 63 * SC), 3, 3), P_(SAND, .9 * min(1, amt * 2)))
            break

def refill_stream(c, g, t):
    _, _, _, _, refill = state(g, t)
    if refill <= 0: return
    x, gy, d = g["x"], g["y"] + 30 * SC, g["d"]
    bx, by = x + d * CHUTE[1][0] * SC, gy + CHUTE[1][1] * SC
    for k in range(9):
        age = ((t * 4 + grain_xy(g["ph"], k + 90)) % 1.0) * .14
        xx = bx + 3 * (grain_xy(g["ph"], k + 70) - .5)
        yy = by + 900 * age * age + 3
        if yy < gy - 62 * SC:
            c.drawCircle(xx, yy, 1.6, P_(SAND_HI, .95))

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
            text(c, LET[i], col_x(i, 1) - STAG, 522, F_AX, AMBER, .9)
        for g in G:
            pile(c, g, t)
        for g in G:
            draw_truck(c, g, t)
            refill_stream(c, g, t)
        yb = 1560
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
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
def clunk(f0, bright=False):      # steel bed landing on the chassis
    n = int(.22 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = np.sin(2 * np.pi * (f * .5) * t) * np.exp(-t * 26) * 1.0
    s += .45 * np.sin(2 * np.pi * f * 1.51 * t) * np.exp(-t * 38)
    s += bp(_cr.standard_normal(n), 300 if not bright else 380, 2400) * np.exp(-t * 80) * .45
    return s * np.minimum(1, t * 2500)
def whine(dur):                   # hydraulic lift
    n = int(dur * SR); t = np.arange(n) / SR
    fr = 180 + 160 * t / dur
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * .25 + bp(_cr.standard_normal(n), 500, 1600) * .25
    return s * np.sin(np.pi * t / dur) ** 2
def hiss(dur):                    # sand sliding out
    n = int(dur * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 1500, 6000) * np.sin(np.pi * t / dur) ** 1.5 * .5
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for e in g["ev"]:
            s, tu, h, td = e[:4]
            evs.append((s % LOOP, "whine", round(tu, 2), False, g["x"]))
            evs.append(((s + tu * .5) % LOOP, "hiss", round(tu * .5 + h + td * .4, 2), False, g["x"]))
            evs.append(((s + tu + h + td) % LOOP, "clunk", f0, g["odd"] and e[5], g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "clunk"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, p, br)
        if key not in SND:
            SND[key] = clunk(p, br) if kind == "clunk" else whine(max(.15, p)) if kind == "whine" else hiss(max(.2, p))
        dens = np.searchsorted(allt, t0 + .06) - np.searchsorted(allt, t0 - .06)
        gain = {"clunk": .75, "whine": .10, "hiss": .12}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    tt = np.arange(n) / SR
    idle = .012 * np.sin(2 * np.pi * 42 * tt) * (1 + .3 * np.sin(2 * np.pi * 7 * tt))
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 60, 400) * .02 + idle
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "trucks; odd", ODD, "dir", ODDG["d"], "events", [(round(e[0], 2), e[5]) for e in ODDG["ev"]])
    print("decoys:", [(g["lab"], g["d"]) for g in G if g.get("dec")])
    print("dumps per truck", np.bincount([len(g["ev"]) for g in G]))
    for e in EV:
        print("at", e, "beds up:", sum(1 for g in G if state(g, e + .2)[0] > 3), "/", len(G))
    frac = np.mean([[state(g, f / 10)[0] > 3 for g in G] for f in range(120)])
    print("avg fraction tipping", round(frac, 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_trucks.mp4"))
