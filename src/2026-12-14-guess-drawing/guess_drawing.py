"""GUESS THE DRAWING — a Fourier machine (spinning brass circles, each turning k times as fast) draws a picture;
the number of circles climbs 1 -> 100, so the outline sharpens from a circle into something you can name.
Our own format (whatiffun, 2026-12-14). Usage: python3 guess_drawing.py [stills t1,t2,...]"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
import kit
from kit import W, H, FPS, SR, CREAM, AMBER, font, text
from shape import outline, coeffs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
GOLD = (1.0, 0.80, 0.45)
BRASS = (0.80, 0.62, 0.36)
NMAX, N0 = 100, 3
T_GROW, T_END = 19.0, 22.5
KNOTS = [(0, 3), (3, 10), (14, 25), (19, 100)]   # quick start, a long guessable middle (10–25), then a fast finish            # circles climb until T_GROW; then reveal + hold; loop crossfade at the end
REV = 1.25                              # seconds per full turn of the machine
CX, CY, SC = 565, 1108, 505

TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
F_Q = font(TF_BOLD, 84); F_CNT = font(TF_BOLD, 150); F_LBL = font(TF_SB, 38)
F_CTA = font(TF_SB, 42); F_LIKE = font(kit.TF_SERIF_I, 38); F_MARK = font(kit.TF_SERIF_I, 34)

z = outline(); K, C = coeffs(z)
K, C = K[:NMAX], C[:NMAX]

def n_of(t):
    """circles in play (float): exponential climb N0 -> NMAX, so early turns stay vague"""
    t = min(max(t, 0.0), T_GROW)
    for (t0, n0), (t1, n1) in zip(KNOTS, KNOTS[1:]):
        if t <= t1:
            return n0 * (n1 / n0) ** ((t - t0) / (t1 - t0))
    return NMAX

def weights(n):
    w = np.clip(n - np.arange(NMAX), 0, 1)             # the newest circle grows in smoothly
    return w

def curve(th, w):
    return (C[:, None] * w[:, None] * np.exp(1j * K[:, None] * th[None, :])).sum(0)

def to_px(zz): return CX + SC * zz.real, CY - SC * zz.imag

BG = kit.background(1100)

def draw(c, t):
    c.drawImage(BG, 0, 0)
    tg = min(t, T_GROW); n = n_of(tg); w = weights(n)
    reveal = kit.ss((t - T_GROW) / 1.4)                 # 0 while growing, 1 after the reveal
    theta = 2 * math.pi * t / REV

    # ---- the trail: the last ~0.9 turn, fading towards its tail; on reveal the whole loop lights up
    span = 0.97 + 0.03 * reveal
    th = theta - 2 * math.pi * span * np.linspace(1, 0, 1400)
    xs, ys = to_px(curve(th, w))
    if reveal > 0:
        full = curve(np.linspace(0, 2 * math.pi, 2400), w); fx, fy = to_px(full)
        path = skia.Path(); path.moveTo(fx[0], fy[0])
        for a, b in zip(fx[1:], fy[1:]): path.lineTo(a, b)
        path.close()
        c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*GOLD, .16 * reveal),
                                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
        for wd, al, blur in ((14, .25, 10), (4.5, .95, 0)):
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wd, StrokeJoin=skia.Paint.kRound_Join,
                           Color4f=skia.Color4f(*GOLD, al * reveal))
            if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
            c.drawPath(path, p)
    segs = 70; L = len(xs)
    for i in range(segs):
        a0, a1 = i * L // segs, min(L - 1, (i + 1) * L // segs + 1)
        f = (i + 1) / segs
        p = skia.Path(); p.moveTo(xs[a0], ys[a0])
        for j in range(a0 + 1, a1 + 1): p.lineTo(xs[j], ys[j])
        al = (0.30 + 0.70 * f ** 1.6) * (1 - reveal)
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.2 + 2.2 * f,
                                 StrokeCap=skia.Paint.kRound_Cap, Color4f=skia.Color4f(*GOLD, al)))
        if f > .6:
            c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16,
                                     Color4f=skia.Color4f(*GOLD, .08 * al), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))

    # ---- the machine: brass circles + arms, each turning k times per turn
    arm_a = 1 - reveal
    if arm_a > 0:
        terms = C * w * np.exp(1j * K * theta)
        pts = np.r_[0, np.cumsum(terms)]
        px, py = to_px(pts)
        ring = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style)
        arm = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
        for i in range(NMAX):
            if w[i] <= 0: break
            r = abs(C[i]) * w[i] * SC
            if r < .6: continue
            ring.setStrokeWidth(max(1.0, min(4.0, r / 30))); ring.setColor4f(skia.Color4f(*BRASS, (.28 + .32 * min(1, r / 120)) * arm_a))
            c.drawCircle(px[i], py[i], r, ring)
            arm.setStrokeWidth(max(1, min(4, r / 30))); arm.setColor4f(skia.Color4f(*CREAM, (.35 + .4 * min(1, r / 80)) * arm_a))
            c.drawLine(px[i], py[i], px[i + 1], py[i + 1], arm)
            if r > 6:
                c.drawCircle(px[i], py[i], max(2.5, min(7, r / 18)), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*BRASS, .85 * arm_a)))
        tx, ty = px[-1], py[-1]
        c.drawCircle(tx, ty, 26, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*GOLD, .35 * arm_a),
                                             MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
        c.drawCircle(tx, ty, 7, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, .95, .85, arm_a)))

    # ---- text
    text(c, "GUESS THE DRAWING", W / 2, 268, F_Q, CREAM)
    text(c, "BEFORE 100 CIRCLES", W / 2, 360, F_Q, AMBER)
    nn = int(n + 1e-6) if reveal == 0 else NMAX
    pulse = max(0.0, 1 - (n - math.floor(n)) * 6) if n < 20 else 0
    c.save(); c.translate(W / 2, 520); c.scale(1 + .06 * pulse, 1 + .06 * pulse); c.translate(-W / 2, -520)
    text(c, f"{nn}", W / 2, 560, F_CNT, CREAM, .95)
    c.restore()
    text(c, "circle" if nn == 1 else "circles", W / 2, 612, F_LBL, CREAM, .55)
    text(c, "Comment what it is", W / 2 - 22, 1522, F_CTA, CREAM)
    fe = font(TF_EMOJI, 34); text(c, "👇", W / 2 + F_CTA.measureText("Comment what it is") / 2 + 4, 1522, fe, CREAM, align="left")
    text(c, "Like it if you got it early", W / 2, 1574, F_LIKE, CREAM, .6)
    text(c, "@whatiffun", W / 2, 1636, F_MARK, CREAM, .42)

def frame(t):
    s = skia.Surface.MakeRaster(kit.INFO)
    with s as c: draw(c, t)
    return s

def render():
    nf = int(T_END * FPS); xf = int(0.5 * FPS)
    first = frame(0).makeImageSnapshot()
    wr = kit.Writer(os.path.join(OUT, "video.mp4"))
    for f in range(nf):
        s = frame(f / FPS)
        if f >= nf - xf:                                   # crossfade back to frame 1 for a clean loop
            a = (f - (nf - xf) + 1) / xf
            with s as c: c.drawImage(first, 0, 0, paint=skia.Paint(Alphaf=kit.ss(a)))
        wr.write(s)
    assert wr.close()

def sound():
    mix = kit.Mix(T_END); rng = np.random.default_rng(3)
    # soft pen scratch: filtered noise, louder as the machine gets busier
    from scipy.signal import butter, sosfilt
    n = int(T_GROW * SR) + SR; nz = sosfilt(butter(2, [1800, 6000], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    tt = np.arange(n) / SR; env = (.05 + .07 * np.clip(tt / T_GROW, 0, 1)) * np.clip((T_GROW + .4 - tt) / .4, 0, 1)
    env *= .75 + .25 * np.sin(2 * np.pi * tt / REV) ** 2
    mix.add(nz * env, 0, 1.1)
    for q in range(int(T_GROW / (REV / 4))):               # the machine's soft ratchet: 4 ticks a turn
        t = q * REV / 4; st = int(2 * math.log2(n_of(t)))
        mix.add(kit.glass_click(kit.note(st + (q % 4 == 0) * 2, 330), 90), t, .26 if q % 4 == 0 else .16, 540 + 260 * math.cos(q * math.pi / 2))
    # a click for every new circle (pitch climbs the pentatonic), a mallet + thump at each doubling
    last = int(n_of(0))
    for f in range(1, int(T_GROW * FPS) + 1):
        t = f / FPS; cur = int(n_of(t))
        for m in range(last + 1, cur + 1):
            step = min(22, int(3 * math.log2(m)))
            x = 540 + 300 * math.sin(m * 2.3)
            mix.add(kit.glass_click(kit.note(step, 392), 70), t + rng.uniform(0, 1 / FPS), .32 / (1 + m / 40), x)
            if m & (m - 1) == 0:
                d = int(math.log2(m))
                mix.add(kit.mallet(kit.note(d, 196), 1.6, .7), t, .26)
                mix.add(kit.thud(55, .45), t, .18)
        last = cur
    # reveal chord
    for i, st in enumerate((0, 4, 7, 9)):
        mix.add(kit.mallet(kit.note(st, 196), 4.0, .8), T_GROW + .05 + .06 * i, .30, 540 + (i - 1.5) * 120)
    mix.add(kit.thud(48, .8), T_GROW + .05, .3)
    for i in range(14):                                     # soft sparkle over the finished drawing
        t = T_GROW + .9 + i * .24 + rng.uniform(0, .08)
        mix.add(kit.glass_click(kit.note(10 + (i * 3) % 7, 392), 45, .25), t, .14, 540 + 300 * math.sin(i * 1.7))
    rms = mix.save(os.path.join(OUT, "audio.wav"), room=.22)
    print("rms/s", rms)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2].split(",")):
            frame(t).makeImageSnapshot().save(os.path.join(OUT, f"still_{t:05.1f}.png"))
        sys.exit()
    render(); sound()
    kit.mux(os.path.join(OUT, "video.mp4"), os.path.join(OUT, "audio.wav"), os.path.join(OUT, "guess-drawing.mp4"))
    print("done")
