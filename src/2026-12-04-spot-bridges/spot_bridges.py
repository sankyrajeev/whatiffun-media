"""SPOT IT v3 (13:00, 2026-12-04): WHICH BRIDGE LIFTS / THE WRONG WAY?
63 identical drawbridges (cream lift tower with an amber roof and a lamp, walnut-and-amber deck leaf with a brass rail,
dark stone banks, a canal of dark water) in STAGGERED CANAL ROWS: 7 columns A-G x 9 canals, every tower on the LEFT
bank, alternate rows shifted +-14 px like brickwork.
Every bridge lifts its leaf from the TOWER end (hinge at the tower, the far tip rises ~70-78 deg), holds, and drops
back with a thunk and a small bounce: 3-4 lifts per loop, ±25% speed, random phase; the tower lamp glows while up.
ONE bridge (ODD) twice per loop, for ~0.55 s, lifts the WRONG WAY: hinge at the FAR bank, its tower end rises.
At those moments 5 DECOYS per moment do a quick legal lift, mostly right around the odd one.
Rule type: WRONG WAY.  Sound: chain ratchet on each lift, a wooden thunk on each landing (pentatonic by row, panned by
x, density-normalised) over a soft water lap; the odd bridge's wrong-way thunk is a touch brighter.
12 s seamless loop.  Reproduce: python3 spot_bridges.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/bridges"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 9
CP = float(os.environ.get("CP", "119"))
RP = float(os.environ.get("RP", "106"))
SC = float(os.environ.get("SC", "1.02"))
Y0 = float(os.environ.get("Y0", "610"))      # deck level of row 1
STAG = 14.0
PCT = int(os.environ.get("PCT", "8"))
ODD = (os.environ.get("OL", "F"), int(os.environ.get("ON", "3")))
NDEC = int(os.environ.get("NDEC", "5"))
EV = [float(x) for x in os.environ.get("EV", "4.6,9.9").split(",")]
rng = np.random.default_rng(int(os.environ.get("SEED", "1204")))

def col_x(i, r=0): return 550 + (i - (NC - 1) / 2) * CP + (STAG if r % 2 else -STAG)
def row_y(r): return Y0 + r * RP

def ease_out(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def ease_in(u): u = min(1, max(0, u)); return u ** 2

# event: (start, up, hold, down, max_deg, wrong)
def ev_len(e): return e[1] + e[2] + e[3] + .25
def prof(e, t):
    s, tu, h, td, amax, wr = e
    d = (t - s) % LOOP
    if d >= ev_len(e): return 0.0, d
    if d < tu: return amax * ease_out(d / tu), d
    if d < tu + h: return amax * (1 - .03 * math.sin(math.pi * (d - tu) / max(h, 1e-3))), d
    if d < tu + h + td: return amax * (1 - ease_in((d - tu - h) / td)), d
    u = (d - tu - h - td) / .25
    return 5.0 * math.sin(math.pi * u) * (1 - u), d

G = []
for r in range(NR):
    for i in range(NC):
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, x=col_x(i, r), y=row_y(r),
                      d=1, ev=[], ph=rng.uniform(0, 6.28)))
ODDG = [g for g in G if g["odd"]][0]

def fits(evs, s, L):
    for e in evs:
        L2 = ev_len(e) + .35
        for a, la, b in ((s, L + .35, e[0]), (e[0], L2, s)):
            if (b - a) % LOOP < la + .1: return False
    return True

# decoys: quick legal lifts at the odd moments near the odd one, preferring the mirrored half
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 4]
cand.sort(key=lambda g: (abs(g["r"] - ODDG["r"]) + abs(g["i"] - ODDG["i"]) > 2, rng.uniform()))
pick = cand[:NDEC * len(EV)]
rng.shuffle(pick)
for n, g in enumerate(pick):
    e = EV[n % len(EV)] + rng.uniform(-.15, .15)
    g["ev"].append((e, .17, .12, .2, rng.uniform(58, 66), False)); g["dec"] = True
for e in EV:
    ODDG["ev"].append((e, .17, .1, .2, 62.0, True))
for g in G:
    sp = rng.uniform(.75, 1.25)
    want = int(rng.integers(3, 5)) - (1 if g.get("dec") or g["odd"] else 0)
    tries = 0
    while want > 0 and tries < 800:
        tries += 1
        e = (rng.uniform(0, LOOP), .42 * sp, rng.uniform(.4, .8) * sp, .42 * sp, rng.uniform(70, 78), False)
        if g["odd"] or g.get("dec"):
            if min(min((e[0] - q) % LOOP, (q - e[0]) % LOOP) for q in EV) < 1.0 + ev_len(e): continue
        if fits(g["ev"], e[0], ev_len(e)):
            g["ev"].append(e); want -= 1

def state(g, t):
    for e in g["ev"]:
        a, d = prof(e, t)
        if d < ev_len(e): return a, e[5], d < e[1] + e[2] + e[3]
    return 0.0, False, False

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
def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BRIDGE LIFTS"), os.environ.get("L2", "THE WRONG WAY?")
def fit_font(s, mx=84, wmax=860):
    sz = mx
    while sz > 60:
        f = font(TF_BOLD, sz)
        if sum(f.measureText(ch) for ch in s) + (len(s) - 1) < wmax: return f
        sz -= 2
    return font(TF_BOLD, sz)
F_Q1, F_Q2 = fit_font(L1), fit_font(L2)
F_Q1 = F_Q2 = min((F_Q1, F_Q2), key=lambda f: f.getSize())
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.95, .89, .77), (.70, .61, .47)
AMB_HI, AMB, AMB_LO = (1.0, .78, .36), (.93, .60, .18), (.60, .34, .09)
BRASS, BRASS_HI, BRASS_LO = (.84, .68, .38), (1, .89, .62), (.50, .38, .19)
WAL_HI, WAL, WAL_LO = (.62, .40, .22), (.45, .27, .14), (.27, .15, .08)
STONE_HI, STONE, STONE_LO = (.40, .33, .27), (.27, .22, .18), (.15, .12, .10)
WAT_HI, WAT, WAT_LO = (.30, .47, .50), (.12, .24, .27), (.05, .11, .13)
DARK = (.10, .08, .07)

# bridge geometry, local coords for d=+1 (tower on the LEFT), origin = deck level at the cell centre (y up negative)
GAPL, GAPR = -28.0, 34.0        # canal gap between the banks
LEAF0, LEAF1 = -30.0, 36.0      # leaf ends (rests a little on both banks)
PIV_N = (-30.0, 0.0)            # legal hinge: tower end
PIV_W = (36.0, 0.0)             # wrong hinge: far end
TW0, TW1, TWH = -54.0, -32.0, 50.0

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            text(c, str(r + 1), 110, row_y(r) + 14, F_AX, AMBER, .9, align="right")
        for g in G:
            d, x, y = g["d"], g["x"], g["y"]
            c.save(); c.translate(x, y); c.scale(d * SC, SC)
            # water in the gap
            c.drawRect(skia.Rect(GAPL - 2, 8, GAPR + 2, 30), lin(0, 8, 0, 30, [WAT, WAT_LO]))
            # banks (stone blocks)
            for (a, b) in ((-56, GAPL), (GAPR, 47)):
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(a, 0, b, 30), 2, 2), lin(0, 0, 0, 30, [STONE_HI, STONE, STONE_LO]))
                c.drawLine(a + 1, 1, b - 1, 1, S_((.55, .46, .36), .7, 1.2))
                for yy in (10, 20):
                    c.drawLine(a + 1, yy, b - 1, yy, S_(STONE_LO, .9, 1))
            # tower body
            c.drawRect(skia.Rect(TW0, -TWH, TW1, 0), lin(TW0, 0, TW1, 0, [CRM_LO, CRM_HI, CRM], [0, .45, 1]))
            c.drawRect(skia.Rect(TW0, -TWH, TW1, 0), S_((.35, .27, .18), .8, 1.2))
            # roof
            c.drawPath(poly([(TW0 - 4, -TWH), (TW1 + 4, -TWH), ((TW0 + TW1) / 2, -TWH - 17)]),
                       lin(TW0, 0, TW1, 0, [AMB_LO, AMB_HI, AMB]))
            # door
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-47, -15, -39, 0), 3, 3), P_(WAL_LO))
            # counterweight wheel axle on the tower side of the gap
            c.drawCircle(PIV_N[0], PIV_N[1] - 2, 5.5, P_(BRASS_LO))
            c.drawCircle(PIV_W[0], PIV_W[1] - 2, 3.2, P_(STONE_LO))
            c.restore()
    return s.makeImageSnapshot()

def draw_leaf(c, ang, wrong):
    c.save()
    if ang > 0:
        px, py = PIV_W if wrong else PIV_N
        c.translate(px, py); c.rotate(ang if wrong else -ang); c.translate(-px, -py)
    # deck + solid girder side panel: one chunky amber leaf
    c.drawRect(skia.Rect(LEAF0, -16, LEAF1, 0), lin(0, -16, 0, 0, [AMB_HI, AMB, AMB_LO], [0, .45, 1]))
    c.drawRect(skia.Rect(LEAF0, -16, LEAF1, 0), S_((.30, .17, .06), .95, 1.4))
    c.drawLine(LEAF0 + 1, -15, LEAF1 - 1, -15, S_(BRASS_HI, .95, 2.4))
    for k in range(1, 4):
        xx = LEAF0 + k * (LEAF1 - LEAF0) / 4
        c.drawLine(xx, -13, xx, -3, S_(AMB_LO, .8, 2.0))
    for k in range(4):
        xx = LEAF0 + 5 + k * (LEAF1 - LEAF0 - 10) / 3
        c.drawCircle(xx, -8, 1.8, P_(BRASS_HI, .9))
    c.restore()

def draw_bridge(c, g, t):
    x, y, d = g["x"], g["y"], g["d"]
    ang, wrong, moving = state(g, t)
    c.save(); c.translate(x, y); c.scale(d * SC, SC)
    # water shimmer (always moving)
    for k in range(3):
        u = (t * (.35 + .1 * k) + g["ph"] / 6.28 + k * .33) % 1.0
        xx = GAPL + 4 + u * (GAPR - GAPL - 16)
        c.drawLine(xx, 13 + 5 * k, xx + 9, 13 + 5 * k, S_(WAT_HI, .55 * math.sin(math.pi * u), 1.4))
    # lamp on the tower: glows while the leaf is up
    lit = min(1, ang / 25)
    lx, ly = (TW0 + TW1) / 2, -TWH + 14
    if lit > .02:
        c.drawCircle(lx, ly, 15, rad(lx, ly, 15, [(1, .55, .25), (1, .55, .25)], [.55 * lit, 0]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(lx - 5, ly - 6, lx + 5, ly + 6), 2, 2),
                P_(tuple(a + (b - a) * lit for a, b in zip((.30, .20, .12), (1, .62, .3)))))
    draw_leaf(c, ang, wrong)
    c.restore()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = f / FPS
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        text(c, L1, W / 2, 262, F_Q1, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 354, F_Q2, AMBER, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(W / 2 - tw / 2 - 30, 400, W / 2 + tw / 2 + 30, 462), 31, 31),
                    skia.Paint(AntiAlias=True, Color4f=c4((.75, .2, .14), .92)))
        text(c, s_, W / 2, 445, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for i in range(NC):
            text(c, LET[i], col_x(i, 1) - STAG, 518, F_AX, AMBER, .9)
        # draw back rows first so a raised leaf overlaps the row above (it never reaches its banks)
        for g in G:
            draw_bridge(c, g, t)
        yb = 1560
        text(c, "Comment its letter + number", W / 2, yb - 8, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 32, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 30, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def thunk(f0, bright=False):      # wooden leaf landing on the bank
    n = int(.24 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * (f * .5) * t) * np.exp(-t * 24) * 1.0
    s += .4 * np.sin(2 * np.pi * f * 1.33 * t) * np.exp(-t * 40)
    s += bp(_cr.standard_normal(n), 250 if not bright else 300, 2000) * np.exp(-t * 90) * .4
    return s * np.minimum(1, t * 2500)
def ratchet(dur):                 # chain ratchet while lifting
    n = int(dur * SR); s = np.zeros(n)
    k = 0; step = int(SR / 38)
    clk = bp(_cr.standard_normal(int(.012 * SR)), 2500, 7000) * np.exp(-np.arange(int(.012 * SR)) / SR * 500)
    while k + len(clk) < n:
        s[k:k + len(clk)] += clk; k += step
    return s * np.sin(np.pi * np.arange(n) / n) * .6
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (NR - 1 - g["r"]) // 2 + (g["i"] % 3), 196.0)
        for e in g["ev"]:
            s, tu, h, td = e[:4]
            evs.append((s % LOOP, "ratchet", round(tu, 2), False, g["x"]))
            evs.append(((s + tu + h + td) % LOOP, "thunk", f0, g["odd"] and e[5], g["x"]))
    allt = np.sort([e[0] for e in evs if e[1] == "thunk"])
    for (t0, kind, p, br, x) in evs:
        key = (kind, p, br)
        if key not in SND:
            SND[key] = thunk(p, br) if kind == "thunk" else ratchet(max(.15, p))
        dens = np.searchsorted(allt, t0 + .06) - np.searchsorted(allt, t0 - .06)
        gain = {"thunk": .75, "ratchet": .10}[kind] / math.sqrt(max(1, dens))
        m.add(SND[key], t0, gain, x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    tt = np.arange(n) / SR
    lap = (1 + .5 * np.sin(2 * np.pi * tt / 3.0)) * .5   # 3 s period: loops seamlessly in 12 s
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 120, 900) * .018 * lap
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "bridges; odd", ODD, "dir", ODDG["d"], "events", [(round(e[0], 2), e[5]) for e in ODDG["ev"]])
    print("decoys:", [(g["lab"], g["d"]) for g in G if g.get("dec")])
    print("lifts per bridge", np.bincount([len(g["ev"]) for g in G]))
    for e in EV:
        print("at", e, "leaves up:", sum(1 for g in G if state(g, e + .2)[0] > 3), "/", len(G))
    frac = np.mean([[state(g, f / 10)[0] > 3 for g in G] for f in range(120)])
    print("avg fraction up", round(frac, 2), "font", F_Q1.getSize())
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_bridges.mp4"))
