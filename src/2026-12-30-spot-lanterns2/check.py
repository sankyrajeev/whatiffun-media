"""Finds the odd lantern from the finished file without being told: track each lantern's glow, measure its swing
size over time (1 s window), and find the lantern whose swing never dies away while every other one comes to rest.
Also reports plain signals, how stills look, the loop seam, and the closest any two lanterns get (from the model)."""
import sys,subprocess,math,numpy as np
from collections import Counter
X0,X1,PY0,PY1=190,890,536,1406;C,R=7,9;cw=(X1-X0)/(C-1);rh=(PY1-PY0)/(R-1);L="ABCDEFG"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);N=len(V);X={};BR={}
    for r in range(R):
        for k in range(C):
            px=(X0+k*cw)/2;py=(PY0+r*rh)/2
            x0,x1,y0,y1=int(px-30),int(px+31),int(py+14),int(py+40)
            a=np.clip(V[:,y0:y1,x0:x1]-140,0,None)**2;xs=np.arange(x0,x1)-px
            X[k,r]=(a.sum(1)*xs).sum(1)/(a.sum((1,2))+1e-6); BR[k,r]=V[:,y0:y1,x0:x1].mean((1,2))
    win=30
    def swing(x):   # rolling peak-to-peak over 1 s, circular (seamless loop)
        xx=np.concatenate([x,x[:win]]); return np.array([np.ptp(xx[i:i+win]) for i in range(N)])
    SWG={q:swing(x) for q,x in X.items()}
    low={q:s.min() for q,s in SWG.items()}; full=np.median([s.max() for s in SWG.values()])
    stops={q:low[q]<.2*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; lanterns that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; smallest swing of the odd one {max([low[q] for q in odd],default=0):.1f} px vs others max {max(low[q] for q in low if stops[q]):.1f} px (full {full:.1f})')
    return RGB,V,X,BR,odd
RGB,V,X,BR,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(x)).mean() for q,x in X.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
hue={q:(RGB[:,int((PY0+q[1]*rh)/2)+20:int((PY0+q[1]*rh)/2)+34,int((X0+q[0]*cw)/2)-6:int((X0+q[0]*cw)/2)+6,2]).mean() for q in X}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'colour',pct(hue),'flicker',pct(fl))
first6=[]
for f in range(0,len(V),15):
    d={(k,r):np.mean([abs(X[k,r][f]-X[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in X]) for k,r in X}
    first6.append(NC-sorted(d,key=d.get).index(o))
print('stills every 0.5 s: rank of odd cell by mismatch with neighbours (1 = sticks out most):',first6)
print('  first 6 s best rank:',min(first6[:12]),'| whole loop: top-1 in',sum(a==1 for a in first6),'of',len(first6))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
# closest approach between lantern bodies, from the model itself
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import importlib; M=importlib.import_module('lant')
best=1e9
for f in range(M.TOTAL):
    t=f/M.FPS; P={}
    for r in range(R):
        for k in range(C): P[k,r]=M.centre(X0+k*cw,PY0+r*rh,M.theta(k,r,t))
    for (k,r),(x,y) in P.items():
        for a,b in ((k+1,r),(k,r+1),(k+1,r+1),(k-1,r+1)):
            if (a,b) in P:
                dx,dy=P[a,b][0]-x,P[a,b][1]-y
                gap=math.hypot(dx/(M.BW/2+1e-9),dy/(M.BH/2+8))   # >2 = ellipses (body+caps) apart
                best=min(best,gap)
print('closest neighbour separation in body-ellipse units (>2.0 means never touching):',round(best,2))
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
