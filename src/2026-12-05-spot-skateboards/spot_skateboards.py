"""SPOT IT v3 (15:00, 2026-12-05): WHICH SKATEBOARD / NEVER STOPS?
60 identical little half-pipes on STEPPED SKATEPARK TERRACES: 6 columns A-F x 10 rows, every row on its own concrete
step.  In every pipe a skateboard (amber maple deck, dark grip, brass trucks, red wheels) is kicked off from the
bottom with a tail-snap, rolls up and down the walls (a real damped pendulum on the arc: periods 0.95-1.3 s,
+-25% speed jitter, random phase), loses height each pass, settles at the bottom and REST for 0.5-1.4 s before the
next kick: 3-4 runs per loop.  ONE board (ODD) NEVER STOPS: twice per loop it dies down like a board about to settle
- and then, with no kick, it pumps itself back up to the lip within half a second.  At those moments 5 boards nearby
settle and stop and 5 are kicked off (with a cream swoosh).  Rule type: NEVER STOPS.
Sound: a wooden tail-snap at every kick (pentatonic by row, panned by x), a soft settle tock when a board comes to
rest (the odd one's near-rest tock 4% brighter), a urethane roll bed that follows how many boards are rolling.
12 s seamless loop.  Reproduce: python3 spot_skateboards.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/sk8"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDE"
NC, NR = 5, 12
CP = float(os.environ.get("CP", "164"))
RP = float(os.environ.get("RP", "78"))
XC = float(os.environ.get("XC", "566"))
Y0 = float(os.environ.get("Y0", "570"))
SC = float(os.environ.get("SC", "1.75"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "9")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.2,10.9").split(",")]
AMIN = float(os.environ.get("AMIN", "0.07"))     # how still the odd board gets at its near-stop (rad)
RG = float(os.environ.get("RG", "0.45"))         # how fast it pumps back up (s)
rng = np.random.default_rng(int(os.environ.get("SEED", "1505")))

R = 80.0          # pipe radius (px)
LIPA = math.radians(68)

def col_x(i): return XC + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
A_END = .05

G = []
for r in range(NR):
    for i in range(NC):
        cx, cy = col_x(i), row_y(r)
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=cx, cy=cy, oy=cy + 26 - R))  # oy = pipe centre
ODDG = [g for g in G if g["odd"]][0]

def make_cycles(g, T, pin=None):
    """runs (start, D, A0) + rests; D a multiple of T/2.  pin=('stop', e) -> a run ends at e; ('kick', e) -> a run starts at e"""
    sp = g["sp"]
    for _ in range(400):
        n = 3 if rng.uniform() < .6 else 4
        D = [max(2, round(rng.uniform(1.8, 3.5) * sp / (T / 2))) * T / 2 for _ in range(n)]
        Rs = rng.uniform(.6, 1.3, n)
        free = LOOP - sum(D)
        if free <= 0: continue
        Rs = Rs * free / Rs.sum()
        if Rs.min() >= .45 and Rs.max() <= 1.5: break
    if pin is None: t0 = rng.uniform(0, LOOP)
    elif pin[0] == "stop": t0 = pin[1] - D[0]
    else: t0 = pin[1]
    runs = []; t = t0
    for k in range(n):
        runs.append((t % LOOP, D[k], rng.uniform(.78, .92)))
        t += D[k] + Rs[k]
    return runs

def bump01(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 2]  # 5 columns
rng.shuffle(cand)
dec_stop = cand[:NDEC * len(EV)]
dec_kick = cand[NDEC * len(EV):2 * NDEC * len(EV)]
for g in G:
    g["sp"] = rng.uniform(.8, 1.2)
    g["T"] = rng.uniform(.95, 1.3) * g["sp"]
    g["dir"] = 1 if rng.uniform() < .5 else -1
    phi = np.zeros(NS); rolling = np.zeros(NS, bool)
    g["kicks"], g["stops"] = [], []
    if g["odd"]:
        # amplitude: pumps up right after each EV, decays to AMIN at the next EV
        A = np.zeros(NS)
        evs = sorted(EV)
        for k, e in enumerate(evs):
            e2 = evs[(k + 1) % len(evs)] + (LOOP if k == len(evs) - 1 else 0)
            span = e2 - e
            A0 = .88
            tau = (span - RG - .25) / math.log(A0 / AMIN)
            u = (TT - e) % LOOP
            m = u < span
            a = np.where(u < RG, AMIN + (A0 - AMIN) * bump01(u / RG) ** 1.3,
                         np.maximum(AMIN, A0 * np.exp(-(u - RG) / tau)))
            A[m] = a[m]
        th = np.cumsum(np.full(NS, 2 * math.pi / g["T"])) / RES
        tot = th[-1]; kk = round(tot / (2 * math.pi)) * 2 * math.pi
        th = th * kk / tot + rng.uniform(0, 6.28)
        phi = A * np.sin(th)
        rolling[:] = True
        g["near"] = [e - .05 for e in evs]
    else:
        pin = None
        if g in dec_stop:
            pin = ("stop", EV[dec_stop.index(g) % len(EV)] + rng.uniform(-.12, .1)); g["dec"] = "stops"
        elif g in dec_kick:
            pin = ("kick", EV[dec_kick.index(g) % len(EV)] + rng.uniform(.05, .35)); g["dec"] = "kick"
        runs = make_cycles(g, g["T"], pin)
        for (s0, D, A0) in runs:
            a = int(round(s0 * RES)); n = int(round(D * RES))
            idx = (a + np.arange(n)) % NS
            u = np.arange(n) / RES
            tau = D / math.log(A0 / A_END)
            phi[idx] = g["dir"] * A0 * np.exp(-u / tau) * np.sin(2 * math.pi * u / g["T"])
            rolling[idx] = True
            g["kicks"].append(s0); g["stops"].append((s0 + D) % LOOP)
        g["near"] = []
    g["phi"], g["rolling"] = phi, rolling

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w, cap=skia.Paint.kRound_Cap): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH SKATEBOARD"), os.environ.get("L2", "NEVER STOPS?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
RED, RED_HI = (.74, .21, .14), (.95, .42, .30)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
CON, CON_HI, CON_LO = (.36, .31, .26), (.52, .46, .39), (.17, .14, .11)

def pipe_path(ox, oy, r_in, r_out):
    p = skia.Path()
    n = 40
    for k in range(n + 1):
        a = -LIPA + 2 * LIPA * k / n
        x, y = ox + r_in * math.sin(a), oy + r_in * math.cos(a)
        (p.moveTo if k == 0 else p.lineTo)(x, y)
    for k in range(n + 1):
        a = LIPA - 2 * LIPA * k / n
        p.lineTo(ox + r_out * math.sin(a), oy + r_out * math.cos(a))
    p.close()
    return p

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2, col_x(NC - 1) + CP / 2
        for r in range(NR):
            cy = row_y(r)
            text(c, str(r + 1), x0 - 12, cy + 4, F_AX, AMBER, .9, align="right")
            # concrete step: top face + front face, every row a step lower and the row's pipes standing on it
            ty = cy + 30
            c.drawRect(skia.Rect(x0, ty, x1, ty + 8), lin(0, ty, 0, ty + 8, [CON_HI, CON]))
            c.drawRect(skia.Rect(x0, ty + 8, x1, ty + 20), lin(0, ty + 8, 0, ty + 20, [CON, CON_LO]))
            c.drawLine(x0, ty, x1, ty, S_(BRASS, .35, 1.2, skia.Paint.kButt_Cap))
            for i in range(NC):
                g = G[r * NC + i]
                ox, oy = g["x"], g["oy"]
                lx = R * math.sin(LIPA) + 2; ly = oy + R * math.cos(LIPA)
                # plywood side face under the riding surface, between the decks, down to the step
                body = skia.Path()
                body.moveTo(ox - lx - 10, ly); body.lineTo(ox - lx, ly)
                for k in range(41):
                    a = -LIPA + 2 * LIPA * k / 40
                    body.lineTo(ox + (R + 2) * math.sin(a), oy + (R + 2) * math.cos(a))
                body.lineTo(ox + lx, ly); body.lineTo(ox + lx + 10, ly)
                body.lineTo(ox + lx + 10, ty); body.lineTo(ox - lx - 10, ty); body.close()
                c.drawPath(body, lin(0, ly, 0, ty, [(.24, .16, .10), (.13, .09, .06)]))
                c.save(); c.clipPath(body, True)
                for xx in (-lx + 14, -lx * .45, 0, lx * .45, lx - 14):
                    c.drawLine(ox + xx, ly, ox + xx, ty, S_((.06, .04, .03), .5, 1.5))
                c.restore()
                c.drawPath(body, S_((.20, .12, .06), .8, 1.4))
                # riding surface (cream band) with a light sheen
                c.drawPath(pipe_path(ox, oy, R - 1, R + 5), lin(ox - R, 0, ox + R, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .35, .65, 1]))
                # decks + brass coping
                for sgn in (-1, 1):
                    xa, xb = sorted((ox + sgn * lx, ox + sgn * (lx + 10)))
                    c.drawRect(skia.Rect(xa, ly - 4, xb, ly + 2), lin(0, ly - 4, 0, ly + 2, [CRM_HI, CRM_LO]))
                    c.drawRRect(rr(ox + sgn * lx - 4.5, ly - 6, ox + sgn * lx + 4.5, ly + 2, 3), lin(0, ly - 6, 0, ly + 2, [BRASS_HI, BRASS, BRASS_LO]))
    return s.makeImageSnapshot()

DECK = skia.Path()
def _deck():
    p = skia.Path()
    # deck centreline from tail to nose with kicktails, thickness ~4
    pts_top = [(-26, -20), (-22, -14.5), (-16, -13), (16, -13), (22, -14.5), (26, -20)]
    pts_bot = [(29, -16.5), (24, -8.5), (16, -7), (-16, -7), (-24, -8.5), (-29, -16.5)]
    p.moveTo(*pts_top[0])
    for q in pts_top[1:]: p.lineTo(*q)
    for q in pts_bot: p.lineTo(*q)
    p.close()
    return p
DECK = _deck()
GRIP = skia.Path()
for k, q in enumerate([(-25.5, -20.3), (-21.8, -14.8), (-16, -13.3), (16, -13.3), (21.8, -14.8), (25.5, -20.3)]):
    (GRIP.moveTo if k == 0 else GRIP.lineTo)(*q)

def draw_board(c, g, t):
    phi = samp(g["phi"], t)
    ox, oy = g["x"], g["oy"]
    px, py = ox + (R - 3.5) * math.sin(phi), oy + (R - 3.5) * math.cos(phi)
    c.save(); c.translate(px, py); c.rotate(-math.degrees(phi)); c.scale(SC, SC)
    c.drawOval(skia.Rect(-24, 0, 24, 3.5), P_((0, 0, 0), .35))
    # trucks
    for wx in (-13, 13):
        c.drawRect(skia.Rect(wx - 4.5, -7.5, wx + 4.5, -5), lin(0, -8, 0, -5, [BRASS_HI, BRASS_LO]))
    # wheels (rolling: a little spoke line turning with the distance travelled)
    rot = (R - 1) * phi / 4.6
    for wx in (-13, 13):
        c.drawCircle(wx, -4.6, 4.6, lin(wx, -9, wx, 0, [RED_HI, RED, mixc(RED, (0, 0, 0), .4)]))
        c.drawLine(wx, -4.6, wx + 3.6 * math.cos(rot), -4.6 + 3.6 * math.sin(rot), S_(CRM_HI, .55, 1.1))
    # deck
    c.drawPath(DECK, lin(0, -20, 0, -7, [CRM_HI, AMB_HI, AMB]))
    c.drawPath(DECK, S_((.25, .12, .04), .7, 1.0))
    c.drawPath(GRIP, S_((.12, .10, .09), 1.0, 1.6))
    c.drawLine(-14, -10, 14, -10, S_(RED, .95, 2.6))   # a red stripe on the deck's side
    c.restore()

def draw_swoosh(c, g, t):
    for k0 in g["kicks"]:
        d = (t - k0) % LOOP
        if d < .40:
            a = (1 - d / .40) * .75
            x, y = g["x"], g["oy"] + R - 20
            for k, rr_ in enumerate((36, 46)):
                p = skia.Path()
                p.addArc(skia.Rect(x - rr_, y - rr_ * .42, x + rr_, y + rr_ * .42), 200 + 70 * d, 140)
                c.drawPath(p, S_(CRM, a * (.9 - .35 * k), 2.6 - k))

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
            text(c, LET[i], col_x(i), 510, F_AX, AMBER, .9)
        for g in G:
            draw_board(c, g, t)
        for g in G:
            draw_swoosh(c, g, t)
        yb = 1556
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
def snap(f0):
    """tail-snap: a hard wooden pop + a short pitched knock"""
    n = int(.45 * SR); t = np.arange(n) / SR
    s = bp(_cr.standard_normal(n), 1200, 6000) * np.exp(-t * 120) * .9
    s += np.sin(2 * np.pi * f0 * t) * np.exp(-t * 22) * .6
    s += .25 * np.sin(2 * np.pi * f0 * 2.4 * t) * np.exp(-t * 40)
    return s * np.minimum(1, t * 4000)
def tock(f0, bright=False):
    """settle: wheels rock once at the bottom - a soft wooden tock"""
    f0 = f0 * (1.04 if bright else 1.0)
    n = int(.4 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 26) * .7
    s += bp(_cr.standard_normal(n), 500, 2500) * np.exp(-t * 80) * .25
    return s * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (NR - 1 - g["r"]) // 2 + (g["i"] % 2), 196.0)
        for s0 in g["kicks"]: evs.append((s0 % LOOP, "snap", f0 * 2, False, g["x"]))
        for s0 in g["stops"]: evs.append(((s0 - .04) % LOOP, "tock", f0, False, g["x"]))
        for s0 in g["near"]: evs.append((s0 % LOOP, "tock", f0, True, g["x"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = snap(p) if kind == "snap" else tock(p, br)
        dens = np.searchsorted(allt, t0 + .08) - np.searchsorted(allt, t0 - .08)
        gain = {"snap": .22, "tock": .20}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    # urethane roll bed: follows total speed of the boards
    spd = np.zeros(NS)
    for g in G:
        spd += np.abs(np.gradient(g["phi"]) * RES)
    spd /= spd.max()
    tt = np.arange(n) / SR
    env = np.interp(tt, TT, spd)
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 700) * .05 * env + bp(rg.standard_normal(n), 1500, 3500) * .006 * env
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "boards; odd", ODD, "EV", EV)
    print("decoys stop:", [g["lab"] for g in dec_stop], "kick:", [g["lab"] for g in dec_kick])
    print("runs per board", np.bincount([len(g["kicks"]) for g in G if not g["odd"]]))
    print("avg fraction resting", round(1 - np.mean([g["rolling"].mean() for g in G]), 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_skateboards.mp4"))
