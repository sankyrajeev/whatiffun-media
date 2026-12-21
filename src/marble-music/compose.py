"""Film MARBLE MUSIC from the rendered wall: a 1080x1920 window follows the marble down the wall; every pad
lights up the instant it is struck; the soundtrack is synthesised from the same hit list (one note per hit).
    python3 compose.py plan/<song>.json [stills t1,t2,...]  -> out/<song>.mp4 (or stills/*.png)"""
import json, math, os, subprocess, sys, wave
import numpy as np, skia
from PIL import Image
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
P = json.load(open(sys.argv[1])); SONG = P["song"]
RD = os.path.join(HERE, "render", SONG)
W, H, FPS, SR = 1080, 1920, 30, 48000
G = P["g"]; BR = P["ball_r"]
CREAM, AMBER = (0.96, 0.92, 0.84), (0.88, 0.64, 0.30)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
FD = os.path.join(ROOT, "fonts") + "/"
TF_SERIF_I = skia.Typeface.MakeFromFile(FD + "InstrumentSerif-Italic.ttf")
TF_SEMI = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_XB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
def font(tf, s):
    f = skia.Font(tf, s); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); return f
def ss(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def sk(arr):  # RGBA uint8 (straight alpha) -> skia image (premultiplied)
    a = arr.astype(np.float32); a[..., :3] *= a[..., 3:4] / 255.0
    return skia.Image.fromarray(a.astype(np.uint8), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)

# ---------------- motion ----------------
HITS = P["hits"]; LOOP = bool(P.get("loop"))
# 2026-12-19: skip the silent pre-roll so the first chime is struck IN frame 1, trail already drawn (reviews: "no strike in frame 1")
SHIFT = HITS[0]["t"]
for _h in HITS: _h["t"] -= SHIFT
P["t_end"] -= SHIFT
def ball_at(t):
    if LOOP:
        k = math.floor(t / P["t_end"] + 1e-9); t -= k * P["t_end"]
        h = [h for h in HITS if h["t"] <= t + 1e-6][-1]; dt = t - h["t"]
        return np.array([h["x"], h["y"] + k * P["period_y"]]) + np.array(h["vout"]) * dt + np.array([0, .5 * G]) * dt * dt
    if t <= HITS[0]["t"]:
        dt = HITS[0]["t"] - t; vin = np.array(HITS[0]["vin"])
        return np.array([HITS[0]["x"], HITS[0]["y"]]) - vin * dt + np.array([0, .5 * G]) * dt * dt
    for h in reversed(HITS):
        if t >= h["t"]:
            dt = t - h["t"]
            return np.array([h["x"], h["y"]]) + np.array(h["vout"]) * dt + np.array([0, .5 * G]) * dt * dt
TJ = json.load(open(os.path.join(RD, "tiles.json")))
AX, BX, AY, BY = TJ["ax"], TJ["bx"], TJ["ay"], TJ["by"]          # design (x, y) on the pad plane -> strip px
def to_px(x, y): return AX * x + BX, AY * y + BY
T_END = P["t_end"]; NF = int(round(T_END * FPS))
TS = np.arange(NF) / FPS
BXY = np.array([ball_at(t) for t in TS])
# camera: keep the marble a little above centre, smoothed both ways so it glides (and anticipates the drops)
last_y = HITS[-1]["y"]
# 2026-12-14: marble at 0.40 H (was 0.52) so more of the coming chimes are in view below it (reviews: "sparse")
target = AY * np.minimum(BXY[:, 1], last_y + 260) + BY - 0.40 * H
sig = 0.32 * FPS; kx = np.arange(-int(3 * sig), int(3 * sig) + 1); kern = np.exp(-0.5 * (kx / sig) ** 2); kern /= kern.sum()
pad_t = np.concatenate([np.full(len(kx), target[0]), target, np.full(len(kx), target[-1])])
CAM = np.convolve(pad_t, kern, mode="same")[len(kx):-len(kx)]
if LOOP:                                   # the path repeats one wall-length lower, so smooth it across the join
    DPX = AY * P["period_y"]
    tgt = np.concatenate([AY * BXY[:, 1] + BY - 0.40 * H + k * DPX for k in (-1, 0, 1)])
    CAM = np.convolve(tgt, kern, mode="same")[NF:2 * NF]
# spin: a marble rolling along the wall turns about the view axis; angle follows horizontal travel
SPIN = np.cumsum(np.r_[0, np.diff(BXY[:, 0])]) / BR

# ---------------- wall strips ----------------
def load_strip(state):
    tiles = []
    for k in range(TJ["tiles"]):
        im = Image.open(os.path.join(RD, f"{state}_{k:02d}.png")).convert("RGBA")
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        tiles.append(np.asarray(im))
    st = np.concatenate(tiles, 0)
    if not LOOP: return st
    # one exact period: resample so it is a whole number of px, cross-fading the wood grain over the last 260 px
    n = PER; y0 = 40; seg = st[y0:y0 + n].astype(np.float32); u = np.linspace(0, 1, 260)[:, None, None]; u = u * u * (3 - 2 * u)
    seg[:260] = st[y0 + n:y0 + n + 260] * (1 - u) + seg[:260] * u
    return np.roll(seg.round().astype(np.uint8), y0, axis=0)          # row r now shows wall px == r (mod period)
if LOOP: PER = int(round(DPX))
IDLE = load_strip("idle"); LIT = load_strip("lit")
# one lit sprite per pad: the lit wall around the pad, feathered so only the pad and its glow light up
SPR = []; IDL = []          # IDL (loop mode): the unlit pads cut out tightly, redrawn over the wall light so brass stays gold
WARM = skia.ColorFilters.Blend(skia.Color(255, 188, 96), skia.BlendMode.kModulate)
DECOR = P.get("decor", [])
if LOOP:                                   # unroll three copies of the wall so everything below can index it directly
    IDLE = np.concatenate([IDLE] * 3, 0); LIT = np.concatenate([LIT] * 3, 0); OFF = PER
    HITS1 = HITS
    HITS = [dict(h, t=h["t"] + k * T_END, y=h["y"] + k * P["period_y"], k=k) for k in (-1, 0, 1) for h in HITS1]
    P["pads"] = [dict(p, y=p["y"] + k * P["period_y"]) for k in (-1, 0, 1) for p in P["pads"]]
    DECOR = [dict(d, y=d["y"] + k * P["period_y"]) for k in (-1, 0, 1) for d in DECOR]
    BY += OFF; CAM = CAM + OFF
for k, pd in enumerate(P["pads"] + DECOR):
    rad = pd["len"] / 2 + 46
    cxp, cyp = to_px(pd["x"], pd["y"])
    x0, x1 = int(cxp - rad * AX), int(cxp + rad * AX); y0, y1 = int(cyp - rad * AX), int(cyp + rad * AX)
    x0c, x1c = max(0, x0), min(W, x1); y0c, y1c = max(0, y0), min(len(LIT), y1)
    if y1c - y0c < 8: SPR.append((sk(np.zeros((8, 8, 4), np.uint8)), 0, -10 ** 6)); IDL.append(SPR[-1]); continue
    crop = LIT[y0c:y1c, x0c:x1c].copy()
    yy, xx = np.mgrid[y0c:y1c, x0c:x1c].astype(np.float32)
    dxd, dyd = (xx - cxp) / AX, (yy - cyp) / AY                   # back to design units
    ux, uy = math.cos(pd["ang"]), math.sin(pd["ang"])
    along = dxd * ux + dyd * uy; perp = -dxd * uy + dyd * ux
    m = np.clip(1.0 - np.maximum(np.abs(along) - pd["len"] / 2, 0) / 40.0, 0, 1) * np.clip(1.0 - np.maximum(np.abs(perp) - pd["half"] - 14, 0) / 40.0, 0, 1)
    if LOOP:                                    # tight cut-out; the glow around it is added light (halo), not a brown patch
        m = np.clip(1 - (np.abs(along) - pd["len"] / 2 - 1) / 3, 0, 1) * np.clip(1 - (np.abs(perp) - pd["half"] - 1) / 3, 0, 1)
    crop[..., 3] = (m ** 1.5 * 255).astype(np.uint8)
    SPR.append((sk(crop), x0c, y0c))
    if LOOP:
        cr = IDLE[y0c:y1c, x0c:x1c].astype(np.float32)
        dl, dp = np.abs(along) - pd["len"] / 2, np.abs(perp) - pd["half"]
        cr[..., :3] = np.clip(cr[..., :3] * np.array([1.30, 1.18, 1.0]) , 0, 255)
        cr[..., 3] = np.clip(1 - (dl - 1) / 3, 0, 1) * np.clip(1 - (dp - 1) / 3, 0, 1) * 255
        IDL.append((sk(cr.astype(np.uint8)), x0c, y0c))
ECHO = [sorted((len(HITS) + j for j, d in enumerate(DECOR) if math.hypot(d["x"] - h["x"], d["y"] - h["y"]) < 330),
               key=lambda k: math.hypot(DECOR[k - len(HITS)]["x"] - h["x"], DECOR[k - len(HITS)]["y"] - h["y"]))[:2] for h in HITS]
if LOOP:                                   # finale: in the last section every note ripples out through all the side chimes on screen
    LAST = max(h["sec"] for h in HITS)
    ECHO = [e if h["sec"] < LAST else sorted((len(HITS) + j for j, d in enumerate(DECOR) if abs(d["y"] - h["y"]) < 620),
            key=lambda k: math.hypot(DECOR[k - len(HITS)]["x"] - h["x"], DECOR[k - len(HITS)]["y"] - h["y"])) for h, e in zip(HITS, ECHO)]
ECHO_FIRST = {}
for _h, _n in zip(HITS, ECHO):
    for _k in _n: ECHO_FIRST.setdefault(_k, _h)
BALL = [sk(np.asarray(Image.open(os.path.join(RD, f"ball_{k:02d}.png")).convert("RGBA"))) for k in range(36)]
BALL_SPAN = 2.6 * BR * AX

# ---------------- overlay ----------------
def overlay(c, t):
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(
        (W / 2, H * 0.5), 1150, [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.0), skia.Color4f(0.01, 0.008, 0.006, 0.7)], [0, .45, 1])))
    # soft dark bands so the text reads over the wall
    c.drawRect(skia.Rect(0, 0, W, 470), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 0), (0, 470)], [skia.Color4f(0.02, 0.016, 0.012, 0.92), skia.Color4f(0.02, 0.016, 0.012, 0.0)])))
    c.drawRoundRect(skia.Rect(285, 180, 795, 385), 60, 60, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.02, 0.016, 0.012, 0.85),
               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))     # clear band behind the headline
    c.drawRect(skia.Rect(0, 1380, W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 1380), (0, H)], [skia.Color4f(0.02, 0.016, 0.012, 0.0), skia.Color4f(0.02, 0.016, 0.012, 0.95)])))
    c.drawOval(skia.Rect(250, 1470, 830, 1665), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.02, 0.016, 0.012, 0.8),
               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 45)))      # clear band behind the CTA
    def ctext(s, y, f, rgb, a=1.0):
        w = f.measureText(s); c.drawString(s, W / 2 - w / 2, y, f, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*rgb, a)))
    ctext("GUESS", 268, font(TF_XB, 96), CREAM)
    ctext("THE SONG", 370, font(TF_XB, 96), AMBER)
    ctext("Comment the song", 1534, font(TF_SEMI, 44), CREAM)
    ctext("Like it if you got it", 1590, font(TF_SERIF_I, 36), CREAM, 0.75)
    ctext("@whatiffun", 1640, font(TF_SERIF_I, 32), CREAM, 0.6)

surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
IDLE_SK = None
def halo(c, k, a, top):
    pd = (P["pads"] + DECOR)[k]; x, y = to_px(pd["x"], pd["y"]); hl, hh = pd["len"] / 2 * AX, pd["half"] * AY
    c.save(); c.translate(x, y - top); c.rotate(math.degrees(pd["ang"]))
    c.drawRoundRect(skia.Rect(-hl - 8, -hh - 8, hl + 8, hh + 8), 14, 14, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus,
        Color4f=skia.Color4f(1.0, 0.62, 0.22, a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
    c.restore()

def wall_light(c, t, fi, top):
    # 2026-12-20: each section washes the wall in its own light (reviews 12-18/12-19: "stronger colour change per section")
    cur = [h for h in HITS if h["t"] <= t]
    if cur:
        sec = cur[-1]["wash"]; t0 = next(h["t"] for h in HITS if h["wash"] == sec); u = ss((t - t0) / 0.35) if sec else 1.0
        gn = 1.0
        if LOOP:                               # lights by the clock, each change finishing just before its beat (frame 1 = full colour)
            ph = (t + 0.4) / T_END * 4; sec = math.floor(ph); u = ss((ph - sec) * T_END / 4 / 0.2); gn = 2.1
        for s_, al in ((sec - 1, 1 - u), (sec, u)):
            if (s_ < 0 and not LOOP) or al <= 0: continue
            rgb = WASH[s_ % len(WASH)]
            cxw, cyw = to_px(BXY[fi][0], BXY[fi][1])
            c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(
                (cxw * 0.4 + W * 0.3, cyw - top), 1150, [skia.Color4f(*rgb, 0.30 * al * gn), skia.Color4f(*rgb, 0.15 * al * gn * 1.2), skia.Color4f(*rgb, 0.04 * al * gn * 1.5)], [0, .45, 1])))

def frame(fi):
    global IDLE_SK
    t = TS[fi]; top = int(round(CAM[fi]))
    with surf as c:
        top = max(0, min(top, len(IDLE) - H))
        c.drawImage(sk(IDLE[top:top + H]), 0, 0)
        if LOOP:
            wall_light(c, t, fi, top)
            for k, h in enumerate(HITS):
                dt = t - h["t"]
                if dt < 0: break
                if SPR[k][2] + SPR[k][0].height() >= top and SPR[k][2] <= top + H: halo(c, k, 0.16 + 0.75 * math.exp(-dt / 0.22), top)
            for img, sx, sy in IDL:
                if sy + img.height() >= top and sy <= top + H: c.drawImage(img, sx, sy - top)
        for k, pd in enumerate(P["pads"] + DECOR):   # standing glow: glass is too dark on walnut; chimes above the start are lit
            a = 0.62 if pd["y"] < HITS[0]["y"] - 40 and not LOOP else 0.34 if pd["fam"] == "glass" else 0
            img, sx, sy = SPR[k]
            if not a or sy + img.height() < top or sy > top + H: continue
            p = skia.Paint(ColorFilter=WARM); p.setAlphaf(a); c.drawImage(img, sx, sy - top, SAMP, p)
        # the side chimes answer the melody: each note makes its two nearest silent chimes shimmer, then keep an ember
        for h, near in zip(HITS, ECHO):
            dt = t - h["t"]
            if dt < 0: break
            for k in near:
                img, sx, sy = SPR[k]
                if sy + img.height() < top or sy > top + H: continue
                a = 0.75 * math.exp(-dt / 0.3) if dt < 1.5 else 0
                if LOOP and h["sec"] == LAST:
                    pd = DECOR[k - len(HITS)]; w = dt - math.hypot(pd["x"] - h["x"], pd["y"] - h["y"]) / 2600
                    a = 0.9 * math.exp(-w / 0.12) if 0 <= w < 0.6 else 0
                    if a > 0.05: halo(c, k, 0.55 * a, top)
                if ECHO_FIRST[k] is h and not (LOOP and h["sec"] == LAST): a = max(a, 0.22)
                if a < 0.02: continue
                p = skia.Paint(ColorFilter=WARM); p.setAlphaf(a); c.drawImage(img, sx, sy - top, SAMP, p)
        # lit pads (flash on strike, then a soft ember)
        for k, h in enumerate(HITS):
            dt = t - h["t"]
            if 0 <= dt:                    # struck pads flash, then keep a soft ember so the played path stays visible
                img, sx, sy = SPR[k]
                if sy + img.height() < top or sy > top + H: continue
                p = skia.Paint(ColorFilter=WARM); p.setAlphaf(0.5 if LOOP else 0.34); c.drawImage(img, sx, sy - top, SAMP, p)
                a = math.exp(-dt / 0.2) * min(1, dt / 0.02 + 0.95)
                if a < 0.01: continue
                p = skia.Paint(); p.setAlphaf(min(1, a))
                c.drawImage(img, sx, sy - top, SAMP, p)
        r = BR * AX
        # 2026-12-15: glowing comet trail (last 0.45 s of the path) so the marble's route reads even in a still
        # (reviews 12-11 → 12-15: "marble alone on bare wood")
        NT = int(0.45 * FPS)
        pts = [to_px(*(BXY[j] if j >= 0 else ball_at(j / FPS))) for j in range(fi - NT, fi + 1)]
        NL = 14 if LOOP else 6                                   # nested tails: alpha and width build up towards the marble
        for L in range(NL):
            sub = pts[int(L * len(pts) / NL):]
            if len(sub) < 2: continue
            path = skia.Path(); path.moveTo(sub[0][0], sub[0][1] - top)
            for (x, y) in sub[1:]: path.lineTo(x, y - top)
            u = (L + 1) / NL
            for wdt, al, blur in ((r * 1.5 * u + 4, 0.30 / NL, 10), (r * 0.5 * u + 2, 0.72 / NL, 1.5 if LOOP else 0)):
                pp = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Style=skia.Paint.kStroke_Style, StrokeWidth=wdt,
                                StrokeCap=skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join, Color4f=skia.Color4f(1, .72, .35, al))
                if blur: pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
                c.drawPath(path, pp)
        if not LOOP: wall_light(c, t, fi, top)
        # marble shadow on the wall, then the marble
        bx, by = to_px(BXY[fi][0], BXY[fi][1]); by -= top
        c.drawOval(skia.Rect(bx + 10 - r, by + 16 - r * 0.9, bx + 10 + r, by + 16 + r * 0.9),
                   skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, .5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
        k = int(round((SPIN[fi] % (2 * math.pi)) / (2 * math.pi) * 36)) % 36
        c.drawImageRect(BALL[k], skia.Rect(bx - BALL_SPAN / 2, by - BALL_SPAN / 2, bx + BALL_SPAN / 2, by + BALL_SPAN / 2), SAMP, skia.Paint(AntiAlias=True))
        # impact sparkle at the contact point
        for h in HITS:
            dt = t - h["t"]
            if 0 <= dt < 0.35:
                n = np.array(h["nrm"]); cx, cy = to_px(h["x"] - n[0] * BR, h["y"] - n[1] * BR); cy -= top
                u = dt / 0.35
                glow = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(
                    (cx, cy), 70, [skia.Color4f(1, .8, .45, .55 * (1 - u)), skia.Color4f(1, .6, .2, 0)]))
                c.drawCircle(cx, cy, 70, glow)
                c.drawCircle(cx, cy, 18 + 70 * ss(u), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3,
                             Color4f=skia.Color4f(1, .85, .55, .5 * (1 - u))))
        overlay(c, t)
        # 2026-12-14: seamless loop — the last XF s dissolve into frame 1, so a replay flows straight on
        if F0 is not None and not LOOP and t > T_END - XF:
            p = skia.Paint(); p.setAlphaf(min(1.0, (t - (T_END - XF)) / XF)); c.drawImage(F0, 0, 0, SAMP, p)
    return surf
XF = 0.5
# the first section changes light once on its own, at the first hit after ~2 s (review: "first colour change within 3 s")
for _h in HITS: _h["wash"] = _h["sec"] + (1 if _h["sec"] or _h["t"] > 2.0 else 0)
WASH = [(0.55, 0.30, 0.06), (0.42, 0.12, 0.48), (0.05, 0.42, 0.22), (0.10, 0.26, 0.62), (0.62, 0.10, 0.14), (0.55, 0.30, 0.06)]
if LOOP: WASH = [(0.02, 0.30, 0.62), (0.42, 0.10, 0.52), (0.02, 0.42, 0.30), (0.62, 0.10, 0.14)]      # cool/deep lights so the gold chimes stand out
F0 = None

# ---------------- sound ----------------
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def voice(fam, f0, dur=2.6):
    t = np.arange(int(dur * SR)) / SR; att = np.minimum(1, t * 900)
    if fam == "wood":     # marimba
        s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * f0 * 3.93 * t) * np.exp(-t * 16) \
            + .12 * np.sin(2 * np.pi * f0 * 9.2 * t) * np.exp(-t * 40)
    elif fam == "tube":   # tubular chime
        s = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * d) for r, a, d in
                [(1, 1, 1.3), (2.76, .5, 2.2), (5.40, .25, 3.5), (8.93, .12, 6), (1.003, .4, 1.4)])
    elif fam == "glass":
        s = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 2.2) + .3 * np.sin(2 * np.pi * f0 * 2 * t) * np.exp(-t * 4) \
            + .15 * np.sin(2 * np.pi * f0 * 4.1 * t) * np.exp(-t * 9)
    else:                 # saucer: steel-pan-ish
        s = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * d) for r, a, d in
                [(1, 1, 3.0), (2, .45, 4.5), (3, .22, 6), (4.2, .1, 9)])
    return s * att
def soundtrack(path):
    n = int(round((2 * T_END if LOOP else T_END + 0.5) * SR)); L = np.zeros(n); R = np.zeros(n)
    rng = np.random.default_rng(5)
    for h in HITS:
        if LOOP and h["k"] == 1: continue                 # last pass's notes ring on into frame 1
        f0 = mtof(h["midi"]); gain = {"wood": .5, "tube": .32, "glass": .38, "saucer": .4}[h["fam"]]
        if h is HITS[-1] and not LOOP: gain *= 1.6
        s = voice(h["fam"], f0) * gain
        click = sosfilt(butter(2, [2500, 9000], "bandpass", fs=SR, output="sos"), rng.standard_normal(int(.006 * SR))) * .25
        s[:len(click)] += click
        pan = (h["x"] - 540) / 540 * 0.6
        i = int((h["t"] + (T_END if LOOP else 0)) * SR)
        m = min(len(s), n - i)
        if m <= 0: continue
        L[i:i + m] += s[:m] * math.sqrt(0.5 * (1 - pan)); R[i:i + m] += s[:m] * math.sqrt(0.5 * (1 + pan))
    # small warm room
    ir_t = np.arange(int(1.6 * SR)) / SR
    irL = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2); irR = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2)
    lp = butter(2, 5000, "lowpass", fs=SR, output="sos"); irL = sosfilt(lp, irL); irR = sosfilt(lp, irR)
    irL /= np.abs(irL).sum() ** .5 * 6; irR /= np.abs(irR).sum() ** .5 * 6
    L = L + fftconvolve(L, irL)[:n] * .9; R = R + fftconvolve(R, irR)[:n] * .9
    if LOOP: L, R = L[n // 2:], R[n // 2:]                 # keep the second pass: the first one's ring-out is already in it
    st = np.stack([L, R], 1); st /= max(1e-9, np.abs(st).max()) / 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    F0 = frame(0).makeImageSnapshot()
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        os.makedirs(os.path.join(HERE, "stills"), exist_ok=True)
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            fi = min(NF - 1, int(tt * FPS))
            frame(fi).makeImageSnapshot().save(os.path.join(HERE, "stills", f"{SONG}-{tt:05.2f}.png"), skia.kPNG)
        print("stills ok"); sys.exit()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    base = os.path.join(HERE, "out", SONG); tmp = base + "_v.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(NF): p.stdin.write(frame(fi).makeImageSnapshot().toarray().tobytes())
    p.stdin.close(); assert p.wait() == 0
    wav = base + "_a.wav"; soundtrack(wav)
    out = base + ".tmp.mp4"; af = "loudnorm=I=-14:TP=-2:LRA=11"
    if LOOP:                                    # plain gain + limiter, so the level at the end matches the start
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        g = -13.8 - float(e.rsplit("I:", 1)[1].split("LUFS")[0]); af = f"volume={g:.2f}dB,alimiter=limit=0.79:level=false"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    os.replace(out, base + ".mp4"); os.remove(tmp); os.remove(wav)
    print("wrote", base + ".mp4", f"{T_END:.1f}s")
