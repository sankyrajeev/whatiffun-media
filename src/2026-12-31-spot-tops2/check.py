"""Finds the odd top from the finished file without being told: for every top, read the painted wedges round a ring
on its face, follow the wedge pattern's angle frame to frame, and take the sign of its turning speed. Then checks plain
signals and single stills don't give it away, the loop seam, and the closest any two tops get.
Uses tops.py only for WHERE each face is (tip position, lean); never its ODD setting."""
import sys,subprocess,math,numpy as np
from collections import Counter
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] or '.'); import tops as M
C,R=M.COLS,M.ROWS; L="ABCDEFG"; NC=C*R; Wd,Hd=540,960
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={Wd}:{Hd}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,Hd,Wd,3)
Q=np.linspace(0,2*math.pi,64,endpoint=False); K=M.NW//2
def ring(k,r,t):
    px,py=M.X0+k*M.cw,M.Y0+r*M.rh; a=M.axis(k,r,t); u,v=M.frame_uv(a); cen=a*M.HB
    return np.array([M.proj(px,py,cen+.62*M.RD*(math.cos(q)*u+math.sin(q)*v)) for q in Q])/2
def analyse(p,label):
    V=load(p); n=len(V); Z={}; BR={}; MV={}
    for r in range(R):
        for k in range(C):
            z=np.zeros(n,complex); b=np.zeros(n)
            for f in range(n):
                xy=ring(k,r,f/M.FPS); xs=np.clip(xy[:,0].round().astype(int),0,Wd-1); ys=np.clip(xy[:,1].round().astype(int),0,Hd-1)
                prof=V[f,ys,xs,1].astype(float); z[f]=(prof*np.exp(-1j*K*Q)).sum(); b[f]=prof.mean()
            Z[k,r]=z; BR[k,r]=b
            px,py=int((M.X0+k*M.cw)/2),int((M.Y0+r*M.rh)/2)
            cell=V[:,py-36:py+4,px-24:px+24].astype(np.int16); MV[k,r]=np.abs(np.diff(cell,axis=0)).mean()
    sp={q:np.angle(z[1:]*np.conj(z[:-1])) for q,z in Z.items()}       # wedge-pattern turn per frame (x K)
    d={q:np.sign(np.median(s)) for q,s in sp.items()}; maj=Counter(d.values()).most_common(1)[0][0]
    odd=[q for q in d if d[q]!=maj]
    clar={q:(np.sign(s)==d[q]).mean() for q,s in sp.items()}
    print(f'[{label}] frames {n}; turning direction counts {dict(Counter(d.values()))}; odd one(s):',[L[k]+str(r+1) for k,r in odd],
          f'; frames agreeing with each top\'s own direction: worst {min(clar.values()):.0%}')
    return V,Z,BR,MV,odd
V,Z,BR,MV,odd=analyse(sys.argv[1],'finished file')
assert len(odd)==1; o=odd[0]
pct=lambda D:round(100*sorted(D,key=D.get).index(o)/(NC-1))
br={q:b.mean() for q,b in BR.items()}; fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}
px,py=lambda q:int((M.X0+q[0]*M.cw)/2),lambda q:int((M.Y0+q[1]*M.rh)/2)
colr={q:(V[:,py(q)-30:py(q)-10,px(q)-15:px(q)+15,0].astype(float)-V[:,py(q)-30:py(q)-10,px(q)-15:px(q)+15,2]).mean() for q in Z}
print('plain-signal percentile of the odd cell (must be 25-75): movement',pct(MV),'brightness',pct(br),'flicker',pct(fl),'colour',pct(colr))
st=[]
for f in range(0,len(V),11):                     # a still (every 11 frames: 15 would land on the same wedge angle every time): does this top's wedge angle disagree with its neighbours more than usual?
    ph={q:np.angle(z[f]) for q,z in Z.items()}
    dd={(k,r):np.mean([abs(np.angle(np.exp(1j*(ph[k,r]-ph[a,b])))) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in ph]) for k,r in ph}
    st.append(NC-sorted(dd,key=dd.get).index(o))
print('stills every 11 frames: rank of the odd cell by mismatch with neighbours (1 = sticks out most):',st)
print('  first 6 s best rank:',min(st[:17]),'| whole loop: top-1 in',sum(a==1 for a in st),'of',len(st))
print('loop jump',np.abs(V[0].astype(int)-V[-1]).mean().round(2),' normal frame step',np.abs(V[1].astype(int)-V[0]).mean().round(2))
# closest approach between neighbouring tops (model geometry, every frame)
gx=gy=1e9
for f in range(M.TOTAL):
    t=f/M.FPS; ext={}
    for r in range(R):
        for k in range(C):
            pxx,pyy=M.X0+k*M.cw,M.Y0+r*M.rh; a=M.axis(k,r,t); u,v=M.frame_uv(a); cen=a*M.HB
            pts=[M.proj(pxx,pyy,cen+M.RD*(math.cos(q)*u+math.sin(q)*v)) for q in Q]+[M.proj(pxx,pyy,cen+a*(M.HS+7))]
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; ext[k,r]=(min(xs),max(xs),min(ys),pyy+9)
    for r in range(R):
        for k in range(C-1): gx=min(gx,ext[k+1,r][0]-ext[k,r][1])
    for r in range(R-1):
        for k in range(C): gy=min(gy,ext[k,r+1][2]-ext[k,r][3])
print(f'closest gap between neighbours: side by side {gx:.1f} px, row to row {gy:.1f} px (full size)')
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
