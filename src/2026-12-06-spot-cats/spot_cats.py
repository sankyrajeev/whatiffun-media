"""SPOT IT v3 (18:00, 2026-12-06): WHICH CAT / LANDS ON ITS HEAD?
64 identical cartoon CATS (cream, sitting, seen from the front, cobalt eyes + collar) on 8 walnut WALL SHELVES,
8 per shelf: columns A-H, shelves 1-8 from the top.
Every cat hops and does a full flip all the time and lands on its feet with a little wobble (some double flips, some
teeter hard), +-22% speed jitter, random phase, ~8 flips per loop.  ONE cat (ODD, E7) LANDS ON ITS HEAD: twice per
loop its flip stops half-way and it lands upside down on its head, stays ~0.4 s, then hops back upright.  At those
moments 4 decoys land a double flip and 3 teeter hard, while ~25% of the cats are mid-air (upside down for an
instant, legally).  Rule type: LANDS WRONG.  Sound: a soft paw thock per landing (pentatonic by shelf, panned by x,
density-normalised); the odd one's head landing is 6% brighter with a tiny click.  12 s seamless loop.
(First drafted as water bottles; switched to cats because No. 74 used bottle flips on 11-25.)
Reproduce: python3 spot_cats.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cats"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
X0, X1 = 150.0, 975.0
YTOP, YBOT = 518.0, 1508.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "7")))
NDBL = int(os.environ.get("NDBL", "4"))
NTEE = int(os.environ.get("NTEE", "3"))
EV = [float(x) for x in os.environ.get("EV", "4.6,10.3").split(",")]
CAPREST = float(os.environ.get("CAPREST", "0.40"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1806")))

BH, BW = 86.0, 34.0          # bottle height / width
HB = BH / 2

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r,
                      cx=X0 + (i + .5) * CWD, shelf=YTOP + (r + 1) * RH - 6))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- motion ----------------
# event: dict(s, T, R, H, A, f, a0)  start, airtime, rotation deg (signed), hop px, wobble amp deg, wobble Hz, start angle
def toss(s, sp, R=None, A=None, f=None, a0=0.0, T=None, H=None, sgn=1):
    T = T if T is not None else .46 * sp * rng.uniform(.93, 1.07)
    if R is None: R = 720 if rng.random() < .10 else 360
    if A is None:
        A = rng.uniform(12, 18) if rng.random() < .10 else rng.uniform(3, 7)
    if f is None: f = 2.4 if A > 11 else rng.uniform(3.0, 3.8)
    H = H if H is not None else rng.uniform(24, 30)
    return dict(s=s % LOOP, T=T, R=sgn * R, H=H, A=A * rng.choice([-1, 1]), f=f, a0=a0)

def schedule(sp, sgn, anchors=(), odd=False):
    """anchors: list of (start_time, overrides) — those tosses must start exactly there"""
    cyc = .46 * sp + .62 * sp + rng.uniform(.10, .35)
    n = max(6, int(round(LOOP / cyc)))
    for _ in range(3000):
        ph = anchors[0][0] if anchors else rng.uniform(0, LOOP)
        starts = [ph + j * LOOP / n + (0 if j == 0 else rng.uniform(-.14, .14)) for j in range(n)]
        evs = [toss(s, sp, sgn=sgn) for s in starts]
        for (a, ov) in anchors[1:]:
            j = int(np.argmin([abs(((s - a + 6) % LOOP) - 6) for s in starts]))
            evs[j]["s"] = a % LOOP
        for k, (a, ov) in enumerate(anchors):
            j = [e for e in evs if abs(((e["s"] - a + 6) % LOOP) - 6) < 1e-6][0]
            j.update(ov)
        extra = []
        if odd:   # recovery hops after cap landings
            for e in evs:
                if abs(abs(e["R"]) - 180) < 1:
                    extra.append(dict(s=(e["s"] + e["T"] + CAPREST) % LOOP, T=.36, R=e["R"], H=20.0,
                                      A=rng.uniform(3, 5), f=3.4, a0=180.0))
        allev = sorted(evs + extra, key=lambda e: e["s"])
        ok = True
        for j, e in enumerate(allev):
            nxt = allev[(j + 1) % len(allev)]["s"] + (LOOP if j == len(allev) - 1 else 0)
            need = e["T"] + (CAPREST - .02 if abs(e["R"]) == 180 and e["a0"] == 0 else .40)
            if nxt - e["s"] < need: ok = False; break
        if ok: return allev
    raise RuntimeError("schedule")

sgn_odd = 1
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_d = cand[:NDBL * len(EV)]
dec_t = cand[NDBL * len(EV):NDBL * len(EV) + NTEE * len(EV)]
T_ODD = .44
for g in G:
    sp = rng.uniform(.78, 1.22); g["sp"] = sp
    sgn = int(rng.choice([-1, 1])); g["sgn"] = sgn
    if g["odd"]:
        ov = dict(R=180, T=T_ODD, H=27.0, A=4.0, f=4.0)
        g["ev"] = schedule(sp, sgn, [(e, dict(ov)) for e in EV], odd=True); g["dec"] = "odd"
    elif g in dec_d:
        e = EV[dec_d.index(g) % len(EV)]
        T = .52
        g["ev"] = schedule(sp, sgn, [(e + T_ODD + rng.uniform(-.08, .10) - T, dict(R=720, T=T, H=30.0))]); g["dec"] = "double"
    elif g in dec_t:
        e = EV[dec_t.index(g) % len(EV)]
        T = .46 * sp
        g["ev"] = schedule(sp, sgn, [(e + T_ODD - .12 + rng.uniform(-.05, .1) - T, dict(T=T, A=24.0, f=2.0))]); g["dec"] = "teeter"
    else:
        g["ev"] = schedule(sp, sgn); g["dec"] = ""
    g["lands"] = [((e["s"] + e["T"]) % LOOP, abs(e["R"]) == 180 and e["a0"] == 0) for e in g["ev"]]

def state(g, t):
    """returns (lift px of centre above resting, angle deg, tilt deg, cap_down at rest)"""
    evs = g["ev"]
    best = None
    for e in evs:
        u = (t - e["s"]) % LOOP
        if best is None or u < best[0]: best = (u, e)
    u, e = best
    end = e["a0"] + e["R"]
    if u < e["T"]:
        x = u / e["T"]
        lift = 4 * e["H"] * x * (1 - x)
        ang = e["a0"] + e["R"] * x
        return lift, ang, 0.0
    w = u - e["T"]
    tilt = e["A"] * math.exp(-w * (4.2 if abs(e["A"]) > 11 else 7.0)) * math.sin(2 * math.pi * e["f"] * w)
    # tiny squash on impact
    return -1.6 * math.exp(-w * 40) if w < .1 else 0.0, end, tilt

def upside(ang): return abs(((ang % 360) - 180)) < 1

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH CAT"), os.environ.get("L2", "LANDS ON ITS HEAD?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.90, .84, .72), (.58, .52, .42)
COB_HI, COB, COB_LO = (.52, .70, 1.0), (.22, .42, .92), (.09, .18, .48)
ACC = (.42, .62, 1.0)
WAT = (.55, .74, 1.0)
WAL_HI, WAL, WAL_LO = (.42, .28, .18), (.30, .19, .12), (.15, .09, .06)

# cat (local, origin at centre, y down, paws at +HB, ear tips at -HB): a sitting cat seen from the front
def _body():
    p = skia.Path(); p.moveTo(0, -12)
    p.cubicTo(17, -12, 25, 26, 23, 41); p.quadTo(22, 43, 18, 43); p.lineTo(-18, 43); p.quadTo(-22, 43, -23, 41)
    p.cubicTo(-25, 26, -17, -12, 0, -12); p.close(); return p
def _ears():
    p = skia.Path()
    for k in (-1, 1):
        p.moveTo(k * 17, -24); p.lineTo(k * 14, -43); p.lineTo(k * 3, -36); p.close()
    return p
BODY, EARS = _body(), _ears()
TAIL = skia.Path(); TAIL.moveTo(17, 39); TAIL.cubicTo(34, 40, 36, 22, 29, 8)

def draw_cat(c, ang):
    c.drawPath(TAIL, S_(CRM_LO, 1, 7.5)); c.drawPath(TAIL, S_(CRM, 1, 5.0))
    c.drawPath(BODY, lin(-24, 0, 24, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .38, .7, 1]))
    c.drawPath(BODY, S_(CRM_LO, .9, 1.2))
    # chest + front legs
    c.drawOval(skia.Rect(-9, -2, 9, 22), P_(CRM_HI, .55))
    for k in (-1, 1):
        c.drawLine(k * 7, 22, k * 7, 40, S_(CRM_LO, .9, 1.5))
        c.drawOval(skia.Rect(k * 7 - 6, 37, k * 7 + 6, 44), P_(CRM_HI, 1))
    # ears + head
    c.drawPath(EARS, P_(CRM, 1)); c.drawPath(EARS, S_(CRM_LO, .9, 1.2))
    for k in (-1, 1):
        q = skia.Path(); q.moveTo(k * 14.5, -27); q.lineTo(k * 13.2, -38.5); q.lineTo(k * 6, -33.5); q.close()
        c.drawPath(q, P_(COB, .55))
    c.drawOval(skia.Rect(-19, -40, 19, -9), lin(-19, 0, 19, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .38, .7, 1]))
    c.drawOval(skia.Rect(-19, -40, 19, -9), S_(CRM_LO, .9, 1.2))
    # eyes, nose, whiskers
    for k in (-1, 1):
        c.drawOval(skia.Rect(k * 7 - 4, -30, k * 7 + 4, -21), P_(COB, 1))
        c.drawOval(skia.Rect(k * 7 - 1.1, -29, k * 7 + 1.1, -22), P_((.05, .05, .08), 1))
        c.drawCircle(k * 7 + 1.4, -27.5, 1.0, P_((1, 1, 1), .9))
        for dy in (-1.5, 1.5):
            c.drawLine(k * 9, -17 + dy, k * 22, -18 + dy * 2.2, S_(CRM_HI, .55, .8))
    p = skia.Path(); p.moveTo(-2.6, -19.5); p.lineTo(2.6, -19.5); p.lineTo(0, -16.8); p.close()
    c.drawPath(p, P_((.85, .55, .55), 1))
    c.drawLine(0, -16.8, -2.5, -14.5, S_(CRM_LO, .9, 1.0)); c.drawLine(0, -16.8, 2.5, -14.5, S_(CRM_LO, .9, 1.0))
    # collar + tag
    c.drawLine(-12, -10, 12, -10, S_(COB, 1, 4.0))
    c.drawCircle(0, -6, 3.2, P_(COB_HI, 1))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, YTOP - 10, F_AX, ACC, .95)
        for r in range(NR):
            ys = YTOP + (r + 1) * RH - 6
            # soft back-wall glow behind each shelf
            c.drawRect(skia.Rect(X0 - 6, ys - 95, X1 + 6, ys), lin(0, ys - 95, 0, ys, [(.12, .09, .07), (.20, .14, .10)], alphas=[0, .45]))
            c.drawRRect(rr(X0 - 8, ys, X1 + 8, ys + 10, 2), lin(0, ys, 0, ys + 10, [WAL_HI, WAL, WAL_LO]))
            c.drawLine(X0 - 6, ys + .5, X1 + 6, ys + .5, S_((.62, .45, .30), .7, 1.0))
            c.drawRect(skia.Rect(X0 - 4, ys + 10, X1 + 4, ys + 18), lin(0, ys + 10, 0, ys + 18, [(0, 0, 0), (0, 0, 0)], alphas=[.45, 0]))
            text(c, str(r + 1), X0 - 16, ys - 34, F_AX, ACC, .95, align="right")
    return s.makeImageSnapshot()

def draw_one(c, g, t):
    lift, ang, tilt = state(g, t)
    cx, ys = g["cx"], g["shelf"]
    # shadow
    sh = max(.15, 1 - lift / 45)
    c.drawOval(skia.Rect(cx - 23 * sh, ys - 3, cx + 23 * sh, ys + 3), P_((0, 0, 0), .45 * sh))
    c.save()
    if abs(tilt) > 1e-3:
        bw = 13 if upside(ang) else 20
        px = cx + (bw if tilt > 0 else -bw)
        c.translate(px, ys); c.rotate(tilt); c.translate(-px, -ys)
    c.translate(cx, ys - HB - lift)
    c.rotate(ang)
    draw_cat(c, ang + tilt)
    c.restore()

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
        # airborne bottles drawn last so they pass in front of the shelf above
        order = sorted(G, key=lambda g: state(g, t)[0] > 0)
        for g in order:
            draw_one(c, g, t)
        yb = 1568
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1638, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def thock(f0, bright=False):
    f = f0 * (1.06 if bright else 1.0)
    n = int(.30 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + .30 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 30) \
        + bp(_cr.standard_normal(n), 500, 2500) * np.exp(-t * 70) * .30
    if bright:
        s += bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 160) * .18                       # tiny bump click
    return s * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(4 + (7 - g["r"]) // 2 + (g["i"] % 2), 130.81)
        for (t0, cap) in g["lands"]:
            evs.append((t0, f0, cap, g["cx"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, p, br, x) in evs:
        key = (round(p, 2), br)
        if key not in SND: SND[key] = thock(p, br)
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        m.add(SND[key], t0 % LOOP, .30 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "cats; odd", ODD, "EV", EV, "cap landings", [l for l in ODDG["lands"] if l[1]])
    print("decoys double:", [g["lab"] for g in dec_d], "teeter:", [g["lab"] for g in dec_t])
    for e in EV:
        tl = e + T_ODD + .15
        air = sum(1 for g in G if state(g, tl)[0] > 0)
        moving = sum(1 for g in G if state(g, tl)[0] > 0 or abs(state(g, tl)[2]) > 1.5)
        print(f"t={tl:.2f}: airborne {air}, moving {moving}/{len(G)}")
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "3"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .45 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_cats.mp4"))
