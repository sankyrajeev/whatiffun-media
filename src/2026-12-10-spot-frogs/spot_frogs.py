"""SPOT IT v3 (15:00, 2026-12-10): WHICH FROG / JUMPS BACKWARDS?
60 identical lime FROGS, each hopping between its own two lily pads on a dark pond lane, 6 columns A-F x 10 rows = 60.
Every frog: sits, turns around to face the other pad, leaps across (legs kicking out behind), lands with a ripple, turns,
leaps back... 3-5 round trips per 12 s loop with random sit times (+-25% tempo jitter) and a random phase.
About 1 in 5 turns is a fidget (the frog looks back over its shoulder: flip-flip-flip) so look-arounds are common.
Decoys at the odd one's moments (none in the 8 cells around it): frogs that leap TWICE AS HIGH and frogs that fidget.
ONE (ODD) twice per loop doesn't turn around: it glances back (flip-flip) and leaps BACKWARDS, tail first, legs kicking
the wrong way (~0.5 s), then glances again before its next (normal) leap.
Rule type: WRONG WAY (jumps backwards).  Accent colour: LIME.  Family: frogs on lily pads (new).
Arrangement: POND LANES (6 x 10, two lily pads per cell on one water lane per row).
Sound: a soft water 'plip' + wooden tock on each landing (pentatonic by row, panned by x, density-normalised), a tiny
skitter on each take-off; the odd one's backwards landing plip is 4% higher.
Reproduce: python3 spot_frogs.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/frogs"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
X0, X1 = 138.0, 972.0
YTOP, YBOT = 520.0, 1490.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "8")))
NHIGH = int(os.environ.get("NHIGH", "3"))
NFID = int(os.environ.get("NFID", "3"))
EV = [float(x) for x in os.environ.get("EV", "5.15,11.15").split(",")]
SEED = int(os.environ.get("SEED", "1510"))
rng = np.random.default_rng(SEED)

PADX = 34.0        # pad centres at cx +- PADX
FS = 1.32          # frog scale
PADY = 26.0        # pad surface relative to the cell centre
HOPH = 40.0        # normal leap height
HOPD = .50         # leap duration

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
TURN_D = {1: .30, 2: .46, 3: .58}

# ---------------- timelines ----------------
def make_timeline(g):
    """list of segments (t0, dur, kind, data) covering [0, LOOP) (before the phase offset)."""
    odd = g["odd"]
    k = 4 if odd else int(rng.choice([3, 4, 4, 5]))
    n = 2 * k
    if odd:
        half = [rng.uniform(.25, .75) for _ in range(k)]
        sitsA = half + half
        sitsB = [rng.uniform(.10, .22) for _ in range(k)] * 2
        hopd = [HOPD] * n
    else:
        sitsA = list(rng.uniform(.2, 1.0, n)); sitsB = list(rng.uniform(.08, .25, n))
        hopd = list(HOPD * rng.uniform(.9, 1.1, n))
    back = set()
    if odd: back = {1, 1 + k}
    s0 = int(rng.choice([-1, 1]))
    f = s0                                  # facing: arrived travelling towards s0
    s = s0
    plan = []
    for h in range(n):
        travel = -s
        need = -travel if h in back else travel
        if f == need: nfl = 2
        else: nfl = 3 if (not odd and rng.random() < .2) else 1
        plan.append([nfl, need, travel])
        f = need; s = -s
    assert f == s0 and s == s0
    fixed = sum(TURN_D[p[0]] for p in plan) + sum(hopd)
    free = LOOP - fixed
    sc = free / (sum(sitsA) + sum(sitsB))
    segs = []; t = 0.0; f = s0; s = s0
    for h in range(n):
        nfl, need, travel = plan[h]
        segs.append((t, sitsA[h] * sc, "sit", (s, f))); t += sitsA[h] * sc
        segs.append((t, TURN_D[nfl], "turn", (s, f, nfl))); t += TURN_D[nfl]
        f = need
        segs.append((t, sitsB[h] * sc, "sit", (s, f))); t += sitsB[h] * sc
        segs.append((t, hopd[h], "hop", (s, f, travel, h in back))); t += hopd[h]
        s = -s
    assert abs(t - LOOP) < 1e-6, t
    g["segs"] = segs; g["s0"] = s0

for g in G: make_timeline(g)

def hops(g):
    return [(sg[0], sg[1], sg[3]) for sg in g["segs"] if sg[2] == "hop"]

# phase: odd -> its backwards leaps centred on EV; others random
def set_offset(g, tcentre, target):
    g["off"] = (target - tcentre) % LOOP
bh = [h for h in hops(ODDG) if h[2][3]]
set_offset(ODDG, bh[0][0] + bh[0][1] / 2, EV[0])
for g in G:
    if not g["odd"]: g["off"] = rng.uniform(0, LOOP)

# decoys
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 4 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 2]
rng.shuffle(cand)
ci = 0
for e in EV:
    for kind, cnt in (("high", NHIGH), ("fidget", NFID)):
        for _ in range(cnt):
            g = cand[ci]; ci += 1
            g["dec"] = kind; g["te"] = e + rng.uniform(-.15, .15)
            if kind == "high":
                hh = hops(g); j = int(rng.integers(len(hh)))
                set_offset(g, hh[j][0] + hh[j][1] / 2, g["te"])
                g["high"] = hh[j][0]
            else:
                # turn the nearest turn into a fidget and centre it on te
                ts = [k for k, sg in enumerate(g["segs"]) if sg[2] == "turn"]
                k = ts[int(rng.integers(len(ts)))]
                t0, d, _, (s, f, nfl) = g["segs"][k]
                if nfl == 1:
                    # replace by a triple flip, borrowing time from the next sit
                    nd = TURN_D[3]; extra = nd - d
                    nxt = g["segs"][k + 1]
                    if nxt[1] - extra < .02:
                        prv = g["segs"][k - 1]
                        g["segs"][k - 1] = (prv[0], prv[1] - extra, "sit", prv[3])
                        g["segs"][k] = (t0 - extra, nd, "turn", (s, f, 3))
                    else:
                        g["segs"][k] = (t0, nd, "turn", (s, f, 3))
                        g["segs"][k + 1] = (nxt[0] + extra, nxt[1] - extra, "sit", nxt[3])
                    t0, d = g["segs"][k][0], nd
                set_offset(g, t0 + d / 2, g["te"])
DEC = [(g["lab"], g["dec"]) for g in G if g.get("dec")]

for g in G:
    g["starts"] = np.array([sg[0] for sg in g["segs"]])

def state(g, t):
    """returns x offset, y offset (up negative), facing scale sx, leg extension, tilt(deg, local), pad-landing info"""
    tl = (t - g["off"]) % LOOP
    k = int(np.searchsorted(g["starts"], tl, side="right") - 1)
    t0, d, kind, data = g["segs"][k]
    u = (tl - t0) / d if d > 0 else 0
    breath = .6 * math.sin(2 * math.pi * (t * .9 + g["i"] * .37 + g["r"] * .61))
    if kind == "sit":
        s, f = data
        return s * PADX, breath * .5, float(f), 0.0, 0.0
    if kind == "turn":
        s, f, nfl = data
        uu = float(sm(u))
        sx = f * math.cos(math.pi * nfl * uu)
        if abs(sx) < .38: sx = .38 * (1 if sx >= 0 else -1)
        return s * PADX, -5 * math.sin(math.pi * u), sx, 0.0, 0.0
    s, f, travel, back = data
    hh = HOPH * (1.95 if g.get("high") is not None and abs(t0 - g["high"]) < 1e-6 else 1.0)
    x = s * PADX + travel * 2 * PADX * float(sm(u * 1.04 - .02) * .15 + .85 * u)
    y = -hh * 4 * u * (1 - u)
    ext = float(np.clip(math.sin(math.pi * min(1, u * 1.25)), 0, 1))
    # tilt: nose up when leaving, nose down when landing (in the direction of motion)
    tilt = -22 * (1 - 2 * u) * (1 if f == travel else -1)
    return x, y, float(f), ext, tilt

def landings(g):
    out = []
    for (t0, d, (s, f, travel, back)) in hops(g):
        out.append(((t0 + d + g["off"]) % LOOP, -s, back))
    return out
for g in G: g["land"] = landings(g)

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rad(x, y, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (x, y), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH FROG"), os.environ.get("L2", "JUMPS BACKWARDS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

FR_HI, FR, FR_LO = (.86, .98, .52), (.55, .84, .22), (.22, .44, .08)
BELLY = (.98, .95, .72)
ACC = (.70, .93, .32)
PAD_HI, PAD, PAD_LO = (.36, .62, .40), (.17, .40, .26), (.07, .18, .12)
WAT_HI, WAT, WAT_LO = (.16, .26, .28), (.07, .13, .15), (.03, .06, .07)
CRM_HI = (1.0, .97, .90)

def body_path():
    p = skia.Path()
    p.moveTo(-25, -2)
    p.cubicTo(-28, -14, -18, -25, -4, -26)       # back hump
    p.cubicTo(6, -27, 14, -24, 20, -19)          # head top
    p.cubicTo(27, -14, 30, -8, 28, -4)           # snout
    p.cubicTo(25, 0, 14, 1, 4, 1)                # chin / belly
    p.cubicTo(-8, 1, -20, 2, -25, -2)
    p.close(); return p
BODY = body_path()
def belly_path():
    p = skia.Path(); p.moveTo(-20, -3); p.cubicTo(-8, 3, 14, 3, 26, -5)
    p.cubicTo(18, -6, -6, -6, -20, -3); p.close(); return p
BELLYP = belly_path()

def draw_frog(c, ext, t, seed):
    """frog facing +x, origin at the feet line (y=0 = pad surface)."""
    # shadow-ish contact
    # hind leg: folded thigh (sitting) -> extended back (leaping)
    hip = (-16, -9)
    knee = (-16 - 4 * ext - 6 * (1 - ext), -2 + 6 * ext - 6 * (1 - ext) * 0)
    knee = (-14 - 14 * ext, 0 + 2 * ext)
    foot = (-2 - 40 * ext, 1 + 6 * ext)
    th = skia.Path(); th.moveTo(*hip); th.lineTo(*knee)
    c.drawPath(th, S_(FR_LO, 1, 12)); c.drawPath(th, S_(FR, 1, 9))
    sh = skia.Path(); sh.moveTo(*knee); sh.lineTo(*foot)
    c.drawPath(sh, S_(FR_LO, 1, 7)); c.drawPath(sh, S_(FR, 1, 5))
    # webbed foot
    fx, fy = foot
    fp = skia.Path(); fp.moveTo(fx + 4, fy - 1); fp.lineTo(fx - 9, fy - 4); fp.lineTo(fx - 8, fy + 1); fp.lineTo(fx - 9, fy + 5)
    fp.close(); c.drawPath(fp, P_(FR_LO))
    # body
    c.drawPath(BODY, lin(0, -27, 0, 2, [FR_HI, FR, FR_LO], [0, .45, 1]))
    c.drawPath(BELLYP, P_(BELLY, .85))
    # spots
    for (x, y, r) in ((-12, -18, 3.2), (-3, -21, 2.4), (-17, -9, 2.2)):
        c.drawCircle(x, y, r, P_(FR_LO, .55))
    # back highlight
    c.drawPath(skia.Path().moveTo(-20, -15).cubicTo(-16, -22, -6, -25, 4, -24), S_((1, 1, 1), .28, 2.4))
    # front leg: tucked -> reaching forward/down
    a0 = (14, -6); a1 = (16 + 8 * ext, 1 + 2 * ext)
    c.drawLine(*a0, *a1, S_(FR_LO, 1, 7)); c.drawLine(*a0, *a1, S_(FR, 1, 5))
    c.drawCircle(a1[0] + 2, a1[1], 2.6, P_(FR_LO))
    # eye
    blink = 1.0 if (math.sin(t * 1.3 + seed) < .985) else .25
    c.drawCircle(13, -25, 7.2, lin(0, -32, 0, -18, [FR_HI, FR]))
    c.drawOval(skia.Rect(8.5, -25 - 4.6 * blink, 17.5, -25 + 4.6 * blink), P_((1, .98, .85)))
    c.drawOval(skia.Rect(11.6, -25 - 3.4 * blink, 17.0, -25 + 3.4 * blink), P_((.05, .04, .03)))
    c.drawCircle(13.6, -26.6, 1.3, P_((1, 1, 1), .9))
    # mouth
    c.drawPath(skia.Path().moveTo(27, -6).cubicTo(22, -4, 16, -5, 10, -8), S_(FR_LO, .9, 1.6))
    c.drawCircle(26, -13, 1.0, P_(FR_LO, .9))

def draw_pad(c, x, y, sink, notch_dir):
    y += sink
    c.drawOval(skia.Rect(x - 29, y - 6, x + 29, y + 8), P_((0, 0, 0), .35))
    p = skia.Path(); p.addOval(skia.Rect(x - 28, y - 8, x + 28, y + 7))
    notch = skia.Path(); notch.moveTo(x, y); notch.lineTo(x + notch_dir * 30, y - 3); notch.lineTo(x + notch_dir * 30, y + 4); notch.close()
    p = skia.Op(p, notch, skia.PathOp.kDifference_PathOp)
    c.drawPath(p, lin(x, y - 8, x, y + 7, [PAD_HI, PAD, PAD_LO], [0, .5, 1]))
    for a in (-2.2, -1.4, -.6, .4, 1.2, 2.0):
        c.drawLine(x, y, x + 22 * math.cos(a) * (1 if notch_dir < 0 else -1) * -1, y + 6 * math.sin(a), S_(PAD_LO, .5, 1.0))
    c.drawPath(skia.Path().moveTo(x - 24, y - 4).cubicTo(x - 12, y - 9, x + 8, y - 9, x + 20, y - 6), S_(PAD_HI, .6, 1.4))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            y = YTOP + (r + .5) * RH + PADY
            for i in range(NC):     # one little pond per cell, with a clear gap between cells
                cx = X0 + (i + .5) * CWD
                c.drawRRect(rr(cx - 62, y - 17, cx + 62, y + 15, 15), lin(0, y - 17, 0, y + 15, [WAT_HI, WAT, WAT_LO], [0, .5, 1]))
                c.drawLine(cx - 52, y - 15, cx + 52, y - 15, S_(CRM_HI, .07, 1.2))
        # reeds at the lane ends
        rs = np.random.default_rng(4)
        for r in range(NR):
            y = YTOP + (r + .5) * RH + PADY
            for xe in [X0 + k * CWD for k in range(0, NC + 1)]:
                for _ in range(2):
                    x = xe + rs.uniform(-5, 5); hgt = rs.uniform(26, 42)
                    c.drawLine(x, y + 6, x + rs.uniform(-5, 5), y - hgt, S_(PAD_HI if rs.random() < .3 else PAD, .7, 2.4))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 496, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 24, YTOP + (r + .5) * RH + 18, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        # pads + ripples
        for g in G:
            sinks = {-1: 0.0, 1: 0.0}
            for (tl, side, back) in g["land"]:
                dtl = (t - tl) % LOOP
                if dtl < .9:
                    x = g["cx"] + side * PADX; y = g["cy"] + PADY
                    for k in range(2):
                        q = dtl / .9 - k * .25
                        if 0 < q < 1:
                            rw = 22 + 34 * q
                            c.drawOval(skia.Rect(x - rw, y - rw * .26, x + rw, y + rw * .26), S_(CRM_HI, .35 * (1 - q), 1.4))
                    sinks[side] = max(sinks[side], 3.0 * math.exp(-dtl * 7) * math.sin(min(math.pi, dtl * 25) + .3))
            for side in (-1, 1):
                draw_pad(c, g["cx"] + side * PADX, g["cy"] + PADY, sinks[side], -side)
        # frogs
        for g in G:
            x, y, sx, ext, tilt = state(g, t)
            pad_sink = 0
            c.save(); c.translate(g["cx"] + x, g["cy"] + PADY - 4 + y); c.scale(sx, 1); c.rotate(tilt)
            c.scale(FS, FS)
            draw_frog(c, ext, t, g["i"] * 1.7 + g["r"] * 2.3)
            c.restore()
        yb = 1574
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def plip(f0, odd=False):
    f = f0 * (1.04 if odd else 1.0)
    n = int(.32 * SR); t = np.arange(n) / SR
    # water droplet: a quick upward pitch sweep + soft wooden tock body
    sweep = np.sin(2 * np.pi * (f * 1.6 * t + f * 1.6 * 1.2 * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * 30) * .5
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 26) + .3 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 45) + sweep
    s += bp(_cr.standard_normal(n), 800, 4000) * np.exp(-t * 90) * .18
    return s * np.minimum(1, t * 900)
def skitter():
    n = int(.12 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 1500, 6000) * np.exp(-t * 50) * .35
SK = skitter()
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(4 + (9 - g["r"]) // 2 + (g["i"] % 2), 261.63)
        for (t0, d, data) in hops(g):
            evs.append(((t0 + g["off"]) % LOOP, None, False, g["cx"]))
        for (tl, side, back) in g["land"]:
            evs.append((tl, f0, bool(back), g["cx"] + side * PADX))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, od, x) in evs:
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if p is None:
            m.add(SK, t0, .08 / math.sqrt(max(1, dens)), x)
        else:
            key = (round(p, 2), od)
            if key not in SND: SND[key] = plip(p, od)
            m.add(SND[key], t0, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft pond bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 300) ** 2)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "frogs; odd", ODD, "EV", EV, "decoys", DEC)
    for e in EV:
        mid = sum(1 for g in G if state(g, e)[1] < -2 or abs(state(g, e)[2]) < .99)
        print(f"event {e}: frogs mid-leap or turning: {mid}/{len(G)}; odd state", [round(v, 2) for v in state(ODDG, e)])
    bk = [(round((t0 + ODDG['off']) % LOOP, 2), round(d, 2)) for (t0, d, dt) in hops(ODDG) if dt[3]]
    print("odd backwards leaps (start, dur):", bk)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_frogs.mp4"))
