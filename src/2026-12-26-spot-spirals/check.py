"""Verify the FINISHED video without being told the answer.
1. Motion: optical flow per disc -> divergence (spiral pours out > 0, in < 0). Exactly one disc must disagree.
2. Stills: in single frames, score every disc's anomaly against discs on the same ripple ring (rotation-invariant
   colour + radial profile). The odd disc must not stand out: top in at most 2 of 12 stills (chance), median rank >= 10.
3. Repeat (1) after a 720p / 1.5 Mbps re-encode (what a phone may see).
python3 check.py video.mp4"""
import cv2, json, sys, os, subprocess, numpy as np
P = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/params.json'))
C, Rr = P['COLS'], P['ROWS']; L = 'ABCDEFGH'
def centres(sc=1.0):
    return [[(round((P['X0'] + i * (P['X1'] - P['X0']) / (C - 1)) * sc), round((P['Y0'] + j * (P['Y1'] - P['Y0']) / (Rr - 1)) * sc)) for i in range(C)] for j in range(Rr)]
def motion(path, sc=1.0):
    v = cv2.VideoCapture(path); pr = None; D = np.zeros((Rr, C)); hy, hx = int(34 * sc), int(46 * sc)
    yy, xx = np.mgrid[-hy:hy + 1, -hx:hx + 1]; cs = centres(sc); n = 0
    while n < 120:
        ok, f = v.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if pr is not None:
            fl = cv2.calcOpticalFlowFarneback(pr, g, None, .5, 3, max(7, int(15 * sc)), 3, 5, 1.2, 0)
            for j in range(Rr):
                for i in range(C):
                    x, y = cs[j][i]; w = fl[y - hy:y + hy + 1, x - hx:x + hx + 1]
                    u = w[..., 0] - w[..., 0].mean(); vv = w[..., 1] - w[..., 1].mean()
                    D[j, i] += (xx * u + yy * vv).mean()
        pr = g; n += 1
    s = np.sign(D); maj = np.sign(s.sum()); odd = [f"{L[i]}{j + 1}" for j, i in zip(*np.where(s != maj))]
    margin = np.min(np.abs(D)) / np.median(np.abs(D))
    return odd, maj, margin
def stills(path, times):
    v = cv2.VideoCapture(path); cs = centres(); cc, cr = (C - 1) / 2, (Rr - 1) / 2
    rhcw = (P['Y1'] - P['Y0']) / (Rr - 1) / ((P['X1'] - P['X0']) / (C - 1))
    rad = np.array([[np.hypot(i - cc, (j - cr) * rhcw) for i in range(C)] for j in range(Rr)])
    ranks = {}
    for t in times:
        v.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = v.read()
        F = np.zeros((Rr, C, 3 + 12))
        for j in range(Rr):
            for i in range(C):
                x, y = cs[j][i]; p = f[y - 40:y + 41, x - 52:x + 53].astype(float)
                pol = cv2.warpPolar(p.astype(np.uint8), (12, 36), (52, 40), 52, cv2.WARP_POLAR_LINEAR).astype(float)
                F[j, i, :3] = p.reshape(-1, 3).mean(0); F[j, i, 3:] = pol.mean(axis=(0, 2))
        A = np.zeros((Rr, C))
        for j in range(Rr):
            for i in range(C):
                peers = [(jj, ii) for jj in range(Rr) for ii in range(C) if abs(rad[jj, ii] - rad[j, i]) < .6 and (jj, ii) != (j, i)]
                ref = np.median([F[q] for q in peers], axis=0); A[j, i] = np.linalg.norm(F[j, i] - ref)
        order = np.argsort(-A.ravel()); ranks[t] = {f"{L[k % C]}{k // C + 1}": r + 1 for r, k in enumerate(order)}
    return ranks
if __name__ == '__main__':
    src = sys.argv[1]
    odd, maj, mg = motion(src)
    print('1. motion: majority', 'OUTWARD' if maj > 0 else 'INWARD', '| odd cells found:', odd, f'| weakest/median |div| = {mg:.2f}')
    ranks = stills(src, [0.5 + k * 0.93 for k in range(12)])
    if len(odd) == 1:
        rk = [ranks[t][odd[0]] for t in ranks]; top = [min(ranks[t], key=ranks[t].get) for t in ranks]
        print(f'2. stills: rank of {odd[0]} among {C * Rr} by single-frame anomaly in 12 stills:', rk, '| median', int(np.median(rk)), '| most anomalous per still:', top)
    lo = '/tmp/check_720.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '1500k', '-maxrate', '1500k', '-bufsize', '3000k', '-an', lo], check=True)
    odd2, _, mg2 = motion(lo, 720 / 1080)
    print('3. 720p/1.5 Mbps: odd cells found:', odd2, f'| margin {mg2:.2f}')
    # chance level: with random spiral angles any disc tops ~1 in 56 stills; allow <= 2 of 12, and the odd disc's median rank must not be near the top
    rk = [ranks[t][odd[0]] for t in ranks] if len(odd) == 1 else [1]
    ok = len(odd) == 1 and odd2 == odd and sum(r == 1 for r in rk) <= 2 and np.median(rk) >= 10
    print('PASS' if ok else 'FAIL')
