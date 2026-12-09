"""SPOT IT v3 (18:00, 2026-12-09): WHICH BUCKET / TIPS TWICE?
64 identical WATER-PARK TIPPING BUCKETS (orange bucket with cream rim + dark hoops, swinging on a brass axle between two
cream posts, a pipe above pouring a thin stream into it, a shallow pool below) laid out as a SPLASH FUNNEL (7 columns A-G:
rows 1-8 full, row 9 B-F, row 10 C-E).  Every bucket fills (water level rising, a slight lean as it gets heavy), then tips
right over, dumps its water with a splash, swings back and wobbles upright - 3-5 times per loop, +-25% timing jitter,
random phase.  Decoys at the odd one's moments: buckets that rebound hard the other way after dumping, and buckets that
lurch half-over and fall back without pouring (both legal: one tip each).  ONE (ODD) twice per loop tips, swings back
upright and IMMEDIATELY tips again, empty (~0.55 s), then settles.
Rule type: TWICE.  Accent colour: ORANGE.
Sound: a soft wooden clonk when a bucket hits its stop + a splash when its water lands (pentatonic by row, panned by x,
density-normalised) over a seamless trickle bed; the odd one's second clonk is 5% higher with a tiny click.
Reproduce: python3 spot_buckets.py render x <outdir>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
from kit import *
from scipy.signal import butter, sosfilt
from scipy.interpolate import PchipInterpolator

OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/buckets"
LOOP = 12.0
TOTAL = int(LOOP * FPS)
LET = "ABCDEFG"
NC, NR = 7, 10
X0, X1 = 144.0, 958.0
YTOP, YBOT = 470.0, 1526.0
CWD = (X1 - X0) / NC
RH = (YBOT - YTOP) / NR
PCT = int(os.environ.get("PCT", "5"))
ODD = (os.environ.get("OL", "B"), int(os.environ.get("ON", "7")))
NDEC = int(os.environ.get("NDEC", "3"))       # per kind per event
E1 = float(os.environ.get("E1", "4.25"))
E2 = float(os.environ.get("E2", "10.15"))
rng = np.random.default_rng(int(os.environ.get("SEED", "1809")))

def present(i, r):
    if r <= 7: return True
    if r == 8: return 1 <= i <= 5
    return 2 <= i <= 4

G = []
for r in range(NR):
    for i in range(NC):
        if not present(i, r): continue
        cx = X0 + (i + .5) * CWD
        G.append(dict(lab=(LET[i], r + 1), odd=(LET[i], r + 1) == ODD, i=i, r=r, cx=cx, cy=YTOP + r * RH))
ODDG = [g for g in G if g["odd"]][0]

# local geometry (cell top = 0): pivot at (0, PY)
PY = 46.0
POOL = RH - 9.0           # pool surface (local y)
SC = float(os.environ.get("SC", "1.25"))
RT, RB, HT, HB = 27.0 * SC, 20.0 * SC, -20.0 * SC, 24.0 * SC   # bucket: top half-width, bottom half-width, top y, bottom y
POSTX = CWD / 2
NOZX = -9.0

# ---------------- motion ----------------
DT = 1 / 240.
TT = np.arange(0, LOOP, DT)
def curve(keys):
    k = np.array(keys, float)
    f = PchipInterpolator(k[:, 0], k[:, 1])
    return f, k[-1, 0]
TIP = curve([(0, 0), (.10, 28), (.20, 135), (.33, 131), (.62, -20), (.80, 7), (.95, -2), (1.10, 0)])
REB = curve([(0, 0), (.10, 28), (.20, 135), (.33, 131), (.60, -42), (.80, 15), (.97, -5), (1.15, 0)])
LUR = curve([(0, 0), (.14, 22), (.28, 44), (.48, 2), (.60, -8), (.74, 0)])
TWO = curve([(0, 0), (.10, 28), (.20, 135), (.33, 131), (.55, 4), (.60, 0), (.69, 45), (.79, 135), (.88, 131),
             (1.12, -20), (1.30, 7), (1.45, -2), (1.60, 0)])
POUR0, POUR1 = .12, .36      # water leaves between these (s after tip start)

def wrapd(t, t0):
    return (t - t0) % LOOP

def build(g):
    kind = g.get("dec", "")
    n = int(rng.integers(3, 6))
    iv = rng.uniform(.75, 1.25, n); iv = iv / iv.sum() * LOOP
    tips = np.cumsum(iv) - iv[0]
    if g["odd"]:
        tips = np.array([E1 - .2, E1 + 2.9, E2 - .2, E2 + 2.9]) % LOOP
        shapes = [TWO, TIP, TWO, TIP]
    else:
        if kind == "reb":
            k = int(rng.integers(0, n)); tips = (tips - tips[k] + g["te"] - .2) % LOOP
        else:
            tips = (tips + rng.uniform(0, LOOP)) % LOOP
        shapes = [TIP] * n
        if kind == "reb":
            shapes[k] = REB
    order = np.argsort(tips); tips = tips[order]; shapes = [shapes[j] for j in order]
    ang = np.zeros_like(TT); vol = np.zeros_like(TT)
    # volume: fills from end of last pour to next tip start
    for j, (t0, (f, dur)) in enumerate(zip(tips, shapes)):
        d = wrapd(TT, t0)
        m = d < dur
        ang[m] = f(d[m])
    for j, t0 in enumerate(tips):
        prev = tips[j - 1]
        start = prev + POUR1
        span = (t0 - start) % LOOP
        d = wrapd(TT, start)
        m = d < span
        vol[m] = np.maximum(vol[m], d[m] / span)
        d2 = wrapd(TT, t0)
        m2 = d2 < POUR1
        vol[m2] = np.maximum(vol[m2], np.clip(1 - (d2[m2] - POUR0) / (POUR1 - POUR0), 0, 1))
    # lean as it gets heavy
    lean = 7 * vol ** 2
    still = np.ones_like(TT, bool)
    for t0, (f, dur) in zip(tips, shapes):
        still &= wrapd(TT, t0) >= dur
    ang = ang + np.where(still, lean, 0)
    if kind == "lur":
        t0 = g["te"] - .1
        # keep away from own tips
        d = wrapd(TT, t0); m = d < LUR[1]
        ang[m] = ang[m] + LUR[0](d[m])
    g["tips"] = tips; g["shapes"] = shapes; g["ang"] = ang; g["vol"] = vol

def far_from_tips(g, te):
    return all(min(abs(wrapd(te, t)), abs(wrapd(t, te))) > 1.3 for t in g["tips"])

build(ODDG)
cand = [g for g in G if not g["odd"] and abs(g["r"] - ODDG["r"]) <= 3 and abs(g["i"] - ODDG["i"]) <= 3
        and not (abs(g["r"] - ODDG["r"]) <= 1 and abs(g["i"] - ODDG["i"]) <= 1)]
rng.shuffle(cand)
kk = 0
for e in (E1, E2):
    for kind in ("reb", "lur"):
        for _ in range(NDEC):
            g = cand[kk]; kk += 1
            g["dec"] = kind; g["te"] = e + rng.uniform(-.15, .15)
for g in G:
    if g["odd"]: continue
    if g.get("dec") == "lur":
        for _ in range(200):
            build(g)
            if far_from_tips(g, g["te"]): break
    else:
        build(g)
DEC = [(g["lab"], g["dec"]) for g in G if g.get("dec")]

def val(arr, t):
    t = t % LOOP
    kf = t / DT; k0 = int(kf) % len(TT); k1 = (k0 + 1) % len(TT); w = kf - int(kf)
    return arr[k0] * (1 - w) + arr[k1] * w

def pour_events(g):
    """(t_land, strength) for tips that carry water"""
    ev = []
    for t0, sh in zip(g["tips"], g["shapes"]):
        ev.append((t0 + .30, 1.0))
    return ev

# ---------------- drawing ----------------
def c4(c, a=1.0): return skia.Color4f(*[min(1, max(0, v)) for v in c], a)
def P_(col, a=1.0, **kw): return skia.Paint(AntiAlias=True, Color4f=c4(col, a), **kw)
def S_(col, a, w): return P_(col, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                             StrokeJoin=skia.Paint.kRound_Join)
def lin(x0, y0, x1, y1, cols, pos=None, alphas=None):
    alphas = alphas or [1] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [c4(cc, a).toColor() for cc, a in zip(cols, alphas)], pos))
def rr(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
L1, L2 = os.environ.get("L1", "WHICH BUCKET"), os.environ.get("L2", "TIPS TWICE?")
FQ = float(os.environ.get("FQ", "88"))
F_PCT = font(TF_BOLD, 38); F_AX = font(TF_SB, 34)
F_CTA = font(TF_SB, 42); F_LIKE = font(TF_SERIF_I, 36)

CRM_HI, CRM, CRM_LO = (1.0, .97, .90), (.90, .85, .74), (.50, .45, .38)
OR_HI, OR, OR_LO = (1.0, .74, .36), (.98, .48, .10), (.50, .17, .02)
ACC = (1.0, .55, .16)
BRASS_HI, BRASS, BRASS_LO = (1.0, .88, .55), (.80, .60, .28), (.40, .27, .10)
WAT_HI, WAT, WAT_LO = (.88, .97, 1.0), (.55, .80, .95), (.20, .40, .55)

def bucket_path(shrink=0.0):
    p = skia.Path()
    p.moveTo(-RT + shrink, HT + shrink * .5); p.lineTo(RT - shrink, HT + shrink * .5)
    p.lineTo(RB - shrink, HB - shrink); p.lineTo(-RB + shrink, HB - shrink); p.close()
    return p
BPATH = bucket_path(); BIN = bucket_path(3.2)

def rot(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return x * ca - y * sa, x * sa + y * ca

def draw_bucket(c, ang, vol, t):
    a = math.radians(ang)
    c.save(); c.translate(0, PY)
    c.save(); c.rotate(ang)
    c.drawPath(BPATH, lin(-RT, 0, RT, 0, [OR_LO, OR_HI, OR, OR_LO], [0, .3, .68, 1]))
    # water inside: world-horizontal surface
    if vol > .01:
        pts = [rot(x, y, a) for x, y in ((-RT + 3, HT + 2), (RT - 3, HT + 2), (RB - 3, HB - 3), (-RB + 3, HB - 3))]
        ys = [p[1] for p in pts]
        lo, hi = max(ys), min(ys)
        lvl = lo - (lo - hi) * min(1, vol) * .92
        c.save(); c.clipPath(BIN, doAntiAlias=True)
        c.rotate(-ang)
        c.drawRect(skia.Rect(-60, lvl, 60, lo + 4), lin(0, lvl, 0, lo, [WAT_HI, WAT, WAT_LO], [0, .25, 1], [.95, .92, .92]))
        c.drawLine(-60, lvl, 60, lvl, S_(WAT_HI, .9, 2.2))
        c.restore()
    else:
        c.drawPath(BIN, lin(-RT, 0, RT, 0, [(.40, .14, .03), (.72, .32, .08), (.40, .14, .03)]))
        c.drawPath(BIN, S_(OR_HI, .5, 1.4))
    # hoops + rim
    for yy, ww in ((HT + 14, RT - (RT - RB) * 14 / (HB - HT)), (HB - 8, RB + (RT - RB) * 8 / (HB - HT))):
        c.drawLine(-ww, yy, ww, yy, S_((.35, .12, .02), .85, 2.6))
    c.drawRRect(rr(-RT - 3, HT - 3, RT + 3, HT + 3, 3), lin(0, HT - 3, 0, HT + 3, [CRM_HI, CRM_LO]))
    c.restore()
    c.drawCircle(0, 0, 6.5, lin(-5, -5, 5, 5, [BRASS_HI, BRASS, BRASS_LO]))
    c.restore()

def draw_frame(c):
    for sx in (-1, 1):
        x = sx * POSTX
        c.drawRRect(rr(x - 3.5, PY - 10, x + 3.5, POOL + 2, 2.5), lin(x - 3.5, 0, x + 3.5, 0, [CRM_LO, CRM_HI, CRM]))
        c.drawCircle(x, PY, 4.2, lin(x - 4, PY - 4, x + 4, PY + 4, [BRASS_HI, BRASS_LO]))
    c.drawLine(-POSTX, PY, POSTX, PY, S_(BRASS, .9, 3.0))

def stream(c, ang, t, phase):
    # always-on feed stream from the nozzle down into the bucket (hidden behind it) or through to the pool
    y0 = 12.0
    c.drawLine(NOZX, y0, NOZX, POOL, S_(WAT, .55, 3.2))
    off = ((t * 3.1 + phase) % 1.0) * 18
    for k in range(int((POOL - y0) / 18) + 1):
        yy = y0 + off + k * 18
        if yy < POOL - 3: c.drawLine(NOZX, yy, NOZX, min(POOL, yy + 5), S_(WAT_HI, .8, 2.0))

def pour_sheet(c, ang, vol_out, s):
    """water leaving the lip: from rotated lip down to the pool"""
    a = math.radians(ang)
    lip = max([rot(x, y, a) for x, y in ((-RT, HT), (RT, HT))], key=lambda p: p[1])
    lx, ly = lip[0], lip[1] + PY
    w = 4 + 10 * vol_out
    p = skia.Path(); p.moveTo(lx - w / 2, ly)
    p.cubicTo(lx - w / 2 + 6, ly + 20, lx - 2, POOL - 20, lx - w * .8, POOL)
    p.lineTo(lx + w * .8 + 8, POOL)
    p.cubicTo(lx + w / 2 + 8, POOL - 20, lx + w / 2 + 6, ly + 20, lx + w / 2, ly)
    p.close()
    c.drawPath(p, lin(0, ly, 0, POOL, [WAT_HI, WAT], alphas=[.9 * min(1, vol_out * 2), .7 * min(1, vol_out * 2)]))
    return lx

_dr = np.random.default_rng(77)
DROPS = [(_dr.uniform(-1, 1, 9), _dr.uniform(.5, 1.0, 9)) for _ in range(16)]

def splash(c, x, s, k):
    """s: seconds since water hit the pool"""
    if s < 0 or s > .7: return
    vx, vy = DROPS[k % 16]
    for a, b in zip(vx, vy):
        px = x + a * 70 * s
        py = POOL - (b * 150 * s - 520 * s * s)
        if py <= POOL:
            c.drawCircle(px, py, 2.6, P_(WAT_HI, .9 * (1 - s / .7)))
    for kk in range(2):
        rr_ = 6 + 60 * (s - kk * .12)
        if rr_ > 6:
            c.drawOval(skia.Rect(x - rr_, POOL - rr_ * .16, x + rr_, POOL + rr_ * .16),
                       S_(WAT_HI, .55 * max(0, 1 - s / .7), 1.6))

def static_layer():
    s = skia.Surface.MakeRaster(INFO)
    with s as c:
        c.drawImage(background(1000), 0, 0)
        for r in range(NR):
            row = [g for g in G if g["r"] == r]
            xa, xb = row[0]["cx"] - CWD / 2 + 4, row[-1]["cx"] + CWD / 2 - 4
            y0 = YTOP + r * RH
            # pool tray
            c.drawRRect(rr(xa, y0 + POOL - 2, xb, y0 + RH + 1, 4), lin(0, y0 + POOL, 0, y0 + RH, [(.16, .36, .46), (.05, .12, .16)]))
            c.drawLine(xa + 2, y0 + POOL - 1, xb - 2, y0 + POOL - 1, S_(WAT_HI, .55, 1.6))
            c.drawRRect(rr(xa - 3, y0 + RH - 3, xb + 3, y0 + RH + 3, 3), lin(0, y0 + RH - 3, 0, y0 + RH + 3, [CRM_HI, CRM_LO]))
            # feed pipe
            c.drawRRect(rr(xa, y0 + 2, xb, y0 + 9, 3.5), lin(0, y0 + 2, 0, y0 + 9, [BRASS_HI, BRASS, BRASS_LO]))
            for g in row:
                c.drawRRect(rr(g["cx"] + NOZX - 4, y0 + 7, g["cx"] + NOZX + 4, y0 + 14, 2), lin(0, y0 + 7, 0, y0 + 14, [BRASS, BRASS_LO]))
        for i in range(NC):
            text(c, LET[i], X0 + (i + .5) * CWD, 458, F_AX, ACC, .95)
        for r in range(NR):
            row = [g for g in G if g["r"] == r]
            text(c, str(r + 1), row[0]["cx"] - CWD / 2 - 8 if r >= 8 else X0 - 12, YTOP + r * RH + PY + 14, F_AX, ACC, .95,
                 align="right")
    return s.makeImageSnapshot()

BASE = None
def frame(f):
    global BASE
    if BASE is None: BASE = static_layer()
    t = (f / FPS) % LOOP
    out = skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BASE, 0, 0)
        fq = FQ
        while max(sum(font(TF_BOLD, fq).measureText(ch) for ch in s) + len(s) for s in (L1, L2)) > 860: fq -= 1
        F_Q = font(TF_BOLD, fq)
        text(c, L1, W / 2, 236, F_Q, CREAM, 1.0, spacing=1)
        text(c, L2, W / 2, 328, F_Q, ACC, 1.0, spacing=1)
        s_ = f"ONLY {PCT}% CAN FIND IT"
        tw = sum(F_PCT.measureText(ch) for ch in s_) + 2 * (len(s_) - 1)
        c.drawRRect(rr(W / 2 - tw / 2 - 30, 360, W / 2 + tw / 2 + 30, 418, 29), P_((.75, .2, .14), .92))
        text(c, s_, W / 2, 403, F_PCT, (1, .96, .9), 1.0, spacing=2)
        for k, g in enumerate(G):
            c.save(); c.translate(g["cx"], g["cy"])
            ang = val(g["ang"], t); vol = val(g["vol"], t)
            stream(c, ang, t, k * .37)
            draw_frame(c)
            # pour + splash
            for j, (t0, sh) in enumerate(zip(g["tips"], g["shapes"])):
                d = (t - t0) % LOOP
                if POUR0 - .02 < d < POUR1 + .08:
                    vo = math.sin(math.pi * min(1, max(0, (d - POUR0 + .02) / (POUR1 - POUR0 + .1))))
                    a_now = sh[0](min(d, sh[1]))
                    lx = pour_sheet(c, a_now, vo, d)
                    g.setdefault("lx", {})[j] = lx
                splash(c, 28.0, d - .30, k * 3 + j)
            draw_bucket(c, ang, vol, t)
            c.restore()
        yb = 1570
        text(c, "Comment its letter + number", W / 2, yb - 6, F_CTA, CREAM, .95)
        s1 = "Like it if you found it "
        fe = font(TF_EMOJI, 30)
        w1, w2 = F_LIKE.measureText(s1), fe.measureText("👍")
        x0 = W / 2 - (w1 + w2) / 2
        text(c, s1, x0, yb + 30, F_LIKE, CREAM, .6, align="left")
        c.drawString("👍", x0 + w1, yb + 28, fe, skia.Paint(AntiAlias=True, Alphaf=.8))
        text(c, "@whatiffun", W / 2, 1641, F_MARK, CREAM, .42)
    return out

# ---------------- sound ----------------
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
_cr = np.random.default_rng(9)
def clonk(f0, odd=False):
    f = f0 * (1.05 if odd else 1.0)
    n = int(.4 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 16) + .35 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 30) \
        + .35 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 12)
    s += bp(_cr.standard_normal(n), 500, 2500) * np.exp(-t * 110) * .25
    if odd:
        s += bp(_cr.standard_normal(n), 3000, 7000) * np.exp(-t * 180) * .15
    return s * np.minimum(1, t * 600)
def splosh():
    n = int(.6 * SR); t = np.arange(n) / SR
    s = bp(_cr.standard_normal(n), 400, 5000) * (np.minimum(1, t * 80) * np.exp(-t * 7))
    s += .4 * bp(_cr.standard_normal(n), 150, 600) * np.exp(-t * 14)
    return s / np.abs(s).max()
SPL = [splosh() for _ in range(6)]
SND = {}
def audio(path):
    m = Mix(LOOP + 1)
    evs = []
    for g in G:
        f0 = note(3 + (9 - g["r"]) // 2 + (g["i"] % 2), 196.0)
        for t0, sh in zip(g["tips"], g["shapes"]):
            evs.append((t0 + .2, "c", f0, False, g["cx"]))          # hits the tipped stop
            evs.append((t0 + .30, "s", 0, False, g["cx"] + 28))       # water lands
            if sh is TWO:
                evs.append((t0 + .79, "c", f0, True, g["cx"]))
    allt = np.sort([e[0] % LOOP for e in evs if e[1] == "c"])
    for k, (t0, kind, p, od, x) in enumerate(evs):
        t0 = t0 % LOOP
        dens = np.searchsorted(allt, t0 + .12) - np.searchsorted(allt, t0 - .12)
        if kind == "c":
            key = (round(p, 2), od)
            if key not in SND: SND[key] = clonk(p, od)
            m.add(SND[key], t0, .26 / math.sqrt(max(1, dens)), x)
        else:
            m.add(SPL[k % 6], t0, .10 / math.sqrt(max(1, dens)), x)
    n = int(LOOP * SR)
    m.L[:m.N - n] += m.L[n:]; m.R[:m.N - n] += m.R[n:]
    m.L, m.R, m.N = m.L[:n], m.R[:n], n
    for ch, seed in ((m.L, 1), (m.R, 2)):     # seamless trickle bed
        X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        X *= 1 / (1 + ((fr - 2200) / 1200) ** 2)
        bed = np.fft.irfft(X, n)
        swell = 1 + .25 * np.sin(2 * np.pi * 3 * np.arange(n) / n + seed)
        ch += bed / np.abs(bed).max() * .02 * swell
    return m.save(path, fade_in=.0, fade_out=.01)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(len(G), "buckets; odd", ODD, "tips", np.round(ODDG["tips"], 2), "decoys", DEC)
    if sys.argv[1] == "preview":
        for f in [int(x) for x in sys.argv[2].split(",")]:
            frame(f).makeImageSnapshot().save(f"{OUT}/P_{f:04d}.png", skia.kPNG)
    elif sys.argv[1] == "audio":
        print(audio(f"{OUT}/spot.wav"))
    else:
        w = Writer(f"{OUT}/silent.mp4")
        NSUB = int(os.environ.get("NSUB", "2"))
        for f in range(TOTAL):
            acc = None
            for k in range(NSUB):
                a = frame(f + .4 * (k - (NSUB - 1) / 2) / NSUB).makeImageSnapshot().toarray().astype(np.float32)
                acc = a if acc is None else acc + a
            w.p.stdin.write((acc / NSUB + .5).astype(np.uint8).tobytes())
        print("video", w.close())
        print(audio(f"{OUT}/spot.wav"))
        print("mux", mux(f"{OUT}/silent.mp4", f"{OUT}/spot.wav", f"{OUT}/spot_buckets.mp4"))
