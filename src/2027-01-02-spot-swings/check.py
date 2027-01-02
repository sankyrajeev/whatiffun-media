"""Finds the odd swing from the finished file without being told: for each swing, find its glowing seat (saturated
pixels under the A-frame), track its sideways position (= swing angle), measure how big the swinging is over a 1 s
window, and find the swing whose swinging never dies away while every other one comes to rest.
Also reports plain signals, how stills look, the loop seam, and the closest gaps between neighbours (from the model)."""
import sys,subprocess,math,numpy as np
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import importlib; M=importlib.import_module('swings')
C,R=M.COLS,M.ROWS; L="ABCDEFGHI"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);SAT=V-RGB.min(3);N=len(V);X={};BR={};HU={}
    for r in range(R):
        for k in range(C):
            cx,cy=M.pos(k,r); px=int(round(cx/2)); py=int(round(cy/2))
            y0,y1=py-2,py+14; x0,x1=px-23,px+24; xs=np.arange(x0,x1)[None,None,:]
            w=np.clip(SAT[:,y0:y1,x0:x1]-55,0,None)**2
            X[k,r]=(w*xs).sum((1,2))/(w.sum((1,2))+1e-6)-px
            BR[k,r]=V[:,y0:y1,x0:x1].mean((1,2)); HU[k,r]=RGB[:,y0:y1,x0:x1,1].mean()
    win=30
    def rock(x):
        xx=np.concatenate([x,x[:win]]); return np.array([np.ptp(xx[i:i+win]) for i in range(N)])
    RK={q:rock(x) for q,x in X.items()}
    low={q:s.min() for q,s in RK.items()}; full=np.median([s.max() for s in RK.values()])
    stops={q:low[q]<.25*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; swings that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; smallest swing of the odd one {max([low[q] for q in odd],default=0):.1f} px vs others max {max(low[q] for q in low if stops[q]):.1f} px (full {full:.1f})')
    return RGB,V,X,BR,HU,odd
RGB,V,X,BR,HU,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1 and odd[0]==M.ODD, odd; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(x)).mean() for q,x in X.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'colour',pct(HU),'flicker',pct(fl))
st=[]
for f in range(0,len(V),11):                       # off-beat step so stills don't land on the same phase
    d={(k,r):np.mean([abs(X[k,r][f]-X[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in X]) for k,r in X}
    st.append((round(f/30,1),NC-sorted(d,key=d.get).index(o)))
print('stills: (time s, rank of odd cell by mismatch with neighbours, 1 = sticks out most):',st)
print('  first 6 s best rank:',min(a for t,a in st if t<6),'| whole loop: top-1 in',sum(a==1 for t,a in st),'of',len(st))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
gx=1e9
for f in range(0,M.TOTAL,2):
    t=f/M.FPS
    for r in range(R):
        for k in range(C-1):
            a=M.ang(k,r,t); b=M.ang(k+1,r,t)
            gx=min(gx,M.cw+M.ROPE*math.sin(b)-M.ROPE*math.sin(a)-2*M.SEAT)
gy=M.rh-(M.LEG+2)+M.APEX-4
print(f'closest gap: seats side by side {gx:.1f} px, frame to next row {gy:.1f} px (full size); swing width {2*M.SPL} px, seat {2*M.SEAT} px')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
