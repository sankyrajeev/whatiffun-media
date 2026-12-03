"""SPOT IT v3 (18:00, 2026-12-03): WHICH PIGGY BANK / SPITS IT BACK OUT?
64 identical pink piggy banks (brass coin slot, snout, curly tail) on PAIRED SHELF BAYS: 8 columns A-H in facing
pairs (A faces B, C faces D, ...) x 8 walnut shelves.  Brass coins keep dropping from behind the shelf above, flipping
as they fall, and slide into each pig's slot; every pig hops on each coin and waddles all the time (random phase,
+-25% speed).  Some coins clink off a pig's back first, bounce up and then drop in (legal).  ONE pig (ODD) SPITS IT
BACK OUT: twice per loop its coin goes all the way in - and 0.2 s later shoots back up out of the slot and away.
At those moments 5 decoys have a coin bounce off their back.  Rule type: BOUNCES BACK / SPITS OUT.
Sound: a clink per coin in (pentatonic by row, panned by x), a tink for a bounce, a soft thump per hop; the odd
one's spit-out is the same clink a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_piggybanks.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/pig"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
PIN = float(os.environ.get("PIN", "106"))   # spacing inside a facing pair
PGAP = float(os.environ.get("PGAP", "100"))  # spacing between pairs
RP = float(os.environ.get("RP", "117"))
SC = float(os.environ.get("SC", "0.95"))
Y0 = float(os.environ.get("Y0", "648"))      # feet line of row 1
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.3,10.9").split(",")]
PB = float(os.environ.get("PB", "0.10"))     # share of random coins that bounce first
rng = np.random.default_rng(int(os.environ.get("SEED", "1803")))

SPAN = 4 * PIN + 3 * PGAP
def col_x(i): return 566 - SPAN / 2 + (i // 2) * (PIN + PGAP) + (i % 2) * PIN
def row_y(r): return Y0 + r * RP

FALL = .40      # visible fall time
SLIDE = .07
HOP = .30
G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r),
                      face=1 if i % 2 == 0 else -1))
ODDG = [g for g in G if g["odd"]][0]

# pig local geometry (facing +1, feet at 0)
SLOT_X, SLOT_Y = -3, -56
def slot_world(g, dy=0.0): return g["x"] + SLOT_X * g["face"] * SC, g["y"] + SLOT_Y * SC + dy
def ytop(g): return g["y"] - RP + 20   # just under the shelf above (and its brackets)

def coin_times(n, sp, fixed=()):
    """n landing times on the loop, at least 1.05*sp apart, including fixed ones"""
    for _ in range(40000):
        ts = list(fixed) + list(rng.uniform(0, LOOP, n - len(fixed)))
        s = np.sort(np.array(ts) % LOOP)
        gaps = np.diff(np.concatenate([s, [s[0] + LOOP]]))
        if gaps.min() > .9 * sp: return list(s)
    raise RuntimeError("no times")

cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3]
rng.shuffle(cand)
dec = cand[:NDEC * len(EV)]
BOUNCE_PRE = .56    # a bouncing coin first touches the back this long before it lands in the slot
SPIT_D, SPIT_T = .30, .56   # the odd coin pops back out this long after it went in, and flies this long
HOPA = float(os.environ.get("HOPA", "24"))
for g in G:
    sp = rng.uniform(.8, 1.25); g["sp"] = sp
    n = int(round(LOOP / (1.55 * sp)))
    coins = []
    if g["odd"]:
        lands = [e - SPIT_D for e in EV]
        ts = coin_times(n, sp, lands)
        for t in ts:
            coins.append(dict(t=t, kind="spit" if min(abs((t - l + 6) % 12 - 6) for l in lands) < 1e-6 else "in"))
    elif g in dec:
        e = EV[dec.index(g) % len(EV)]
        # contact with the back right around the odd one's pop, so both coins are in the air together
        land = e + rng.uniform(-.12, .12) + BOUNCE_PRE
        ts = coin_times(n, sp, [land])
        for t in ts:
            coins.append(dict(t=t, kind="bounce" if abs(t - land % LOOP) < 1e-6 else "in"))
    else:
        ts = coin_times(n, sp)
        for t in ts:
            coins.append(dict(t=t, kind="bounce" if rng.uniform() < PB else "in"))
    for cn in coins:
        cn["spin"] = rng.uniform(2.5, 4) * (1 if rng.uniform() < .5 else -1)
        cn["H"] = rng.uniform(46, 54)
    g["coins"] = coins
    # continuous waddle: integer cycles per loop
    g["wc"] = int(rng.integers(5, 9)) * (1 if rng.uniform() < .5 else -1)
    g["wp"] = rng.uniform(0, 6.28)
    g["tc"] = int(rng.integers(6, 11)); g["tp"] = rng.uniform(0, 6.28)

def dl(t, t0):
    """signed time from t0, wrapped to [-6, 6)"""
    return (t - t0 + LOOP / 2) % LOOP - LOOP / 2

def hop_events(cn):
    ev = [(cn["t"], 1.0)]
    if cn["kind"] == "bounce": ev.append((cn["t"] - BOUNCE_PRE, .6))
    if cn["kind"] == "spit": ev += [(cn["t"] + SPIT_D, .8), (cn["t"] + SPIT_D + SPIT_T, .55)]
    return ev

def hop_dy(g, t):
    dy, sq = 0.0, 0.0
    for cn in g["coins"]:
        for t0, amp in hop_events(cn):
            d = dl(t, t0)
            if 0 <= d < HOP:
                u = d / HOP
                dy -= HOPA * amp * math.sin(math.pi * u)
                sq += amp * max(0, 1 - d / .12)
    return dy, sq

CR = 15.0   # coin radius
def coin_state(g, cn, t):
    """returns (x, y, spin_angle, free) in world coords or None; free coins may fly over the row above"""
    sx, sy = slot_world(g)
    yt = ytop(g)
    tl = cn["t"]
    d = dl(t, tl)
    k = cn["kind"]
    if k == "bounce":
        tb = tl - BOUNCE_PRE
        bx = sx + 20 * g["face"] * SC
        db = dl(t, tb)
        if -FALL <= db < 0:
            u = (db + FALL) / FALL
            return bx, yt + (sy - CR + 4 - yt) * u * u, cn["spin"] * (1 - u) * 6, False
        if 0 <= db < BOUNCE_PRE:
            u = db / BOUNCE_PRE
            x = bx + (sx - bx) * u
            y = sy - CR + 4 - cn["H"] * 4 * u * (1 - u)
            return x, y, cn["spin"] * 3 * math.sin(math.pi * u), True
    elif -FALL <= d < 0:
        u = (d + FALL) / FALL
        return sx, yt + (sy - CR + 4 - yt) * u * u, cn["spin"] * (1 - u) * 6, False
    if 0 <= d < SLIDE + .02:
        return sx, sy - CR + 4 + (2 * CR) * d / SLIDE, 0, False
    if k == "spit":
        ds = d - SPIT_D
        if 0 <= ds < SPIT_T:
            u = ds / SPIT_T
            _, sy2 = slot_world(g, hop_dy(g, t)[0])
            y = sy2 + CR + 2 - (cn["H"] + CR + 2) * math.sin(math.pi * u)
            return sx, y, cn["spin"] * 4 * u, True
    return None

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
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH PIGGY BANK"), os.environ.get("L2", "SPITS IT BACK OUT?")
F_Q = font(TF_BOLD, float(os.environ.get("FQ", "82")))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

PINK_HI, PINK, PINK_LO = (1.0, .80, .82), (.95, .62, .67), (.70, .38, .45)
SNOUT, SNOUT_LO = (.98, .55, .62), (.62, .26, .34)
BRASS, BRASS_HI, BRASS_LO = (.86, .68, .34), (1, .91, .60), (.52, .38, .16)
WAL, WAL_HI = (.30, .19, .11), (.50, .34, .20)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            text(c, str(r + 1), 132, row_y(r) - 22, F_AX, AMBER, .9, align="right")
        for r in range(NR):
            sy = row_y(r) + 1
            for p in range(4):
                x0 = col_x(2 * p) - 52 * SC; x1 = col_x(2 * p + 1) + 52 * SC
                c.drawRRect(rr(x0, sy, x1, sy + 9, 2), lin(0, sy, 0, sy + 9, [WAL_HI, WAL]))
                c.drawLine(x0, sy + .6, x1, sy + .6, S_((.78, .58, .35), .6, 1))
                for bx in (x0 + 16, x1 - 16):
                    c.drawRect(skia.Rect(bx - 2, sy + 9, bx + 2, sy + 17), P_(BRASS_LO, .9))
    return s.makeImageSnapshot()

def draw_pig(c, g, t):
    dy, sq = hop_dy(g, t)
    ph = 2 * math.pi * g["wc"] * t / LOOP + g["wp"]
    tilt = 7.5 * math.sin(ph)
    c.save(); c.translate(g["x"] + 5 * math.cos(ph), g["y"] + 1); c.scale(SC * g["face"], SC)
    # shadow on the shelf
    sh = 1 - min(1, -dy / 20) * .5
    c.drawOval(skia.Rect(-36 * sh, -3, 36 * sh, 3), P_((0, 0, 0), .45 * sh))
    c.translate(0, dy)
    c.rotate(tilt)
    c.scale(1 + .07 * sq, 1 - .09 * sq)
    # legs (back pair darker)
    for lx, dark in ((-20, 1), (16, 1), (-27, 0), (23, 0)):
        col = PINK_LO if dark else PINK
        c.drawRRect(rr(lx - 5, -16, lx + 5, 0, 3), lin(0, -16, 0, 0, [col, mixc(col, (0, 0, 0), .25)]))
        c.drawRRect(rr(lx - 5, -4, lx + 5, 0, 2), P_(mixc(col, (.2, .1, .1), .5)))
    # tail curl
    tw = 3 * math.sin(2 * math.pi * g["tc"] * t / LOOP + g["tp"])
    p = skia.Path(); p.moveTo(-40, -34); p.cubicTo(-50, -40 + tw, -54, -28, -48, -27); p.cubicTo(-43, -26, -45, -35 - tw, -52, -36)
    c.drawPath(p, S_(PINK_LO, 1, 2.6))
    # body
    c.drawOval(skia.Rect(-42, -58, 40, -12), rad(-10, -46, 52, [PINK_HI, PINK, PINK_LO], [1, 1, 1], [0, .55, 1]))
    c.drawOval(skia.Rect(-42, -58, 40, -12), S_(PINK_LO, .8, 1.2))
    c.drawOval(skia.Rect(-26, -55, 4, -44), P_((1, 1, 1), .25))
    # ear (back) + head bump
    ear = skia.Path(); ear.moveTo(16, -52); ear.lineTo(27, -66); ear.lineTo(30, -49); ear.close()
    c.drawPath(ear, P_(PINK_LO));
    ear2 = skia.Path(); ear2.moveTo(20, -51); ear2.lineTo(30, -63); ear2.lineTo(33, -48); ear2.close()
    c.drawPath(ear2, lin(20, -63, 33, -48, [PINK_HI, PINK]))
    # snout
    c.drawOval(skia.Rect(36, -44, 48, -24), lin(36, 0, 48, 0, [SNOUT_LO, SNOUT, PINK_HI]))
    c.drawOval(skia.Rect(36, -44, 48, -24), S_(SNOUT_LO, .9, 1))
    for ny in (-38, -30):
        c.drawOval(skia.Rect(41.5, ny - 2.2, 44.5, ny + 2.2), P_((.35, .12, .16)))
    # eye + cheek
    c.drawCircle(28, -41, 2.6, P_((.08, .05, .05)))
    c.drawCircle(28.8, -41.8, .9, P_((1, 1, 1), .9))
    c.drawOval(skia.Rect(22, -34, 32, -28), P_((1, .45, .5), .35))
    # coin slot
    c.drawRRect(rr(SLOT_X - 15, SLOT_Y - 3, SLOT_X + 15, SLOT_Y + 3, 3), P_((.18, .07, .09)))
    c.drawRRect(rr(SLOT_X - 16.5, SLOT_Y - 4.5, SLOT_X + 16.5, SLOT_Y + 4.5, 4), S_(BRASS, 1, 1.6))
    c.restore()
    return dy

def mixc(a, b, u): return tuple(a[k] * (1 - u) + b[k] * u for k in range(3))

def draw_coin(c, x, y, ang, a=1.0):
    R = CR
    w = max(1.6, R * abs(math.cos(ang)))
    c.drawOval(skia.Rect(x - w, y - R, x + w, y + R), lin(x - w, y - R, x + w, y + R, [BRASS_HI, BRASS, BRASS_LO]))
    c.drawOval(skia.Rect(x - w, y - R, x + w, y + R), S_(BRASS_LO, a, 1.3))
    if w > 5:
        c.drawOval(skia.Rect(x - w * .62, y - R * .62, x + w * .62, y + R * .62), S_(BRASS_HI, .7, 1))

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462, 31), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i), 530, F_AX, AMBER, .9)
        DY = {}
        for g in G:
            DY[g["lab"]] = draw_pig(c, g, t)
        for g in G:
            _, sy = slot_world(g, DY[g["lab"]])
            top = ytop(g) - 1 if g["r"] > 0 else 545
            for cn in g["coins"]:
                st = coin_state(g, cn, t)
                if not st: continue
                c.save(); c.clipRect(skia.Rect(g["x"] - 80, (top - 22 if g["r"] > 0 else 545) if st[3] else top, g["x"] + 80, sy + .5))
                draw_coin(c, st[0], st[1], st[2])
                c.restore()
        yb = 1562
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
def clink(f0, bright=False, dur=.45):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1.03 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    s += .45 * np.sin(2 * np.pi * f * 2.41 * t) * np.exp(-t * 16) * (1.4 if bright else 1.0)
    s += .2 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 30)
    s += bp(_cr.standard_normal(n), 2500, 8000) * np.exp(-t * 260) * .3
    return s * np.minimum(1, t * 4000)
def tink(f0):
    n = int(.18 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * 1.5 * t) * np.exp(-t * 30) + bp(_cr.standard_normal(n), 3000, 9000) * np.exp(-t * 300) * .4)
def thump():
    n = int(.2 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t * 28)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(7 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 261.63)
        for cn in g["coins"]:
            evs.append((cn["t"], "clink", f0, False, g["x"]))
            evs.append((cn["t"] + .02, "thump", 0, False, g["x"]))
            if cn["kind"] == "bounce": evs.append(((cn["t"] - BOUNCE_PRE) % LOOP, "tink", f0, False, g["x"]))
            if cn["kind"] == "spit":
                evs.append(((cn["t"] + SPIT_D) % LOOP, "spit", f0, True, g["x"]))
                evs.append(((cn["t"] + SPIT_D + SPIT_T) % LOOP, "clink", f0, False, g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] in ("clink", "spit")])
    for (t0, kind, p, br, x) in evs:
        key = (kind, p, br)
        if key not in SND:
            SND[key] = {"clink": lambda: clink(p), "spit": lambda: clink(p, True), "tink": lambda: tink(p),
                        "thump": thump}[kind]()
        dens = np.searchsorted(allt, t0 + .08) - np.searchsorted(allt, t0 - .08)
        gain = {"clink": .22, "spit": .22, "tink": .10, "thump": .05}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0 % LOOP, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    room = bp(rg.standard_normal(n), 150, 900) * .006
    m.L += room; m.R += room
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "pigs; odd", ODD, "EV", EV)
    print("decoys:", [g["lab"] for g in dec])
    print("coins per pig", np.bincount([len(g["coins"]) for g in G]))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_piggybanks.mp4"))
