"""SPOT IT v3 (18:00, 2026-12-01): WHICH SHUTTER GOES / THROUGH THE FLOOR?
68 identical little shop fronts with roller shutters, in a BRICK-BOND MARKET STREET: 9 rows, alternately 8 and 7
shops, every other row shifted half a shop; each shop's own label (A1, F8...) on its fascia sign.
Every shutter rolls down, clangs onto the pavement (small bounce), stays shut, rolls up, stays open, non-stop
(3-4 cycles per loop, +-25% speed jitter, random phase).
DECOYS: at each of the odd one's moments ~5 shutters clang down (one with a big bounce) and ~5 start rolling up.
ONE shutter (ODD) passes through the pavement: twice per loop, instead of stopping at the ground, it keeps sliding
down THROUGH the pavement over the shop below for ~0.55 s, then pops back up to the ground.
Rule type: PASSES THROUGH.  Sound: a soft metal clang per landing (pentatonic by row, panned by x,
density-normalised) + a faint roll whirr; the odd one's clang is a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_shutters.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/shutters"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NR = 9
CP = float(os.environ.get("CP", "110"))
RP = float(os.environ.get("RP", "112"))
Y0 = float(os.environ.get("Y0", "498"))       # top of row 1
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.6,10.2").split(",")]
OVER = float(os.environ.get("OVER", "0.55"))   # how far below the ground the odd one goes (x opening height)
ODUR = float(os.environ.get("ODUR", "0.5"))
rng = np.random.default_rng(int(os.environ.get("SEED", "12011800")))

SW = 98                      # shop width
FAS, BOX, OH, PAV = 22, 9, 64, 11   # fascia, shutter box, opening height, pavement
def ncols(r): return 8 if r % 2 == 0 else 7
def col_x(i, r): return W / 2 + (i - (ncols(r) - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

NS = 3600
TT = np.arange(NS) / NS * LOOP
def idx_of(t): return int(round((t % LOOP) / LOOP * NS)) % NS

G = []
for r in range(NR):
    for i in range(ncols(r)):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i, r), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]
near = lambda g: abs(g["r"] - ODDG["r"]) <= 1 and abs(g["x"] - ODDG["x"]) < 1.6 * CP
cand = [g for g in G if not g["odd"] and not near(g)]
perm = list(rng.permutation(len(cand)))
dec_slam = [cand[j] for j in perm[:NDEC * len(EV)]]
dec_up = [cand[j] for j in perm[NDEC * len(EV):2 * NDEC * len(EV)]]

def schedule(k, L, jit, first="down"):
    """k cycles of (down, shut, up, open) normalised to length L; returns list of (phase, dur, extra)"""
    segs = []
    order = ["down", "shut", "up", "open"]
    if first == "up": order = ["up", "open", "down", "shut"]
    for _ in range(k):
        for ph in order:
            d = dict(down=rng.uniform(.55, .85), shut=rng.uniform(.45, 1.0), up=rng.uniform(.75, 1.1),
                     open=rng.uniform(.35, .9))[ph] / jit
            segs.append([ph, d])
    tot = sum(s[1] for s in segs)
    for s in segs: s[1] *= L / tot
    return segs

def render_segs(h, segs, t0, odd_over=False, bigb=False):
    t = t0
    for ph, d in segs:
        n = max(1, int(round(d / LOOP * NS)))
        u = np.arange(n) / n
        if ph == "down": v = .04 + .96 * u ** 1.7
        elif ph == "up": v = 1 - .96 * (u * u * (3 - 2 * u))
        elif ph == "open": v = np.full(n, .04)
        else:
            v = np.ones(n)
            tt = u * d
            if odd_over:
                m = tt < ODUR
                v[m] = 1 + OVER * np.sin(np.pi * tt[m] / ODUR) ** 1.0
                m2 = (tt >= ODUR) & (tt < ODUR + .16)
                v[m2] = 1 - .05 * np.sin(np.pi * (tt[m2] - ODUR) / .16)
            else:
                b = .16 if bigb else rng.uniform(.03, .07)
                m = tt < .2
                v[m] = 1 - b * np.sin(np.pi * tt[m] / .2)
                if bigb:
                    m2 = (tt >= .2) & (tt < .32)
                    v[m2] = 1 - .04 * np.sin(np.pi * (tt[m2] - .2) / .12)
        ix = (idx_of(t) + np.arange(n)) % NS
        h[ix] = v
        t += d
    return h

def first_time(segs, ph_name, nth=0):
    t = 0; c = 0
    for ph, d in segs:
        if ph == ph_name:
            if c == nth: return t
            c += 1
        t += d
    return None

def build(g, anchor=None, kind=None):
    jit = rng.uniform(.8, 1.25)
    h = np.zeros(NS)
    g["lands"] = []
    if g["odd"]:
        # two halves, each starting so that its first landing is at EV[k] with the pass-through
        for k in range(len(EV)):
            L = (EV[(k + 1) % len(EV)] - EV[k]) % LOOP
            segs = schedule(2, L, 1.0)
            # make sure the odd's shut phase is long enough for the overshoot
            segs[1][1] = max(segs[1][1], ODUR + .5)
            tot = sum(s[1] for s in segs); scale = L / tot
            for s in segs: s[1] *= scale
            # rotate: we want the half to begin at the landing (start of 'shut'), so put 'down' at the end
            segs = segs[1:] + segs[:1]
            render_segs(h, segs[:1], EV[k], odd_over=True)
            render_segs(h, segs[1:], EV[k] + segs[0][1])
            g["lands"].append(EV[k])
            g["lands"].append((EV[k] + sum(s[1] for s in segs[:-1]) + segs[-1][1] - 0) % LOOP)  # placeholder fixed below
        g["lands"] = []
    else:
        k = int(rng.choice([3, 4], p=[.5, .5]))
        first = "up" if kind == "up" else "down"
        segs = schedule(k, LOOP, jit, first)
        bigb = False
        if kind == "slam":
            t0 = anchor - first_time(segs, "shut") + rng.uniform(-.12, .1)
            bigb = dec_slam.index(g) % NDEC == 0
        elif kind == "up":
            t0 = anchor + rng.uniform(-.15, .1)
        else:
            t0 = rng.uniform(0, LOOP)
        # render; give the first landing the big bounce for one slam decoy per event
        t = t0
        first_shut = True
        for ph, d in segs:
            render_segs(h, [[ph, d]], t, bigb=(bigb and ph == "shut" and first_shut))
            if ph == "shut": first_shut = False
            t += d
    g["h"] = h
    # landings = times where h reaches 1 from below after a down stroke
    lands = []
    for j in range(NS):
        if h[j - 1] < .999 and h[j] >= .999 and h[j - 30] < .9: lands.append(TT[j])
    g["lands"] = lands
    ups = []
    for j in range(NS):
        if h[j - 1] >= .999 and h[j] < h[j - 1] - 1e-4 and h[(j + 3) % NS] < .9 and h[(j + 30) % NS] < .7: ups.append(TT[j])
    g["ups"] = ups

for g in G:
    if g in dec_slam: build(g, EV[dec_slam.index(g) // NDEC], "slam"); g["dec"] = "slam"
    elif g in dec_up: build(g, EV[dec_up.index(g) // NDEC], "up"); g["dec"] = "up"
    else: build(g)

def hval(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    return g["h"][k] * (1 - f) + g["h"][(k + 1) % NS] * f

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_B = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-Bold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH SHUTTER GOES", "THROUGH THE FLOOR?"
QS = 84
while max(font(TF_BOLD, QS).measureText(L1) + len(L1), font(TF_BOLD, QS).measureText(L2) + len(L2)) > 880: QS -= 1
F_Q = font(TF_BOLD, QS)
F_PCT = font(TF_BOLD, 38); F_LAB = font(TF_B, 19)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .9), (.93, .87, .75), (.64, .57, .45)
AMB_HI, AMB, AMB_LO = (1.0, .80, .44), (.90, .60, .22), (.62, .37, .12)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL_HI, WAL, WAL_LO = (.40, .26, .16), (.27, .17, .10), (.14, .09, .05)
STONE_HI, STONE, STONE_LO = (.42, .38, .33), (.30, .27, .23), (.17, .15, .13)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            y = row_y(r)
            # pavement strip under the whole row
            xa, xb = 104, W - 104
            yp = y + FAS + BOX + OH
            c.drawRect(skia.Rect(xa, yp, xb, yp + PAV), lin(0, yp, 0, yp + PAV, [STONE_HI, STONE, STONE_LO]))
            c.drawLine(xa, yp + .5, xb, yp + .5, S_((.6, .55, .47), .6, 1))
            for xx in np.arange(xa + 14, xb, 26):
                c.drawLine(xx, yp + 2, xx, yp + PAV - 1, S_(STONE_LO, .8, 1))
            for i in range(ncols(r)):
                x = col_x(i, r)
                x0, x1 = x - SW / 2, x + SW / 2
                # pillars + back wall
                c.drawRect(skia.Rect(x0, y, x1, yp), lin(x0, 0, x1, 0, [WAL_LO, WAL, WAL_HI, WAL, WAL_LO], [0, .1, .5, .9, 1]))
                # lit interior
                ix0, ix1, iy0 = x0 + 7, x1 - 7, y + FAS + BOX
                c.drawRect(skia.Rect(ix0, iy0, ix1, yp), lin(0, iy0, 0, yp, [(.98, .72, .34), (.80, .48, .18), (.45, .24, .09)]))
                for sy in (iy0 + 20, iy0 + 41):
                    c.drawRect(skia.Rect(ix0 + 3, sy, ix1 - 3, sy + 3), P_(WAL_LO, .85))
                    for bx in np.arange(ix0 + 7, ix1 - 8, 11):
                        hh = 9 + (int(bx * 7 + sy) % 3) * 3
                        c.drawRect(skia.Rect(bx, sy - hh, bx + 7, sy), P_(CRM if int(bx + sy) % 2 else AMB_HI, .55))
                c.drawRect(skia.Rect(ix0 + 18, yp - 22, ix1 - 18, yp), P_(WAL_LO, .7))   # counter
                # fascia sign
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 2, y, x1 + 2, y + FAS), 3, 3),
                            lin(0, y, 0, y + FAS, [WAL_HI, WAL, WAL_LO]))
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 2, y, x1 + 2, y + FAS), 3, 3), S_(BRASS, .75, 1.2))
                text(c, f"{LET[i]}{r + 1}", x, y + 17.5, F_LAB, CRM_HI, .95, spacing=1)
                # shutter box (roll housing)
                c.drawRect(skia.Rect(x0 + 3, y + FAS, x1 - 3, y + FAS + BOX),
                           lin(0, y + FAS, 0, y + FAS + BOX, [(.78, .74, .66), (.55, .51, .45), (.32, .29, .25)]))
    return s.makeImageSnapshot()

def draw_shutter(c, g, hv):
    x, y = g["x"], g["y"]
    x0, x1 = x - SW / 2 + 5, x + SW / 2 - 5
    top = y + FAS + BOX
    bot = top + OH * hv
    if bot - top < 1: return
    c.drawRect(skia.Rect(x0, top, x1, bot),
               lin(x0, 0, x1, 0, [(.60, .56, .50), (.86, .82, .74), (.95, .92, .85), (.80, .76, .68), (.56, .52, .46)],
                   [0, .2, .45, .75, 1]))
    # slat ribs scroll with the shutter (ribs fixed to the curtain, so they move with its bottom)
    off = (bot - top) % 5.5
    yy = bot - 6
    while yy > top:
        c.drawLine(x0, yy, x1, yy, S_((.40, .37, .33), .55, 1.1))
        c.drawLine(x0, yy + 1.4, x1, yy + 1.4, S_((1, .98, .93), .35, .8))
        yy -= 5.5
    # bottom bar + handle
    c.drawRect(skia.Rect(x0 - 1, bot - 5, x1 + 1, bot + 1), lin(0, bot - 5, 0, bot + 1, [BRASS_HI, BRASS, BRASS_LO]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 9, bot - 11, x + 9, bot - 6), 2, 2), P_(BRASS_LO, .9))
    # soft shadow line where it meets the box
    c.drawLine(x0, top + .5, x1, top + .5, S_((0, 0, 0), .35, 1.5))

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
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        late = []
        for g in G:
            hv = hval(g, t)
            if hv > 1.001: late.append((g, hv))
            else: draw_shutter(c, g, hv)
        for g, hv in late:      # through the pavement: drawn over the row below
            draw_shutter(c, g, hv)
        yb = 1556
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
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
def clang(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.18 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 30) * .35 + .25 * np.sin(2 * np.pi * 2.76 * f * t + 1) * np.exp(-t * 55)
         + .12 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 80))
    s += bp(rg.standard_normal(n), 1800 * (1.08 if bright else 1), 6500) * np.exp(-t * 140) * .3
    s += np.sin(2 * np.pi * (75 * t)) * np.exp(-t * 28) * .35
    return s * np.minimum(1, t * 4000)
def whirr(seed, dur):
    rg = np.random.default_rng(seed)
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(rg.standard_normal(n), 500, 2600) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 22 * t))) * .5
    env = np.minimum(1, t / .08) * np.minimum(1, (dur - t) / .15)
    return s * np.clip(env, 0, 1)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        for t0 in g["lands"]: ev.append((k, t0, "clang"))
        for t0 in g["ups"]: ev.append((k, t0, "whirr"))
    et = np.array([e[1] for e in ev if e[2] == "clang"])
    for k, t0, kind in ev:
        g = G[k]
        if kind == "clang":
            dens = math.sqrt(max(1, ((np.abs(et - t0) < .05) | (np.abs(et - t0) > LOOP - .05)).sum()))
            s = clang(k * 131 + int(t0 * 977), note(7 + (8 - g["r"]) // 2 + (g["i"] % 3), 220.0), g["odd"])
            m.add(s, t0, .42 / dens, g["x"])
        else:
            m.add(whirr(k * 17 + int(t0 * 31), .8), t0, .05, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 800) * .010
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "shutters; odd", ODD, "headline size", QS)
    print("decoys slam:", [g["lab"] for g in dec_slam], "up:", [g["lab"] for g in dec_up])
    print("odd below ground at", [round(t, 2) for t in np.arange(0, 12, 1 / 30) if hval(ODDG, t) > 1.08][:3], "...",
          "total s", round(sum(hval(ODDG, t) > 1.08 for t in np.arange(0, 12, 1 / 30)) / 30, 2))
    print("others max h", round(max(g["h"].max() for g in G if not g["odd"]), 3))
    print("moving fraction", [round(np.mean([abs(hval(g, t + .05) - hval(g, t)) > .005 for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("lands per shutter", np.mean([len(g["lands"]) for g in G]), "odd lands", [round(x, 2) for x in ODDG["lands"]])
    print("seam", max(abs(g["h"][0] - g["h"][-1]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_shutters.mp4"))
