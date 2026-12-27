"""Measures the finished reel: count curve, first hit, near misses, nothing through the saw, loudness per second + true peak,
seamless loop, and a 12-frame strip of the first hit.   python3 check.py /tmp/clock/clock_coins.mp4"""
import sys, json, subprocess, re, numpy as np
from PIL import Image
VID = sys.argv[1]; OUT = "/tmp/globe"; M = json.load(open(OUT + "/meta.json")); F = M["frames"]; C = M["C"]; ok = True
def say(name, good, msg):
    global ok; ok &= bool(good); print(("PASS " if good else "FAIL ") + name + ": " + msg)
# count curve (video time)
cnt = [f["count"] for f in F]; tv = lambda n: next(i for i, c in enumerate(cnt) if c >= n) / 30
for n, lo, hi in ((10, 2.8, 4.2), (50, 4.3, 6.0), (200, 6.3, 8.0), (300, 8.0, 9.5)):
    say(f"reaches {n}", lo <= tv(n) <= hi, f"at {tv(n):.2f} s (target {lo}-{hi})")
ff = M["first_frame"] / 30; say("first hit", 2.0 <= ff <= 3.0, f"at {ff:.2f} s video")
pre = open(OUT + "/x.txt").read()
near = [l for l in pre.splitlines() if l.startswith("S")]
out = subprocess.run(["/tmp/globesim", "run", "5.70", "700", "-1", "/tmp/globe/y.bin", "/tmp/globe/y.txt"], capture_output=True, text=True, env=dict(__import__("os").environ, P="820,0.05,1.5,0.42,55", SA="-2.2")).stdout
nm = int(re.search(r"near (\d+)", out).group(1)); say("near misses", 2 <= nm <= 4, f"{nm} passes where the lone die came within 70 px of a sail without a hit")
# nothing passes through the hand: every coin stays outside the hand (allow 35% of its radius for one substep of overlap)
d = np.fromfile(OUT + "/frames.bin", np.float32); worst = 1e9
for f in range(M["L"]):
    fr = F[f]; a = d[fr["off"]:fr["off"] + 12 * fr["n"]].reshape(-1, 12)
    gap = np.full(len(a), 1e9)
    for kk in range(4):
        ux, uy = np.cos(fr["th"] + kk*np.pi/2), np.sin(fr["th"] + kk*np.pi/2); qx, qy = a[:, 0] - C["CX"], a[:, 1] - C["CY"]; t = np.clip(qx*ux + qy*uy, 0, C["HL"])
        gap = np.minimum(gap, np.hypot(qx - t*ux, qy - t*uy) - C["HWD"] - a[:, 3])
    worst = min(worst, float((gap / a[:, 3]).min()))
say("nothing through the sails", worst > -.35, f"deepest overlap {worst * 100:.0f}% of a die's radius")
# loudness per second and true peak
r = subprocess.run(["ffmpeg", "-nostats", "-v", "verbose", "-i", VID, "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"], capture_output=True, text=True).stderr
mom = {}
for l in r.splitlines():
    mt = re.search(r"t:\s*([\d.]+).*M:\s*(-?[\d.]+)", l)
    if mt: mom.setdefault(int(float(mt.group(1))), []).append(float(mt.group(2)))
sec = {k: max(v) for k, v in mom.items()}; print("loudness per second (max momentary LUFS):", " ".join(f"{k}:{v:.0f}" for k, v in sorted(sec.items())))
tp = float(re.findall(r"Peak:\s*(-?[\d.]+) dBFS", r)[-1]); I = float(re.findall(r"I:\s*(-?[\d.]+) LUFS", r)[-1])
bs = int((M["L"] + M["HOLD"]) / 30); say("burst is loudest", sec.get(bs, -99) >= max(v for k, v in sec.items() if k != bs) - .5 or sec.get(bs + 1, -99) >= max(sec.values()) - .5, f"second {bs}: {sec.get(bs)} vs max {max(sec.values())}")
say("true peak", tp < -1.0, f"{tp} dBTP, integrated {I} LUFS")
# seamless loop: last frame -> first frame jump vs a typical frame-to-frame change
fr = lambda t: np.asarray(Image.open(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", VID, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout and __import__("io").BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", VID, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout)).convert("L"), float)
N = len(F); a0, a1, aN = fr(0), fr(1 / 30), fr((N - 1) / 30 - .012)
j = np.abs(aN - a0).mean(); typ = np.abs(a1 - a0).mean(); say("seamless loop", j < 3 * typ + 2, f"loop jump {j:.2f} vs normal step {typ:.2f}")
# first-hit strip
f0 = M["first_frame"]; ims = [Image.fromarray(fr((f0 - 5 + k) / 30).astype(np.uint8)) for k in range(12)]
ims = [Image.open(__import__("io").BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(f0 - 5 + k) / 30:.4f}", "-i", VID, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout)).crop((80, 560, 1000, 1520)).resize((320, 267)) for k in range(12)]
S = Image.new("RGB", (320 * 6, 267 * 2))
for k, im in enumerate(ims): S.paste(im, ((k % 6) * 320, (k // 6) * 267))
S.save(OUT + "/first_hit_strip.jpg", quality=88); print("strip ->", OUT + "/first_hit_strip.jpg")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
