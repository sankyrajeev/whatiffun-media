"""SPOT IT v3 (15:00, 2026-12-01): WHICH PUNCHING BAG / NEVER STOPS?
63 identical heavy punching bags (red leather, cream bands, amber stitching, brass chain + swivel) hanging in
GYM CEILING RAILS: 7 columns A-G x 9 rows, each row hung from its own dark steel beam.
Every bag is punched (a visible impact flash + jolt), swings big (18-26 deg, period 1.2-1.9 s with +-25% jitter,
random phase), its swing dies down, it HANGS STILL for 1.0-1.6 s, then is punched again (2 or 3 per loop).
DECOYS: at each of the odd one's moments ~5 bags are punched right after a rest, and ~5 are in the last tiny
wobbles before they hang still.
ONE bag (ODD) never stops: twice per loop, just as its swing has died down to a small wobble, it surges
straight back to a full swing in ~0.6 s with NO punch.  It never hangs still for the whole loop.
Rule type: NEVER STOPS.  Sound: soft chain clink at each swing end (pentatonic by row, panned by x,
density-normalised) + a leather thump on each punch; the odd bag's clink is a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_bags.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bags"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 8
CP = float(os.environ.get("CP", "108"))
RP = float(os.environ.get("RP", "120"))
Y0 = float(os.environ.get("Y0", "546"))       # beam line of row 1
SC = float(os.environ.get("SC", "1.0"))
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "5.4,10.6").split(",")]
AMIN, AMAX = float(os.environ.get("AMIN", "14")), float(os.environ.get("AMAX", "20"))
rng = np.random.default_rng(int(os.environ.get("SEED", "12011500")))

def col_x(i): return W / 2 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

NS = 3600
TT = np.arange(NS) / NS * LOOP

def cycle_wave(D, T0, A, tail):
    m = max(2, int(round(D / (T0 / 2))))
    n = int(round(D / LOOP * NS))
    u = np.arange(n) / n
    env = A * (tail + (1 - tail) * (1 - u) ** 1.3) if tail > 0 else A * (1 - u) ** 1.3
    return env * np.sin(np.pi * m * u)

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r)))
ODDG = [g for g in G if g["odd"]][0]
near = lambda g: abs(g["i"] - ODDG["i"]) <= 1 and abs(g["r"] - ODDG["r"]) <= 1
cand = [g for g in G if not g["odd"] and not near(g)]
perm = list(rng.permutation(len(cand)))
dec_re = [cand[j] for j in perm[:NDEC * len(EV)]]
dec_tail = [cand[j] for j in perm[NDEC * len(EV):2 * NDEC * len(EV)]]

def build(g, anchor=None, kind=None):
    jit = rng.uniform(.8, 1.25)
    T0 = rng.uniform(1.2, 1.9) / jit * .9
    n = int(rng.choice([2, 3], p=[.35, .65]))
    seg = LOOP / n
    th = np.zeros(NS)
    g["pushes"] = []
    if g["odd"]:
        for k in range(len(EV)):
            s0, s1 = EV[k - 1], EV[k]
            D = (s1 - s0) % LOOP
            w = cycle_wave(D, 1.5, 17.5, .24) * rng.choice([-1, 1])
            idx = (int(round(s0 / LOOP * NS)) + np.arange(len(w))) % NS
            th[idx] = w
    else:
        rests = [rng.uniform(1.0, 1.6) for _ in range(n)]
        off = rng.uniform(0, LOOP)
        if kind == "re": off = anchor + rng.uniform(-.15, .1)
        t = off
        for k in range(n):
            D = seg - rests[k]
            if kind == "tail" and k == 0: t = anchor - D + rng.uniform(-.1, .35)
            sgn = rng.choice([-1, 1])
            if g["i"] == 0: sgn = 1          # glove stays inside the frame
            if g["i"] == NC - 1: sgn = -1
            w = cycle_wave(D, T0, rng.uniform(AMIN, AMAX), 0) * sgn
            idx = (int(round((t % LOOP) / LOOP * NS)) + np.arange(len(w))) % NS
            th[idx] = w
            g["pushes"].append((t % LOOP, sgn))
            t += seg
    g["th"] = th

for g in G:
    if g in dec_re: build(g, EV[dec_re.index(g) % len(EV)], "re"); g["dec"] = "punched"
    elif g in dec_tail: build(g, EV[dec_tail.index(g) % len(EV)], "tail"); g["dec"] = "settling"
    else: build(g)

def angle(g, t):
    s = (t % LOOP) / LOOP * NS
    k = int(s) % NS; f = s - int(s)
    return g["th"][k] * (1 - f) + g["th"][(k + 1) % NS] * f

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH PUNCHING BAG", "NEVER STOPS?"
QS = 84
while font(TF_BOLD, QS).measureText(L1) + len(L1) > 880: QS -= 1
F_Q = font(TF_BOLD, QS)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1, .97, .9), (.95, .89, .77), (.70, .62, .48)
AMB_HI, AMB, AMB_LO = (1.0, .78, .40), (.90, .58, .20), (.66, .38, .12)
RED_HI, RED, RED_LO, RED_DK = (.95, .40, .30), (.80, .20, .14), (.50, .10, .07), (.30, .06, .04)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
STEEL_HI, STEEL, STEEL_LO = (.36, .33, .30), (.22, .20, .18), (.11, .10, .09)

# ---- bag sprite: origin = hook pivot, hangs down ----
S = 3
BW, BH = 60, 124                  # sprite box (scale 1): x -30..30, y -4..120
BAG_T, BAG_B, BAG_R = 30, 116, 20  # bag top/bottom y, half width
def make_bag():
    surf = skia.Surface(BW * S, BH * S)
    with surf as c:
        c.clear(skia.ColorTRANSPARENT)
        c.translate(BW * S / 2, 4 * S); c.scale(S, S)
        # chain: links from hook to swivel
        for k in range(4):
            y = 2 + k * 4.6
            if k % 2 == 0: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-2.2, y, 2.2, y + 6), 2.2, 2.2), S_(BRASS, 1, 1.5))
            else: c.drawLine(0, y, 0, y + 5, S_(BRASS_HI, 1, 1.8))
        c.drawCircle(0, 22, 3.2, S_(BRASS_HI, 1, 1.8))   # swivel ring
        # four straps fanning to the bag top
        for dx in (-17, -6, 6, 17):
            c.drawLine(0, 24, dx, BAG_T + 2, S_(BRASS_LO, 1, 1.6))
            c.drawLine(0, 24, dx * .98, BAG_T + 1.5, S_(BRASS, .8, .8))
        # bag body: long leather cylinder with a domed bottom
        body = skia.Path()
        body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-BAG_R, BAG_T, BAG_R, BAG_B), 6, 6))
        body2 = skia.Path(); body2.addRRect(skia.RRect.MakeRectXY(skia.Rect(-BAG_R, BAG_B - 30, BAG_R, BAG_B), BAG_R, 13))
        body = skia.Op(body, body2, skia.PathOp.kUnion_PathOp)
        c.drawPath(body, lin(-BAG_R, 0, BAG_R, 0, [RED_DK, RED_LO, RED, RED_HI, RED, RED_LO, RED_DK],
                               [0, .12, .33, .45, .62, .86, 1]))
        c.save(); c.clipPath(body, True)
        # dark leather top cap with a cream collar
        c.drawRect(skia.Rect(-BAG_R, BAG_T, BAG_R, BAG_T + 8), lin(-BAG_R, 0, BAG_R, 0, [(.10, .06, .04), (.30, .18, .11), (.10, .06, .04)]))
        c.drawRect(skia.Rect(-BAG_R, BAG_T + 8, BAG_R, BAG_T + 11.5), lin(-BAG_R, 0, BAG_R, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .42, .6, 1]))
        mid = BAG_T + 40
        # side seams (amber stitching)
        for sx in (-15, 15):
            for yy in np.arange(BAG_T + 14, BAG_B - 12, 4.2):
                c.drawLine(sx, yy, sx, yy + 2.2, S_(AMB, .7, .9))
        # gloss highlight
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-12, BAG_T + 13, -8, BAG_B - 14), 2, 2),
                    P_((1, .85, .75), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.2)))
        # bottom shading
        c.drawRect(skia.Rect(-BAG_R, BAG_B - 13, BAG_R, BAG_B), lin(-BAG_R, 0, BAG_R, 0, [(.10, .06, .04), (.30, .18, .11), (.10, .06, .04)]))
        c.drawRect(skia.Rect(-BAG_R, BAG_B - 16, BAG_R, BAG_B - 13), lin(-BAG_R, 0, BAG_R, 0, [CRM_LO, CRM_HI, CRM, CRM_LO], [0, .42, .6, 1]))
        c.restore()
        c.drawPath(body, S_(RED_DK, .9, 1.0))
    return surf.makeImageSnapshot()

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xa, xb = col_x(0) - CP / 2 + 8, col_x(NC - 1) + CP / 2 - 8
        for r in range(NR):
            y = row_y(r)
            # soft warm light pool on the wall under each beam
            c.drawRect(skia.Rect(xa, y, xb, y + RP - 6),
                       lin(0, y, 0, y + RP - 6, [(.16, .11, .08), (.075, .06, .05)]))
            c.drawRect(skia.Rect(xa, y - 7, xb, y + 3), lin(0, y - 7, 0, y + 3, [STEEL_HI, STEEL, STEEL_LO]))
            c.drawLine(xa, y - 7, xb, y - 7, S_((.5, .45, .38), .5, 1))
            for i in range(NC):
                x = col_x(i)
                c.drawRect(skia.Rect(x - 5, y + 1, x + 5, y + 5), P_(BRASS_LO))   # hook plate
                c.drawCircle(x, y + 5, 2.6, S_(BRASS, 1, 1.6))
    return s.makeImageSnapshot()

BAG = None
def draw_bag(c, g, t):
    th = angle(g, t)
    x, y = g["x"], g["y"] + 5
    c.save()
    c.translate(x, y)
    c.rotate(th)
    hit = None
    for (p, sgn) in g["pushes"]:
        dt = (t - p) % LOOP
        if dt < .2 or dt > LOOP - .14: hit = (dt if dt < 1 else dt - LOOP, sgn)
    if hit and hit[0] >= 0:
        dt = hit[0]
        sq = 1 - .09 * math.exp(-dt * 18)
        c.save(); c.translate(0, 72); c.scale(sq, 1 + (1 - sq) * .3); c.translate(0, -72)
        c.scale(SC / S, SC / S); c.drawImage(BAG, -BW * S / 2, -4 * S, SAMP); c.restore()
    else:
        c.scale(SC / S, SC / S); c.drawImage(BAG, -BW * S / 2, -4 * S, SAMP)
    c.restore()
    if hit:
        dt, sgn = hit
        # a boxing glove jabs in from the side (world coords), lands at dt = 0, pulls back
        reach = (-dt / .14) ** 1.5 if dt < 0 else (dt / .2)
        gx = x + sgn * (BAG_R + 17 + 30 * reach)
        gy = y + 70
        al = 1 - max(0, reach - .6) / .4
        draw_glove(c, gx, gy, sgn, max(0, min(1, al)))
        if dt >= 0:
            a = math.exp(-dt * 14)
            hx = x + sgn * (BAG_R + 2)
            for k in range(5):
                ang = math.radians(-60 + k * 30)
                r0, r1 = 14 + dt * 50, 22 + dt * 90
                c.drawLine(hx + sgn * r0 * math.cos(ang), gy + r0 * math.sin(ang),
                           hx + sgn * r1 * math.cos(ang), gy + r1 * math.sin(ang), S_(CRM_HI, .85 * a, 2.2))

def draw_glove(c, gx, gy, sgn, al):
    """glove fist faces -sgn (towards the bag)"""
    c.save(); c.translate(gx, gy); c.scale(sgn * 1.35, 1.35)
    pa = skia.Paint(AntiAlias=True, Alphaf=al)
    c.saveLayer(None, pa)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(6, -9, 22, 9), 3, 3), lin(0, -9, 0, 9, [CRM_HI, CRM, CRM_LO]))   # cuff
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-14, -13, 10, 12), 11, 11), lin(0, -13, 0, 12, [AMB_HI, AMB, AMB_LO]))  # fist
    c.drawOval(skia.Rect(-10, 2, 4, 13), lin(0, 2, 0, 13, [AMB, AMB_LO]))       # thumb
    c.drawLine(-9, -6, -9, 5, S_(AMB_LO, .6, 1.2))
    c.drawCircle(-6, -8, 3, P_((1, .95, .8), .35))
    c.restore(); c.restore()

BASE = None
def frame(f):
    global BASE, BAG
    if BASE is None: BASE = static_layer(); BAG = make_bag()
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
        for i in range(NC):
            text(c, LET[i], col_x(i), 516, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 112, row_y(r) + 58, F_AX, AMBER, .9)
        for g in G: draw_bag(c, g, t)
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
def clink(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.12 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 38) * .45 + .3 * np.sin(2 * np.pi * 2.41 * f * t + 1) * np.exp(-t * 60)
         + .15 * np.sin(2 * np.pi * 3.9 * f * t) * np.exp(-t * 90))
    s += bp(rg.standard_normal(n), 2500 * (1.08 if bright else 1), 7000) * np.exp(-t * 220) * .25
    return s * np.minimum(1, t * 4000)
def punch(seed):
    rg = np.random.default_rng(seed)
    n = int(.22 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (70 * t + 40 * (1 - np.exp(-t * 25)) / 25)) * np.exp(-t * 16) * .7
    slap = bp(rg.standard_normal(n), 300, 2200) * np.exp(-t * 70) * .45
    return (body + slap) * np.minimum(1, t * 3000)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        th = g["th"]; d = np.diff(np.concatenate([th, th[:1]]))
        sc = np.nonzero((np.sign(d) != np.sign(np.roll(d, 1))) & (np.abs(th) > 1.5))[0]
        for j in sc: ev.append((k, TT[j], min(1, abs(th[j]) / 20), "clink"))
        for (p, _) in g["pushes"]: ev.append((k, p, 1.0, "punch"))
    et = np.array([e[1] for e in ev])
    for k, t0, lv, kind in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .05) | (np.abs(et - t0) > LOOP - .05)).sum()))
        if kind == "clink":
            s = clink(k * 131 + int(t0 * 977), note(8 + (8 - g["r"]) // 2 + (g["i"] % 3), 220.0), g["odd"])
            m.add(s, t0, .40 * (.35 + .65 * lv) / dens, g["x"])
        else:
            m.add(punch(k * 17 + int(t0 * 31)), t0, .45 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 800) * .010
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "bags; odd", ODD, "headline size", QS)
    print("decoys punched:", [g["lab"] for g in dec_re], "settling:", [g["lab"] for g in dec_tail])
    still = lambda g, t: abs(angle(g, t)) < .5 and abs(angle(g, t + .1)) < .5
    print("fraction still", [round(np.mean([still(g, t) for g in G]), 2) for t in np.arange(0, 12, 1.0)])
    print("odd ever still?", any(still(ODDG, t) for t in np.arange(0, 12, 1 / 30)))
    print("odd max |amp| in 0.6 s before EV", [round(max(abs(angle(ODDG, t)) for t in np.arange(e - .6, e, .01)), 1) for e in EV])
    print("seam", max(abs(g["th"][0] - g["th"][-1]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_bags.mp4"))
