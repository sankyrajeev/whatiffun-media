"""SPOT IT v3 (13:00, 2026-11-29): WHICH PARACHUTE / TURNS INSIDE OUT?
70 identical cargo parachutes in an OPEN SKY grid: 7 columns A-G x 10 rows, no frames or shelves, just faint cloud
wisps behind. Each one is a cream/amber striped canopy on cream lines with a little walnut crate, swinging like a
pendulum non-stop (period 1.71 / 2.0 / 2.4 / 3.0 s, amplitude 20-30 deg, random phase), drifting and bobbing, its
canopy breathing. ~30% of the parachutes get a legal GUST: the canopy squashes nearly flat and wide, then puffs back.
ONE parachute (ODD) twice per loop (t = 5.3 s and 10.6 s) for ~0.6 s turns INSIDE OUT: its dome flips into a bowl
hanging below the rim, then pops back. At each of those moments 5 decoys squash in a gust and nearly all swing.
Rule type: INSIDE OUT.  Sound: a soft cloth 'fwump' at each swing reversal (pentatonic by row, panned by x,
density-normalised) over a quiet wind bed; a fabric flap per gust; the odd one's pop is the same flap a touch
brighter (subtle).  12 s seamless loop.
Reproduce: python3 spot_parachutes.py render x <outdir>   (preview: ... preview 0,159,318 <outdir>)"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/parachutes"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
CP = float(os.environ.get("CP", "120"))
RP = float(os.environ.get("RP", "97"))
Y0 = float(os.environ.get("Y0", "600"))     # canopy-rim y of row 1
X0 = 196.0
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "5"))
DUR = float(os.environ.get("DUR", "0.62"))
BT = [float(os.environ.get("B1", "5.3")), float(os.environ.get("B2", "10.6"))]
GUSTP = float(os.environ.get("GUSTP", "0.30"))
rng = np.random.default_rng(int(os.environ.get("SEED", "2913")))

R0, H0 = 44.0, 30.0        # canopy half width, dome height
LL = 40.0                   # line length (rim -> crate top)
CW, CH = 19.0, 15.0         # crate
PERS = [LOOP / 7, LOOP / 6, LOOP / 5, LOOP / 4]
def col_x(i): return X0 + i * CP
def row_y(r): return Y0 + r * RP

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i, ev=[],
                      P=float(rng.choice(PERS)), ph=rng.uniform(0, 1), A=rng.uniform(.36, .52),
                      dn=int(rng.integers(2, 4)), dph=rng.uniform(0, 6.3), dA=rng.uniform(6, 12),
                      bn=int(rng.integers(3, 6)), bph=rng.uniform(0, 6.3),
                      brn=int(rng.integers(7, 11)), brph=rng.uniform(0, 6.3)))
ODDG = [g for g in G if g["odd"]][0]
for tb in BT:
    ODDG["ev"].append(dict(t=tb, kind="invert"))
    cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)
            and not g["ev"]]
    for j in rng.permutation(len(cand))[:NDEC]:
        cand[j]["ev"].append(dict(t=tb + rng.uniform(-.08, .08), kind="gust"))
# legal gusts elsewhere, never within 0.9 s of the inversions
for g in G:
    if g["odd"]: continue
    if rng.random() < GUSTP:
        for _ in range(20):
            t = rng.uniform(0, LOOP)
            if min(abs(((t - b) + 6) % 12 - 6) for b in BT) > .9 and \
               all(abs(((t - e["t"]) + 6) % 12 - 6) > 2 for e in g["ev"]):
                g["ev"].append(dict(t=t, kind="gust")); break

def wrap(d): return ((d) + 6) % 12 - 6
def theta(g, t): return g["A"] * math.sin(2 * math.pi * (t / g["P"] + g["ph"]))
def event_k(g, t):
    """(k, kind) profile 0..1 of the strongest active event"""
    best = (0.0, None)
    for e in g["ev"]:
        s = wrap(t - e["t"]) / DUR + .5
        if 0 < s < 1:
            k = min(ss(s / .30), ss((1 - s) / .30))
            if k > best[0]: best = (k, e["kind"])
    return best
def shape(g, t):
    br = math.sin(2 * math.pi * g["brn"] * t / LOOP + g["brph"])
    h, R = H0 * (1 + .10 * br), R0 * (1 - .035 * br)
    k, kind = event_k(g, t)
    if kind == "gust": h *= 1 - .80 * k; R *= 1 + .10 * k
    if kind == "invert": h *= 1 - 1.85 * k; R *= 1 + .04 * k
    return h, R, k, kind
def pos(g, t):
    dx = g["dA"] * math.sin(2 * math.pi * g["dn"] * t / LOOP + g["dph"])
    dy = 5 * math.sin(2 * math.pi * g["bn"] * t / LOOP + g["bph"])
    return g["x"] + dx, g["y"] + dy

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos_=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols], pos_))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH PARACHUTE", "TURNS INSIDE OUT?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM = (.96, .91, .82); CRM_LO = (.78, .70, .58)
BRASS = (.86, .70, .40)
AMB = (.97, .58, .18); AMB_LO = (.74, .36, .10)
NG = 7   # gores

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        rg = np.random.default_rng(5)
        blur = skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)
        for _ in range(14):     # faint cloud wisps
            x, y = rg.uniform(120, 960), rg.uniform(560, 1520)
            w, h = rg.uniform(120, 260), rg.uniform(20, 40)
            p = P_((1, .85, .65), .035); p.setMaskFilter(blur)
            c.drawOval(skia.Rect(x - w, y - h, x + w, y + h), p)
    return s.makeImageSnapshot()

def dome_y(u, h):   # u in [-1, 1]
    return -h * max(0.0, 1 - u * u) ** .55

def draw_chute(c, g, t):
    x, y = pos(g, t)
    h, R, k, kind = shape(g, t)
    th = theta(g, t)
    c.save(); c.translate(x, y); c.rotate(math.degrees(th))
    inside = h < 0
    # lines (behind the canopy when it is a dome, in front of nothing either way)
    ca = (0, LL)
    for u in (-1, -.45, .45, 1):
        c.drawLine(u * R, 1.5, ca[0] + u * CW * .38, ca[1], S_(CRM, .70, 1.4))
    # crate
    cr = skia.Rect(-CW / 2, LL, CW / 2, LL + CH)
    c.drawRRect(skia.RRect.MakeRectXY(cr, 2.5, 2.5), lin(0, LL, 0, LL + CH, [(.55, .36, .22), (.30, .19, .11)]))
    c.drawLine(-CW / 2 + 1, LL + CH * .5, CW / 2 - 1, LL + CH * .5, S_(BRASS, .9, 2.0))
    # canopy gores
    N = 8
    shade = .78 if inside else (1 - .08 * (k if kind == "gust" else 0))
    for gi in range(NG):
        ua, ub = -1 + 2 * gi / NG, -1 + 2 * (gi + 1) / NG
        p = skia.Path()
        us = [ua + (ub - ua) * j / N for j in range(N + 1)]
        p.moveTo(us[0] * R, dome_y(us[0], h))
        for u in us[1:]: p.lineTo(u * R, dome_y(u, h))
        # scalloped rim back to the start
        p.quadTo((ua + ub) / 2 * R, 5.0, ua * R, 0.0)
        p.close()
        col = CRM if gi % 2 == 0 else AMB
        col2 = CRM_LO if gi % 2 == 0 else AMB_LO
        cc = [tuple(v * shade for v in col), tuple(v * shade for v in col2)]
        c.drawPath(p, lin(0, -abs(h) - 2, 0, 4, cc if not inside else cc[::-1]))
    # soft highlight on the dome / dark inside shading
    if not inside:
        hp = skia.Path(); hp.moveTo(-R * .7, dome_y(-.7, h) + 2)
        for j in range(1, 11):
            u = -.7 + .55 * j / 10; hp.lineTo(u * R, dome_y(u, h) + 2)
        c.drawPath(hp, S_((1, 1, 1), .22 * max(0, h / H0), 2.4))
    c.drawLine(-R, 0, R, 0, S_((.45, .30, .18), .35, 1.2))
    c.restore()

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
            text(c, LET[i], col_x(i), 530, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 118, row_y(r) + 22, F_AX, AMBER, .9)
        for g in G: draw_chute(c, g, t)
        yb = 1578
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1652, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_rg = np.random.default_rng(11)
_NZ = _rg.standard_normal(int(.5 * SR))
def fwump(f0):
    n = int(.22 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 22) * .14
    s += bp(_NZ[:n], 300, 1400) * np.exp(-t * 30) * .05
    return s * np.minimum(1, t / .006)
def flap(bright=False):
    n = int(.45 * SR); t = np.arange(n) / SR
    lo, hi = (900, 3600) if not bright else (940, 3760)
    env = np.exp(-t * 9) * (1 + .6 * np.sin(2 * np.pi * 26 * t)) * np.minimum(1, t / .01)
    return bp(_NZ[:n], lo, hi) * env * .10

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        for j in range(int(2 * LOOP / g["P"]) + 1):     # swing reversals: t/P + ph = .25 + j/2
            t0 = ((.25 + j / 2 - g["ph"]) * g["P"]) % LOOP
            ev.append((k, t0, "fw"))
        for e in g["ev"]:
            ev.append((k, (e["t"] - DUR * .30) % LOOP, "flap_odd" if e["kind"] == "invert" else "flap"))
    ev = sorted(set((k, round(t0, 4), ty) for k, t0, ty in ev), key=lambda e: e[1])
    tt = np.array([e[1] for e in ev if e[2] == "fw"])
    for k, t0, typ in ev:
        g = G[k]
        if typ == "fw":
            dens = math.sqrt(max(1, (np.abs(tt - t0) < .12).sum()))
            m.add(fwump(note(2 + (9 - g["r"]) // 2 + (g["i"] % 3), 110.0)), t0, 1.0 / dens, g["x"])
        else:
            m.add(flap(typ == "flap_odd"), t0, .55, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    lfo = 1 + .35 * np.sin(2 * np.pi * 3 * np.arange(n) / n)     # 3 slow wind swells per loop (seamless)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 700) * .010 * lfo
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "parachutes; odd", ODD, "inverts at", BT)
    print("decoys:", sorted([(g["lab"], round(e["t"], 2)) for g in G for e in g["ev"] if e["kind"] == "gust"
                             and min(abs(e["t"] - b) for b in BT) < .2]))
    print("total gusts", sum(1 for g in G for e in g["ev"] if e["kind"] == "gust"))
    for tb in BT:
        mov = sum(1 for g in G if abs(theta(g, tb + .05) - theta(g, tb - .05)) > .03)
        print("swinging at", tb, ":", mov)
    print("loop err", max(abs(theta(g, 0) - theta(g, LOOP)) + abs(pos(g, 0)[0] - pos(g, LOOP)[0]) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_parachutes.mp4"))
