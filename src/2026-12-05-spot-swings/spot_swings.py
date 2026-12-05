"""SPOT IT v3 (18:00, 2026-12-05): WHICH SWING / GOES ALL THE WAY ROUND?
63 identical playground swings seen from the side, PLAYGROUND ROWS: 7 columns A-G x 9 rows, every row on its own
rubber play-mat strip.  Each swing = a cream A-frame with a brass top bolt, a brass chain, an amber seat and a little
rider (amber top, dark trousers) who pumps their legs in time with the swing.  Every swing swings non-stop (period
1.33-2.0 s, amplitude slowly breathing between ~22 and ~68 deg, random phase).
ONE swing (ODD) GOES ALL THE WAY ROUND: twice per loop it swings up, OVER the top bar and down the other side - a full
360 in 0.6 s - then carries on swinging as if nothing happened.  At those moments 4 nearby swings go dramatically
high (100-118 deg, the rider above the bar for an instant, then falling back - legal) and 2 more swing high (~85 deg).
Rule type: OVER THE TOP.  Sound: a soft chain chink at every forward turnaround (pentatonic by row, panned by x,
density-normalised), a soft whoosh on every big swing (> 80 deg, decoys too); the odd one's chink at the top is 4%
brighter.  12 s seamless loop.  Reproduce: python3 spot_swings.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/sw"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "120"))
RP = float(os.environ.get("RP", "108"))
Y0 = float(os.environ.get("Y0", "536"))
XC = float(os.environ.get("XC", "562"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "5")))
EV = [float(x) for x in os.environ.get("EV", "4.6,10.6").split(",")]
LOOPT = float(os.environ.get("LOOPT", "0.6"))
NDEC = int(os.environ.get("NDEC", "4"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1805")))

def col_x(i): return XC + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP     # pivot (top bar) y

LC = 56.0       # pivot -> seat
LEG = 88.0      # pivot -> ground (vertical)
SPREAD = 40.0   # A-frame half spread at the ground

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]

RES = 240
NS = int(LOOP * RES)
TT = np.arange(NS) / RES
W2 = 2 * math.pi / LOOP

def base_motion(n, phi, a0, a1, m, psi):
    A = a0 + a1 * np.sin(W2 * m * TT + psi)
    return A, A * np.sin(W2 * n * TT + phi)

for g in G:
    n = int(rng.integers(6, 10))           # 6..9 swings per loop -> period 2.0..1.33 s
    g["n"] = n
    g["phi"] = rng.uniform(0, 2 * math.pi)
    g["a0"], g["a1"] = rng.uniform(38, 50), rng.uniform(8, 16)
    g["m"], g["psi"] = int(rng.integers(1, 3)), rng.uniform(0, 2 * math.pi)
    g["dec"] = None

# ---- odd: n = 8 (period 1.5 s); bottom crossing (moving +) at EV[0]; EV gap is a whole number of periods ----
o = ODDG
o["n"] = 8
o["phi"] = -W2 * 8 * EV[0]                 # sin(W2*8*(t-EV0)) -> crosses 0 going up at EV0
o["a0"], o["a1"], o["m"] = 46, 6, 1
for e in EV:
    assert abs(((e - EV[0]) * 8 / LOOP) - round((e - EV[0]) * 8 / LOOP)) < 1e-6, "events must be whole periods apart"

def loop_profile(u):
    u = np.clip(u, 0, 1)
    return u - .9 * np.sin(2 * math.pi * u) / (2 * math.pi)

# ---- decoys: near the odd one, peak very high at the odd one's top moment ----
near = [g for g in G if not g["odd"] and abs(g["r"] - o["r"]) <= 2 and abs(g["i"] - o["i"]) <= 3]
rng.shuffle(near)
dec_plan = []   # (g, event, target_deg)
k = 0
for e in EV:
    for _ in range(NDEC): dec_plan.append((near[k], e, rng.uniform(100, 118))); k += 1
    for _ in range(2): dec_plan.append((near[k], e, rng.uniform(80, 90))); k += 1

for g in G:
    A, th = base_motion(g["n"], g["phi"], g["a0"], g["a1"], g["m"], g["psi"])
    g["A"], g["th"] = A, th.copy()

for (g, e, tgt) in dec_plan:
    # find the turnaround of this swing closest to e + LOOPT/2 (+- jitter), and bump amplitude there
    tp_want = e + LOOPT / 2 + rng.uniform(-.15, .15)
    om = W2 * g["n"]
    # extremes where om*t + phi = pi/2 + k*pi
    kk = round((om * tp_want + g["phi"] - math.pi / 2) / math.pi)
    tp = (math.pi / 2 + kk * math.pi - g["phi"]) / om
    Ap = g["a0"] + g["a1"] * math.sin(W2 * g["m"] * tp + g["psi"])
    d = ((TT - tp + LOOP / 2) % LOOP) - LOOP / 2
    bump = (tgt / Ap - 1) * np.exp(-(d / .55) ** 2)
    g["th"] = g["A"] * (1 + bump) * np.sin(om * TT + g["phi"])
    g["dec"] = "high" if tgt >= 100 else "mid"
    g["tp"] = tp % LOOP

# odd: base + full loop added during each event
th = o["th"].copy()
for e in EV:
    d = ((TT - e + LOOP / 2) % LOOP) - LOOP / 2
    th += 360 * loop_profile(d / LOOPT) * (d > -LOOP / 2 + 1) * 1.0
    # after the loop the +360 stays until the wrap: subtract it again far away (identical angle, keeps continuity)
o["th"] = np.mod(th + 180, 360) - 180
o["dec"] = "odd"

def samp(arr, t): return float(arr[int(round(t * RES)) % NS])
def vel(arr, t):
    k = int(round(t * RES)) % NS
    d = arr[(k + 1) % NS] - arr[k - 1]
    d = (d + 180) % 360 - 180
    return d * RES / 2

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH SWING GOES"), os.environ.get("L2", "ALL THE WAY ROUND?")
FQ = float(os.environ.get("FQ", "84"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .96, .88), (.93, .86, .72), (.62, .53, .40)
AMB_HI, AMB, AMB_LO = (1.0, .74, .36), (.88, .52, .19), (.48, .25, .08)
BRS_HI, BRS, BRS_LO = (1.0, .86, .52), (.80, .62, .30), (.45, .33, .14)
MAT, MAT_HI, MAT_LO = (.30, .17, .10), (.44, .26, .15), (.14, .08, .05)
DARK = (.17, .12, .10)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            yy = row_y(r)
            gy = yy + LEG
            text(c, str(r + 1), col_x(0) - CP / 2 - 8, yy + 44, F_AX, AMBER, .9, align="right")
            xa, xb = col_x(0) - CP / 2 + 4, col_x(NC - 1) + CP / 2 - 4
            c.drawRRect(rr(xa, gy - 3, xb, gy + 9, 5), lin(0, gy - 3, 0, gy + 9, [MAT_HI, MAT, MAT_LO]))
            c.drawLine(xa + 4, gy - 2.5, xb - 4, gy - 2.5, S_(MAT_HI, .6, 1))
    return s.makeImageSnapshot()

def draw_frame_back(c, x, y):
    gy = y + LEG
    # back leg (darker), drawn behind the swing
    c.drawLine(x, y, x + SPREAD * .6, gy, S_((.40, .33, .25), 1, 5.5))
    c.drawLine(x, y, x - SPREAD * .6, gy, S_((.40, .33, .25), 1, 5.5))

def draw_frame_legs(c, x, y):
    gy = y + LEG
    c.drawLine(x, y, x - SPREAD, gy, S_(CRM, .95, 7.5))
    c.drawLine(x, y, x + SPREAD, gy, S_(CRM, .95, 7.5))
    c.drawLine(x - SPREAD - 3, gy, x - SPREAD + 5, gy, S_(CRM_LO, 1, 5))
    c.drawLine(x + SPREAD - 5, gy, x + SPREAD + 3, gy, S_(CRM_LO, 1, 5))

def draw_frame_front(c, x, y):
    c.drawCircle(x, y, 9, P_(BRS_LO))
    c.drawCircle(x, y, 6.5, P_(BRS))
    c.drawCircle(x - 1.5, y - 1.5, 2, P_(BRS_HI))

def draw_swing(c, g, t):
    x, y = g["x"], g["y"]
    th = samp(g["th"], t)
    v = vel(g["th"], t)
    # shadow on the mat under the seat (only when the seat is below the bar)
    sx = x - LC * math.sin(math.radians(th))
    if math.cos(math.radians(th)) > 0:
        c.drawOval(skia.Rect(sx - 16, y + LEG - 4, sx + 16, y + LEG + 3), P_((0, 0, 0), .28))
    draw_frame_back(c, x, y)
    draw_frame_legs(c, x, y)
    c.save()
    c.translate(x, y)
    c.rotate(th)
    # chain: line + links
    c.drawLine(0, 0, 0, LC - 2, S_(BRS_LO, 1, 4.4))
    for q in range(4, int(LC) - 3, 7):
        c.drawLine(0, q, 0, q + 3.5, S_(BRS_HI, .95, 2.6))
    # rider faces -x (forward is the direction the seat goes for negative theta)
    pump = max(-1, min(1, -v / 220))       # legs kick out going forward, tuck going back
    hx, hy = 0, LC - 5                      # hips
    # back leg (dark)
    kx, ky = hx - 17, hy - 1
    ax_ = kx - 4 - 13 * (pump + 1) / 2
    ay_ = ky + 17 - 12 * (pump + 1) / 2
    c.drawLine(hx, hy, kx, ky, S_((.34, .24, .18), 1, 9))
    c.drawLine(kx, ky, ax_, ay_, S_((.34, .24, .18), 1, 8))
    c.drawLine(ax_ + 1, ay_ + 1, ax_ - 6, ay_ + 2, S_((.10, .08, .07), 1, 7))
    # seat
    c.drawRRect(rr(-20, LC - 4, 20, LC + 6, 3.5), lin(0, LC - 3, 0, LC + 5, [AMB_HI, AMB, AMB_LO]))
    # torso
    tx, ty = 4, LC - 31
    c.drawLine(hx + 2, hy - 2, tx, ty, S_((.80, .22, .16), 1, 14))
    # arm to the chain
    c.drawLine(tx - 2, ty + 3, 0, LC - 22, S_((.62, .16, .12), 1, 5.5))
    # head
    c.drawCircle(tx + 1, ty - 13, 9.5, P_((.96, .80, .64)))
    c.drawArc(skia.Rect(tx - 9, ty - 24, tx + 11, ty - 4), 150, 210, True, P_((.30, .18, .10)))
    c.restore()
    draw_frame_front(c, x, y)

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
            text(c, LET[i], col_x(i), 506, F_AX, AMBER, .9)
        # draw swings whose seat is above the bar last-ish so a looping/high seat reads on top of the row above
        order = sorted(G, key=lambda g: (math.cos(math.radians(samp(g["th"], t))) < 0, g["r"]))
        for g in order:
            draw_swing(c, g, t)
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def chink(f0, bright=False):
    n = int(.35 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 26)
         + .25 * bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 160))
    return s * np.minimum(1, t * 900)
def whoosh():
    n = int(.45 * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / .45, 0, 1)) ** 2
    return bp(_cr.standard_normal(n), 300, 1600) * env
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(7 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        th = g["th"]
        d = np.diff(np.concatenate([th, th[:1]]))
        d = (d + 180) % 360 - 180
        # forward turnarounds: velocity changes from - to +  (theta minimum)
        tk = np.nonzero((d[:-1] < 0) & (d[1:] >= 0))[0]
        for kk in tk:
            evs.append(((kk + 1) / RES, "chink", f0, False, g["x"]))
        if g["dec"] in ("high", "mid"):
            evs.append((g["tp"] - .2, "whoosh", 0, False, g["x"]))
        if g["odd"]:
            for e in EV:
                evs.append((e + LOOPT / 2, "chink", f0, True, g["x"]))
                evs.append((e + .05, "whoosh", 0, False, g["x"]))
    allc = np.sort([e[0] for e in evs if e[1] == "chink"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, round(p, 2), br)
        if key not in SND:
            SND[key] = {"chink": lambda: chink(p, br), "whoosh": whoosh}[kind]()
        dens = np.searchsorted(allc, t0 + .07) - np.searchsorted(allc, t0 - .07)
        gain = {"chink": .09 / math.sqrt(max(1, dens)), "whoosh": .05}[kind]
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 200, 1200) * .004   # faint outdoor air
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "swings; odd", ODD, "EV", EV)
    print("decoys:", [(g["lab"], g["dec"], round(g["tp"], 2)) for g in G if g["dec"] in ("high", "mid")])
    mx = [float(np.max(np.abs(g["th"]))) for g in G if not g["odd"]]
    print("max |theta| non-odd:", round(max(mx), 1), "median max", round(float(np.median(mx)), 1))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_swings.mp4"))
