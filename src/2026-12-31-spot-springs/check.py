"""Finds the odd spring from the finished file without being told: track each weight's height (bright-pixel centroid),
measure its bounce size over time (1 s window), and find the spring whose bounce never dies away while every other one
comes to rest. Also reports plain signals, how stills look, the loop seam, and the closest any weight gets to the next row."""
import sys,subprocess,math,numpy as np
X0,X1,PY0,PY1=190,890,520,1430;C,R=7,9;cw=(X1-X0)/(C-1);rh=(PY1-PY0)/(R-1);L="ABCDEFG"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);N=len(V);Y={};BR={}
    for r in range(R):
        for k in range(C):
            px=(X0+k*cw)/2;py=(PY0+r*rh)/2
            x0,x1,y0,y1=int(px-11),int(px+12),int(py+14),int(py+52)
            a=np.clip(V[:,y0:y1,x0:x1]-120,0,None)**2;ys=np.arange(y0,y1)-py
            Y[k,r]=(a.sum(2)*ys).sum(1)/(a.sum((1,2))+1e-6); BR[k,r]=V[:,y0:y1,x0:x1].mean((1,2))
    win=30
    def swing(x):
        xx=np.concatenate([x,x[:win]]); return np.array([np.ptp(xx[i:i+win]) for i in range(N)])
    SWG={q:swing(x) for q,x in Y.items()}
    low={q:s.min() for q,s in SWG.items()}; full=np.median([s.max() for s in SWG.values()])
    stops={q:low[q]<.2*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; springs that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; smallest bounce of the odd one {max([low[q] for q in odd],default=0):.1f} px vs others max {max(low[q] for q in low if stops[q]):.1f} px (full {full:.1f})')
    return RGB,V,Y,BR,odd
RGB,V,Y,BR,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(x)).mean() for q,x in Y.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'flicker',pct(fl))
st=[]
for f in range(0,len(V),15):
    d={(k,r):np.mean([abs(Y[k,r][f]-Y[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in Y]) for k,r in Y}
    st.append(NC-sorted(d,key=d.get).index(o))
print('stills every 0.5 s: rank of odd cell by mismatch with neighbours (1 = sticks out most):',st)
print('  first 6 s best rank:',min(st[:12]),'| whole loop: top-1 in',sum(a==1 for a in st),'of',len(st))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import importlib; M=importlib.import_module('spring')
mx=max(M.ext(k,r,f/M.FPS) for f in range(M.TOTAL) for k in range(C) for r in range(R))
print('lowest weight bottom below its rod:',round(mx+7+M.WH+5,1),'px; row pitch',round(rh,1),'px -> gap',round(rh-(mx+7+M.WH+5),1),'px')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
