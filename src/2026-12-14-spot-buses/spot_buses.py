"""SPOT IT v3 (18:00, 2026-12-14): WHICH BUS / SKIPS ITS STOP?
66 identical cartoon city BUSES (side view, sunflower yellow), one per little street tile, 6 columns A-F x 11 rows.
Every bus drives in, brakes (nose dips), stops at its bus-stop sign, opens its doors, closes them and drives off;
4-5 stops per 12 s loop, random phase, +-25% timing.  Columns A/C/E drive right, B/D/F drive left.
Legal DECOYS at the odd one's moments: QUICK (fast in, a very short stop, doors flick open, fast out),
CREEP (stops, rolls forward a little, stops again, doors open).
ONE (ODD) twice per loop drives straight past its stop without slowing (doors shut).
Rule type: MOVES WHILE IT SHOULD STOP.  Accent: SUNFLOWER YELLOW.  Family: buses (new, a VEHICLE).
Arrangement: STREET TILES (separate rounded cards, direction alternates by column).
Sound: soft air-brake 'pssh' + a door 'ding' at each stop (pentatonic by row, panned by x, density-normalised);
the odd one's ding is a touch higher.
Reproduce: python3 spot_buses.py render x <outdir>"""
import sys, os, math, bisect
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/buses"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 11
X0, X1 = 132.0, 980.0
YTOP, YBOT = 528.0, 1512.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "4")))
EV0 = float(os.environ.get("EV0", "4.7"))
SEED = int(os.environ.get("SEED", "1814"))
NDEC = int(os.environ.get("NDEC", "6"))
SKIPD = float(os.environ.get("SKIPD", "0.95"))
RAND_SPECIAL = float(os.environ.get("RS", "0.45"))
rng = np.random.default_rng(SEED)

SC = float(os.environ.get("SC", "1.08"))
TL = 50.0 * SC           # half bus length
XOFF = CWD / 2 + TL + 6  # fully outside the tile
GY = 30.0                # road level rel. cell centre
SIGNX = TL * .62         # stop sign ahead of the bus centre (by the front door)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, face=1 if i % 2 == 0 else -1,
                      cx=X0 + (i + .5) * CWD, cy=YTOP + (r + .5) * RH))
ODDG = [g for g in G if g["odd"]][0]

# ---------------- timelines ----------------
RANGE = dict(G=(.1, .35), A=(.75, .95), D=(.5, .9), L=(.7, .9))
FIXED = ("SKIP", "QA", "QD", "QL", "CA", "CD1", "CR", "CD2", "CL")
SPECIAL = dict(QUICK=[(.5, "QA"), (.3, "QD"), (.5, "QL")],
               CREEP=[(.8, "CA"), (.35, "CD1"), (.35, "CR"), (.45, "CD2"), (.75, "CL")])

def compile_seq(seq):
    tf = sum(d for d, k in seq if k in FIXED)
    tv = sum(d for d, k in seq if k not in FIXED)
    sc = (LOOP - tf) / tv
    segs = []; t = 0.0
    for d, k in seq:
        d2 = d if k in FIXED else d * sc
        segs.append(dict(t0=t, t1=t + d2, kind=k)); t += d2
    segs[-1]["t1"] = LOOP
    return segs, sc

def mk(nrun, repl):
    seq = []
    for j in range(nrun):
        seq.append((rng.uniform(*RANGE["G"]), "G"))
        k = repl.get(j)
        if k == "SKIP": seq.append((SKIPD, "SKIP"))
        elif k in SPECIAL: seq += SPECIAL[k]
        else: seq += [(rng.uniform(*RANGE[x]), x) for x in "ADL"]
    return seq

def build(specials=()):
    for _ in range(600):
        n = int(rng.choice([4, 4, 5]))
        js = rng.choice(n, size=len(specials), replace=False)
        segs, sc = compile_seq(mk(n, {int(j): sp for j, sp in zip(js, specials)}))
        if .8 <= sc <= 1.25: return segs
    raise RuntimeError("build")

def odd_build():
    for _ in range(4000):
        n = int(rng.choice([5, 6]))
        a = int(rng.integers(0, n)); b = (a + n // 2 + int(rng.integers(0, 2))) % n
        if a == b: continue
        segs, sc = compile_seq(mk(n, {a: "SKIP", b: "SKIP"}))
        xs = [s for s in segs if s["kind"] == "SKIP"]
        gap = (xs[1]["t0"] - xs[0]["t0"]) % LOOP
        if .85 <= sc <= 1.2 and 5.3 <= gap <= 6.7: return segs
    raise RuntimeError("odd")

MOMENT = dict(SKIP=.5, QD=.5, CR=.5)
def roll(segs, off):
    return [dict(s, t0=(s["t0"] + off) % LOOP, t1=(s["t0"] + off) % LOOP + (s["t1"] - s["t0"])) for s in segs]
def moments(segs, kind):
    return [s["t0"] + MOMENT[kind] * (s["t1"] - s["t0"]) for s in segs if s["kind"] == kind]

osegs = odd_build()
ODDG["segs"] = roll(osegs, EV0 - moments(osegs, "SKIP")[0])
EV = sorted([c % LOOP for c in moments(ODDG["segs"], "SKIP")])

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and max(abs(g["r"] - ODDG["r"]), abs(g["i"] - ODDG["i"])) >= 1]
rng.shuffle(cand)
kinds = ["QUICK", "CREEP", "QUICK", "CREEP", "QUICK", "QUICK"][:NDEC]
DEC = []
for k, kind in enumerate(kinds):
    g = cand[k]; e = EV[k % 2] + rng.uniform(-.2, .2)
    segs = build([kind])
    mk_ = "QD" if kind == "QUICK" else "CR"
    g["segs"] = roll(segs, e - moments(segs, mk_)[0])
    DEC.append((g["lab"], kind, round(e % LOOP, 2)))
SPK = ["QUICK", "CREEP"]
for g in G:
    if "segs" in g: continue
    sp = [str(rng.choice(SPK))] if rng.random() < RAND_SPECIAL else []
    segs = build(sp)
    for _ in range(100):
        rs = roll(segs, rng.uniform(0, LOOP))
        bad = any(min(abs(c % LOOP - e), LOOP - abs(c % LOOP - e)) < 1.0
                  for kk in ("QD", "CR") for c in moments(rs, kk) for e in EV)
        if not bad: break
    g["segs"] = rs

for g in G:
    g["segs"].sort(key=lambda s: s["t0"])
    g["t0s"] = [s["t0"] for s in g["segs"]]
    g["stops"] = [s["t0"] for s in g["segs"] if s["kind"] in ("D", "QD", "CD1", "CD2")]
    g["skips"] = [s["t0"] + .45 * (s["t1"] - s["t0"]) for s in g["segs"] if s["kind"] == "SKIP"]
    g["starts"] = [s["t0"] for s in g["segs"] if s["kind"] in ("L", "QL", "CL", "CR")]

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def seg_at(g, t):
    t = t % LOOP
    k = bisect.bisect_right(g["t0s"], t) - 1
    if k < 0: k = len(g["segs"]) - 1
    s = g["segs"][k]
    tt = t if t >= s["t0"] else t + LOOP
    if tt > s["t1"]:
        s = g["segs"][(k - 1) % len(g["segs"])]; tt = t + LOOP if t < s["t0"] else t
    d = max(1e-6, s["t1"] - s["t0"])
    return s, min(1, max(0, (tt - s["t0"]) / d)), d

CREEPX = 16.0
def state(g, t):
    """-> x along the direction of travel (rel stop position), door 0..1, pitch (nose dip deg), visible, moving"""
    s, u, d = seg_at(g, t); k = s["kind"]
    if k == "G": return -XOFF, 0.0, 0.0, False, False
    if k in ("A", "QA"):
        x = -XOFF * (1 - u) ** 2
        dip = math.sin(math.pi * min(1, max(0, (u - .7) / .3))) * 2.6
        return x, 0.0, dip, True, True
    if k == "CA":
        x = -(XOFF - CREEPX) * (1 - u) ** 2 - CREEPX
        dip = math.sin(math.pi * min(1, max(0, (u - .7) / .3))) * 2.2
        return x, 0.0, dip, True, True
    if k in ("D", "QD", "CD2"):
        e = .15 / max(d, .2)
        door = ss_(u / max(e * 1.5, .12)) * ss_((1 - u) / max(e * 1.5, .12))
        rb = -math.sin(math.pi * min(1, u / .25)) * 1.2 * (1 - min(1, u / .25))   # settle back
        return 0.0, door, rb, True, False
    if k == "CD1":
        return -CREEPX, .0, -math.sin(math.pi * min(1, u / .3)) * .8, True, False
    if k == "CR":
        x = -CREEPX + CREEPX * ss_(u)
        return x, 0.0, math.sin(math.pi * u) * 1.2, True, True
    if k in ("L", "QL", "CL"):
        return XOFF * u ** 2, 0.0, -math.sin(math.pi * min(1, u / .35)) * 1.6, True, True
    if k == "SKIP":
        return -XOFF + 2 * XOFF * u, 0.0, 0.0, True, True
    raise KeyError(k)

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
L1, L2 = os.environ.get("L1", "WHICH BUS"), os.environ.get("L2", "SKIPS ITS STOP?")
FQ = float(os.environ.get("FQ", "92"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34); F_BUS = font(TF_BOLD, 9)

ACC = (1.0, .80, .18)                          # sunflower yellow
Y_HI, Y, Y_LO = (1.0, .90, .45), (.99, .76, .14), (.80, .52, .05)
DARK = (.12, .11, .13)
GLASS = (.20, .27, .33)
WARM = (1.0, .86, .55)
CREAMW = (.96, .92, .84)
RED = (.86, .22, .18)

def tile_rect(g):
    return skia.Rect(g["cx"] - CWD / 2 + 5, g["cy"] - RH / 2 + 4, g["cx"] + CWD / 2 - 5, g["cy"] + RH / 2 - 4)

def static_layers():
    base = skia.Surface.MakeRaster(INFO)
    with base as c:
        c.drawImage(background(1000), 0, 0)
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 504, F_AX, ACC, .95)
        for r in range(NR):
            text(c, str(r + 1), X0 - 20, YTOP + (r + .5) * RH + 12, F_AX, ACC, .95, align="right")
        for g in G:
            R_ = tile_rect(g); ry = g["cy"] + GY
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 11, 11), skia.ClipOp.kIntersect, True)
            c.drawRect(R_, lin(0, R_.top(), 0, ry, [(.24, .22, .21), (.30, .27, .24)]))       # evening street wall
            # little lit windows of the buildings behind
            rr_ = np.random.default_rng(g["r"] * 7 + g["i"])
            for k in range(5):
                wx = R_.left() + 8 + k * 26 + rr_.uniform(-3, 3)
                c.drawRRect(rr(wx, R_.top() + 7, wx + 10, R_.top() + 17, 2), P_(WARM, .10 + .12 * rr_.random()))
            c.drawRect(skia.Rect(R_.left(), ry - 3, R_.right(), ry + 1), P_((.50, .47, .44), .9))      # kerb
            c.drawRect(skia.Rect(R_.left(), ry + 1, R_.right(), R_.bottom()), P_((.13, .12, .12)))     # road
            for xx in np.arange(R_.left() + 4, R_.right(), 22):
                c.drawRect(skia.Rect(xx, ry + 8, xx + 11, ry + 10), P_(CREAMW, .35))
            # bus stop sign by the front door
            sx = g["cx"] + g["face"] * SIGNX
            c.drawLine(sx, ry - 2, sx, ry - 56, S_((.70, .70, .72), 1, 2.4))
            c.drawRRect(rr(sx - 9, ry - 66, sx + 9, ry - 52, 3), P_(RED))
            c.drawRect(skia.Rect(sx - 9, ry - 61, sx + 9, ry - 57), P_(CREAMW))
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(R_, 11, 11), S_((.40, .36, .30), .55, 1.2))
    return base.makeImageSnapshot()

# bus in local coords: origin = middle of the bus at road level, front to +x, length 100
def draw_bus(c, wheel_a, door):
    c.drawRRect(rr(-50, -45, 50, -8, 7), lin(0, -45, 0, -8, [Y_HI, Y, Y_LO], [0, .45, 1]))   # body
    c.drawRRect(rr(-48, -47, 44, -43, 2.5), P_(Y_HI, .9))                                     # roof rim
    c.drawRect(skia.Rect(-50, -19, 50, -15), P_(CREAMW, .85))                                   # stripe
    # windows (warm cabin)
    for wx in (-44, -31, -18):
        c.drawRRect(rr(wx, -39, wx + 11, -25, 2), P_(WARM, .92))
        c.drawRRect(rr(wx, -39, wx + 11, -33, 2), P_((1, .95, .80), .5))
    c.drawRRect(rr(-4, -39, 10, -25, 2), P_(WARM, .92))
    # front door (two panels slide apart)
    dx0, dx1 = 26, 41
    c.drawRRect(rr(dx0, -40, dx1, -9, 1.5), P_((1, .93, .62)))             # lit doorway
    half = (dx1 - dx0) / 2; o = half * .85 * door
    c.drawRect(skia.Rect(dx0, -40, dx0 + half - o, -9), P_(GLASS))
    c.drawRect(skia.Rect(dx1 - half + o, -40, dx1, -9), P_(GLASS))
    c.drawLine(dx0 + half - o, -40, dx0 + half - o, -9, S_(DARK, .6, 1))
    # windscreen + destination sign
    c.drawRRect(rr(43, -40, 50, -21, 2), P_(GLASS))
    c.drawRRect(rr(13, -43, 23, -40, 1), P_((1, .66, .2)))
    c.drawCircle(48.5, -12, 2.4, P_((1, .95, .75)))                         # headlight
    c.drawRect(skia.Rect(-50, -14, -48, -10), P_(RED))                       # tail lamp
    c.drawRect(skia.Rect(-50, -10, 50, -7), P_(DARK))                        # skirt
    for wx in (-30, 32):
        c.drawCircle(wx, -7, 8, P_(DARK))
        c.drawCircle(wx, -7, 4.6, P_((.70, .70, .72)))
        for k in range(3):
            a = wheel_a + k * 2 * math.pi / 3
            c.drawLine(wx, -7, wx + 4.2 * math.cos(a), -7 + 4.2 * math.sin(a), S_(DARK, .9, 1.3))
        c.drawCircle(wx, -7, 1.4, P_(DARK))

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
            x, door, dip, vis, mv = state(g, t)
            if not vis: continue
            R_ = tile_rect(g); ry = g["cy"] + GY; fc = g["face"]
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(R_, 11, 11), skia.ClipOp.kIntersect, True)
            bx = g["cx"] + fc * x
            c.drawOval(skia.Rect(bx - 50 * SC, ry - 2, bx + 50 * SC, ry + 4), P_((0, 0, 0), .35))
            if abs(x) < XOFF - 1:
                # headlight beam on the road
                c.drawOval(skia.Rect(bx + fc * 50 * SC - 14, ry - 3, bx + fc * 50 * SC + 14, ry + 5) if fc > 0 else
                           skia.Rect(bx - 50 * SC - 14, ry - 3, bx - 50 * SC + 14, ry + 5), P_((1, .9, .6), .12))
            c.translate(bx, ry - 1); c.scale(fc * SC, SC)
            c.rotate(fc * 0 + dip)          # nose dip: positive rotates front (+x) downwards
            draw_bus(c, x / 7.0, door)
            c.restore()
        yb = 1566
        text(c, "Comment its letter + number", W / 2, yb - 4, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def pssh():
    n = int(.42 * SR); t = np.arange(n) / SR
    env = np.minimum(1, t * 80) * np.exp(-t * 9)
    return bp(_cr.standard_normal(n), 2500, 7000) * env * .10
def ding(f0):
    n = int(.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f0 * 2.01 * t) * np.exp(-t * 12)
    return s * np.minimum(1, t * 2000) * .5
def hum():
    n = int(.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (70 * t + 25 * t * t)) * np.sin(np.pi * t / .6) ** 2
    return s * .18
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(5 + (10 - g["r"]) // 2 + (g["i"] % 3), 261.63) * (1.06 if g["odd"] else 1.0)
        for te in g["stops"]:
            evs.append((te - .05, ("p", 0), g["cx"], .7))
            evs.append((te + .12, ("d", round(f0, 2)), g["cx"], .55))
        for te in g["starts"]:
            evs.append((te, ("h", 0), g["cx"], .6))
        for te in g["skips"]:
            evs.append((te - .3, ("h", 0), g["cx"], .6))
    allt = np.sort([e[0] % LOOP for e in evs])
    for (t0, key, x, gain) in evs:
        t0 %= LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if key not in SND:
            SND[key] = pssh() if key[0] == "p" else (hum() if key[0] == "h" else ding(key[1]))
        m.add(SND[key], t0, gain * .4 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless soft evening-city bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + (fr / 400) ** 2) * (fr > 50)
        bed = np.fft.irfft(X, n)
        ch += bed / np.abs(bed).max() * .025
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "buses; odd", ODD, "EV", [round(e, 2) for e in EV], "decoys", DEC, "XOFF", round(XOFF, 1))
    for e in EV:
        busy = sum(1 for g in G if state(g, e)[4])
        print(f"  at {e:.2f}: {busy}/{len(G)} moving")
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_buses.mp4"))
