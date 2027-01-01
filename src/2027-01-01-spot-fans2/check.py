"""Finds the odd fan from the finished file without being told: for each fan, track the angle of its glowing coloured
blade (brightness-weighted circular mean on a ring round the hub), turn that into speed, and find the fan whose speed
never drops to rest while every other fan comes to rest once. Also reports plain signals, how stills look, the loop seam,
and the gap between fans."""
import sys,subprocess,math,numpy as np
X0,X1,Y0,Y1=190,890,560,1450;C,R=7,9;cw=(X1-X0)/(C-1);rh=(Y1-Y0)/(R-1);L="ABCDEFG"
def load(p,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def analyse(p,label):
    RGB=load(p);V=RGB.max(3);N=len(V);A={};BR={}
    yy,xx=np.mgrid[-25:26,-25:26]; rr=np.hypot(xx,yy); ring=(rr>13)&(rr<24); ex=np.exp(1j*np.arctan2(yy,xx))
    for r in range(R):
        for k in range(C):
            px=int(round((X0+k*cw)/2));py=int(round((Y0+r*rh)/2))
            P=V[:,py-25:py+26,px-25:px+26]; w=np.clip(P-150,0,None)**2*ring
            A[k,r]=np.angle((w*ex).sum((1,2))); BR[k,r]=P.mean((1,2))
    SP={}
    for q,a in A.items():
        d=np.angle(np.exp(1j*np.diff(np.concatenate([a,a[:1]]))))   # per-frame turn, wrap-safe
        dd=np.concatenate([d,d[:15]]); SP[q]=np.array([dd[i:i+15].mean() for i in range(N)])
    full=np.median([np.median(s) for s in SP.values()])
    low={q:s.min() for q,s in SP.items()}; stops={q:low[q]<.2*full for q in low}; odd=[q for q in stops if not stops[q]]
    print(f'[{label}] frames {N}; fans that come to rest: {sum(stops.values())} of {len(stops)}; never rest:',[L[k]+str(r+1) for k,r in odd],
          f'; slowest speed of the odd one {max([low[q] for q in odd],default=0)/full:.2f} x normal vs others max {max(low[q] for q in low if stops[q])/full:.2f} x')
    return RGB,V,A,BR,SP,odd
RGB,V,A,BR,SP,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(s).mean() for q,s in SP.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
print('plain-signal percentile of the odd cell: movement',pct(mv),'brightness',pct(br),'flicker',pct(fl))
st=[]
for f in range(0,len(V),11):
    d={}
    for k,r in A:
        nb=[(a,b) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in A]
        d[k,r]=np.mean([abs(np.angle(np.exp(1j*(A[k,r][f]-A[a,b][f])))) for a,b in nb])
    st.append(NC-sorted(d,key=d.get).index(o))
print('stills every 11 frames: rank of odd cell by mismatch with neighbours (1 = sticks out most):',st)
print('  first 6 s best rank:',min(st[:17]),'| whole loop: top-1 in',sum(a==1 for a in st),'of',len(st))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
print('fan diameter 102 px (at 1080 wide); column pitch',round(cw,1),'-> gap',round(cw-102,1),'px; row pitch',round(rh,1),'-> gap',round(rh-102,1),'px')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
