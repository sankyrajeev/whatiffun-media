"""Film + sound for the pin-reveal reel from the Blender frames.  python3 compose.py <framesdir> <out.mp4>"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
import kit, overlay
from relief import pooled
from timeline import STAGES, FPS, T_END, XF, SINK, stage_at, ss
FR, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
NF = int(T_END * FPS)
SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())

def frame_img(f):
    return skia.Image.open(os.path.join(FR, f"f{f:04d}.png"))

def film():
    tmp = OUT.replace(".mp4", "_v.mp4"); wr = kit.Writer(tmp)
    first = None
    for f in range(NF):
        t = f / FPS; k = stage_at(t); R, a, b, c = STAGES[k]
        pulse = max(0.0, 1 - abs(t - max(a, 0) - .15) / .25) if t >= max(a, 0) else 0
        s = skia.Surface.MakeRaster(kit.INFO)
        with s as cv:
            cv.drawImageRect(frame_img(f), skia.Rect(0, 0, kit.W, kit.H), SAMP)
            overlay.draw(cv, R * R, pulse)
        if f == 0: first = s.makeImageSnapshot()
        if f >= NF - int(XF * FPS):
            u = (f - (NF - int(XF * FPS)) + 1) / int(XF * FPS)
            with s as cv: cv.drawImage(first, 0, 0, paint=skia.Paint(Alphaf=ss(u)))
        wr.write(s)
    assert wr.close(); return tmp

def sound():
    mix = kit.Mix(T_END); rng = np.random.default_rng(11)
    from scipy.signal import butter, sosfilt
    def noise(d, lo, hi):
        n = rng.standard_normal(int(d * kit.SR)); return sosfilt(butter(2, [lo, hi], btype="band", fs=kit.SR, output="sos"), n)
    for k, (R, a, b, c) in enumerate(STAGES):
        N = R * R; xs = (np.arange(R) + .5) / R * 2 - 1
        X = np.tile(xs, R); Hf = pooled(R).ravel()
        jit = np.random.default_rng(k).uniform(0, .12, N)
        delay = (X - X.min()) / (X.max() - X.min()) * 0.55 + jit
        t_rise = a + 0.12 + delay * ((b - a) - 0.5) + 0.12          # when each pin reaches the top of its spring
        # every raised pin ticks as it lands: pitch from its height, quieter as the count grows
        g = 0.55 / math.sqrt(N) * 3
        pick = np.where(Hf > .05)[0]
        if len(pick) > 500: pick = rng.choice(pick, 500, replace=False)
        for i in pick:
            if 0 <= t_rise[i] < T_END:
                st = int(4 + Hf[i] * 10)
                mix.add(kit.glass_click(kit.note(st, 520), 120, .05, .5), t_rise[i], g * (.6 + .6 * Hf[i]), 540 + 420 * X[i])
        # emerging from the bed: a soft thump + a low bell for the new count
        if a >= 0:
            mix.add(kit.thud(52, .5), a, .22)
            mix.add(kit.mallet(kit.note(k * 2, 196), 1.8, .6), a + .05, .18)
        # the sink: a short metallic slide into the bed
        if c < T_END:
            sl = noise(SINK + .2, 2500, 9000) * np.exp(-np.linspace(0, 5, int((SINK + .2) * kit.SR)))
            mix.add(sl, c, .14); mix.add(kit.thud(46, .4), c + SINK - .05, .2)
        # while it holds: pins settling, a few soft ticks a second
        tt = b + .3
        while tt < min(c, T_END - .6):
            mix.add(kit.glass_click(kit.note(int(rng.integers(6, 14)), 520), 140, .04, .4), tt, .26, 540 + rng.uniform(-380, 380))
            tt += rng.uniform(.09, .22)
    # the breathing board: a soft metallic shimmer that swells with the ripple
    n = int(T_END * kit.SR); tt = np.arange(n) / kit.SR
    bed = noise(T_END, 3000, 11000)[:n] * (.5 + .5 * np.sin(2 * math.pi * .55 * tt) ** 2)
    mix.add(bed * .05, 0, 1.0)
    # the reveal: the finest board is up
    a4, b4 = STAGES[-1][1], STAGES[-1][2]
    for i, st in enumerate((0, 4, 7, 9, 12)):
        mix.add(kit.mallet(kit.note(st, 196), 3.6, .8), b4 + .05 * i, .2, 540 + (i - 2) * 120)
    path = OUT.replace(".mp4", ".wav"); rms = mix.save(path, room=.2); print("rms/s", rms); return path

if __name__ == "__main__":
    v = film(); a = sound(); kit.mux(v, a, OUT); os.remove(v); print("wrote", OUT)
