"""Finds the odd turbine from the finished file without being told: for each turbine, find its glowing coloured blade
(saturated pixels inside the rotor circle), track the blade's angle round the hub, measure how far it turns in a 0.4 s
window, and find the turbine whose rotor never comes to rest while every other one does.
Also reports plain signals, how stills look, the loop seam, and the closest gaps between neighbours (from the model)."""
import sys,subprocess,math,numpy as np
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import importlib; M=importlib.import_module('turbines')
C,R=M.COLS,M.ROWS; L="ABCDEFGHIJ"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);SAT=V-RGB.min(3);N=len(V);A={};BR={};HU={}
    rad=M.RB/2+1.5
    for r in range(R):
        for k in range(C):
            cx,cy=M.pos(k,r); hx=cx/2; hy=(cy+M.HUB)/2
            x0,x1=int(hx-rad-1),int(hx+rad+2); y0,y1=int(hy-rad-1),int(hy+rad+2)
            yy,xx=np.mgrid[y0:y1,x0:x1]; dx=xx-hx; dy=yy-hy; mask=(dx*dx+dy*dy<=rad*rad)&(dx*dx+dy*dy>=9)
            w=np.clip(SAT[:,y0:y1,x0:x1]-60,0,None)**2*mask
            sx=(w*dx).sum((1,2)); sy=(w*dy).sum((1,2))
            A[k,r]=np.unwrap(np.arctan2(sx,-sy))          # clockwise from up, like the model
            BR[k,r]=V[:,y0:y1,x0:x1].mean((1,2)); HU[k,r]=RGB[:,y0:y1,x0:x1,1].mean()
    win=12
    def turn(a):
        aa=np.concatenate([a,a[:win]+(a[-1]-a[0])+(a[1]-a[0])]); return np.abs(aa[win:win+N]-aa[:N])
    TR={q:turn(a) for q,a in A.items()}
    low={q:s.min() for q,s in TR.items()}; full=np.median([np.median(s) for s in TR.values()])
    stops={q:low[q]<.2*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; turbines that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; slowest turn of the odd one {max([low[q] for q in odd],default=0):.2f} rad/0.4 s vs others max {max(low[q] for q in low if stops[q]):.2f} (normal {full:.2f})')
    turns={q:(a[-1]-a[0])/(2*math.pi) for q,a in A.items()}
    print('  turns per loop: odd',[round(turns[q],2) for q in odd],' others median',round(float(np.median([turns[q] for q in turns if stops[q]])),2))
    return RGB,V,A,BR,HU,odd
RGB,V,A,BR,HU,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1 and odd[0]==M.ODD, odd; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(a)).mean() for q,a in A.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'colour',pct(HU),'flicker',pct(fl))
st=[]
def ad(a,b): return abs((a-b+math.pi)%(2*math.pi)-math.pi)
for f in range(0,len(V),11):                       # off-beat step so stills don't land on the same phase
    d={(k,r):np.mean([ad(A[k,r][f],A[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in A]) for k,r in A}
    st.append((round(f/30,1),NC-sorted(d,key=d.get).index(o)))
print('stills: (time s, rank of odd cell by mismatch with neighbours, 1 = sticks out most):',st)
print('  first 6 s best rank:',min(a for t,a in st if t<6),'| whole loop: top-1 in',sum(a==1 for t,a in st),'of',len(st))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
print(f'closest gap: rotors side by side {M.cw-2*M.RB:.1f} px, rotor bottom to next row rotor top {M.rh-2*M.RB:.1f} px, tower foot to next rotor top {M.rh+M.HUB-M.RB-M.TOW:.1f} px (full size)')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
