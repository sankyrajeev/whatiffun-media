"""SPOT IT v3 (18:00, 2026-12-16): WHICH CHICKEN / CROSSES ON RED?
60 identical cartoon chickens, 5 columns A-E x 12 rows. Each cell is a little street corner at dusk: a slate road
running down the cell with a zebra crossing, warm pavement on both sides, and a pedestrian signal lamp above the
road that switches RED / GREEN on its own irregular cycle (4 greens per 12 s loop, random phase, +-25% jitter).
Every chicken waits at the kerb on RED (pecking, bobbing) and walks across on GREEN, then waits on
the other side for the next green: ~18 chickens are crossing at any moment.
Legal DECOYS at the odd one's moments: FLINCH (steps off the kerb on red and straight back) and DASH (runs across
quickly on green).
ONE (ODD) twice per loop dashes across while its lamp is RED (~0.55 s each).
Rule type: MOVES WHEN IT SHOULD STOP (crosses on red).  Accent: CHERRY RED.  Family: chickens (new, a CHARACTER).
Arrangement: ZEBRA-CROSSING STREET CORNERS (5 x 12, each cell its own road; the road glows its lamp colour).
Sound: a soft pip when a lamp turns green, a soft 'bok' when a chicken reaches the far kerb (pentatonic by row,
panned by x); the odd one's red-light arrival is a touch higher.
Reproduce: python3 spot_chickens.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/ck"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDE"
NC, NR = 5, 12
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "10")))
EV0 = float(os.environ.get("EV0", "4.4"))
SEED = int(os.environ.get("SEED", "1618"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", "1.18"))
JAY = float(os.environ.get("JAY", ".55"))      # duration of the odd one's red-light dash
rng = np.random.default_rng(SEED)

GY = 31.0                  # ground line (cell-local)
RW = 34.0                  # road half-width
KX = 60.0                  # kerb waiting spot (|x|)
LAMPY = -27.0

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

def wrap(t): return t % LOOP

# ---------------- timelines ----------------
def make_greens():
    """4 green windows per loop with irregular spacing -> list of (gs, ge)"""
    while True:
        c = rng.uniform(2.3, 3.7, 4)
        if abs(c.sum() - LOOP) < .4: break
    c *= LOOP / c.sum()
    off = rng.uniform(0, LOOP); out = []; t = off
    for cj in c:
        gl = rng.uniform(1.45, 1.8) * cj / 3.0 * 1.0
        gl = min(max(gl, 1.35), 1.9)
        out.append((wrap(t), wrap(t) + gl)); t += cj
    return out

def is_green(greens, t):
    t = wrap(t)
    for gs, ge in greens:
        if gs <= t < ge or gs <= t + LOOP < ge: return True
    return False

def red_windows(greens):
    gs = sorted(greens)
    out = []
    for k in range(len(gs)):
        a = gs[k][1]; b = gs[(k + 1) % len(gs)][0]
        if b <= a - 1e-9: b += LOOP
        while b - a > LOOP: b -= LOOP
        out.append((a, b))
    return out

def build(g, odd=False, decoy=None, ev=None):
    greens = make_greens()
    crosses = []                         # (t0, t1, kind)
    for gs, ge in greens:
        react = rng.uniform(.05, .35); du = rng.uniform(.75, 1.0)
        crosses.append((gs + react, gs + react + du, "G"))
    flinch = []
    if odd or decoy:
        # rebuild greens so that `ev` falls inside a red window, with margin
        for _ in range(4000):
            greens = make_greens()
            ok = True
            for e in ev:
                if is_green(greens, e - .5) or is_green(greens, e + .5) or is_green(greens, e): ok = False
            if decoy == "DASH":
                ok = any(gs + .05 <= e <= gs + .35 or gs + .05 <= e + LOOP <= gs + .35 for gs, ge in greens for e in ev[:1])
            if ok: break
        crosses = []
        for gs, ge in greens:
            react = rng.uniform(.05, .35); du = rng.uniform(.75, 1.0)
            if decoy == "DASH" and (gs <= ev[0] <= ge or gs <= ev[0] + LOOP <= ge):
                react = (ev[0] - gs) % LOOP - .05; du = .55
            crosses.append((gs + react, gs + react + du, "G"))
        if odd:
            for e in ev:
                crosses.append((e - JAY / 2, e + JAY / 2, "R"))
        if decoy == "FLINCH":
            flinch.append((ev[0] - .25, ev[0] + .3))
    crosses = sorted([(wrap(a), wrap(a) + (b - a), k) for a, b, k in crosses])
    g["greens"] = greens; g["crosses"] = crosses; g["flinch"] = flinch
    g["c0"] = [c[0] for c in crosses]
    side0 = -1 if rng.random() < .5 else 1   # side at the start of the first crossing
    g["side0"] = side0
    # idle extras: pecks and look-backs in the gaps
    idles = []
    n = len(crosses)
    for k in range(n):
        a = crosses[k][1]; b = crosses[(k + 1) % n][0]
        if b < a: b += LOOP
        t = a + rng.uniform(.15, .4)
        while t < b - .55:
            kind = rng.choice(["P", "P", "B"])
            du = {"P": .38, "L": .75, "B": .4}[kind] * rng.uniform(.8, 1.2)
            if t + du > b - .3: break
            idles.append((wrap(t), wrap(t) + du, kind))
            t += du + rng.uniform(.1, .5)
    g["idles"] = sorted(idles); g["i0"] = [x[0] for x in g["idles"]]
    g["phase"] = rng.uniform(0, 6.28)

def cyc_find(starts, items, t):
    """item whose [t0, t1) contains t (cyclic), or None"""
    t = wrap(t)
    k = bisect.bisect_right(starts, t) - 1
    for kk in (k, len(items) - 1):
        if kk < 0: continue
        a, b = items[kk][0], items[kk][1]
        if a <= t < b: return items[kk], t - a
        if a <= t + LOOP < b: return items[kk], t + LOOP - a
    return None

def side_at(g, t):
    """kerb (-1/+1) when idle at t: side0 flipped once per crossing already started"""
    k = bisect.bisect_right(g["c0"], wrap(t))
    return g["side0"] * (-1) ** k

def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def chick_state(g, t):
    """-> x, facing (-1..1), walk phase, peck (0..1), lift, crossing kind"""
    hit = cyc_find(g["c0"], g["crosses"], t)
    if hit:
        (a, b, k), dt = hit
        u = dt / (b - a)
        frm = g["side0"] * (-1) ** g["crosses"].index((a, b, k))
        x = frm * KX + (-frm * KX - frm * KX) * (.25 * sm(u) + .75 * u)
        spd = 2 * KX / (b - a)
        return x, -frm, dt * spd / 17.0, 0, 1.5 * abs(math.sin(dt * spd / 17.0 * math.pi)), k
    s = side_at(g, t)
    x = s * KX; face = -s; peck = 0; lift = 0; ph = 0
    for a, b in g["flinch"]:
        tt = wrap(t)
        for off in (0, LOOP, -LOOP):
            if a <= tt + off < b:
                u = (tt + off - a) / (b - a)
                x = s * (KX - 16 * math.sin(math.pi * u)); ph = u * 2
    hit = cyc_find(g["i0"], g["idles"], t)
    if hit:
        (a, b, k), dt = hit
        u = dt / (b - a)
        if k == "P": peck = math.sin(math.pi * u)
        elif k == "L":
            face = -s * math.cos(math.pi * sm(min(1, u * 2.2)) if u < .5 else math.pi * sm(max(0, 1 - (u - .5) * 2.2)))
            if abs(face) < .14: face = .14 * (1 if face >= 0 else -1)
        else: lift = 5 * abs(math.sin(math.pi * u * 2))
    return x, face, ph, peck, lift + .8 * abs(math.sin(t * 3 + g["phase"])), "I"

# odd one: two red-light dashes 5-7 s apart
EV = [EV0, wrap(EV0 + float(os.environ.get("GAP", "6.1")))]
for _ in range(200):
    build(ODDG, odd=True, ev=EV)
    if not any(is_green(ODDG["greens"], e + d) for e in EV for d in (-.45, 0, .45)): break
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
DEC = []
for k in range(NDEC):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    kind = "FLINCH" if k % 2 == 0 else "DASH"
    build(g, decoy=kind, ev=[e])
    DEC.append(("%s%d" % g["lab"], kind, round(wrap(e), 2)))
for g in G:
    if "crosses" not in g: build(g)

# sanity: every crossing parity closes the loop (even count)
for g in G:
    assert len(g["crosses"]) % 2 == 0, (g["lab"], len(g["crosses"]))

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
L1, L2 = os.environ.get("L1", "WHICH CHICKEN"), os.environ.get("L2", "CROSSES ON RED?")
FQ = float(os.environ.get("FQ", "86"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

ACC = (.96, .34, .40)                          # cherry red
RED_L, GRN_L = (1.0, .22, .20), (.30, 1.0, .45)
PAVE_T, PAVE_B = (.36, .30, .26), (.25, .20, .17)
ROAD = (.13, .14, .17)
WHITE, WHITE_D = (.99, .97, .93), (.84, .80, .74)
COMB = (.90, .16, .18); BEAK = (1.0, .66, .16); LEG = (.98, .58, .14)
INK = (.06, .05, .05)

def cell_rect(g):
    return skia.Rect(g["cx"] - CWD / 2 + 3, g["cy"] - RH / 2 + 3, g["cx"] + CWD / 2 - 3, g["cy"] + RH / 2 - 3)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    srng = np.random.default_rng(5)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 510, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = cell_rect(g); cx, cy = g["cx"], g["cy"]
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 11, 11), skia.ClipOp.kIntersect, True)
            c.drawRect(R_, lin(0, R_.top(), 0, R_.bottom(), [PAVE_T, PAVE_B]))
            # paving joints
            for yy in np.arange(R_.top() + 14, R_.bottom(), 16):
                c.drawLine(R_.left(), yy, cx - RW - 5, yy, S_((0, 0, 0), .16, 1))
                c.drawLine(cx + RW + 5, yy, R_.right(), yy, S_((0, 0, 0), .16, 1))
            # road + kerbs
            c.drawRect(skia.Rect(cx - RW - 5, R_.top(), cx + RW + 5, R_.bottom()), P_((.55, .52, .48)))
            c.drawRect(skia.Rect(cx - RW, R_.top(), cx + RW, R_.bottom()), P_(ROAD))
            # zebra stripes (bars along the road, crossed by the chicken)
            for k in range(-3, 4):
                bx = cx + k * 9.6
                c.drawRect(skia.Rect(bx - 3.0, cy + GY - 13, bx + 3.0, cy + GY + 9), P_((.93, .92, .88), .80))
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 11, 11), S_((.9, .85, .7), .2, 1.4))
    return base.makeImageSnapshot()

def draw_lamp(c, green):
    col = GRN_L if green else RED_L
    top, bot = -RH / 2 + 3, RH / 2 - 3
    c.drawRect(skia.Rect(-RW, top, RW, bot), P_(col, .17))
    c.drawRect(skia.Rect(-RW - 5, top, -RW - 1, bot), P_(col, .55))
    c.drawRect(skia.Rect(RW + 1, top, RW + 5, bot), P_(col, .55))
    c.drawRRect(rr(-10, LAMPY - 10, 10, LAMPY + 10, 5), P_((.08, .08, .09)))
    c.drawCircle(0, LAMPY, 13, P_(col, .25))
    c.drawCircle(0, LAMPY, 7.5, P_(col))
    c.drawCircle(-2, LAMPY - 2.2, 2.2, P_((1, 1, 1), .55))

def draw_chicken(c, ph, peck, walking):
    """origin = ground under the feet; faces +x"""
    c.save(); c.scale(KS, KS)
    sw = math.sin(ph * math.pi) * (28 if walking else 6)
    for j, s in ((0, 1), (1, -1)):
        a = math.radians(sw * s)
        hx, hy = -2 + 4 * j, -13
        fx, fy = hx + 13 * math.sin(a), hy + 13 * math.cos(a)
        c.drawLine(hx, hy, fx, fy, S_(INK, .9, 4.2)); c.drawLine(hx, hy, fx, fy, S_(LEG, 1, 2.6))
        c.drawLine(fx - 2, fy, fx + 5, fy, S_(LEG, 1, 2.4))
    c.save(); c.translate(0, -13); c.rotate(26 * peck)
    # tail feathers
    tp = skia.Path(); tp.moveTo(-12, -14); tp.cubicTo(-24, -26, -26, -14, -22, -6); tp.cubicTo(-18, -2, -14, -4, -12, -6)
    tp.close(); c.drawPath(tp, S_(INK, .9, 2.4)); c.drawPath(tp, P_(WHITE_D))
    # body
    body = skia.Rect(-17, -22, 14, 2)
    c.drawOval(body, S_(INK, .95, 2.6)); c.drawOval(body, lin(0, -22, 0, 2, [WHITE, WHITE_D]))
    # wing (flaps a little when walking)
    c.save(); c.translate(-2, -10); c.rotate(-8 + (10 * math.sin(ph * math.pi * 2) if walking else 0))
    c.drawOval(skia.Rect(-10, -6, 8, 5), S_(INK, .5, 1.6)); c.drawOval(skia.Rect(-10, -6, 8, 5), P_((.92, .89, .83)))
    c.restore()
    # neck + head
    c.drawOval(skia.Rect(4, -30, 16, -12), P_(WHITE))
    c.save(); c.translate(11, -30)
    for bx, br in ((-4, 3.6), (0, 4.4), (4, 3.6)):
        c.drawCircle(bx, -7, br, S_(INK, .9, 1.6)); c.drawCircle(bx, -7, br, P_(COMB))
    c.drawCircle(0, 0, 8, S_(INK, .95, 2.4)); c.drawCircle(0, 0, 8, P_(WHITE))
    bp_ = skia.Path(); bp_.moveTo(6, -3); bp_.lineTo(14, 0); bp_.lineTo(6, 3); bp_.close()
    c.drawPath(bp_, S_(INK, .9, 1.8)); c.drawPath(bp_, P_(BEAK))
    c.drawOval(skia.Rect(4, 3, 9, 11), P_(COMB))
    c.drawCircle(2.5, -2, 1.9, P_(INK)); c.drawCircle(3.1, -2.6, .65, P_((1, 1, 1)))
    c.restore()
    c.restore()
    c.restore()

BASE = None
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
            c.translate(g["cx"], g["cy"])
            draw_lamp(c, is_green(g["greens"], t))
            x, face, ph, peck, lift, k = chick_state(g, t)
            c.drawOval(skia.Rect(x - 17, GY - 3, x + 17, GY + 3), P_(INK, .35))
            c.translate(x, GY - lift); c.scale(face, 1)
            draw_chicken(c, ph, peck, k != "I" or ph > 0)
            c.restore()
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
def pip(f0):
    n = int(.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f0 * t) * np.exp(-t * 45) * np.minimum(1, t * 900) * .5
def bok(f0):
    n = int(.16 * SR); t = np.arange(n) / SR
    fr = f0 * (1.25 - .35 * np.minimum(1, t / .08))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30)
    s += .5 * np.sin(2 * np.pi * np.cumsum(fr * 2.01) / SR) * np.exp(-t * 40)
    s += bp(_cr.standard_normal(n), 500, 2500) * np.exp(-t * 60) * .25
    return s * np.minimum(1, t * 600) * .6
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 330.0)
        for gs, ge in g["greens"]:
            evs.append((gs, ("p", round(f0 * 2, 2)), g["cx"], .22))
        for a, b, k in g["crosses"]:
            mul = 1.06 if k == "R" else 1.0
            evs.append((b - .02, ("b", round(f0 * mul, 2)), g["cx"], .5))
    allt = np.sort([wrap(e[0]) for e in evs])
    for (t0, key, x, gain) in evs:
        t0 = wrap(t0)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = pip(key[1]) if key[0] == "p" else bok(key[1])
        m.add(SND[key], t0, gain * .45 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft evening street air
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 700) ** 2) * (fr > 50)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .02
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "chickens; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
    print("odd crosses", [(round(a, 2), round(b, 2), k) for a, b, k in ODDG["crosses"]])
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_chickens.mp4"))
