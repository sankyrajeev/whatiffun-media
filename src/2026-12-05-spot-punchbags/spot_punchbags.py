"""SPOT IT v3 (13:00, 2026-12-05): WHICH GLOVE / PUNCHES TWICE?
70 identical gym rigs on a GYM CEILING: 7 columns A-G x 10 rows, every row hanging from its own steel I-beam.
Each rig = an amber leather heavy bag on a chain + a red boxing glove on a spring-loaded brass punching arm.
Every glove punches ONCE (shoots out, smacks the bag, pulls back) three times a loop at random moments; the bag
swings away and back like a real damped pendulum (periods 0.95-1.25 s, +-25% speed jitter, random phase).  When a
hard-hit bag swings back it can knock its own glove back on its spring (legal: the glove moves BACKWARDS).
ONE glove (ODD) PUNCHES TWICE: twice per loop it throws a one-two (a quick jab, then 0.26 s later a full punch), the
whole one-two lasting ~0.55 s.  At those moments 4 nearby gloves throw single punches (2 with the jab, 2 with the
cross) and 2 hard-hit bags nearby swing back into their gloves (knock-backs).  Rule type: TWICE.
Sound: a leather thud per punch (pentatonic by row, panned by x, density-normalised), a soft chain clink at each
bag's far swing, a little tap on knock-backs; the odd one's two thuds are 4% brighter.  12 s seamless loop.
Reproduce: python3 spot_punchbags.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/pb"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
CP = float(os.environ.get("CP", "136"))
RP = float(os.environ.get("RP", "100"))
SC = float(os.environ.get("SC", "1.17"))
Y0 = float(os.environ.get("Y0", "562"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
EV = [float(x) for x in os.environ.get("EV", "5.3,10.8").split(",")]
GAP2 = float(os.environ.get("GAP2", "0.32"))   # jab -> cross
NSIM = int(os.environ.get("NSIM", "2"))        # simultaneous single punches per beat
NKNOCK = int(os.environ.get("NKNOCK", "2"))    # knock-backs per event
rng = np.random.default_rng(int(os.environ.get("SEED", "1305")))

def col_x(i): return 572 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

# rig geometry (local, unscaled)
PVX, PVY = 16, -40        # pivot relative to cell centre
BW, BT, BB = 19, 13, 76   # bag half-width, top, bottom (below pivot)
GH = 50                   # glove height below pivot
GAP = 7                   # rest gap glove front -> bag
EXT = 24                  # punch reach
KD = 0.8                  # damping
OUTT, BACKT, WIND = .11, .34, .16

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]

def cdist(a, b): return abs((a - b + LOOP / 2) % LOOP - LOOP / 2)

def sched(pins, n=4, mins=2.0):
    """pins: list of (t, A, kind).  Fill to n punches with random times, circular spacing >= mins."""
    P = list(pins)
    tries = 0
    while len(P) < n and tries < 2000:
        t = rng.uniform(0, LOOP); tries += 1
        if all(cdist(t, p[0]) >= mins for p in P):
            P.append((t, rng.uniform(.36, .52), "n"))
    return P

near = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(near)
k = 0
roles = {}
for e in EV:
    for j in range(NSIM):
        roles[id(near[k])] = ("sim", e + rng.uniform(-.05, .05)); k += 1
    for j in range(NSIM):
        roles[id(near[k])] = ("sim", e + GAP2 + rng.uniform(-.05, .05)); k += 1
    for j in range(NKNOCK):
        roles[id(near[k])] = ("knock", e + rng.uniform(-.08, .08)); k += 1

for g in G:
    sp = rng.uniform(.8, 1.2)
    g["T"] = rng.uniform(.95, 1.25) * sp
    g["w"] = 2 * math.pi / g["T"]
    g["dec"] = None
    if g["odd"]:
        pins = []
        for e in EV:
            pins += [(e, .12, "jab"), (e + GAP2, .44, "cross")]
        # one ordinary single punch well away from both events
        P = pins + [(2.3, .46, "n"), (8.2, .44, "n")]
        g["P"] = P
        continue
    ro = roles.get(id(g))
    if ro and ro[0] == "sim":
        g["P"] = sched([(ro[1], rng.uniform(.38, .52), "n")]); g["dec"] = "sim"
    elif ro and ro[0] == "knock":
        # hard punch timed so its first swing back (~0.75 T later) knocks the glove at the event
        tp = ro[1] - .76 * g["T"]
        g["P"] = sched([(tp, .66, "n")], mins=2.2); g["dec"] = "knock"
    else:
        g["P"] = sched([])
    # keep ordinary gloves from punching at the exact event moments near the odd one (no accidental "doubles")

def ramp(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
for g in G:
    phi = np.zeros(NS); ext = np.zeros(NS)
    for (tp, A, kind) in g["P"]:
        for n in (-1, 0, 1):
            u = TT - tp - n * LOOP
            m = u > 0
            phi[m] += A * np.exp(-KD * u[m]) * np.sin(g["w"] * u[m])
            wd = (u > -OUTT - WIND) & (u <= -OUTT)
            ext[wd] = np.minimum(ext[wd], -6 * np.sin(np.pi * (u[wd] + OUTT + WIND) / WIND) ** 1)
            o = (u > -OUTT) & (u <= 0)
            ext[o] = np.maximum(ext[o], EXT * ramp((u[o] + OUTT) / OUTT))
            b = (u > 0) & (u < BACKT)
            ext[b] = np.maximum(ext[b], EXT * (1 - ramp(u[b] / BACKT)))
    g["phi"], g["ext"] = phi, ext
    # bag left edge at glove height (relative to pivot) -> glove front clamp (knock-back)
    edge = GH * np.sin(phi) - BW * np.cos(phi)
    front_rest = -BW - GAP
    front = np.minimum(front_rest + ext, edge)
    g["front"] = front
    g["push"] = np.maximum(0, np.minimum(front_rest, front_rest + ext) - edge)       # >0 when the bag shoves the glove back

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
L1, L2 = os.environ.get("L1", "WHICH GLOVE"), os.environ.get("L2", "PUNCHES TWICE?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.88, .52, .19), (.48, .25, .08)
RED_HI, RED, RED_LO = (.98, .36, .28), (.78, .14, .10), (.40, .05, .04)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
STEEL, STEEL_HI, STEEL_LO = (.30, .27, .24), (.46, .42, .37), (.14, .12, .11)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        for r in range(NR):
            yy = row_y(r)
            text(c, str(r + 1), x0 - 8, yy + 11, F_AX, AMBER, .9, align="right")
            # soft gym-floor glow under each row
            c.drawRRect(rr(x0 + 2, yy - RP / 2 + 4, x1 - 2, yy + RP / 2 - 4, 12),
                        lin(0, yy - RP / 2, 0, yy + RP / 2, [(.10, .075, .055), (.065, .05, .04)]))
            # steel I-beam
            by = yy + PVY * SC - 9
            c.drawRect(skia.Rect(x0 + 2, by, x1 - 2, by + 9), lin(0, by, 0, by + 9, [STEEL_HI, STEEL, STEEL_LO]))
            c.drawLine(x0 + 2, by + .5, x1 - 2, by + .5, S_(BRASS, .35, 1))
    return s.makeImageSnapshot()

def draw_rig(c, g, t):
    cx, cy = g["x"], g["y"]
    phi = samp(g["phi"], t)
    front = samp(g["front"], t)
    c.save(); c.translate(cx, cy); c.scale(SC, SC)
    px, py = PVX, PVY
    # floor shadow of the bag (moves with it)
    sx_ = (BB - 8) * math.sin(phi)
    c.drawOval(skia.Rect(px + sx_ - 24, RP / 2 / SC - 10, px + sx_ + 24, RP / 2 / SC - 5), P_((0, 0, 0), .4))
    # ---- glove + arm (behind the bag) ----
    gy = py + GH
    gfx = px + front                    # glove front x
    gcx = gfx - 16
    bx = -62
    c.drawRRect(rr(bx - 3, gy - 12, bx + 4, gy + 12, 2), lin(bx - 3, 0, bx + 4, 0, [BRASS_LO, BRASS, BRASS_LO]))
    cuff = gcx - 26
    c.drawLine(bx + 3, gy, cuff, gy, S_(BRASS_LO, 1, 5))
    n = 5; L = cuff - (bx + 4)
    pts = [(bx + 4 + L * k / n, gy + (5 if k % 2 else -5) * (0 < k < n)) for k in range(n + 1)]
    for (a, b) in zip(pts[:-1], pts[1:]):
        c.drawLine(a[0], a[1], b[0], b[1], S_(BRASS_HI, .9, 1.8))
    # cuff with laces
    c.drawRRect(rr(gcx - 28, gy - 12, gcx - 10, gy + 12, 4), lin(0, gy - 12, 0, gy + 12, [CRM_HI, CRM, CRM_LO]))
    for yy in (-6, 0, 6):
        c.drawLine(gcx - 24, gy + yy - 2, gcx - 17, gy + yy + 2, S_(RED_LO, .7, 1.3))
    # mitt: elongated rounded fist facing right + thumb lying on top
    mitt = skia.Path(); mitt.addRRect(rr(gcx - 16, gy - 14, gcx + 16, gy + 14, 13))
    c.drawPath(mitt, rad(gcx + 4, gy - 7, 26, [RED_HI, RED, RED_LO], [1, 1, 1], [0, .5, 1]))
    th = skia.Path(); th.addRRect(rr(gcx - 13, gy - 19, gcx + 9, gy - 7, 6))
    c.drawPath(th, lin(0, gy - 19, 0, gy - 7, [RED_HI, RED, RED_LO]))
    c.drawPath(th, S_(RED_LO, .7, 1))
    c.drawLine(gcx + 9, gy - 2, gcx + 9, gy + 9, S_(RED_LO, .55, 1.3))          # knuckle crease
    c.drawOval(skia.Rect(gcx + 2, gy - 12, gcx + 12, gy - 8), P_((1, .9, .85), .4))
    c.drawPath(mitt, S_(RED_LO, .6, 1))
    # ---- chain + bag (rotated about the pivot); phi > 0 swings the bottom to the right ----
    c.translate(px, py); c.rotate(-math.degrees(phi))
    c.drawCircle(0, 0, 3.2, P_(BRASS_HI))
    for sx in (-14, 0, 14):
        c.drawLine(0, 1, sx, BT, S_(BRASS_LO, 1, 2.6)); c.drawLine(0, 1, sx, BT, S_(BRASS, .9, 1.3))
    body = rr(-BW, BT, BW, BB, 12)
    c.drawRRect(body, lin(-BW, 0, BW, 0, [AMB_LO, AMB, AMB_HI, AMB, AMB_LO], [0, .25, .42, .7, 1]))
    c.drawRRect(rr(-BW, BT, BW, BT + 8, 5), lin(-BW, 0, BW, 0, [(.22, .11, .04), (.42, .24, .10), (.22, .11, .04)]))
    c.drawRRect(rr(-BW, BB - 7, BW, BB, 5), lin(-BW, 0, BW, 0, [(.22, .11, .04), (.42, .24, .10), (.22, .11, .04)]))
    for sxx in (-BW * .55, BW * .55):
        c.drawLine(sxx, BT + 9, sxx, BB - 8, S_(AMB_LO, .45, 1))
    c.drawRRect(rr(-10, BT + 22, 10, BT + 40, 3), lin(0, BT + 22, 0, BT + 40, [CRM_HI, CRM]))
    c.drawLine(-6, BT + 28, 6, BT + 28, S_(RED, .8, 2)); c.drawLine(-6, BT + 34, 4, BT + 34, S_(AMB_LO, .6, 1.4))
    c.drawRRect(body, S_(AMB_LO, .7, 1.2))
    c.drawLine(-BW + 6, BT + 10, -BW + 6, BB - 9, S_((1, .9, .7), .22, 3))
    c.restore()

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
        for i in range(NC):
            text(c, LET[i], col_x(i), Y0 - RP / 2 - 12, F_AX, AMBER, .9)
        for g in G:
            draw_rig(c, g, t)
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
def punch(f0, bright=False):
    n = int(.28 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 30) + .4 * np.sin(2 * np.pi * f * 2.02 * t) * np.exp(-t * 45)
    s += bp(_cr.standard_normal(n), 500 * (1.04 if bright else 1), 2600) * np.exp(-t * 110) * .9
    return s * np.minimum(1, t * 3000)
def clink(f0):
    n = int(.10 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * f0 * 2.7 * t) * np.exp(-t * 90)
    return s * np.minimum(1, t * 4000)
def tap():
    n = int(.12 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 300, 1500) * np.exp(-t * 70) * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note((NR - 1 - g["r"]) // 2 + (g["i"] % 3), 110.0)
        for (tp, A, kind) in g["P"]:
            evs.append((tp % LOOP, "punch", f0, g["odd"] and kind in ("jab", "cross"), g["x"], A))
        # chain clink at the far-right swing peaks (where velocity changes sign from + to -) with enough amplitude
        ph = g["phi"]; v = np.diff(ph, append=ph[:1])
        for kk in np.nonzero((v[:-1] > 0) & (v[1:] <= 0) & (ph[:-1] > .12))[0]:
            evs.append(((kk + 1) / RES, "clink", note(8 + (g["i"] + g["r"]) % 5, 261.63), False, g["x"], ph[kk]))
        pu = g["push"]
        for kk in np.nonzero((pu[:-1] <= .3) & (pu[1:] > .3))[0]:
            evs.append(((kk + 1) / RES, "tap", 0, False, g["x"], 1))
    allp = np.sort([e[0] for e in evs if e[1] == "punch"])
    allc = np.sort([e[0] for e in evs if e[1] == "clink"])
    for (t0, kind, p, br, x, A) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"punch": lambda: punch(p, br), "clink": lambda: clink(p), "tap": tap}[kind]()
        arr = allp if kind == "punch" else allc
        dens = np.searchsorted(arr, t0 + .07) - np.searchsorted(arr, t0 - .07)
        gain = {"punch": .26 * (.6 + A), "clink": .035, "tap": .08}[kind] / math.sqrt(max(1, dens if kind != "tap" else 1))
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 900) * .004   # faint gym room tone
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "rigs; odd", ODD, "EV", EV)
    print("decoys:", [(g["lab"], g["dec"]) for g in G if g["dec"]])
    for e in EV:
        for d in (0, GAP2):
            k = int((e + d) * RES)
            pun = [g["lab"] for g in G if g["ext"][k] > 8]
            kn = [g["lab"] for g in G if g["push"][(k - 30):(k + 30)].max() > 2] if k > 30 else []
            print(f"t={e + d:.2f}: gloves out {len(pun)} {pun}; knock-backs near {kn}")
    print("max phi deg", round(max(abs(g['phi']).max() for g in G) * 57.3, 1),
          "max push px", round(max(g['push'].max() for g in G), 1))
    # any non-odd glove with two punches < 1.5 s apart?
    bad = [g["lab"] for g in G if not g["odd"] and any(0 < cdist(a[0], b[0]) < 1.5 for a in g["P"] for b in g["P"] if a is not b)]
    print("non-odd close doubles:", bad)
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_punchbags.mp4"))
