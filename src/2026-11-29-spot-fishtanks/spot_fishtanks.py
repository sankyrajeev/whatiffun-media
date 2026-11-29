"""SPOT IT v3 (10:00, 2026-11-29): WHICH FISH / ESCAPES ITS TANK?
60 identical goldfish aquariums on a PET-SHOP WALL: 5 columns A-E x 12 rows (wide aisles between columns) of tanks standing on walnut shelves with
brass edges (teal water, amber sand, a brass lid, an air stone bubbling). Letters on top, numbers on the left.
Every goldfish glides wall to wall non-stop (round trip 1.71 / 2.0 / 2.4 / 3.0 s, random phase), turning at each
glass wall, bobbing and wagging its tail. ~10% of turns are legal 'bumps': the fish's nose taps the glass, a little
flash + bubble puff, and it turns back. ONE fish (ODD) twice per loop doesn't turn: it swims straight THROUGH the
glass, right out of its tank into the air for ~0.5 s, turns round outside and swims back in. At those moments 5
decoys bump their glass and most fish are mid-glide.
Rule type: PASSES THROUGH A WALL.  Sound: a soft water plip per turn (pentatonic by row, panned by x,
density-normalised) over a quiet aquarium hum + bubbles; a glass tink per bump; the odd fish's crossings are the
same tink a touch brighter (subtle).  12 s seamless loop.
Reproduce: python3 spot_fishtanks.py render x <outdir>   (preview: ... preview 0,147,282 <outdir>)"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/fishtanks"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDE"
NC, NR = 5, 12
CP = float(os.environ.get("CP", "177"))
RP = float(os.environ.get("RP", "81"))
Y0 = float(os.environ.get("Y0", "548"))       # top of row-1 tanks
X0 = 143 + 62.5
PCT = int(os.environ.get("PCT", "4"))
ODD = (os.environ.get("OL", "D"), int(os.environ.get("ON", "10")))
NDEC = int(os.environ.get("NDEC", "5"))
OV = float(os.environ.get("OV", "58"))       # how far past its wall the odd fish's centre goes
OVD = float(os.environ.get("OVD", "0.62"))   # duration of the escape
BT = [float(os.environ.get("B1", "4.9")), float(os.environ.get("B2", "9.4"))]
rng = np.random.default_rng(int(os.environ.get("SEED", "2911")))

TW_, TH_ = 125.0, 70.0      # tank outer size
GL = 4.0                    # glass thickness
FL, FH = 46.0, 24.0         # fish body length / height
def col_x(i): return X0 + i * CP
def row_y(r): return Y0 + r * RP          # tank top
A_ = TW_ / 2 - GL - FL / 2 - 5            # half travel of the fish centre (~31 px)
PERS = [LOOP / 7, LOOP / 6, LOOP / 5, LOOP / 4]

def arrivals(g):
    """wall-arrival times in [0, LOOP): (t, side) side=-1 left, +1 right"""
    out = []
    P = g["P"]
    for k in range(int(2 * LOOP / P) + 3):
        t = (k / 2 - g["ph"]) * P
        t %= LOOP
        out.append((t, -1 if k % 2 == 0 else 1))
    return sorted(set((round(a, 5), s) for a, s in out))

G = []
for r in range(NR):
    for i in range(NC):
        lab = (LET[i], r + 1)
        G.append(dict(lab=lab, odd=lab == ODD, x=col_x(i), y=row_y(r), r=r, i=i, ev=[],
                      P=float(rng.choice(PERS)), ph=rng.uniform(0, 1),
                      dep=rng.uniform(.36, .66), bob=int(rng.integers(3, 7)), bph=rng.uniform(0, 6.3),
                      wag=int(rng.integers(60, 84)), wph=rng.uniform(0, 6.3),
                      bub=[(rng.uniform(.18, .82), int(rng.integers(4, 8)), rng.uniform(0, 1)) for _ in range(2)]))
ODDG = [g for g in G if g["odd"]][0]
# odd fish: P = 3.0, phase so that it reaches its RIGHT wall at BT[0]; BT[1] - BT[0] = 4.5 s = 3 half-trips -> LEFT wall
ODDG["P"] = 3.0; ODDG["ph"] = (0.5 - BT[0] / 3.0) % 1.0; ODDG["dep"] = .52
for tb, side in zip(BT, (1, -1)):
    ODDG["ev"].append(dict(t=tb, side=side, kind="escape"))
    cand = [g for g in G if not g["odd"] and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)
            and not g["ev"]]
    for j in rng.permutation(len(cand))[:NDEC]:
        g = cand[j]
        s = int(rng.choice([-1, 1]))
        tt = tb + rng.uniform(-.06, .06)
        k = 0 if s == -1 else 1
        g["ph"] = (k / 2 - tt / g["P"]) % 1.0
        g["ev"].append(dict(t=tt, side=s, kind="bump"))
# legal bumps elsewhere (~10% of turns), never within 0.8 s of the escapes
for g in G:
    if g["odd"]: continue
    for (t, s) in arrivals(g):
        if any(abs(((t - e["t"]) + 6) % 12 - 6) < .5 for e in g["ev"]): continue
        if min(abs(((t - b) + 6) % 12 - 6) for b in BT) < .8: continue
        if rng.random() < .10: g["ev"].append(dict(t=t, side=s, kind="bump"))

def ss_(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def ease(v): return .15 * v + .85 * ss_(v)
def base_x(g, t):
    u = (t / g["P"] + g["ph"]) % 1.0
    return A_ * ((-1 + 2 * ease(u * 2)) if u < .5 else (1 - 2 * ease((u - .5) * 2)))
def extra_x(g, t):
    dx = 0.0
    for e in g["ev"]:
        d = ((t - e["t"]) + 6) % 12 - 6
        if e["kind"] == "escape":
            s = d / OVD + .5
            if 0 < s < 1: dx += e["side"] * OV * min(ss_(s / .36), ss_((1 - s) / .36))
        else:
            s = d / .30 + .5
            if 0 < s < 1: dx += e["side"] * 7.0 * math.sin(math.pi * s)
    return dx
def fish_x(g, t): return base_x(g, t) + extra_x(g, t)
def fish_y(g, t):
    return g["y"] + TH_ * g["dep"] + 5 * math.sin(2 * math.pi * g["bob"] * t / LOOP + g["bph"])
def facing(g, t):
    for e in g["ev"]:
        d = ((t - e["t"]) + 6) % 12 - 6
        if e["kind"] == "escape" and abs(d) < OVD / 2: return e["side"] * math.tanh(-d / .03)
    v = (fish_x(g, t + .012) - fish_x(g, t - .012)) / .024
    return math.tanh(v / 14.0)
def flash(g, t):
    """(strength, side) of a glass flash"""
    best = (0.0, 1)
    for e in g["ev"]:
        d = ((t - e["t"]) + 6) % 12 - 6
        if e["kind"] == "bump" and -.02 < d < .35: best = max(best, (math.exp(-max(0, d) * 9), e["side"]))
        if e["kind"] == "escape":
            for dd in (d + OVD * .30, d - OVD * .30):     # crossing out and back in
                if -.02 < dd < .35: best = max(best, (.9 * math.exp(-max(0, dd) * 9), e["side"]))
    return best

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
L1, L2 = "WHICH FISH", "ESCAPES ITS TANK?"
F_Q = font(TF_BOLD, 84)
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 30)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM = (.96, .91, .82)
BRASS = (.86, .70, .40); BRASS_LO = (.55, .42, .22)
AMB = (.97, .58, .18); AMB_LO = (.78, .33, .08)
W_TOP = (.13, .33, .36); W_BOT = (.05, .15, .17)

def water_rect(g): return skia.Rect(g["x"] - TW_ / 2 + GL, g["y"] + 9, g["x"] + TW_ / 2 - GL, g["y"] + TH_ - GL)

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        xl, xr = col_x(0) - TW_ / 2 - 4, col_x(NC - 1) + TW_ / 2 + 4
        for r in range(NR):
            y = row_y(r) + TH_
            # walnut shelf with a brass front edge
            c.drawRect(skia.Rect(xl - 4, y, xr + 4, y + 9), lin(0, y, 0, y + 9, [(.40, .26, .16), (.22, .14, .09)]))
            c.drawLine(xl - 4, y + .8, xr + 4, y + .8, S_(BRASS, .8, 1.4))
        for g in G:
            x, y = g["x"], g["y"]
            # warm light spill under each tank
            c.drawOval(skia.Rect(x - TW_ / 2 - 6, y + TH_ - 4, x + TW_ / 2 + 6, y + TH_ + 6), P_((1, .75, .45), .10))
            wr = water_rect(g)
            c.drawRect(wr, lin(0, wr.top(), 0, wr.bottom(), [W_TOP, W_BOT]))
            # sand
            sb = skia.Rect(wr.left(), wr.bottom() - 9, wr.right(), wr.bottom())
            p = skia.Path(); p.moveTo(wr.left(), wr.bottom() - 6)
            for k in range(9):
                xx = wr.left() + (k + 1) * wr.width() / 9
                p.quadTo(xx - wr.width() / 18, wr.bottom() - 10 - 2 * ((k * 7 + g["i"]) % 3), xx, wr.bottom() - 6)
            p.lineTo(wr.right(), wr.bottom()); p.lineTo(wr.left(), wr.bottom()); p.close()
            c.drawPath(p, lin(0, sb.top(), 0, sb.bottom(), [(.86, .62, .32), (.55, .36, .16)]))
            # air stone
            c.drawOval(skia.Rect(x + 30, wr.bottom() - 10, x + 42, wr.bottom() - 4), P_((.70, .68, .62)))
    return s.makeImageSnapshot()

def fish_path():
    body = skia.Path()
    L, Hh = FL / 2, FH / 2
    body.moveTo(L, 0)
    body.cubicTo(L * .8, -Hh * 1.1, -L * .5, -Hh * 1.05, -L * .78, 0)
    body.cubicTo(-L * .5, Hh * 1.05, L * .8, Hh * 1.1, L, 0)
    body.close()
    return body
BODY = fish_path()

def draw_fish(c, x, y, sx, wag, bright=1.0):
    c.save(); c.translate(x, y); c.scale(sx if abs(sx) > .08 else math.copysign(.08, sx), 1)
    L = FL / 2
    # tail
    tp = skia.Path(); tp.moveTo(-L * .70, 0)
    tp.lineTo(-L * 1.32, -FH * .62 + wag); tp.quadTo(-L * 1.12, wag * .5, -L * 1.32, FH * .62 + wag); tp.close()
    c.drawPath(tp, P_((min(1, AMB[0] * bright), AMB[1] * bright, AMB[2]), .92))
    # dorsal fin
    fp = skia.Path(); fp.moveTo(L * .25, -FH * .46); fp.quadTo(-L * .05, -FH * .95, -L * .40, -FH * .40); fp.close()
    c.drawPath(fp, P_(AMB_LO, .95))
    c.drawPath(BODY, lin(0, -FH / 2, 0, FH / 2, [(1, .80 * bright, .40), AMB, AMB_LO]))
    # gill line + side fin
    c.drawArc(skia.Rect(L * .15, -FH * .32, L * .55, FH * .32), 120, 120, False, S_((1, .9, .7), .55, 1.4))
    c.drawOval(skia.Rect(-L * .05, FH * .05, L * .30, FH * .32), P_((1, .82, .5), .8))
    c.drawCircle(L * .55, -FH * .10, 3.2, P_(CRM)); c.drawCircle(L * .60, -FH * .10, 1.7, P_((.08, .06, .05)))
    c.restore()

def draw_tank_dynamic(c, g, t, fish=True):
    wr = water_rect(g)
    x, y = g["x"], g["y"]
    # bubbles from the air stone
    for (bx, n, o) in g["bub"]:
        u = (t * n / LOOP + o) % 1.0
        by = wr.bottom() - 10 - u * (wr.height() - 14)
        bxx = x + 36 + 3 * math.sin(u * 14 + o * 6)
        c.drawCircle(bxx, by, 2.0 + 1.5 * u, S_((.75, .92, .95), .45 * (1 - u * .5), 1.0))
    if fish:
        fx = x + fish_x(g, t); fy = fish_y(g, t)
        wag = 4.0 * math.sin(2 * math.pi * g["wag"] * t / LOOP + g["wph"])
        c.save(); c.clipRect(wr, doAntiAlias=True)
        draw_fish(c, fx, fy, facing(g, t), wag)
        c.restore()
    # glass: frame, lid, glint
    outer = skia.Rect(x - TW_ / 2, y + 6, x + TW_ / 2, y + TH_)
    c.drawRect(outer, S_((.80, .90, .88), .55, GL))
    c.drawRect(skia.Rect(x - TW_ / 2 - 2, y, x + TW_ / 2 + 2, y + 8), lin(0, y, 0, y + 8, [(1, .86, .55), BRASS, BRASS_LO]))
    c.drawLine(x - TW_ / 2 + 12, wr.top() + 6, x - TW_ / 2 + 26, wr.top() + 6, S_((1, 1, 1), .14, 3))
    c.drawLine(x - TW_ / 2 + 9, wr.top() + 6, x - TW_ / 2 + 9, wr.bottom() - 16, S_((1, 1, 1), .08, 3))
    # water surface line
    c.drawLine(wr.left(), wr.top() + 1, wr.right(), wr.top() + 1, S_((.55, .85, .85), .35, 1.5))
    fs, side = flash(g, t)
    if fs > .02:
        wx = x + side * (TW_ / 2 - GL / 2)
        fy = fish_y(g, t)
        c.drawLine(wx, fy - 16, wx, fy + 16, S_((.85, 1, 1), .75 * fs, 3))
        for k in range(3):
            bu = (1 - fs) * (k + 1) * .5
            c.drawCircle(wx - side * (8 + 3 * k), fy - 6 - bu * 26 - k * 5, 2 + k * .6, S_((.8, .95, 1), .7 * fs, 1.1))

def draw_odd_outside(c, t):
    g = ODDG
    wr = water_rect(g)
    fx = g["x"] + fish_x(g, t)
    if abs(fx - g["x"]) + FL * .7 < wr.width() / 2: return
    fy = fish_y(g, t)
    wag = 4.0 * math.sin(2 * math.pi * g["wag"] * t / LOOP + g["wph"])
    c.save(); c.clipRect(wr, skia.ClipOp.kDifference, True)
    c.drawOval(skia.Rect(fx - FL * .55, fy + FH * .9, fx + FL * .55, fy + FH * 1.2), P_((0, 0, 0), .25))
    draw_fish(c, fx, fy, facing(g, t), wag, 1.0)
    # a couple of drips falling off it
    d = ((t - min(BT, key=lambda b: abs(((t - b) + 6) % 12 - 6))) + 6) % 12 - 6
    for k in range(2):
        yy = fy + FH * .4 + max(0, d + .3) * (60 + 30 * k)
        c.drawCircle(fx - 8 + 14 * k, yy, 2.2, P_((.75, .92, .95), .8))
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
            text(c, str(r + 1), 117, row_y(r) + TH_ / 2 + 14, F_AX, AMBER, .9)
        for g in G: draw_tank_dynamic(c, g, t)
        draw_odd_outside(c, t)
        yb = 1576
        text(c, "Comment its letter + number", W / 2, yb, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 38, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 36, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1650, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def plip(f0):
    n = int(.12 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.2 * (1 - np.exp(-t * 60)))       # rising bubble chirp
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 38) * np.minimum(1, t / .003) * .16
def tink(f0, bright=False):
    n = int(.4 * SR); t = np.arange(n) / SR
    f0 *= 1.04 if bright else 1.0
    s = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * d) for a, m, d in ((.16, 1, 9), (.06, 2.76, 16), (.03, 5.4, 26)))
    return s * np.minimum(1, t / .002)

def audio(path):
    m = Mix(LOOP + 2)
    ev = []
    for k, g in enumerate(G):
        evt = {round(e["t"], 3): e for e in g["ev"]}
        for (t0, s) in arrivals(g):
            hit = [e for e in g["ev"] if abs(((t0 - e["t"]) + 6) % 12 - 6) < .12]
            if hit and hit[0]["kind"] == "escape":
                ev.append((k, (hit[0]["t"] - OVD * .30) % LOOP, "tink", True))
                ev.append((k, (hit[0]["t"] + OVD * .30) % LOOP, "tink", True))
            elif hit:
                ev.append((k, hit[0]["t"] % LOOP, "tink", False))
                ev.append((k, t0, "plip", False))
            else:
                ev.append((k, t0, "plip", False))
    tt = np.array([e[1] for e in ev])
    for k, t0, typ, odd in ev:
        g = G[k]
        dens = math.sqrt(max(1, (np.abs(tt - t0) < .12).sum()))
        if typ == "plip":
            s = plip(note(4 + (9 - g["r"]) // 2 + (g["i"] % 3), 220.0)); a = .9 / dens
        else:
            s = tink(note(10 + (g["i"] % 3), 220.0), odd); a = .55
        m.add(s, t0, a, g["x"])
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    rg = np.random.default_rng(3)
    for buf in (m.L, m.R):
        buf += bp(rg.standard_normal(n), 80, 300) * .010      # aquarium hum
        buf += bp(rg.standard_normal(n), 2000, 6000) * .0025  # air-stone fizz
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "tanks; odd", ODD, "escapes at", BT, "A", round(A_, 1))
    print("decoys:", sorted([(g["lab"], round(e["t"], 2)) for g in G for e in g["ev"] if e["kind"] == "bump"
                             and min(abs(e["t"] - b) for b in BT) < .2]))
    print("total bumps", sum(1 for g in G for e in g["ev"] if e["kind"] == "bump"))
    for tb in BT:
        mov = sum(1 for g in G if abs(fish_x(g, tb + .05) - fish_x(g, tb - .05)) > 2.5)
        print("moving at", tb, ":", mov, " odd x", round(fish_x(ODDG, tb), 1))
    # seamless check
    print("loop err", max(abs(fish_x(g, 0) - fish_x(g, LOOP)) for g in G))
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
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_fishtanks.mp4"))
