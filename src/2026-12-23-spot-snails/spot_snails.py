"""SPOT IT v3 (18:00, 2026-12-23): WHICH SNAIL / SLIDES BACKWARDS?
66 identical garden snails (big orange shells), side view, 6 columns A-F x 11 rows, on a plain lime panel with
alternating light / dark row stripes (eleven crawl lanes). Every snail slides head first along its own short lane all the
time, turning round at each end (some turn earlier, some later), and 6-8 times per loop it zips forward, pulls into its
shell or rears up on tip-toe.
ONE (ODD) twice per loop reaches the end of its lane, does NOT turn round and zips all the way back TAIL FIRST
(eye stalks still pointing the other way) in ~0.6 s; then it turns round as normal.
Decoys: neighbours zip head first at those moments.
Rule type: WRONG WAY.  Accent: LIME.  Family: snails.
VEH=bee draws the other opening-frame idea, WHICH BEE / FLIES BACKWARDS? (still only).
Reproduce: python3 spot_snails.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/snails"
VEH = os.environ.get("VEH", "snail"); SN = VEH == "snail"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = (6, 11) if SN else (7, 9)
LET = LET if SN else "ABCDEFG"
X0, X1 = 150.0, 962.0
YTOP, YBOT = 528.0, 1504.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "9")))
EV0 = float(os.environ.get("EV0", "5.3"))
SEED = int(os.environ.get("SEED", "2318"))
NDEC = int(os.environ.get("NDEC", "6"))
KS = float(os.environ.get("KS", ".88"))
OD = float(os.environ.get("OD", ".6"))
AMP = float(os.environ.get("AMP", "20"))                    # half the length of each snail's lane
TW = .07                                                   # turn width, in half-cycles
MOVES = ["dash", "hide", "rear"]
rng = np.random.default_rng(SEED)
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, gy=YTOP + (r + 1) * RH - 9))
ODDG = [g for g in G if g["odd"]][0]
EV = [EV0, EV0 + 6.0]

def build(at=(), kind=None):
    while True:
        n = int(rng.choice([6, 7, 8])); per = LOOP / n; off = rng.uniform(0, per)
        ev = [dict(t=(off + k * per + rng.uniform(-.14, .14) * per) % LOOP, d=float(rng.uniform(.6, .84)),
                   k=str(rng.choice(MOVES, p=[0, .4, .6] if kind == "odd" else [.42, .22, .36])), sg=1) for k in range(n)]
        for a in at:
            ev = [e for e in ev if abs((e["t"] - a + 6) % 12 - 6) > .95]
            ev.append(dict(t=a, d=OD, k=kind if kind != "mix" else "dash", sg=1))
        ev.sort(key=lambda e: e["t"])
        if all(q["t"] - p["t"] - p["d"] > .18 for p, q in zip(ev, ev[1:] + [dict(ev[0], t=ev[0]["t"] + LOOP)])): return ev

ODDG["ev"] = build(EV, "odd")
cand = [g for g in G if not g["odd"] and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) <= 3]
rng.shuffle(cand)
DEC = []
for g in cand[:NDEC]:
    g["ev"] = build([x + float(rng.uniform(-.2, .2)) for x in EV], "mix"); DEC.append("%s%d" % g["lab"])
def ss_(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
for g in G:
    if "ev" not in g: g["ev"] = build()
    nd = sum(e["k"] in ("dash", "odd") for e in g["ev"])
    k = max(3, round((math.pi * LOOP * float(rng.uniform(.6, .95)) + math.pi * nd) / (2 * math.pi)))
    g["w"] = (2 * math.pi * k - math.pi * nd) / LOOP           # closed, so the loop is seamless
    g["ph"] = float(rng.uniform(0, 6.28)); g["amp"] = AMP * float(rng.uniform(.9, 1.1))
    g["q"] = int(rng.choice([5, 6, 7])); g["p2"] = float(rng.uniform(0, 6.28))
ODDG["amp"] = AMP * 1.1
ODDG["ph"] = math.pi * (5 - TW * 1.1) - ODDG["w"] * EV0        # its reverse starts just as it reaches an end of its lane

def contrib(e, t):                                              # 0 -> 1 progress of a dash, seamless over the loop point
    if t >= e["t"]: return ss_((t - e["t"]) / e["d"])
    if e["t"] + e["d"] > LOOP: return ss_((t + LOOP - e["t"]) / e["d"]) - 1
    return 0.0

def theta(g, t):                                               # lane phase: x = AMP cos(theta); a dash = a quick half-cycle
    p = g["ph"] + g["w"] * t
    for e in g["ev"]:
        if e["k"] in ("dash", "odd"): p += math.pi * contrib(e, t)
    return p

def turns(y):                                                  # smooth staircase: +1 at each end of the lane
    n = round(y); r = y - n
    return n - .5 + ss_((r + TW) / (2 * TW))

def facing(g, t):                                              # +1 = head to the right
    return -math.sin(math.pi * turns(theta(g, t) / math.pi))

def pose(g, t):
    th = theta(g, t)
    fc = facing(g, t); frozen = False
    for e in g["ev"]:                                          # the odd one: facing frozen, so it zips back tail first
        if e["k"] == "odd":
            d = (t - e["t"]) % LOOP
            fz = facing(g, e["t"])
            if d < e["d"]: fc = fz; frozen = True
            elif d < e["d"] + .3: fc = fz + (fc - fz) * ss_((d - e["d"]) / .3)
    w = 2 * math.pi * g["q"] * t / LOOP + g["p2"]
    yy = th / math.pi; rr_ = yy - round(yy); hop = 0.
    if abs(rr_) < TW and not frozen: hop = math.sin(math.pi * (rr_ + TW) / (2 * TW))   # turning round = a little hop
    s = dict(x=g["cx"] + g["amp"] * math.cos(th), y=g["gy"] - 14 * hop, fc=fc, st=1 + .05 * math.sin(2 * w), stalk=1 + .12 * math.sin(w),
             hide=0., rear=0., zip=0., wob=4 * math.sin(w), blink=(t - g["ph"]) % 3.3 < .12)
    for e in g["ev"]:
        d = (t - e["t"]) % LOOP
        if d < e["d"]:
            u = d / e["d"]; b = math.sin(math.pi * u); arc = min(1, 1.12 * (1 - abs(2 * u - 1) ** 2.2))
            if e["k"] == "hide": s["hide"] = arc; s["wob"] += 10 * math.sin(6 * math.pi * u) * b
            elif e["k"] == "rear": s["rear"] = arc; s["stalk"] += .45 * arc
            else: s["zip"] = b; s["stalk"] -= .15 * b
    return s

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos, skia.TileMode.kClamp))
def rad(cx, cy, r, cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc).toColor() for cc in cols], None, skia.TileMode.kClamp))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH SNAIL" if SN else "WHICH BEE"), os.environ.get("L2", "SLIDES BACKWARDS?" if SN else "FLIES BACKWARDS?")
FQ = float(os.environ.get("FQ", "112"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)
ACC = (.72, .93, .30) if SN else (.74, .62, 1.0)
INK = (.16, .08, .04)
SH, SH_L, SH_D = (1.0, .50, .12), (1.0, .74, .34), (.80, .28, .05)
BODY, BODY_L, BODY_D = (1.0, .90, .62), (1.0, .96, .80), (.90, .72, .42)
PANEL_A, PANEL_B = ((.80, .93, .55), (.72, .88, .46)) if SN else ((.80, .76, .98), (.80, .76, .98))
BOARD = skia.Rect(X0 - 6, YTOP - 10, X1 + 8, YBOT + 4)

def snail(c, s):                                       # origin = middle of the foot on the ground; head to +x
    c.scale(s["fc"] if abs(s["fc"]) > .62 else math.copysign(.62, s["fc"] if s["fc"] else 1), 1)
    hide, rear, st = s["hide"], s["rear"], s["st"]
    out = 1 - .5 * hide                                    # how far the body is out of the shell
    fx0, fx1 = -50 * (.4 + .6 * out), 54 * out + 4 * s["zip"]
    nh = (34 + 16 * rear) * out * st                        # neck height
    # foot
    foot = skia.Path(); foot.moveTo(fx0, 0); foot.lineTo(fx1 - 8, 0)
    foot.quadTo(fx1 + 4, 0, fx1 + 2, -10); foot.lineTo(fx1 - 6, -14 - nh + 12)
    foot.quadTo(fx1 - 10, -18 - nh, fx1 - 20, -16 - nh); foot.quadTo(fx1 - 30, -14 - nh, fx1 - 30, -6 - nh * .6)
    foot.lineTo(fx1 - 30, -14); foot.lineTo(fx0 + 8, -12); foot.quadTo(fx0 - 6, -10, fx0, 0); foot.close()
    if out > .08:
        c.drawPath(foot, S_(INK, 1, 6)); c.drawPath(foot, lin(0, -14 - nh, 0, 0, [BODY_L, BODY, BODY_D]))
        hx, hy = fx1 - 18, -10 - nh                         # top of the head
        # eye stalks
        L = (26 * s["stalk"]) * out
        for k, (dx, ang) in enumerate(((-6, -28 + s["wob"]), (4, -8 + s["wob"] * .7))):
            a = math.radians(ang - 90 + 90)                  # measured from straight up, tilting forward
            ex = hx + dx + L * math.sin(math.radians(ang + 20)); ey = hy - L * math.cos(math.radians(ang + 20))
            c.drawLine(hx + dx, hy + 4, ex, ey, S_(INK, 1, 9)); c.drawLine(hx + dx, hy + 4, ex, ey, S_(BODY_D, 1, 4.5))
            if s["blink"]: c.drawLine(ex - 6, ey, ex + 6, ey, S_(INK, 1, 3.5))
            else:
                c.drawCircle(ex, ey, 8, P_(INK)); c.drawCircle(ex, ey, 5.8, P_((1, 1, 1)))
                c.drawCircle(ex + 2.4, ey + .5, 3.2, P_(INK)); c.drawCircle(ex + 3.2, ey - .8, 1.1, P_((1, 1, 1)))
        # smile + cheek
        c.drawArc(skia.Rect(fx1 - 14, -6 - nh * .55 - 8, fx1 - 2, -6 - nh * .55 + 4), 20, 120, False, S_(INK, 1, 3))
        c.drawCircle(fx1 - 16, -nh * .55 - 2, 4, P_((1, .55, .45), .6))
    # shell
    sy = -40 + 10 * hide - 6 * rear; sx = -15 + 6 * hide
    c.save(); c.translate(sx, sy); c.rotate(-8 + 6 * hide + (s["wob"] * .4 if hide else 0))
    R = 32
    c.drawCircle(0, 0, R, S_(INK, 1, 6)); c.drawCircle(0, 0, R, rad(-10, -12, R * 1.4, [SH_L, SH, SH_D]))
    sp = skia.Path()
    for n_ in range(0, 181):
        a = n_ / 180 * 2.6 * 2 * math.pi
        rr_ = R * .86 * (1 - n_ / 200)
        x, y = rr_ * math.cos(-a + 2.2), rr_ * math.sin(-a + 2.2)
        (sp.moveTo if n_ == 0 else sp.lineTo)(x, y)
    c.drawPath(sp, S_(SH_D, 1, 5)); c.drawPath(sp, S_(INK, .55, 2))
    c.drawOval(skia.Rect(-20, -26, -4, -16), P_((1, 1, 1), .5))
    c.restore()

def bee(c, s):                                          # still only
    for sd in (-1, 1):
        c.drawOval(skia.Rect(-26 + sd * 2, -62, 10 + sd * 2, -20), S_(INK, 1, 5)); c.drawOval(skia.Rect(-26 + sd * 2, -62, 10 + sd * 2, -20), P_((1, 1, 1), .75))
    body = skia.Rect(-48, -26, 34, 30)
    c.drawOval(body, S_(INK, 1, 6))
    c.save(); c.clipRRect(skia.RRect.MakeOval(body), skia.ClipOp.kIntersect, True)
    c.drawRect(body, lin(0, -26, 0, 30, [(1, .9, .3), (1, .76, .1), (.9, .58, .05)]))
    for x in (-30, -12, 6): c.drawRect(skia.Rect(x, -30, x + 10, 34), P_(INK))
    c.restore()
    c.drawPath(skia.Path().moveTo(-48, 0).lineTo(-64, 4).lineTo(-47, 10).close(), P_(INK))
    c.drawCircle(42, -4, 22, S_(INK, 1, 6)); c.drawCircle(42, -4, 22, P_((1, .82, .2)))
    c.drawCircle(50, -10, 7, P_((1, 1, 1))); c.drawCircle(52, -9, 4, P_(INK))
    c.drawArc(skia.Rect(44, 0, 58, 10), 10, 130, False, S_(INK, 1, 3))
    for dx in (0, 10): c.drawLine(40 + dx, -24, 48 + dx * 1.6, -44, S_(INK, 1, 3.5)); c.drawCircle(48 + dx * 1.6, -44, 4, P_(INK))

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC): text(c, LET[i], X0 + (i + .5) * CWD, 500, F_AX, ACC, .95)
        for r in range(NR): text(c, str(r + 1), X0 - 18, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        c.drawRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), P_(PANEL_A))
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        for r in range(NR):
            if r % 2: c.drawRect(skia.Rect(BOARD.left(), YTOP + r * RH - 2, BOARD.right(), YTOP + (r + 1) * RH - 2), P_(PANEL_B))
        c.restore()
    return base.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layers()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        for ln, y0, col in ((L1, 262, CREAM), (L2, 360, ACC)):
            fq = FQ
            while sum(font(TF_BOLD, fq).measureText(ch) for ch in ln) + len(ln) > 884: fq -= 1
            text(c, ln, W / 2, y0, font(TF_BOLD, fq), col, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(BOARD, 22, 22), skia.ClipOp.kIntersect, True)
        if SN:
            for g in G:
                s = pose(g, t)
                c.save(); c.translate(s["x"], s["y"]); c.scale(KS, KS); snail(c, s); c.restore()
        else:
            r2 = np.random.default_rng(5)
            for g in G:
                c.save(); c.translate(X0 + (g["i"] + .5) * CWD + float(r2.uniform(-10, 10)), YTOP + (g["r"] + .5) * RH + 6)
                c.scale((1 if r2.random() < .5 else -1) * .92, .92); c.rotate(float(r2.uniform(-12, 12))); bee(c, None); c.restore()
        c.restore()
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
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
def slurp(f0):                                           # soft wet slide
    n = int(.24 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.minimum(1, t / .22)) ** 2
    return bp(_cr.standard_normal(n), f0 * 1.5, f0 * 4) * env * .35
def tick(f0):                                            # soft woody shell tock, pitched by row
    n = int(.12 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 42) + .25 * np.sin(2 * np.pi * f0 * 4.3 * t) * np.exp(-t * 70)
    return s * np.minimum(1, t * 900) * .45
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 294.0)
        for e in g["ev"]:
            f = f0 * (.92 if e["k"] == "odd" else 1)
            evs.append((e["t"] + .02, round(f, 2), g["cx"], .42)); evs.append((e["t"] + .05, -round(f * .5, 2), g["cx"], .45))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND: SND[key] = tick(key) if key > 0 else slurp(-key)
        m.add(SND[key], t0, gain * .5 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    tt = np.arange(n) / SR
    for ch, seed, ph in ((m.L, 1, 0), (m.R, 2, 1.3)):     # seamless garden breeze
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 1400) ** 2) * (fr > 80)
        bed = np.fft.irfft(X, n); bed /= np.abs(bed).max()
        sw = .55 + .45 * np.sin(2 * np.pi * 3 * tt / LOOP + ph) ** 2
        ch += bed * sw * .035
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "objects; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_snails.mp4"))
