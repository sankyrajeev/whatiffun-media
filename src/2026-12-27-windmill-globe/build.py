"""Runs the sim, adds hit effects (sparks, flash, kick, windmill recoil), the globe's damage, the hold, the burst and the rewind to one die.
Writes /tmp/globe/frames.bin + sparks.bin + meta.json.   python3 build.py ANGLE SPEED"""
import subprocess, sys, json, math, numpy as np
OUT = "/tmp/globe"; ANG, SP = float(sys.argv[1]), float(sys.argv[2]); fps = 30
CX, CY, RC, HL, HWD, R0, LIM = 540, 1000, 440, 262, 24, 40, 300
SA = -2.2; P = "820,0.05,1.5,0.42,55"
import os; os.environ["P"] = P; os.environ["SA"] = str(SA)
pre = subprocess.run(["/tmp/globesim", "run", sys.argv[1], sys.argv[2], "-1", OUT + "/x.bin", OUT + "/x.txt"], capture_output=True, text=True).stdout
FT = float(pre.split()[1]); print(pre.strip())
print(subprocess.run(["/tmp/globesim", "run", sys.argv[1], sys.argv[2], str(FT), OUT + "/sim.bin", OUT + "/ev.txt"], capture_output=True, text=True).stdout.strip())
d = np.fromfile(OUT + "/sim.bin", np.float32); i = 0; S = []
while i < len(d):
    n = int(d[i]); S.append((float(d[i+1]), float(d[i+2]), float(d[i+3]), d[i+4:i+4+8*n].reshape(n, 8).astype(float))); i += 4 + 8*n
L = len(S); T = np.array([s[2] for s in S])
ev = [l.split() for l in open(OUT + "/ev.txt")]
def frame_of(t): return int(np.searchsorted(T, t))
rng = np.random.default_rng(11)

# ---- sparks, flash, kick, blade glow and jolt from the hit events
hits = [e for e in ev if e[0] == "H"]
sparks = []                                     # (birth frame, x, y, vx, vy, life s, bright)
fx = np.zeros(L + 400); flash = np.zeros(L + 400); fpx = np.full(L + 400, CX*1.); fpy = np.full(L + 400, CY*1.)
kick = np.zeros((L + 400, 2)); glow = np.zeros(L + 400); jolt = np.zeros((L + 400, 2))
for j, e in enumerate(hits):
    t, x, y, g, n, nx, ny = float(e[1]), float(e[2]), float(e[3]), int(e[4]), int(e[5]), float(e[6]), float(e[7]); f = frame_of(t)
    k = min(1, math.log(max(1, n - 1)) / math.log(150))           # 0 on the first hit, 1 from ~150 on
    every = 1 if n < 40 else 3 if n < 120 else 10
    if j % every == 0:
        ns = int(round(15 - 7 * k)) if n < 120 else 4
        tx, ty = nx, ny                                        # sparks spray off the hand's leading face
        for q in range(ns):
            sp = rng.uniform(500, 1500) * (1.25 if n == 2 else 1); a = rng.normal(0, .45)
            vx, vy = sp*(tx*math.cos(a) - ty*math.sin(a)) + nx*rng.uniform(0, 400), sp*(ty*math.cos(a) + tx*math.sin(a)) + ny*rng.uniform(0, 400)
            sparks.append((f, x, y, vx, vy, rng.uniform(.18, .42) * (1.4 if n == 2 else 1), 1.0 - .5*k))
    a = 1.0 if n == 2 else max(.18, .7 - .55*k)
    dk, nq = (.28, 12) if n == 2 else (.75, 6)
    for q in range(nq):
        if f + q < len(flash) and a*math.exp(-q*dk) > flash[f+q]: flash[f+q] = a*math.exp(-q*dk); fpx[f+q] = x; fpy[f+q] = y
    kk = 16 if n == 2 else 5*(1 - k) + 1
    kick[f:f+1] += [-nx*kk, -ny*kk]
    glow[f:] += (.9 if n == 2 else .12*(1 - .6*k)) * np.exp(-np.arange(len(glow) - f) / 9)
    jolt[f:f+1] += [-nx*(10 if n == 2 else 2.5*(1 - k)), -ny*(10 if n == 2 else 2.5*(1 - k))]
def spring(a, dec=.72):                                         # turn impulses into a decaying, overshooting offset
    o = np.zeros_like(a); p = np.zeros(2); v = np.zeros(2)
    for f in range(len(a)):
        v = v*dec - p*.42 + a[f]*2.2; p = p + v; o[f] = p
    return o
kick = spring(kick); jolt = spring(jolt, .6)

# ---- per-frame output
out = []; frames = []; off = 0; soff = 0; sout = []
def emit(objs, spk, **F):
    global off, soff
    objs = np.asarray(objs, np.float32).reshape(-1, 12); spk = np.asarray(spk, np.float32).reshape(-1, 6)
    out.append(objs.ravel()); sout.append(spk.ravel())
    F.update(n=len(objs), off=off, ns=len(spk), soff=soff); off += objs.size; soff += spk.size
    frames.append({k: (round(v, 4) if isinstance(v, float) else v) for k, v in F.items()})
def live_sparks(f, tnow):
    o = []
    for (b, x, y, vx, vy, life, br) in sparks:
        if b > f: continue
        a = (T[min(f, L-1)] if f < L else tnow) - T[min(b, L-1)]
        if a < 0 or a > life: continue
        px, py = x + vx*a, y + vy*a + 600*a*a
        if math.hypot(px - CX, py - CY) > RC - 6: continue          # sparks die on the bezel, never fly through it
        o.append([px, py, 60, vx + 0*a, vy + 1200*a, br*(1 - a/life)**.7])
    return o[-130:]
cnt = [len(s[3]) for s in S]
for f, (th, _z, t, a) in enumerate(S):
    n = len(a); dtf = (T[f+1] - T[f]) if f+1 < L else 1/fps
    v = np.zeros((n, 2))
    if f > 0:
        pr = S[f-1][3]; m = min(n, len(pr)); v[:m] = (a[:m, :2] - pr[:m, :2]) / max(1e-4, T[f] - T[f-1])
    q = n / LIM; push = 1 + .085 * (q**.8)
    crack = q; bulge = max(0, (q - .45) / .55)**1.5
    emit(np.c_[a[:, 0], a[:, 1], np.zeros(n), a[:, 2], a[:, 3], a[:, 4], a[:, 5], a[:, 6], a[:, 7], v*dtf, np.zeros(n)],
         live_sparks(f, t), th=th, jx=jolt[f, 0], jy=jolt[f, 1], glow=min(1.4, glow[f]), flash=flash[f], fx=fpx[f], fy=fpy[f],
         push=push, kx=kick[f, 0], ky=kick[f, 1], crack=crack, bulge=bulge, tb=0., btilt=0., count=n, phase=0)
# ---- the hold: half a second of near silence, everything crawls, the crate strains
th, _z, t, a = S[-1]; OMF = 2*math.pi/1.08; OM0 = 2*math.pi/1.5; n = len(a); pr = S[-2][3]; m = min(n, len(pr))
v = np.zeros((n, 3)); v[:m, :2] = (a[:m, :2] - pr[:m, :2]) / (T[-1] - T[-2]); v[m:, :2] = rng.normal(0, 500, (n - m, 2))
p = np.c_[a[:, 0], a[:, 1], np.zeros(n)]; HOLD = 12
for k in range(HOLD):
    sl = .09; p[:, :2] += v[:, :2] * sl / fps; th += OMF*sl/fps
    sh = 3.5 * (k / HOLD)**2
    emit(np.c_[p, a[:, 2:5], a[:, 5], a[:, 6] + k*sl/fps, a[:, 7], v[:, :2]*sl/fps, np.zeros(n)], [], th=th, jx=0., jy=0., glow=1.4,
         flash=0., fx=CX*1., fy=CY*1., push=1.085 + .02*k/HOLD, kx=sh*math.sin(k*2.9), ky=sh*math.cos(k*3.7), crack=1.0 + .25*k/HOLD,
         bulge=1.0 + .35*k/HOLD, tb=0., btilt=0., count=LIM, phase=1)
# ---- the burst: 1.5 s of slow motion, then full speed; then the rewind back to one cube
hid = int(np.where(a[:, 4] == 0)[0][0])
dr = p[:, :2] - [CX, CY]; dn = np.linalg.norm(dr, axis=1, keepdims=True) + 1
v[:, :2] = v[:, :2]*.3 + dr/dn*rng.uniform(700, 1500, (n, 1)) + dr*.6
v[:, 2] = rng.uniform(0, 1, n)**1.6 * 4200 + 150
G = 1700; SLOW, RAMP, FAST = 36, 6, 8; BACK = 20
def burst_speed(k): return .2 if k < SLOW else .2 + .8*min(1, (k - SLOW)/RAMP)
tb = 0.; FALL = SLOW + RAMP + FAST; th_v = OMF
for k in range(FALL):
    s = burst_speed(k); dt = s/fps
    if k > 0:
        p += v*dt; v[:, 1] += G*dt; tb += dt; th += th_v*dt; th_v *= .95
    keep = (p[:, 1] < 2400) & (p[:, 2] < 4800)
    fl = 2.6*math.exp(-k*.22) + (.5*math.exp(-(k-1)*.5) if k > 0 else 0)
    sh = 34*math.exp(-k*.16)
    emit(np.c_[p[keep], a[keep, 2:5], a[keep, 5] + tb*(2 + a[keep, 4] % 5)*2.5, a[keep, 6] + 1, a[keep, 7], v[keep, :2]*dt, v[keep, 2]*dt],
         [], th=th, jx=0., jy=0., glow=max(0, 1.4 - k/20), flash=fl, fx=CX*1., fy=CY*1., push=1 + .105*math.exp(-k*.35),
         kx=sh*math.sin(k*2.3), ky=sh*math.cos(k*3.1), crack=1.25, bulge=1.35, tb=tb, btilt=tb, count=LIM, phase=2)
TB = tb; HX0 = p[hid].copy(); HV0 = v[hid].copy()
TH0 = S[0][0] - OM0/fps; THT = TH0 + (math.pi/2)*math.ceil((th + 1.2 - TH0)/(math.pi/2)); THE = th   # the hand winds forward to 12, landing one frame before frame 0
H1 = np.array([CX + 366*math.cos(SA), CY + 366*math.sin(SA), 0.]); V1 = np.array([SP*math.cos(ANG), SP*math.sin(ANG), 0.])
for k in range(1, BACK + 1):
    u = k / BACK; w = u*u*(3 - 2*u); dt = 1/fps
    p += v*dt; v[:, 1] += G*dt
    keep = (p[:, 1] < 2400) & (p[:, 2] < 4800); keep[hid] = False
    D = BACK/fps; S0, S1 = HX0, H1; M0 = np.array([HV0[0]*.3, -1400., -HV0[2]*.4])*D*.6; M1 = V1*D
    hp = (2*u**3 - 3*u*u + 1)*S0 + (u**3 - 2*u*u + u)*M0 + (-2*u**3 + 3*u*u)*S1 + (u**3 - u*u)*M1
    hr = a[hid, 2] + (R0 - a[hid, 2])*w; shrink = max(0, 1 - 1.6*w)
    hero = [hp[0], hp[1], hp[2], hr, 0, 0, a[hid, 5]*(1 - w) + .3*w, 9., 0, (V1[0]*u)/fps, (V1[1]*u)/fps, 0]
    objs = np.r_[np.array([hero]), np.c_[p[keep], a[keep, 2]*shrink, a[keep, 3:5], a[keep, 5], a[keep, 6] + 1, a[keep, 7], v[keep, :2]*dt, v[keep, 2]*dt]]
    tbk = TB*(1 - w)
    thk = (2*u**3 - 3*u*u + 1)*THE + (-2*u**3 + 3*u*u)*THT + (u**3 - u*u)*OM0/fps*BACK
    emit(objs, [], th=thk, jx=0., jy=0., glow=0., flash=0., fx=CX*1., fy=CY*1., push=1.,
         kx=0., ky=0., crack=1.25*(1 - w), bulge=1.35*(1 - w)**2, tb=tbk, btilt=tbk, count=max(1, int(round(LIM*(1 - w)**2))), phase=3)
np.concatenate(out).astype(np.float32).tofile(OUT + "/frames.bin"); np.concatenate(sout).astype(np.float32).tofile(OUT + "/sparks.bin")
json.dump(dict(C=dict(CX=CX, CY=CY, RC=RC, HL=HL, HWD=HWD, R0=R0, LIM=LIM), frames=frames, L=L, HOLD=HOLD, FALL=FALL, BACK=BACK, SLOW=SLOW, FT=FT,
               first_frame=frame_of(FT), counts=cnt), open(OUT + "/meta.json", "w"))
print("frames", len(frames), "sec %.2f" % (len(frames)/fps), "limit frame", L, "first hit frame", frame_of(FT), "sparks", len(sparks))
for sec in (2, 3, 4, 5, 6, 7, 8, 9):
    print(sec, cnt[min(L - 1, sec*fps)], end=" | ")
print()
