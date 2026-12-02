"""SPOT IT v3 (13:00, 2026-12-02): WHICH FRIDGE / OPENS THE WRONG SIDE?
72 identical retro fridges (rounded cream bodies, a chrome handle on the right, a little brass badge; inside: a warm
amber light, two wire shelves, a milk bottle and a jar) in an APPLIANCE SHOWROOM: 8 columns A-H x 9 tiers, each tier a
dark walnut plinth with a brass edge; letters on top, numbers on the left.
Every fridge door is HINGED ON THE LEFT: it swings open towards the left (the light comes on), holds, and thuds shut,
3-4 times per loop, ±25% timing jitter, random phase.  ONE fridge (ODD) twice per loop, for 0.6 s, swings open from the
RIGHT side instead (the handle side) and snaps shut.  At those moments 5 DECOYS do a quick 0.6 s peek from the left.
Rule type: WRONG WAY (opens from the wrong side).
Sound: a soft rubber-seal pop on each opening + a muffled thud on each closing (pentatonic by tier, panned by x,
density-normalised) over a quiet fridge hum; the odd fridge's wrong-side pop is a touch brighter.  12 s seamless loop.
Reproduce: python3 spot_fridges.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/fridges"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFGH"
NC, NR = 8, 9
CP = float(os.environ.get("CP", "106"))
RP = float(os.environ.get("RP", "108"))
FW = float(os.environ.get("FW", "80"))       # fridge width
FH = float(os.environ.get("FH", "98"))       # fridge height
Y0 = 592.0                                   # centre of tier 1
PCT = int(os.environ.get("PCT", "7"))
ODD = (os.environ.get("OL", "C"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.7,9.9").split(",")]   # start of the odd one's wrong-side opens
QD = 0.6                                                               # quick open-close length
rng = np.random.default_rng(int(os.environ.get("SEED", "1202")))

def col_x(i): return W / 2 + 12 + (i - (NC - 1) / 2) * CP
def row_y(r): return Y0 + r * RP

def ease_out(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def ease_in(u): u = min(1, max(0, u)); return u ** 2

# event: (start, open_dur, hold, close_dur, max_deg, side)  side +1 = hinge left (legal), -1 = hinge right (wrong)
def prof(ev, t):
    s, to, h, tc, amax, side = ev
    d = (t - s) % LOOP
    tot = to + h + tc + .22
    if d >= tot: return 0.0
    if d < to: return amax * ease_out(d / to)
    if d < to + h: return amax * (1 - .03 * math.sin(math.pi * (d - to) / max(h, 1e-3)))
    if d < to + h + tc: return amax * (1 - ease_in((d - to - h) / tc))
    u = (d - to - h - tc) / .22                         # rebound after the thud
    return 5.0 * math.sin(math.pi * u) * (1 - u)

G = []
for i in range(NC):
    for r in range(NR):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i), y=row_y(r), ev=[]))
ODDG = [g for g in G if g["odd"]][0]

def fits(evs, s, L):
    for e in evs:
        L2 = e[1] + e[2] + e[3] + .22
        for a, la, b in ((s, L, e[0]), (e[0], L2, s)):
            d = (b - a) % LOOP
            if d < la + .25: return False
    return True

# decoys first (quick legal peeks at the odd moments)
cand = [g for g in G if not g["odd"] and not (abs(g["x"] - ODDG["x"]) < 1.5 * CP and abs(g["y"] - ODDG["y"]) < 1.5 * RP)]
for n, j in enumerate(rng.permutation(len(cand))[:NDEC * len(EV)]):
    g = cand[j]; e = EV[n % len(EV)] + rng.uniform(-.12, .12)
    g["ev"].append((e, .22, .08, .2, rng.uniform(70, 88), 1)); g["dec"] = True
for e in EV:
    ODDG["ev"].append((e, .22, .08, .2, 84.0, -1))
for g in G:
    sp = rng.uniform(.75, 1.25)
    want = int(rng.integers(3, 5)) - (1 if g.get("dec") or g["odd"] else 0)
    tries = 0
    while want > 0 and tries < 400:
        tries += 1
        to, h, tc = .32 * sp, rng.uniform(.35, 1.4) * sp, .38 * sp
        amax = rng.uniform(88, 104)
        L = to + h + tc + .22
        s = rng.uniform(0, LOOP)
        if g["odd"] or g.get("dec"):   # keep their ordinary openings away from the odd moments
            if min(min((s - e) % LOOP, (e - s) % LOOP) for e in EV) < 1.2 + L: continue
        if fits(g["ev"], s, L):
            g["ev"].append((s, to, h, tc, amax, 1)); want -= 1

def door(g, t):
    best, side = 0.0, 1
    for ev in g["ev"]:
        a = prof(ev, t)
        if a > best: best, side = a, ev[5]
    return best, side

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def rad(cx, cy, r, cols, alphas, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH FRIDGE OPENS"), os.environ.get("L2", "THE WRONG SIDE?")
F_Q = font(TF_BOLD, 78)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.95, .89, .77), (.78, .69, .54)
AMB_HI, AMB, AMB_LO = (1.0, .80, .45), (.92, .62, .25), (.62, .36, .12)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
CHROME, CHROME_HI = (.70, .68, .64), (1, 1, .97)
WAL = (.30, .17, .09)

def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        x0, x1 = col_x(0) - CP / 2 + 6, col_x(NC - 1) + CP / 2 - 6
        for r in range(NR):
            yb = row_y(r) + FH / 2
            # tier plinth: walnut band with a brass edge
            c.drawRect(skia.Rect(x0, yb, x1, yb + 9), lin(0, yb, 0, yb + 9, [(.30, .18, .10), (.14, .08, .05)]))
            c.drawLine(x0, yb + .5, x1, yb + .5, S_(BRASS, .8, 1.6))
            # soft wall glow behind each tier
        for r in range(NR):
            text(c, str(r + 1), col_x(0) - CP / 2 - 6, row_y(r) + 11, F_AX, AMBER, .9, align="right")
        for g in G:
            x, y = g["x"], g["y"]
            c.drawRRect(rr(x - FW / 2 + 3, y - FH / 2 + 5, x + FW / 2 + 5, y + FH / 2 + 3, 12), P_((0, 0, 0), .45))
    return s.makeImageSnapshot()

def interior(c, x, y, glow):
    x0, y0, x1, y1 = x - FW / 2 + 5, y - FH / 2 + 5, x + FW / 2 - 5, y + FH / 2 - 7
    c.drawRRect(rr(x0, y0, x1, y1, 8), lin(0, y0, 0, y1, [(1, .93, .72), AMB_HI, AMB], [0, .45, 1]))
    c.drawRRect(rr(x0, y0, x1, y1, 8), rad(x, y0 + 6, FW * .8, [(1, 1, .9), (1, .9, .6)], [.55 * glow, 0]))
    for k, fy in enumerate((y0 + (y1 - y0) * .36, y0 + (y1 - y0) * .66)):
        c.drawLine(x0 + 2, fy, x1 - 2, fy, S_((.55, .40, .22), .9, 2.4))
    # milk bottle + jar on the shelves
    by = y0 + (y1 - y0) * .36
    c.drawRRect(rr(x - 22, by - 24, x - 10, by - 1, 4), P_(CRM_HI)); c.drawRect(skia.Rect(x - 20, by - 28, x - 12, by - 23), P_((.75, .2, .14)))
    c.drawRRect(rr(x + 4, by - 15, x + 20, by - 1, 3), P_((.78, .25, .14))); c.drawRect(skia.Rect(x + 3, by - 19, x + 21, by - 14), P_(BRASS))
    by2 = y0 + (y1 - y0) * .66
    c.drawOval(skia.Rect(x - 18, by2 - 13, x + 2, by2 - 1), P_((.98, .75, .25)))
    c.drawRRect(rr(x + 6, by2 - 18, x + 18, by2 - 1, 3), P_((.55, .72, .45)))
    c.drawRect(skia.Rect(x0, y1 - 14, x1, y1), P_((.88, .80, .64)))

def body(c, x, y):
    x0, y0, x1, y1 = x - FW / 2, y - FH / 2, x + FW / 2, y + FH / 2
    c.drawRRect(rr(x0, y0, x1, y1, 13), lin(x0, 0, x1, 0, [CRM_LO, CRM, CRM_HI, CRM_LO], [0, .3, .6, 1]))
    c.drawRRect(rr(x0, y0, x1, y1, 13), S_((.4, .3, .2), .5, 1.2))
    # kick plate
    c.drawRect(skia.Rect(x0 + 6, y1 - 7, x1 - 6, y1 - 1), P_((.25, .2, .16)))

def door_face(c, pts, inner, lit):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close()
    if inner:
        c.drawPath(p, P_((.90, .86, .76)))
    else:
        xa, xb = min(q[0] for q in pts), max(q[0] for q in pts)
        c.drawPath(p, lin(xa, 0, xb + 1, 0, [CRM_HI, CRM, CRM_LO]))
    c.drawPath(p, S_((.38, .28, .18), .6, 1.3))

def draw_fridge(c, g, t):
    x, y = g["x"], g["y"]
    a, side = door(g, t)
    body(c, x, y)
    th = math.radians(a)
    open_amt = min(1, a / 25)
    if a > .5:
        interior(c, x, y, open_amt)
    # door: hinge at x_h, free edge at x_h + side * Wd * cos(th); free edge grows a little as it comes towards us
    Wd = FW - 2
    xh = x - side * Wd / 2
    xf = xh + side * Wd * math.cos(th)
    grow = 1 + .16 * math.sin(th)
    yt, yb = y - FH / 2 + 1, y + FH / 2 - 1
    hh = (yb - yt) / 2
    ft, fb = y - hh * grow, y + hh * grow
    pts = [(xh, yt), (xf, ft), (xf, fb), (xh, yb)]
    inner = math.cos(th) < 0
    if a < .5:
        c.drawRRect(rr(x - FW / 2 + 1, yt, x + FW / 2 - 1, yb, 12), lin(x - FW / 2, 0, x + FW / 2, 0, [CRM_HI, CRM, CRM_LO], [0, .55, 1]))
        c.drawRRect(rr(x - FW / 2 + 1, yt, x + FW / 2 - 1, yb, 12), S_((.38, .28, .18), .6, 1.3))
    else:
        # door edge thickness (seen side-on)
        tk = 7 * math.sin(th)
        edge = [(xf, ft), (xf - side * tk * (-1 if inner else 1) * 0, ft), (xf + side * tk * .0, fb)]
        door_face(c, pts, inner, open_amt)
        c.drawLine(xf, ft + 4, xf, fb - 4, S_(CRM_LO, 1, max(1.5, tk)))
        # light spill on the door's leading edge
        c.drawPath(skia.Path().addPoly(pts, True), P_((1, .8, .45), .10 * open_amt))
    # handle: on the door, near the right side of the closed fridge (u from hinge)
    u = .86 if side > 0 else .14
    hx = xh + side * Wd * u * math.cos(th)
    gr = 1 + .16 * math.sin(th) * u
    if not (a > .5 and math.cos(th) < .05 and side > 0):
        c.drawLine(hx, y - 26 * gr, hx, y + 6 * gr, S_((.25, .22, .2), .5, 6))
        c.drawLine(hx, y - 26 * gr, hx, y + 6 * gr, S_(CHROME, 1, 5))
        c.drawLine(hx - 1, y - 24 * gr, hx - 1, y + 2 * gr, S_(CHROME_HI, .9, 1.6))
    if a < .5 or math.cos(th) > .3:
        # brass badge on the door top
        bx = xh + side * Wd * .5 * math.cos(th)
        c.drawRRect(rr(bx - 9 * math.cos(th), y - FH / 2 + 10, bx + 9 * math.cos(th), y - FH / 2 + 15, 2), P_(BRASS))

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
        for i in range(NC):
            text(c, LET[i], col_x(i), 522, F_AX, AMBER, .9)
        for g in G: draw_fridge(c, g, t)
        yb = 1568
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1640, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def pop(f0, bright=False):        # rubber seal letting go
    n = int(.09 * SR); t = np.arange(n) / SR
    f = f0 * (1.05 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t * (1 + .25 * np.exp(-t * 60))) * np.exp(-t * 55)
    s += bp(_cr.standard_normal(n), 900 if not bright else 1100, 3500) * np.exp(-t * 120) * .35
    return s * np.minimum(1, t * 3000)
def shut(f0):                     # muffled door thud
    n = int(.16 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f0 * .35) * t) * np.exp(-t * 32) * 1.2
    s += bp(_cr.standard_normal(n), 120, 900) * np.exp(-t * 70) * .6
    s += .3 * np.sin(2 * np.pi * f0 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t * 2500)
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(4 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 262.0)
        for ev in g["ev"]:
            s, to, h, tc = ev[:4]
            evs.append((s % LOOP, "pop", f0, g["odd"] and ev[5] < 0, g["x"]))
            evs.append(((s + to + h + tc) % LOOP, "shut", f0, False, g["x"]))
    allt = np.sort([e[0] for e in evs])
    for (t0, kind, f0, br, x) in evs:
        key = (kind, round(f0, 1), br)
        if key not in SND: SND[key] = pop(f0, br) if kind == "pop" else shut(f0)
        dens = np.searchsorted(allt, t0 + .05) - np.searchsorted(allt, t0 - .05)
        m.add(SND[key], t0, (.55 if kind == "pop" else .8) / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    tt = np.arange(n) / SR
    hum = (.010 * np.sin(2 * np.pi * 100 * tt) + .006 * np.sin(2 * np.pi * 200 * tt))
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 80, 500) * .018 + hum
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "fridges; odd", ODD, "events", [round(e[0], 2) for e in ODDG["ev"]], [e[5] for e in ODDG["ev"]])
    print("decoys:", [g["lab"] for g in G if g.get("dec")])
    print("opens per fridge", np.bincount([len(g["ev"]) for g in G]))
    for e in EV:
        tm = e + .3
        print("at", e, "doors moving/open:", sum(1 for g in G if door(g, tm)[0] > 2), "/", len(G))
    frac = np.mean([[door(g, f / 10)[0] > 2 for g in G] for f in range(120)])
    print("avg fraction open", round(frac, 2))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_fridges.mp4"))
