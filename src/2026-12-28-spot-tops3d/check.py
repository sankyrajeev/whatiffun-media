"""Verify the FINISHED video without being told the answer.
1. Motion: optical flow on every top (mean flow removed, so the shared precession sway cancels) -> curl = spin direction. Exactly one top must disagree.
2. Stills: in single frames, score every top's anomaly against tops at the same point of the swirl (same lean phase),
   with rotation-invariant features (mean colour + radial profile). The odd top must not stand out: top in <= 2 of 12 stills, median rank >= 10.
3. Repeat (1) after a 720p / 1.5 Mbps re-encode (what a phone may see).
python3 check.py video.mp4"""
import cv2, json, sys, os, subprocess, numpy as np
P = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/params.json'))
C, Rr = P['COLS'], P['ROWS']; L = 'ABCDEFGH'
cw = (P['X1'] - P['X0']) / (C - 1); rh = (P['Y1'] - P['Y0']) / (Rr - 1)
def centres(sc=1.0):
    return [[(round((P['X0'] + i * cw) * sc), round((P['Y0'] + j * rh) * sc)) for i in range(C)] for j in range(Rr)]
def motion(path, sc=1.0):
    v = cv2.VideoCapture(path); pr = None; D = np.zeros((Rr, C)); h = int(48 * sc); a = int(46 * sc); b = int(40 * sc)
    yy, xx = np.mgrid[-a:b + 1, -h:h + 1]; cs = centres(sc); n = 0
    while n < 120:
        ok, f = v.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if pr is not None:
            fl = cv2.calcOpticalFlowFarneback(pr, g, None, .5, 3, max(7, int(15 * sc)), 3, 5, 1.2, 0)
            for j in range(Rr):
                for i in range(C):
                    x, y = cs[j][i]; w = fl[y - a:y + b + 1, x - h:x + h + 1]
                    u = w[..., 0] - w[..., 0].mean(); vv = w[..., 1] - w[..., 1].mean()
                    D[j, i] += (xx * vv - yy * u).mean()
        pr = g; n += 1
    s = np.sign(D); maj = np.sign(s.sum()); odd = [f"{L[i]}{j + 1}" for j, i in zip(*np.where(s != maj))]
    margin = np.min(np.abs(D)) / np.median(np.abs(D))
    return odd, maj, margin, D
def stills(path, times):
    v = cv2.VideoCapture(path); cs = centres()
    cc, cr = (C - 1) / 2, (Rr - 1) / 2
    d = np.array([[P['ARMS'] * np.arctan2((j - cr) * rh / cw, i - cc) + P['TWIST'] * np.hypot(i - cc, (j - cr) * rh / cw) for i in range(C)] for j in range(Rr)])
    ranks = {}
    for t in times:
        v.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = v.read()
        F = np.zeros((Rr, C, 3 + 12))
        for j in range(Rr):
            for i in range(C):
                x, y = cs[j][i]; p = f[y - 52:y + 53, x - 52:x + 53]
                pol = cv2.warpPolar(p, (12, 36), (52, 52), 52, cv2.WARP_POLAR_LINEAR).astype(float)
                F[j, i, :3] = p.reshape(-1, 3).mean(0); F[j, i, 3:] = pol.mean(axis=(0, 2))
        A = np.zeros((Rr, C))
        for j in range(Rr):
            for i in range(C):
                peers = [(jj, ii) for jj in range(Rr) for ii in range(C) if abs(np.angle(np.exp(1j * (d[jj, ii] - d[j, i])))) < .7 and (jj, ii) != (j, i)]
                ref = np.median([F[q] for q in peers], axis=0); A[j, i] = np.linalg.norm(F[j, i] - ref)
        order = np.argsort(-A.ravel()); ranks[t] = {f"{L[k % C]}{k // C + 1}": r + 1 for r, k in enumerate(order)}
    return ranks
if __name__ == '__main__':
    src = sys.argv[1]
    odd, maj, mg, D = motion(src)
    print('1. motion: majority', 'CLOCKWISE' if maj > 0 else 'ANTICLOCKWISE', '| odd cells found:', odd, f'| weakest/median |curl| = {mg:.2f}')
    ranks = stills(src, [0.5 + k * 0.93 for k in range(12)])
    rk = [ranks[t][odd[0]] for t in ranks] if len(odd) == 1 else [1]
    top = [min(ranks[t], key=ranks[t].get) for t in ranks]
    print(f'2. stills: rank of {odd[0] if odd else "?"} among {C * Rr} by single-frame anomaly in 12 stills:', rk, '| median', int(np.median(rk)), '| most anomalous per still:', top)
    lo = '/tmp/check_720.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-b:v', '1500k', '-maxrate', '1500k', '-bufsize', '3000k', '-an', lo], check=True)
    odd2, _, mg2, _ = motion(lo, 720 / 1080)
    print('3. 720p/1.5 Mbps: odd cells found:', odd2, f'| margin {mg2:.2f}')
    ok = len(odd) == 1 and odd2 == odd and sum(r == 1 for r in rk) <= 2 and np.median(rk) >= 10
    print('PASS' if ok else 'FAIL')
