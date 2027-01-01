"""Finds the odd scale from the finished file without being told: for each scale, find its two glowing pans (saturated
pixels left and right of the post), take the height difference between them (= beam tilt), measure how big the rocking
is over a 1 s window, and find the scale whose rocking never dies away while every other one comes to rest.
Also reports plain signals, how stills look, the loop seam, and the closest gap between neighbours (from the model)."""
import sys,subprocess,math,numpy as np
X0,X1,Y0,Y1=178,902,560,1450;C,R=7,9;cw=(X1-X0)/(C-1);rh=(Y1-Y0)/(R-1);L="ABCDEFG"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);SAT=V-RGB.min(3);N=len(V);T={};BR={};HU={}
    for r in range(R):
        for k in range(C):
            px=int(round((X0+k*cw)/2));py=int(round((Y0+r*rh)/2))
            y0,y1=py-14,py+22;ys=np.arange(y0,y1)[None,:,None]
            def cy(x0,x1):
                w=np.clip(SAT[:,y0:y1,x0:x1]-60,0,None)**2
                return (w*ys).sum((1,2))/(w.sum((1,2))+1e-6)
            T[k,r]=cy(px+8,px+29)-cy(px-29,px-8)          # right pan lower = positive tilt
            BR[k,r]=V[:,y0:y1,px-29:px+29].mean((1,2)); HU[k,r]=RGB[:,y0:y1,px-29:px+29,1].mean()
    win=30
    def rock(x):
        xx=np.concatenate([x,x[:win]]); return np.array([np.ptp(xx[i:i+win]) for i in range(N)])
    RK={q:rock(x) for q,x in T.items()}
    low={q:s.min() for q,s in RK.items()}; full=np.median([s.max() for s in RK.values()])
    stops={q:low[q]<.25*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; scales that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; smallest rocking of the odd one {max([low[q] for q in odd],default=0):.1f} px vs others max {max(low[q] for q in low if stops[q]):.1f} px (full {full:.1f})')
    return RGB,V,T,BR,HU,odd
RGB,V,T,BR,HU,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(x)).mean() for q,x in T.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'colour',pct(HU),'flicker',pct(fl))
st=[]
for f in range(0,len(V),15):
    d={(k,r):np.mean([abs(T[k,r][f]-T[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in T]) for k,r in T}
    st.append(NC-sorted(d,key=d.get).index(o))
print('stills every 0.5 s: rank of odd cell by mismatch with neighbours (1 = sticks out most):',st)
print('  first 6 s best rank:',min(st[:12]),'| whole loop: top-1 in',sum(a==1 for a in st),'of',len(st))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import importlib; M=importlib.import_module('scales')
gx=1e9; gy=1e9
for f in range(0,M.TOTAL,2):
    t=f/M.FPS
    for r in range(R):
        for k in range(C):
            a=M.tilt(k,r,t)
            if k<C-1:
                b=M.tilt(k+1,r,t); right=M.BL*math.cos(a)+M.PW; left=cw-M.BL*math.cos(b)-M.PW; gx=min(gx,left-right)
            low=M.PIV+M.BL*abs(math.sin(a))+M.HANG+8; gy=min(gy,rh-max(48,low)-35)
print(f'closest gap between neighbours: side {gx:.1f} px, rows {gy:.1f} px (full size); scale width {2*(M.BL+M.PW)} px')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
