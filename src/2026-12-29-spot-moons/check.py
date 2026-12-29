"""Finds the odd moon from the finished file without being told: track each warm moon, read its turning direction
from the sign of its orbit frequency. Then checks plain signals and stills don't give it away, and the loop is seamless."""
import sys,subprocess,numpy as np
from collections import Counter
X0,X1,Y0,Y1=190,890,540,1452;C,R=6,10;cw=(X1-X0)/(C-1);rh=(Y1-Y0)/(R-1);A,B=47,22;N=4
W,H=540,960;L="ABCDEF"
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,H,W,3).astype(np.float32)
def track(V):
    warm=np.clip(V[...,0]-V[...,2]-25,0,None)**2; Z={}; BR={}
    for r in range(R):
        for k in range(C):
            px,py=(X0+k*cw)/2,(Y0+r*rh)/2
            x0,x1,y0,y1=int(px-31),int(px+32),int(py-18),int(py+19)
            a=warm[:,y0:y1,x0:x1];xs=np.arange(x0,x1)-px;ys=np.arange(y0,y1)-py;s=a.sum((1,2))+1e-6
            Z[k,r]=(a.sum(1)*xs).sum(1)/s/A*2+1j*(a.sum(2)*ys).sum(1)/s/B*2
            BR[k,r]=V[:,y0:y1,x0:x1].mean((1,2,3))
    return Z,BR
def direction(z):
    F=np.fft.fft(z-z.mean()); n=len(z); return 1 if abs(F[N])>abs(F[n-N]) else -1, max(abs(F[N]),abs(F[n-N]))/(min(abs(F[N]),abs(F[n-N]))+1e-6)
def analyse(p,label):
    V=load(p);Z,BR=track(V);n=len(V)
    d={q:direction(z) for q,z in Z.items()}; maj=Counter(v[0] for v in d.values()).most_common(1)[0][0]
    odd=[q for q in d if d[q][0]!=maj]
    print(f'[{label}] frames {n}; direction counts',Counter(v[0] for v in d.values()),'; odd:',[L[k]+str(r+1) for k,r in odd],
          '; weakest clarity ratio',round(min(v[1] for v in d.values()),1))
    return V,Z,BR,odd
V,Z,BR,odd=analyse(sys.argv[1],'finished file')
o=odd[0];rk=lambda D:sorted(D,key=D.get).index(o)+1
mv={q:np.abs(np.diff(z)).mean() for q,z in Z.items()}; br={q:b.mean() for q,b in BR.items()}
fl={q:np.abs(np.diff(b)).mean() for q,b in BR.items()}; col={q:V[:,int((Y0+q[1]*rh)/2)-10:int((Y0+q[1]*rh)/2)+10,int((X0+q[0]*cw)/2)-10:int((X0+q[0]*cw)/2)+10,2].mean() for q in Z}
print('plain-signal ranks of the odd cell (of 60; must be 15-45): movement',rk(mv),'brightness',rk(br),'flicker',rk(fl),'colour',rk(col))
# stills: how much does each cell's moon differ from where its neighbours' wave says it should be?
A_=[]
for f in range(0,len(V),15):
    dd={}
    for (k,r) in Z:
        nb=[Z[a,b][f] for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in Z]
        dd[k,r]=np.mean([abs(Z[k,r][f]-x) for x in nb])
    A_.append(61-rk(dd))
print('still frames: odd cell rank by neighbour mismatch (1 = sticks out most):',A_,' top-1 in',sum(a==1 for a in A_),'of',len(A_))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),' normal frame step',np.abs(V[1]-V[0]).mean().round(2))
if len(sys.argv)>2: analyse(sys.argv[2],'720p 1.5 Mbps re-encode')
