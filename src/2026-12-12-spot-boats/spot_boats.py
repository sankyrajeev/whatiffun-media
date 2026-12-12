"""SPOT IT v3 (18:00, 2026-12-12): WHICH BOAT SAILS / THROUGH A SHUT GATE?
63 little canal cells seen from ABOVE (7 columns A-G x 9 rows). Every row is one canal; rows flow in alternating
directions (SERPENTINE CANALS: rows 1,3,5,7,9 flow right, rows 2,4,6,8 flow left). Each cell sits between two stone
footbridges and has a pair of VIOLET mitre lock gates in the middle. A little cream boat comes out from under the
upstream bridge, waits at the closed gate while the two leaves swing open, glides through, the gates swing shut behind
it and it disappears under the next bridge. 4-5 passes per 12 s loop, random phase, +-25% timing; boats bob all the time.
Legal DECOYS at the odd one's moments: LATE (the boat stalls nose-to-gate until the gate finally opens), SHAVE (the gates
slam shut right behind its stern), BOUNCE (the leaves start to close and swing open again).
ONE (ODD) twice per loop finds its gates SHUT and glides straight THROUGH them (~0.55 s of overlap).
Rule type: PASSES THROUGH.  Accent: VIOLET.  Family: canal boats + lock gates (new).  Arrangement: serpentine canals.
Sound: gate creak on open, soft wooden clunk when the leaves meet, water swish under each boat (pentatonic by row,
panned by x, density-normalised); the odd one's swish is a touch brighter and no clunk follows it.
Reproduce: python3 spot_boats.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/boats"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 136.0, 966.0
YTOP, YBOT = 522.0, 1492.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "3")))
EV0 = float(os.environ.get("EV0", "4.3"))
SEED = int(os.environ.get("SEED", "1812"))
NDEC = int(os.environ.get("NDEC", "6"))
XDUR = float(os.environ.get("XDUR", "1.0"))
RAND_SPECIAL = float(os.environ.get("RS", "0.35"))
rng = np.random.default_rng(SEED)

WH = 33.0          # half water width
BRW = 18.0         # bridge width (at cell borders)
BL, BB = 88.0, 32.0  # boat length, beam
LL = 2 * WH + 3          # gate leaf length
HALF = CWD / 2
U_HID = HALF + BL / 2 + 2          # boat centre fully hidden under a bridge
U_WAIT = -(BL / 2 + 22)             # bow 7 px short of the gate
U_CLR = U_HID + 4            # stern clear of the swinging leaves

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH, d=1 if r % 2 == 0 else -1))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
# segment: [dur, u_end, g_end, ease_u, kind, gmode]  u = boat centre along the flow, g = gate open (0..1)
def J(a, b): return rng.uniform(a, b)
def pass_(kind="N"):
    s = []
    s.append([J(.12, .32), -U_HID, 0, "lin", "gap", "lin"])                    # hidden, next boat waits in the tunnel
    s.append([J(.60, .85), U_WAIT, 0, "out", "approach", "lin"])
    if kind == "X":
        s.append([J(.30, .42), U_WAIT + 3, 0, "lin", "wait", "lin"])
        s.append([XDUR, U_CLR, 0, "lin", "THROUGH", "lin"])
        s.append([J(.30, .42), U_CLR, 0, "lin", "exit", "lin"])
        return s
    if kind == "LATE":
        s.append([J(.55, .70), U_WAIT + 3, 0, "lin", "STALL", "lin"])         # waits at the shut gate
    s.append([J(.30, .42), U_WAIT + 6, 1, "lin", "open", "smooth"])
    if kind == "BOUNCE":
        s.append([J(.45, .55), U_WAIT + 8, 1, "lin", "BOUNCE", "hump"])         # gate swings half shut and back
    if kind == "SHAVE":
        s.append([J(.85, 1.0), BL / 2 + 68, 1, "smooth", "cross", "lin"])
        s.append([J(.22, .28), U_CLR, 0, "lin", "SHAVE", "smooth"])             # slams shut right behind the stern
        s.append([J(.10, .20), U_CLR, 0, "lin", "exit", "lin"])
        return s
    s.append([J(.85, 1.05), U_CLR, 1, "smooth", "cross", "lin"])
    s.append([J(.35, .45), U_CLR, 0, "lin", "close", "smooth"])
    return s
FIXED = ("THROUGH",)

def compile_seq(seq):
    tot_fixed = sum(s[0] for s in seq if s[4] in FIXED)
    tot = sum(s[0] for s in seq if s[4] not in FIXED)
    sc = (LOOP - tot_fixed) / tot
    segs = []; t = 0.0; u = U_HID; g = 0.0
    for d, ue, ge, eu, kind, gm in seq:
        d2 = d if kind in FIXED else d * sc
        u0 = -U_HID if kind == "gap" else u
        segs.append(dict(t0=t, t1=t + d2, u0=u0, u1=ue, g0=g, g1=ge, eu=eu, gm=gm, kind=kind))
        t += d2; u = ue; g = ge
    segs[-1]["t1"] = LOOP
    return segs, sc

def build(specials=(), n=None):
    for _ in range(200):
        n_ = n or int(rng.choice([4, 4, 5]))
        sp = list(specials)
        slots = sorted(rng.choice(n_, size=len(sp), replace=False)) if sp else []
        seq = []
        for k in range(n_):
            seq += pass_(sp[slots.index(k)] if k in slots else "N")
        segs, sc = compile_seq(seq)
        if .8 <= sc <= 1.25: return segs
    return segs

def odd_build():
    for _ in range(400):
        seq = pass_("X") + pass_() + pass_() + pass_("X") + pass_()
        segs, sc = compile_seq(seq)
        xs = [s for s in segs if s["kind"] == "THROUGH"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.3 <= gap <= 6.7: return segs
    return segs

def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def center_of(segs, kind):
    return [(s["t0"] + s["t1"]) / 2 for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - center_of(osegs, "THROUGH")[0])
EV = sorted([c % LOOP for c in center_of(ODDG["segs"], "THROUGH")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["LATE", "SHAVE", "BOUNCE", "LATE", "SHAVE", "BOUNCE"][:NDEC]
KEYSEG = {"LATE": "STALL", "SHAVE": "SHAVE", "BOUNCE": "BOUNCE"}
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.18, .18)
    segs = build([kind])
    g["segs"] = roll(segs, e - center_of(segs, KEYSEG[kind])[0])
    DEC.append((g["lab"], kind, round(e, 2)))
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(["LATE", "SHAVE", "BOUNCE"]))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("STALL", "SHAVE", "BOUNCE") for c in center_of(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs
for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["ph"] = rng.uniform(0, 2 * math.pi); g["wf"] = rng.uniform(.75, 1.25)

def E(mode, x):
    if mode == "smooth": return x * x * (3 - 2 * x)
    if mode == "out": return 1 - (1 - x) ** 2
    if mode == "in": return x * x
    return x

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d))

def state(g, t):
    """-> u (boat centre along flow), gate open 0..1, kind"""
    s, x = seg_at(g, t)
    u = s["u0"] + (s["u1"] - s["u0"]) * E(s["eu"], x)
    if s["gm"] == "hump": gt = 1 - .62 * math.sin(math.pi * x) ** .9
    else: gt = s["g0"] + (s["g1"] - s["g0"]) * E(s["gm"], x)
    return u, gt, s["kind"]

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None, mode=skia.TileMode.kClamp):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, mode))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BOAT SAILS"), os.environ.get("L2", "THROUGH A SHUT GATE?")
FQ = float(os.environ.get("FQ", "90"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.70, .50, 1.0)
VI_HI, VI, VI_LO = (.82, .68, 1.0), (.55, .33, .92), (.28, .14, .55)
WA_HI, WA, WA_LO = (.16, .32, .42), (.09, .19, .27), (.04, .09, .13)
ST_HI, ST, ST_LO = (.40, .33, .26), (.27, .21, .16), (.15, .11, .08)
BR_HI, BR, BR_LO = (1.0, .86, .52), (.84, .62, .28), (.45, .30, .10)
CR_HI, CR_LO = (.99, .96, .89), (.80, .73, .62)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR):
            cy = YTOP + (r + .5) * RH
            text(c, str(r + 1), X0 - 18, cy + 12, F_AX, ACC, .95, align="right")
            # towpath banks (stone) above and below the canal
            c.drawRRect(rr(X0 - 4, cy - RH / 2 + 3, X1 + 4, cy + RH / 2 - 3, 10),
                        lin(0, cy - RH / 2, 0, cy + RH / 2, [ST_HI, ST, ST_LO, ST, ST_HI], [0, .2, .5, .8, 1]))
            # water
            c.drawRect(skia.Rect(X0, cy - WH, X1, cy + WH),
                       lin(0, cy - WH, 0, cy + WH, [WA_LO, WA, WA_HI, WA, WA_LO], [0, .25, .5, .75, 1]))
            # cream coping stones along both edges
            for yy in (cy - WH - 2.5, cy + WH + 2.5):
                c.drawLine(X0, yy, X1, yy, S_(CR_LO, .85, 5))
                for k in range(int((X1 - X0) / 14)):
                    xx = X0 + 7 + k * 14
                    c.drawLine(xx, yy - 2.5, xx, yy + 2.5, S_(ST_LO, .6, 1.2))
    top = skia.Surface.MakeRaster(INFO)
    with top as c:
        c.clear(skia.ColorTRANSPARENT)
        for r in range(NR):
            cy = YTOP + (r + .5) * RH
            for i in range(NC + 1):
                bx = X0 + i * CWD
                hw = BRW / 2 if 0 < i < NC else BRW / 2 + 2
                # shadow on the water
                c.drawRect(skia.Rect(bx - hw - 5, cy - WH, bx + hw + 5, cy + WH), P_((0, 0, 0), .35,
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
                c.drawRRect(rr(bx - hw, cy - WH - 9, bx + hw, cy + WH + 9, 4),
                            lin(bx - hw, 0, bx + hw, 0, [CR_LO, CR_HI, CR_LO], [0, .5, 1]))
                for yy in (cy - WH - 4, cy + WH + 4):
                    c.drawLine(bx - hw + 2, yy, bx + hw - 2, yy, S_(ST_LO, .55, 2))
                for k in range(1, 5):
                    yy = cy - WH + k * (2 * WH / 5)
                    c.drawLine(bx - hw + 3, yy, bx + hw - 3, yy, S_(CR_LO, .7, 1.0))
    return base.makeImageSnapshot(), top.makeImageSnapshot()

def boat_path(L, B):
    p = skia.Path()
    p.moveTo(L / 2, 0)
    p.cubicTo(L / 2 - 6, -B * .42, L * .12, -B / 2, -L * .1, -B / 2)
    p.lineTo(-L / 2 + 5, -B / 2 + .5)
    p.quadTo(-L / 2, -B / 2 + 1, -L / 2, -B / 2 + 6)
    p.lineTo(-L / 2, B / 2 - 6)
    p.quadTo(-L / 2, B / 2 - 1, -L / 2 + 5, B / 2 - .5)
    p.lineTo(-L * .1, B / 2)
    p.cubicTo(L * .12, B / 2, L / 2 - 6, B * .42, L / 2, 0)
    p.close()
    return p
HULL = boat_path(BL, BB)
DECK = boat_path(BL - 7, BB - 7)

def draw_boat(c, g, u, v, t):
    """u along flow, v speed (px/s)"""
    d = g["d"]
    x = g["cx"] + d * u
    y = g["cy"] + 1.6 * math.sin(2 * math.pi * round(.7 * g["wf"] * LOOP) / LOOP * t + g["ph"])
    ang = 2.2 * math.sin(2 * math.pi * round(.55 * g["wf"] * LOOP) / LOOP * t + g["ph"] * 1.3)
    sp = min(1.0, abs(v) / 120)
    # wake (behind the stern) + bow wave
    if sp > .04:
        sx = x - d * BL / 2
        for sy in (-1, 1):
            p = skia.Path(); p.moveTo(sx, y + sy * BB * .35)
            p.quadTo(sx - d * 22, y + sy * (BB * .45 + 4), sx - d * (30 + 40 * sp), y + sy * (BB * .5 + 9 * sp))
            c.drawPath(p, S_(CR_HI, .45 * sp, 2.2))
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(d, 1)
    c.drawPath(HULL, P_((0, 0, 0), .45, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.5)))
    c.drawPath(HULL, lin(0, -BB / 2, 0, BB / 2, [CR_HI, CR_LO], [0, 1]))
    c.drawPath(HULL, S_((.25, .18, .12), .9, 1.4))
    c.drawPath(DECK, lin(0, -BB / 2, 0, BB / 2, [(.70, .50, .30), (.50, .33, .18)]))
    for k in range(-3, 4):
        c.drawLine(-BL / 2 + 6, k * 2.6, BL / 2 - 12, k * 2.6, S_((.36, .23, .12), .35, .8))
    # cabin
    c.drawRRect(rr(-BL * .30, -BB * .30, BL * .14, BB * .30, 4), P_((0, 0, 0), .35,
                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2)))
    c.drawRRect(rr(-BL * .32, -BB * .31, BL * .12, BB * .31, 4), lin(0, -BB * .3, 0, BB * .3, [CR_HI, CR_LO]))
    c.drawLine(-BL * .32 + 3, 0, BL * .12 - 3, 0, S_(CR_LO, .9, 1.2))
    for wx in (-BL * .25, -BL * .14, -BL * .03):
        for sy in (-1, 1):
            c.drawRect(skia.Rect(wx, sy * BB * .31 - 1.6, wx + 5, sy * BB * .31 + 1.6), P_((.12, .16, .2)))
    c.drawCircle(BL * .30, 0, 2.6, P_(BR_HI))
    c.restore()

def draw_gate(c, g, gt):
    """one solid swing gate hinged on the upper bank: SHUT = straight across the canal, OPEN = swung 90 deg to lie
    along the bank downstream. A lamp on the bank is red while shut, green while open."""
    d = g["d"]
    cx, cy = g["cx"], g["cy"]
    hx, hy = cx, cy - WH - 1.5
    a_closed = math.pi / 2
    a_open = 0.0 if d > 0 else math.pi
    a = a_closed + (a_open - a_closed) * gt
    tx, ty = hx + LL * math.cos(a), hy + LL * math.sin(a)
    c.drawLine(hx + 2, hy + 3, tx + 2, ty + 3, S_((0, 0, 0), .5, 15))
    c.drawLine(hx, hy, tx, ty, S_(VI_LO, 1, 15))
    c.drawLine(hx, hy, tx, ty, S_(VI, 1, 11.5))
    nx, ny = -math.sin(a), math.cos(a)
    c.drawLine(hx + nx * 2.2, hy + ny * 2.2, tx + nx * 2.2, ty + ny * 2.2, S_(VI_HI, .95, 2.4))
    for k in (.28, .5, .72):   # cream bands on the bar
        bx, by = hx + (tx - hx) * k, hy + (ty - hy) * k
        c.drawLine(bx - math.cos(a) * 3, by - math.sin(a) * 3, bx + math.cos(a) * 3, by + math.sin(a) * 3, S_(CR_HI, .9, 8))
    # latch post on the lower bank + hinge post
    c.drawCircle(cx, cy + WH + 2, 5.2, P_(BR_LO)); c.drawCircle(cx - .7, cy + WH + 1.3, 3.6, P_(BR_HI))
    c.drawCircle(hx, hy, 6.5, P_(BR_LO)); c.drawCircle(hx - .8, hy - .8, 4.6, P_(BR_HI))
    lx, ly = cx - d * 17, cy - WH - 9
    on = min(1, max(0, (gt - .35) / .3))
    col = (1.0 * (1 - on) + .25 * on, .22 * (1 - on) + .95 * on, .18 * (1 - on) + .40 * on)
    c.drawCircle(lx, ly, 9, P_(col, .30, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
    c.drawCircle(lx, ly, 5.2, P_((.08, .06, .05)))
    c.drawCircle(lx, ly, 3.8, P_(col))

def glints(c, g, t):
    d = g["d"]
    for k in range(3):
        ph = (t * max(1, round((14 + 4 * k) * g["wf"] / CWD * LOOP)) / LOOP + k * .37 + g["ph"] / 6.28) % 1.0
        x = g["cx"] - HALF + ph * CWD if d > 0 else g["cx"] + HALF - ph * CWD
        y = g["cy"] + (-20, 3, 21)[k]
        a = .16 * math.sin(math.pi * ph)
        c.drawLine(x - 7, y, x + 7, y, S_(CR_HI, a, 1.6))

BASE = TOP = None
def frame(f):
    global BASE, TOP
    if BASE is None: BASE, TOP = static_layers()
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
            u, gt, kind = state(g, t)
            u2, _, _ = state(g, t + .02)
            v = (u2 - u) / .02 if abs(u2 - u) < 30 else 0
            c.save()
            c.clipRect(skia.Rect(g["cx"] - HALF, g["cy"] - WH, g["cx"] + HALF, g["cy"] + WH))
            glints(c, g, t)
            draw_boat(c, g, u, v, t)
            c.restore()
            draw_gate(c, g, gt)
        c.drawImage(TOP, 0, 0)
        yb = 1572
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def swish(dur, bright=False):
    n = int((dur + .2) * SR); t = np.arange(n) / SR
    noise = _cr.standard_normal(n)
    s = bp(noise, 300, 2400) if bright else bp(noise, 200, 1700)
    k = np.clip(t / dur, 0, 1)
    env = np.sin(np.pi * k) ** 1.3 * (t < dur) * (1 + .25 * np.sin(2 * np.pi * 9 * t))
    return s * env * .30
def creak(f0):
    n = int(.42 * SR); t = np.arange(n) / SR
    fm = f0 * (1 + .04 * np.sin(2 * np.pi * 23 * t))
    s = np.sin(2 * np.pi * np.cumsum(fm) / SR) * (1 + .5 * np.sign(np.sin(2 * np.pi * 31 * t)))
    s = bp(s, 300, 3000) * np.sin(np.pi * np.clip(t / .40, 0, 1)) ** 1.5
    return s * .10
def clunk(f0):
    n = int(.3 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 28) + bp(_cr.standard_normal(n), 200, 1400) * np.exp(-t * 70) * .4
    return s * np.minimum(1, t * 900) * .55
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for s in g["segs"]:
            d = round(s["t1"] - s["t0"], 2)
            if s["kind"] == "open": evs.append((s["t0"], ("k", round(f0 * 2, 1)), g["cx"], .5))
            if s["kind"] in ("cross",): evs.append((s["t0"], ("s", d, False), g["cx"], .8))
            if s["kind"] == "THROUGH": evs.append((s["t0"], ("s", d, True), g["cx"], .8))
            if s["kind"] in ("close", "SHAVE"): evs.append((s["t1"] - .03, ("t", round(f0, 1)), g["cx"], .7))
            if s["kind"] == "BOUNCE": evs.append((s["t0"] + .4 * (s["t1"] - s["t0"]), ("t", round(f0 * 1.5, 1)), g["cx"], .35))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            if key[0] == "t": SND[key] = clunk(key[1])
            elif key[0] == "k": SND[key] = creak(key[1])
            else: SND[key] = swish(key[1], key[2])
        m.add(SND[key], t0, gain * .32 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft canal-water bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 60)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .03
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    xs = [s for s in ODDG["segs"] if s["kind"] == "THROUGH"]
    print(len(G), "cells; odd", ODD, "EV", [round(e, 2) for e in EV], "through durs",
          [round(s["t1"] - s["t0"], 2) for s in xs], "decoys", DEC)
    # overlap time of the odd boat with the closed gate
    ov = sum(1 for k in range(int(LOOP * 100)) if abs(state(ODDG, k / 100)[0]) < BL / 2 + 7 and state(ODDG, k / 100)[1] < .05) / 100
    print("  odd overlap per loop (s):", ov)
    for e in EV:
        busy = sum(1 for g in G if abs(state(g, e)[0] - state(g, e + .05)[0]) > .5 or abs(state(g, e)[1] - state(g, e + .05)[1]) > .01)
        print(f"  at {e:.2f}: {busy}/{len(G)} moving")
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "2"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .4 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_boats.mp4"))
