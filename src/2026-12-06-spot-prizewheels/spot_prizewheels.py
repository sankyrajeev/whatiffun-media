"""SPOT IT v3 (10:00, 2026-12-06): WHICH WHEEL / SPINS THE WRONG WAY?
60 identical fairground PRIZE WHEELS (cream/amber segments, one red segment, brass pegs round the rim, a red leather
flapper at the top that clicks over the pegs) on walnut stands, arranged as an OCTAGON: 8 columns A-H x 9 rows
(rows 1 and 9 hold C-F, rows 2 and 8 hold B-G, rows 3-7 hold A-H).
Every wheel is spun CLOCKWISE (1.5-2.3 rev/s, +-25% speed jitter, random phase), slows down with the flapper
clicking over the pegs, stops, gets kicked back a little by the flapper (a legal anticlockwise rock), rests, and is
spun again - three spins per loop.
ONE wheel (ODD) SPINS THE WRONG WAY: twice per loop, mid-spin, for ~0.55 s it whirls ANTICLOCKWISE (~1.2 rev/s, the
flapper flicking the other way) and then carries on clockwise.  At those moments 4 decoys each are rocking back
after a stop (anticlockwise, slower) and 3 are freshly spun.  Rule type: WRONG WAY.
Sound: a soft flapper click per peg (pentatonic by row, panned by x, density-normalised), a soft whoosh per spin, a
wooden knock per stop; the odd one's clicks while reversing are 4% brighter.  12 s seamless loop.
Reproduce: python3 spot_prizewheels.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/pw"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 9
CP = float(os.environ.get("CP", "106"))
RP = float(os.environ.get("RP", "103"))
XC = float(os.environ.get("XC", "556"))
Y0 = float(os.environ.get("Y0", "590"))
RW = float(os.environ.get("RW", "43"))         # wheel radius
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "G"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "4"))
EV = [float(x) for x in os.environ.get("EV", "4.9,8.9").split(",")]
REV = float(os.environ.get("REV", "1.0"))
OHW = float(os.environ.get("OHW", "0.27"))
NPEG = 12
rng = np.random.default_rng(int(os.environ.get("SEED", "1206")))

def span(r):
    if r in (0, 8): return 2, 5
    if r in (1, 7): return 1, 6
    return 0, 7
def col_x(i): return XC + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
ROCK = .55          # rock-back after a stop

G = []
for r in range(NR):
    a, b = span(r)
    for i in range(a, b + 1):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r) - 2))
ODDG = [g for g in G if g["odd"]][0]

def build(g, t0, sp, pin_stop=None):
    """segments SPIN(D) -> ROCK -> REST(R), x3, summing to LOOP. mode 0 spin, 1 rock, 2 rest"""
    n = 3
    D = rng.uniform(2.3, 3.2, n) * sp
    R = rng.uniform(.25, .8, n) * sp
    free = LOOP - n * ROCK
    k = free / (D.sum() + R.sum()); D *= k; R *= k
    mode = np.zeros(NS, int); u = np.zeros(NS); dur = np.ones(NS); w0 = np.zeros(NS)
    if pin_stop is not None: t0 = pin_stop - D[0]
    t = t0; g["starts"], g["stops"] = [], []
    for j in range(n):
        wj = 2 * math.pi * rng.uniform(0.9, 1.2) * (1 + rng.uniform(-.25, .25) * .4)
        for m, L in ((0, D[j]), (1, ROCK), (2, R[j])):
            a = int(round((t % LOOP) * RES)); nn = int(round(L * RES))
            idx = (a + np.arange(nn)) % NS
            mode[idx] = m; u[idx] = np.arange(nn) / RES; dur[idx] = L; w0[idx] = wj
            if m == 0: g["starts"].append(t % LOOP)
            if m == 1: g["stops"].append(t % LOOP)
            t += L
    g["mode"], g["u"], g["dur"], g["w0"] = mode, u, dur, w0

def mode_at(g, t): return g["mode"][int(round((t % LOOP) * RES)) % NS]
def u_at(g, t): return g["u"][int(round((t % LOOP) * RES)) % NS]

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec_rock = cand[:NDEC * len(EV)]
dec_go = cand[NDEC * len(EV):NDEC * len(EV) + 3 * len(EV)]
for g in G:
    sp = rng.uniform(.8, 1.2); g["sp"] = sp
    if g["odd"]:
        def okf():
            # mid-spin (not in the first 0.4 s nor the last 0.8 s of a spin) around both events
            for e in EV:
                for d in (-.45, 0, .45):
                    if mode_at(g, e + d) != 0: return False
                    if u_at(g, e + d) < .3: return False
                    if g["dur"][int(round(((e + d) % LOOP) * RES)) % NS] - u_at(g, e + d) < .7: return False
            return True
        tries = 0
        build(g, 0, sp, pin_stop=EV[0] + 1.1)
        while not okf() and tries < 400:
            build(g, 0, sp, pin_stop=EV[0] + rng.uniform(.8, 1.8)); tries += 1
        assert okf(), "odd schedule"
        g["dec"] = "odd"; continue
    if g in dec_rock:
        e = EV[dec_rock.index(g) % len(EV)] + rng.uniform(-.1, .1)
        build(g, 0, sp, pin_stop=e - .08); g["dec"] = "rock"
    elif g in dec_go:
        e = EV[dec_go.index(g) % len(EV)] + rng.uniform(-.15, .1)
        build(g, 0, sp, pin_stop=e - .05 - ROCK - .45 * sp); g["dec"] = "go"
    else:
        build(g, rng.uniform(0, LOOP), sp)

def ramp(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def plateau(t, c, hw, edge=.08):
    d = (t - c + LOOP / 2) % LOOP - LOOP / 2
    return ramp((hw - np.abs(d)) / edge)

for g in G:
    m, u, D, w0 = g["mode"], g["u"], g["dur"], g["w0"]
    spin = (m == 0)
    x = np.clip(u / D, 0, 1)
    spd = np.where(spin, w0 * (1 - x) ** 1.6 * ramp(u / .12), 0.0)
    # rock back: anticlockwise kick ~ 1/8 rev, damped
    rk = (m == 1)
    A = 2 * math.pi / 8 * rng.uniform(.8, 1.3)
    om = 2 * math.pi / .5
    rspd = -A * om * np.cos(om * u) * np.exp(-6 * u) * .5
    spd = np.where(rk, rspd, spd)
    rev = np.zeros(NS)
    if g["odd"]:
        rev = sum(plateau(TT, e, OHW) for e in EV)
        spd = spd * (1 - rev) - 2 * math.pi * REV * rev
    g["rev"] = rev
    th = np.cumsum(spd) / RES
    tot = th[-1]
    k = max(1, round(tot / (2 * math.pi))) * 2 * math.pi
    sc = k / tot
    spd *= sc; th *= sc
    g["th"] = th + rng.uniform(0, 2 * math.pi)
    g["spd"] = spd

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
L1, L2 = os.environ.get("L1", "WHICH WHEEL SPINS"), os.environ.get("L2", "THE WRONG WAY?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.90, .55, .20), (.55, .29, .09)
RED, RED_HI, RED_LO = (.80, .22, .15), (.95, .38, .27), (.45, .10, .07)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL, WAL_HI, WAL_LO = (.36, .22, .12), (.52, .34, .19), (.18, .11, .06)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            a, b = span(r)
            yy = row_y(r)
            text(c, str(r + 1), col_x(a) - CP / 2 - 2, yy + 4, F_AX, AMBER, .9, align="right")
            xa, xb = col_x(a) - CP / 2 + 6, col_x(b) + CP / 2 - 6
            # booth back panel
            c.drawRRect(rr(xa, yy - RP / 2 + 2, xb, yy + RP / 2 - 2, 12),
                        lin(0, yy - RP / 2, 0, yy + RP / 2, [(.12, .085, .06), (.075, .055, .04)]))
            # walnut counter
            fy = yy + RP / 2 - 13
            c.drawRRect(rr(xa, fy, xb, fy + 9, 3), lin(0, fy, 0, fy + 9, [WAL_HI, WAL, WAL_LO]))
            for i in range(a, b + 1):
                cx, cy = col_x(i), yy - 2
                # stand post + foot
                c.drawRect(skia.Rect(cx - 4.5, cy, cx + 4.5, fy), lin(cx - 5, 0, cx + 5, 0, [WAL_LO, WAL_HI, WAL_LO]))
                c.drawRRect(rr(cx - 17, fy - 5, cx + 17, fy + 1, 3), lin(0, fy - 5, 0, fy + 1, [WAL_HI, WAL_LO]))
            # little bulbs along the top of the booth
            for k in range(int((xb - xa) / 26)):
                bx = xa + 13 + k * 26
                c.drawCircle(bx, yy - RP / 2 + 6, 6, rad(bx, yy - RP / 2 + 6, 6, [AMB_HI, AMB], [.22, 0]))
                c.drawCircle(bx, yy - RP / 2 + 6, 1.6, P_(AMB_HI, .55))
    return s.makeImageSnapshot()

SEGCOL = []
for k in range(NPEG):
    SEGCOL.append(RED if k == 0 else (CRM if k % 2 else AMB))

def wheel_sprite_cache():
    pass

def draw_wheel(c, g, t):
    cx, cy = g["x"], g["y"]
    th = samp(g["th"], t)
    spd = samp(g["spd"], t)
    R = RW
    # drop shadow
    c.drawCircle(cx + 2, cy + 4, R + 2, P_((0, 0, 0), .35))
    c.save(); c.translate(cx, cy); c.rotate(math.degrees(th))
    da = 360 / NPEG
    rect = skia.Rect(-R + 4, -R + 4, R - 4, R - 4)
    blur = min(1.0, abs(spd) / (2 * math.pi * 1.4)) * float(os.environ.get("SMEAR", "0.6"))
    for k in range(NPEG):
        col = SEGCOL[k]
        p = skia.Path(); p.moveTo(0, 0); p.arcTo(rect, k * da, da, False); p.close()
        c.drawPath(p, rad(0, 0, R, [mixc(col, (1, 1, 1), .15), col, mixc(col, (0, 0, 0), .25)], [1, 1, 1], [0, .6, 1]))
        if blur > .05:
            # motion smear: a ghost of the segment trailing behind (clockwise spin -> trails anticlockwise)
            for j in (1, 2):
                q = skia.Path(); q.moveTo(0, 0)
                q.arcTo(rect, k * da - math.copysign(1, spd) * j * 7 * blur, da, False); q.close()
                c.drawPath(q, P_(col, .22 * blur))
    for k in range(NPEG):
        a = math.radians(k * da)
        c.drawLine(0, 0, (R - 4) * math.cos(a), (R - 4) * math.sin(a), S_(BRASS_LO, .7, 1.4))
    c.drawCircle(0, 0, R - 2.5, S_(BRASS_LO, 1, 5))
    c.drawCircle(0, 0, R - 2.5, S_(BRASS_HI, .9, 2.4))
    for k in range(NPEG):
        a = math.radians(k * da)
        px, py = (R + 1) * math.cos(a), (R + 1) * math.sin(a)
        c.drawCircle(px, py, 2.8, rad(px - .8, py - .8, 3.2, [BRASS_HI, BRASS, BRASS_LO], [1, 1, 1]))
    c.restore()
    c.drawCircle(cx, cy, 8, rad(cx - 2, cy - 2, 9, [BRASS_HI, BRASS, BRASS_LO], [1, 1, 1]))
    c.drawCircle(cx, cy, 2.6, P_(AMB_LO))
    # flapper at the top: pivot above the rim, tip between pegs.  Deflection from peg phase + direction
    ph = ((th - math.radians(-90)) / math.radians(da)) % 1.0       # peg position relative to the top
    sgn = 1 if spd >= 0 else -1
    if abs(spd) > .3:
        # pegs pushing the tip in the direction of motion: sawtooth
        q = ph if sgn > 0 else 1 - ph
        defl = sgn * (10 + 16 * q) * min(1, abs(spd) / 3)
    else:
        defl = 0.0
    px, py = cx, cy - R - 9
    c.save(); c.translate(px, py); c.rotate(-defl)
    fl = skia.Path(); fl.moveTo(-6, 0); fl.lineTo(6, 0); fl.lineTo(1.8, 20); fl.lineTo(-1.8, 20); fl.close()
    c.drawPath(fl, lin(-6, 0, 6, 0, [RED_LO, RED_HI, RED])); c.drawPath(fl, S_(RED_LO, .8, 1))
    c.restore()
    c.drawCircle(px, py, 4.4, rad(px - 1, py - 1, 5, [BRASS_HI, BRASS, BRASS_LO], [1, 1, 1]))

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
            text(c, LET[i], col_x(i), Y0 - RP / 2 - 22, F_AX, AMBER, .9)
        for g in G:
            draw_wheel(c, g, t)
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
def click(f0, bright=False):
    n = int(.07 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 80) + .3 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 130)
    s += bp(_cr.standard_normal(n), 1800, 5000) * np.exp(-t * 500) * .5
    return s * np.minimum(1, t * 4000)
def whoosh():
    n = int(.35 * SR); t = np.arange(n) / SR
    return bp(_cr.standard_normal(n), 500, 2500) * np.sin(np.pi * t / .35) ** 2 * .3
def knock():
    n = int(.25 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 35) + bp(_cr.standard_normal(n), 300, 1500) * np.exp(-t * 70) * .4) * np.minimum(1, t * 3000)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(7 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        th = g["th"]
        q = np.floor(th / (2 * math.pi / NPEG))
        for k in np.nonzero(np.diff(q) != 0)[0]:
            tk = (k + 1) / RES
            br = g["odd"] and g["rev"][k] > .5
            evs.append((tk, "click", f0, br, g["x"]))
        for s0 in g["starts"]: evs.append((s0, "whoosh", 0, False, g["x"]))
        for s0 in g["stops"]: evs.append((s0, "knock", 0, False, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "click"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"click": lambda: click(p, br), "whoosh": whoosh, "knock": knock}[kind]()
        dens = np.searchsorted(allt, t0 + .05) - np.searchsorted(allt, t0 - .05)
        gain = {"click": .26, "whoosh": .05, "knock": .14}[kind] / math.sqrt(max(1, dens if kind == "click" else 1))
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "wheels; odd", ODD, "EV", EV)
    print("decoys rock:", [g["lab"] for g in dec_rock], "go:", [g["lab"] for g in dec_go])
    for e in EV:
        k = int(e * RES)
        back = [g["lab"] for g in G if not g["odd"] and (g["th"][(k + 5) % NS] - g["th"][(k - 5) % NS]) < 0]
        spins = sum(1 for g in G if g["mode"][k] == 0)
        print(f"t={e}: wheels turning backwards {len(back)} {back}; spinning {spins}/{len(G)}")
    print("odd rev speed deg/s", round(float(np.min(np.diff(ODDG['th'])) * RES * 57.3)),
          "max decoy back deg/s", round(float(min(np.min(np.diff(g['th'])) for g in G if not g['odd']) * RES * 57.3)))
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "5"))
        for f in range(TOTAL):
            # temporal supersampling over the frame interval = real motion blur (no wagon-wheel strobing)
            acc = None
            for k in range(NSUB):
                a = frame(f + (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_prizewheels.mp4"))
