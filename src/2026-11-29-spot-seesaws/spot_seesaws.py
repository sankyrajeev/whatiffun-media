"""SPOT IT v3 (18:00, 2026-11-29): WHICH SEESAW / NEVER STOPS?
72 identical playground seesaws seen from the side (a cream plank with amber seats and brass handles on a brass
A-frame, a half-buried rubber tyre under each end), each on its own tile of a PLAYGROUND (8 columns A-H x 9 rows,
every row a rubber safety-mat strip); letters on top, numbers on the left.
Every seesaw tips end to end non-stop: it swings over (0.5-0.85 s), thumps down on its tyre with a small rebound, and
RESTS on the ground for 0.4-0.9 s before tipping back (4-6 full rocks per 12 s loop, random phase).
A few DECOYS land with a big double bounce (legal: they still come to rest).
ONE seesaw (ODD) never rests: it touches the tyre and swings straight back, all loop long.
Rule type: NEVER STOPS.  Sound: a soft rubber thock on every landing (pentatonic by row, panned by x,
density-normalised), a faint pivot creak per swing, a quiet outdoor-air bed; the odd seesaw's thock is a touch
brighter (subtle). 12 s seamless loop.  Reproduce: python3 spot_seesaws.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/seesaws"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEF"
NC, NR = 6, 10
CP = float(os.environ.get("CP", "142"))           # column pitch
RP = float(os.environ.get("RP", "96"))           # row pitch
HL = float(os.environ.get("HL", "46"))            # half plank length
PH = 19.0
SC = float(os.environ.get("SC", "1.36"))                                         # pivot height above ground
A = math.degrees(math.asin((PH - 5) / HL))        # landing angle (end rests on the tyre top)
Y0 = 614.0
PCT = int(os.environ.get("PCT", "3"))
ODD = (os.environ.get("OL", "E"), int(os.environ.get("ON", "8")))
NDEC = int(os.environ.get("NDEC", "6"))
OT = float(os.environ.get("OT", "0.92"))          # odd swing time (half period 1.0 s, so ~0.08 s touch)
rng = np.random.default_rng(int(os.environ.get("SEED", "2918")))

X0 = 540 + 12 - 2.5 * CP
def col_x(i): return X0 + i * CP
def row_y(r): return Y0 + r * RP             # ground line of the row

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        k = int(rng.choice([3, 4, 4]))
        h = LOOP / (2 * k)
        T = {3: rng.uniform(.62, .8), 4: rng.uniform(.52, .7)}[k]
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i, k=k, h=h, T=T,
                      ph=rng.uniform(0, LOOP), b=rng.uniform(1.5, 3.5), bd=.22))
ODDG = [g for g in G if g["odd"]][0]
ODDG.update(k=6, h=1.0, T=OT, b=0.0)
cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
for j in rng.permutation(len(cand))[:NDEC]:            # decoys: big double bounce, still rest after
    cand[j].update(b=rng.uniform(9, 12), bd=.36)

def ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)

def angle(g, t):
    """degrees; +A = right end down. Seamless over LOOP."""
    h, T = g["h"], g["T"]
    u = (t - g["ph"]) % (2 * h)
    side = 1.0
    if u >= h: u -= h; side = -1.0                 # second half: swing back
    if u < T:
        e = ease(u / T)
        return side * (-A + 2 * A * e)
    s = u - T                                      # landed: rest with a rubbery rebound
    bd = g["bd"]
    if s < bd and g["b"] > 0:
        bump = g["b"] * math.sin(math.pi * s / bd) ** 2
        if bd >= .3:                               # decoy: two bounces
            q = s / bd
            bump = g["b"] * (math.sin(math.pi * q * 2) ** 2) * (1.0 if q < .5 else .45)
        return side * (A - bump)
    return side * A

def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
def rad(cx, cy, r, cols, pos=None, alphas=None):
    al = alphas or [1.0] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (cx, cy), r, [c4(cc, a).toColor() for cc, a in zip(cols, al)], pos))
def lin(x0, y0, x1, y1, cols):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc).toColor() for cc in cols]))
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = "WHICH SEESAW", "NEVER STOPS?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

AMB_HI, AMB, AMB_LO = (1.0, .80, .45), (.90, .58, .20), (.60, .34, .10)
CRM = (.96, .91, .82)
BRASS, BRASS_LO = (.86, .70, .40), (.55, .42, .22)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        hx = CP / 2
        xa, xb = col_x(0) - hx + 2, col_x(NC - 1) + hx - 2
        for r in range(NR):
            y = row_y(r)
            # warm sky-glow behind each row, then the rubber mat strip
            c.drawRect(skia.Rect(xa, y - 70, xb, y), lin(0, y - 70, 0, y, [(.07, .055, .045), (.13, .10, .075)]))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xa, y - 1, xb, y + 16), 4, 4),
                        lin(0, y, 0, y + 16, [(.36, .20, .13), (.22, .12, .08)]))
            for i in range(NC + 1):
                xx = col_x(0) - hx + i * CP
                c.drawLine(xx, y + 1, xx, y + 15, S_((0, 0, 0), .35, 1.4))
            c.drawLine(xa + 3, y, xb - 3, y, S_((.62, .40, .28), .45, 1.2))
            for i in range(NC):
                c.save(); c.translate(col_x(i), y); c.scale(SC, SC); x = 0.0; y_ = y; y = 0.0
                c.drawOval(skia.Rect(x - HL - 6, y - 3, x + HL + 6, y + 6), P_((0, 0, 0), .35))      # shadow
                for sx in (-1, 1):                                                                # tyres
                    tx = x + sx * HL * math.cos(math.radians(A))
                    c.save(); c.clipRect(skia.Rect(tx - 12, y - 12, tx + 12, y + 0.5))
                    c.drawCircle(tx, y + 1, 7.5, P_((.11, .10, .10)))
                    c.drawCircle(tx, y + 1, 7.5, S_((.30, .28, .27), .9, 2.2))
                    c.restore()
                # A-frame
                p = skia.Path(); p.moveTo(x - 13, y); p.lineTo(x - 3, y - PH); p.lineTo(x + 3, y - PH)
                p.lineTo(x + 13, y); p.lineTo(x + 8, y); p.lineTo(x, y - PH + 7); p.lineTo(x - 8, y); p.close()
                c.drawPath(p, lin(x - 13, 0, x + 13, 0, [BRASS, (1, .88, .6), BRASS_LO]))
                c.drawRect(skia.Rect(x - 15, y - 2, x + 15, y + 1), P_(BRASS_LO))
                c.restore(); y = y_
    return s.makeImageSnapshot()

def draw_seesaw(c, g, t):
    c.save(); c.translate(g["x"], g["y"]); c.scale(SC, SC)
    x, y = 0.0, 0.0
    th = angle(g, t)
    py = y - PH
    c.save(); c.translate(x, py); c.rotate(th)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-HL - 2, -6, HL + 2, 5), 4, 4),
                lin(0, -6, 0, 5, [(1, .97, .9), CRM, (.72, .64, .52)]))                    # plank
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-HL - 2, -6, HL + 2, 5), 4, 4), S_((.35, .28, .2), .7, 1))
    for sx in (-1, 1):
        cx = sx * (HL - 9)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 11, -11, cx + 11, -4), 3, 3),
                    lin(0, -11, 0, -4, [AMB_HI, AMB, AMB_LO]))                              # seat
        hx_ = sx * (HL - 26)
        c.drawLine(hx_, -5, hx_, -19, S_(BRASS, 1, 3))                                       # handle post
        c.drawLine(hx_ - 6, -19, hx_ + 6, -19, S_(BRASS, 1, 3.4))                            # handle bar
    c.restore()
    ca, sa = math.cos(math.radians(th)), math.sin(math.radians(th))
    for sx in (-1, 1):                                       # riders sit upright on the seats
        lx, ly = sx * (HL - 9), -11
        rx, ry = x + lx * ca - ly * sa, py + lx * sa + ly * ca
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(rx - 6, ry - 15, rx + 6, ry + 1), 5, 5),
                    lin(rx - 6, 0, rx + 6, 0, [AMB_HI, AMB, AMB_LO]))
        c.drawLine(rx - sx * 3, ry - 9, rx - sx * 13, ry - 9 + sx * 0, S_(AMB, 1, 3.2))   # arm to handle
        c.drawCircle(rx, ry - 21, 6.5, rad(rx - 2, ry - 23, 8, [(1, .97, .9), CRM, (.75, .66, .52)], [0, .5, 1]))
    c.drawCircle(x, py, 4.5, rad(x - 1, py - 1, 5, [(1, .93, .7), BRASS, BRASS_LO], [0, .5, 1]))  # pivot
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
            text(c, LET[i], col_x(i), 516, F_AX, AMBER, .9)
        for r in range(NR):
            text(c, str(r + 1), 102, row_y(r) - 10, F_AX, AMBER, .9)
        for g in G: draw_seesaw(c, g, t)
        yb = 1560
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
def thock(seed, f0, bright=False):
    rg = np.random.default_rng(seed)
    n = int(.12 * SR); t = np.arange(n) / SR
    f = f0 * (1.04 if bright else 1.0)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 38) * .55
    s += bp(rg.standard_normal(n), 300 * (1.04 if bright else 1), 1800) * np.exp(-t * 90) * .35
    return s * np.minimum(1, t * 3000)
def creak(seed, d):
    rg = np.random.default_rng(seed)
    n = int(d * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / d) ** 2
    return bp(rg.standard_normal(n), 700, 1600) * env * .08

def landings(g):
    out = []
    for c_ in range(2 * g["k"]):
        out.append((g["ph"] + c_ * g["h"] + g["T"]) % LOOP)
    return out

def audio(path):
    m = Mix(LOOP + 2)
    ev = [(k, tl) for k, g in enumerate(G) for tl in landings(g)]
    et = np.array([e[1] for e in ev])
    for k, t0 in ev:
        g = G[k]
        dens = math.sqrt(max(1, ((np.abs(et - t0) < .1) | (np.abs(et - t0) > LOOP - .1)).sum()))
        s = thock(k * 131 + int(t0 * 977), note(2 + (8 - g["r"]) // 2 + (g["i"] % 3), 110.0), g["odd"])
        m.add(s, t0, .6 / dens, g["x"])
        if rng.random() < .25:
            m.add(creak(k * 7 + int(t0 * 13), g["T"]), (t0 - g["T"]) % LOOP, .5 / dens, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 150, 900) * .010        # outdoor air
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "seesaws; odd", ODD, "A", round(A, 1))
    print("decoys:", [g["lab"] for g in G if g["bd"] > .3])
    print("rest range", round(min(g["h"] - g["T"] for g in G if not g["odd"]), 2),
          round(max(g["h"] - g["T"] for g in G if not g["odd"]), 2))
    mv = [np.mean([abs(angle(g, t) - angle(g, t + 1 / 30)) > .05 for g in G]) for t in np.arange(0, 12, .5)]
    print("fraction moving", round(min(mv), 2), round(max(mv), 2))
    print("seam", max(abs(angle(g, 0) - angle(g, LOOP)) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_seesaws.mp4"))
