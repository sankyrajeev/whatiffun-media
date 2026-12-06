"""SPOT IT v3 (13:00, 2026-12-06): WHICH LIFT / SHUTS TWICE?
67 identical LIFT (elevator) doors - brass surround, two brushed cream steel panels that part from the centre, a warm
amber cab behind (some with a passenger), an amber arrow lamp above - set into a CITY SKYLINE: 8 towers A-H of
different heights (7, 9, 8, 10, 10, 9, 8, 6 floors) standing on one street; the letter is the tower (on its roof
sign), the number is the FLOOR counted from the street (1 = ground floor).
Every lift opens, holds, shuts ONCE per cycle (3-4 cycles per loop, +-25% speed jitter, random phase); about a quarter
of all shuts bounce a little (a legal 10-20 % rebound), and every lift's shut ends on a soft thunk.
ONE lift (ODD) SHUTS TWICE: twice per loop its doors shut, spring fully open again and shut a second time, all within
~0.55 s.  At those moments 4 decoys each are shutting with a small bounce and 3 are just starting to open.
Rule type: TWICE.  Sound: a soft lift 'ding' on each opening (pentatonic by floor, panned by x, density-normalised),
a soft slide hiss, a felt thunk on each shut; the odd one's second ding is 4% brighter.  12 s seamless loop.
Reproduce: python3 spot_lifts.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/lifts"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
HTS = [int(x) for x in os.environ.get("HTS", "7,9,8,10,10,9,8,6").split(",")]
NC = len(HTS)
CP = float(os.environ.get("CP", "103"))
RP = float(os.environ.get("RP", "97"))
XC = float(os.environ.get("XC", "566"))
GROUND = float(os.environ.get("GROUND", "1500"))
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "4"))
NGO = int(os.environ.get("NGO", "3"))
EV = [float(x) for x in os.environ.get("EV", "4.6,10.6").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1306")))

DW, DH = 66, 64            # door opening
FW = 84                    # frame outer width
RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES

def col_x(i): return XC + (i - (NC - 1) / 2) * CP
def floor_b(f): return GROUND - (f - 1) * RP      # bottom (floor line) of floor f

G = []
for i in range(NC):
    for f in range(1, HTS[i] + 1):
        G.append(dict(lab=(LET[i], f), odd=(LET[i], f) == ODD, i=i, f=f, x=col_x(i), fb=floor_b(f),
                      pax=rng.random() < .45, paxx=rng.uniform(-12, 12)))
ODDG = [g for g in G if g["odd"]][0]

def ease_out(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 2.2
def ss_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def make_cycles(g, ce0, sp, n=None):
    """cycles: (start, Do, H, Dc) with the first cycle's shut ending at ce0 (mod LOOP)."""
    n = n or (4 if rng.random() < .7 else 3)
    for _ in range(500):
        cyc = []
        for j in range(n):
            Do = .42 * sp * rng.uniform(.9, 1.1); Dc = .52 * sp * rng.uniform(.9, 1.1)
            H = rng.uniform(.45, 1.0) * sp
            ce = ce0 + j * LOOP / n + (0 if j == 0 else rng.uniform(-.3, .3))
            cyc.append([ce - Dc - H - Do, Do, H, Dc, ce])
        ok = True
        for j in range(n):
            nxt = cyc[(j + 1) % n][0] + (LOOP if j == n - 1 else 0)
            if nxt - cyc[j][4] < .35: ok = False
        if ok: return cyc
    raise RuntimeError("cycles")

cand = [g for g in G if not g["odd"] and abs(g["f"] - ODDG["f"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_b = cand[:NDEC * len(EV)]
dec_go = cand[NDEC * len(EV):NDEC * len(EV) + NGO * len(EV)]
for g in G:
    sp = rng.uniform(.75, 1.25); g["sp"] = sp
    g["bnc"] = {}
    if g["odd"]:
        g["cyc"] = make_cycles(g, EV[0], sp, n=4)
        # force the third cycle's shut onto EV[1]
        c = g["cyc"][2]; d = EV[1] - c[4]; c[0] += d; c[4] += d
        g["dec"] = "odd"
    elif g in dec_b:
        e = EV[dec_b.index(g) % len(EV)] + rng.uniform(-.08, .08)
        g["cyc"] = make_cycles(g, e, sp); g["dec"] = "bounce"; g["bnc"][0] = rng.uniform(.14, .2)
    elif g in dec_go:
        e = EV[dec_go.index(g) % len(EV)] + rng.uniform(0, .12)
        Do, H, Dc = .42 * sp, rng.uniform(.45, 1.0) * sp, .52 * sp
        g["cyc"] = make_cycles(g, e + Do + H + Dc, sp); g["dec"] = "go"
    else:
        g["cyc"] = make_cycles(g, rng.uniform(0, LOOP), sp); g["dec"] = ""
    for j in range(len(g["cyc"])):
        if j not in g["bnc"] and not g["odd"] and rng.random() < .25: g["bnc"][j] = rng.uniform(.08, .18)

REOPEN = (.17, .09, .29)      # odd: open fast, hold, shut again  (= 0.55 s)
for g in G:
    o = np.zeros(NS)
    g["opens"], g["shuts"], g["reopen"] = [], [], []
    for j, (s, Do, H, Dc, ce) in enumerate(g["cyc"]):
        u = (TT - s) % LOOP
        v = np.where(u < Do, ease_out(u / Do), 0)
        v = np.where((u >= Do) & (u < Do + H), 1, v)
        v = np.where((u >= Do + H) & (u < Do + H + Dc), 1 - ss_((u - Do - H) / Dc), v)
        w = (TT - ce) % LOOP
        if j in g["bnc"]:
            A = g["bnc"][j]
            v = np.where(w < .3, A * np.sin(np.pi * w / .3), v)
        if g["odd"] and any(abs(((ce - e + 6) % LOOP) - 6) < 1e-6 for e in EV):
            a, h, c = REOPEN
            r = np.where(w < a, ease_out(w / a), 0)
            r = np.where((w >= a) & (w < a + h), 1, r)
            r = np.where((w >= a + h) & (w < a + h + c), 1 - ss_((w - a - h) / c), r)
            v = np.maximum(v, r)
            g["reopen"].append(ce % LOOP)
        o = np.maximum(o, v)
        g["opens"].append(s % LOOP); g["shuts"].append(ce % LOOP)
    g["o"] = o

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])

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
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH LIFT"), os.environ.get("L2", "SHUTS TWICE?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30); F_SIGN = font(TF_BOLD, 26)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.90, .84, .72), (.60, .53, .42)
AMB_HI, AMB, AMB_LO = (1.0, .78, .42), (.90, .55, .20), (.50, .27, .09)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.48, .36, .18)
WAL, WAL_HI, WAL_LO = (.36, .22, .12), (.52, .34, .19), (.18, .11, .06)
STONE_HI, STONE_LO = (.17, .13, .10), (.095, .072, .055)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        # street
        c.drawRect(skia.Rect(118, GROUND, 990, GROUND + 14), lin(0, GROUND, 0, GROUND + 14, [WAL_HI, WAL_LO]))
        c.drawLine(118, GROUND + .5, 990, GROUND + .5, S_(BRASS, .7, 1.5))
        for f in range(1, max(HTS) + 1):
            fb = floor_b(f)
            text(c, str(f), col_x(0) - CP / 2 - 8, fb - 34, F_AX, AMBER, .9, align="right")
        for i, h in enumerate(HTS):
            cx = col_x(i)
            x0, x1 = cx - CP / 2 + 3, cx + CP / 2 - 3
            top = GROUND - h * RP - 4
            c.drawRect(skia.Rect(x0, top, x1, GROUND), lin(0, top, 0, GROUND, [STONE_HI, STONE_LO]))
            c.drawRect(skia.Rect(x0, top, x1, GROUND), S_((.30, .22, .15), .6, 1.2))
            # roof parapet + letter sign
            c.drawRRect(rr(x0 - 3, top - 7, x1 + 3, top + 1, 2), lin(0, top - 7, 0, top + 1, [BRASS_HI, BRASS_LO]))
            sy = top - 36
            c.drawLine(cx - 14, sy + 28, cx - 14, top - 7, S_(BRASS_LO, 1, 3))
            c.drawLine(cx + 14, sy + 28, cx + 14, top - 7, S_(BRASS_LO, 1, 3))
            c.drawRRect(rr(cx - 22, sy, cx + 22, sy + 30, 6), lin(0, sy, 0, sy + 30, [(.16, .11, .08), (.09, .065, .05)]))
            c.drawRRect(rr(cx - 22, sy, cx + 22, sy + 30, 6), S_(AMBER, .8, 1.6))
            text(c, LET[i], cx, sy + 25, F_SIGN, AMB_HI, 1.0)
            for f in range(1, h + 1):
                fb = floor_b(f)
                # floor slab line
                if f > 1:
                    c.drawRect(skia.Rect(x0, fb - 2, x1, fb + 1), P_((.28, .20, .13), .9))
                # lobby floor strip
                c.drawRect(skia.Rect(x0 + 2, fb - 8, x1 - 2, fb - 2), lin(0, fb - 8, 0, fb - 2, [(.24, .17, .11), (.14, .10, .07)]))
                # call button panel
                bx = cx + FW / 2 + 4
                c.drawRRect(rr(bx - 3, fb - 52, bx + 3, fb - 38, 2), P_(BRASS_LO, .9))
                c.drawCircle(bx, fb - 45, 1.8, P_(AMB_HI, .8))
    return s.makeImageSnapshot()

def draw_lift(c, g, t):
    cx, fb = g["x"], g["fb"]
    o = max(0.0, min(1.0, samp(g["o"], t)))
    ox0, ox1 = cx - DW / 2, cx + DW / 2
    oy0, oy1 = fb - 8 - DH, fb - 8
    # frame
    c.drawRRect(rr(cx - FW / 2, oy0 - 16, cx + FW / 2, oy1 + 1, 3),
                lin(cx - FW / 2, 0, cx + FW / 2, 0, [BRASS_LO, BRASS_HI, BRASS, BRASS_HI, BRASS_LO], [0, .2, .5, .8, 1]))
    c.drawRect(skia.Rect(ox0 - 1.5, oy0 - 1.5, ox1 + 1.5, oy1), P_((.08, .06, .045)))
    # arrow lamp
    ly = oy0 - 8
    lit = min(1, o * 3)
    c.drawRRect(rr(cx - 12, ly - 6, cx + 12, ly + 6, 3), P_((.10, .07, .05)))
    tri = skia.Path(); tri.moveTo(cx, ly - 4); tri.lineTo(cx + 6, ly + 3.5); tri.lineTo(cx - 6, ly + 3.5); tri.close()
    c.drawPath(tri, P_(mixc((.35, .22, .10), AMB_HI, lit), .5 + .5 * lit))
    if lit > .05: c.drawCircle(cx, ly, 14, rad(cx, ly, 14, [AMB_HI, AMB], [.35 * lit, 0]))
    c.save(); c.clipRect(skia.Rect(ox0, oy0, ox1, oy1), skia.ClipOp.kIntersect, True)
    if o > .005:
        c.drawRect(skia.Rect(ox0, oy0, ox1, oy1), lin(0, oy0, 0, oy1, [AMB_HI, AMB, (.42, .24, .10)], [0, .45, 1]))
        for k in (-1, 0, 1):
            c.drawLine(cx + k * 16, oy0 + 4, cx + k * 16, oy1 - 10, S_(AMB_LO, .35, 1))
        c.drawLine(ox0 + 3, oy0 + 36, ox1 - 3, oy0 + 36, S_(BRASS_HI, .8, 2.2))
        c.drawRect(skia.Rect(ox0, oy1 - 7, ox1, oy1), P_((.30, .18, .09)))
        if g["pax"]:
            px = cx + g["paxx"]
            c.drawRRect(rr(px - 10, oy0 + 24, px + 10, oy1 - 4, 8), P_((.17, .10, .06), .92))
            c.drawCircle(px, oy0 + 15, 7.5, P_((.17, .10, .06), .92))
    hw = DW / 2
    sh = hw * o
    for side in (-1, 1):
        if side < 0: a, b = ox0 - sh, ox0 - sh + hw
        else: a, b = ox1 + sh - hw, ox1 + sh
        c.drawRect(skia.Rect(a, oy0, b, oy1), lin(a, 0, b, 0, [CRM_LO, CRM, CRM_HI, CRM, CRM_LO], [0, .25, .55, .8, 1]))
        for k in (.33, .66):
            xx = a + (b - a) * k
            c.drawLine(xx, oy0 + 2, xx, oy1 - 2, S_(CRM_LO, .35, 1))
        e = b if side < 0 else a
        c.drawLine(e, oy0, e, oy1, S_((.35, .30, .24), .9, 1.4))
        c.drawRect(skia.Rect(a, oy0, b, oy0 + 3), P_(CRM_HI, .5))
    c.restore()
    if o > .02:
        g_ = skia.Path(); g_.moveTo(ox0, oy1); g_.lineTo(ox1, oy1); g_.lineTo(ox1 + 8, fb - 2); g_.lineTo(ox0 - 8, fb - 2); g_.close()
        c.drawPath(g_, P_(AMB_HI, .30 * o))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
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
        for g in G:
            draw_lift(c, g, t)
        yb = 1574
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 28, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 26, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1638, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def ding(f0, bright=False):
    f = f0 * (1.04 if bright else 1.0)
    n = int(.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .25 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 11) \
        + .1 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 20)
    return s * np.minimum(1, t * 2500)
def hiss(d):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 700, 3000) * np.sin(np.pi * t / d) ** 2 * .25
def thunk():
    n = int(.22 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40) + bp(_cr.standard_normal(n), 250, 1200) * np.exp(-t * 80) * .5) * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(5 + (g["f"] - 1) // 2 + (g["i"] % 2), 261.63)
        for s0 in g["opens"]: evs.append((s0, "ding", f0, False, g["x"])); evs.append((s0, "hiss", .4, False, g["x"]))
        for s0 in g["shuts"]: evs.append((s0, "thunk", 0, False, g["x"]))
        for s0 in g["reopen"]:
            evs.append((s0, "ding", f0, True, g["x"])); evs.append((s0 + REOPEN[0] + REOPEN[1] + REOPEN[2], "thunk", 0, False, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "ding"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"ding": lambda: ding(p, br), "hiss": lambda: hiss(p), "thunk": thunk}[kind]()
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        gain = {"ding": .22, "hiss": .03, "thunk": .10}[kind] / (math.sqrt(max(1, dens)) if kind == "ding" else 1.6)
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "lifts; odd", ODD, "EV", EV, "reopen at", ODDG["reopen"])
    print("decoys bounce:", [g["lab"] for g in dec_b], "go:", [g["lab"] for g in dec_go])
    for e in EV:
        k = int((e + .2) * RES)
        moving = sum(1 for g in G if abs(g["o"][(k + 3) % NS] - g["o"][(k - 3) % NS]) > .01)
        opened = sum(1 for g in G if g["o"][k] > .5)
        print(f"t={e}+0.2: moving {moving}/{len(G)}, open {opened}")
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
                a = frame(f + (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_lifts.mp4"))
