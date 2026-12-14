"""v2 film + sound.  python3 compose2.py <framesdir> <out.mp4>   (missing frames reuse the previous one)"""
import sys, os, math
import numpy as np, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
import kit, overlay
from subjects import domemap, pins64
from timeline2 import *
FR, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
NF = int(T_END * FPS)
SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())

def film():
    tmp = OUT.replace(".mp4", "_v.mp4"); wr = kit.Writer(tmp); first = None; last = None
    for f in range(NF):
        p = os.path.join(FR, f"f{f:04d}.png")
        if os.path.exists(p): last = skia.Image.open(p)
        t = f / FPS; k = step_at(t); s_ = LEVELS[k]
        ts = max(0.0, step_start(k) + 0.15)
        pulse = max(0.0, 1 - abs(t - ts - .12) / .22)
        s = skia.Surface.MakeRaster(kit.INFO)
        with s as cv:
            cv.drawImageRect(last, skia.Rect(0, 0, kit.W, kit.H), SAMP)
            overlay.draw(cv, s_ * s_, pulse, unit="blocks")
        if f == 0: first = s.makeImageSnapshot()
        if f >= NF - int(XF * FPS):
            u = (f - (NF - int(XF * FPS)) + 1) / int(XF * FPS)
            with s as cv: cv.drawImage(first, 0, 0, paint=skia.Paint(Alphaf=ss(u)))
        wr.write(s)
    assert wr.close(); return tmp

def sound():
    mix = kit.Mix(T_END); rng = np.random.default_rng(21)
    from scipy.signal import butter, sosfilt
    def noise(d, lo, hi):
        n = rng.standard_normal(int(d * kit.SR)); return sosfilt(butter(2, [lo, hi], btype="band", fs=kit.SR, output="sos"), n)
    h = domemap(SUBJECT); xs = (np.arange(64) + .5) / 64 * 2 - 1; X = np.tile(xs, 64)
    prev = np.zeros(4096)
    jit = np.random.default_rng(5).uniform(0, .10, 4096)
    delay = (X - X.min()) / (X.max() - X.min()) * (T_MOVE - 0.55) + jit
    scale = [0, 2, 4, 7, 9]
    for i, s in enumerate(LEVELS):
        cur = pins64(h, s).ravel(); a = step_start(i)
        moved = np.where(np.abs(cur - prev) > .04)[0]
        pick = moved if len(moved) <= 90 else rng.choice(moved, 90, replace=False)
        for j in pick:                       # pins clicking into place as the wave passes
            t = a + delay[j] + 0.18 if a >= 0 else rng.uniform(0.03, 0.9)
            if 0 <= t < T_END:
                st = int(3 + 9 * cur[j])
                mix.add(kit.glass_click(kit.note(st, 520), 120, .05, .5), t, .16, 540 + 420 * X[j])
        if a >= 0:                            # each new block size: a soft thump + a rising bell
            mix.add(kit.thud(52, .4), a, .16)
            deg = i; mix.add(kit.mallet(kit.note(scale[deg % 5] + 12 * (deg // 5), 147), 1.6, .6), a + .04, .14, 540)
        prev = cur
    n = int(T_END * kit.SR); tt = np.arange(n) / kit.SR
    bed = noise(T_END, 3000, 11000)[:n] * (.55 + .45 * np.sin(2 * math.pi * .55 * tt) ** 2)
    mix.add(bed * .045, 0, 1.0)
    tf = step_start(len(LEVELS) - 1) + T_MOVE
    for i, st in enumerate((0, 4, 7, 9, 12)):
        mix.add(kit.mallet(kit.note(st, 196), 3.4, .8), tf + .05 * i, .16, 540 + (i - 2) * 120)
    # the payoff ripples: every pin the ring lifts gives a tiny click, outward from the middle
    Y = -np.repeat(xs, 64); fin = pins64(h, 64).ravel()
    cx, cy = (X * fin).sum() / fin.sum(), (Y * fin).sum() / fin.sum()
    rr = np.hypot(X - cx, Y - cy) * 1.0; on = np.where(fin > .03)[0]
    for k0, t0 in enumerate(ripple_starts()):
        mix.add(kit.thud(44, .6), t0, .2)
        for j in rng.choice(on, 160, replace=False):
            t = t0 + rr[j] / RIPPLE_V
            if t < T_END - .4:
                mix.add(kit.glass_click(kit.note(int(14 - 8 * min(1, rr[j])) + 2 * k0, 520), 120, .05, .5), t, .12, 540 + 420 * X[j])
    path = OUT.replace(".mp4", ".wav"); rms = mix.save(path, room=.2); print("rms/s", rms); return path

if __name__ == "__main__":
    v = film(); a = sound(); tmp = OUT.replace(".mp4", "_m.mp4"); kit.mux(v, a, tmp); os.remove(v)
    os.system(f'ffmpeg -v error -y -i "{tmp}" -c:v copy -af "loudnorm=I=-14:TP=-2:LRA=11" -c:a aac -b:a 256k -ar 48000 -movflags +faststart "{OUT}"')
    os.remove(tmp); print("wrote", OUT)
