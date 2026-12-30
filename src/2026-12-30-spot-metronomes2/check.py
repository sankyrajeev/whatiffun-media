"""Finds the odd metronome from the finished file alone: track each weight, count beats per loop.
Also: plain signals (movement, brightness, colour) and single frames must not give it away; loop must be seamless."""
import sys,subprocess,numpy as np
from collections import Counter
X0,X1,PY0,PY1=172,928,600,1468;C,R=8,8;cw=(X1-X0)/7;rh=(PY1-PY0)/7
def load(path,w=540,h=960):
    b=subprocess.run(['ffmpeg','-v','error','-i',path,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def run(path):
    RGB=load(path);V=RGB.max(3);N=len(V);S={};BR={};HU={}
    for r in range(R):
        for k in range(C):
            px=(X0+k*cw)/2;py=(PY0+r*rh)/2
            x0,x1=int(px-24),int(px+25);y0,y1=int(py-38),int(py-18)
            a=np.clip(V[:,y0:y1,x0:x1]-120,0,None)**2;xs=np.arange(x0,x1)-px
            S[k,r]=(a.sum(1)*xs).sum(1)/(a.sum((1,2))+1e-6)
            BR[k,r]=V[:,y0:y1,x0:x1].mean(); HU[k,r]=RGB[:,y0:y1,x0:x1,0].mean()-RGB[:,y0:y1,x0:x1,2].mean()
    n={q:int(np.abs(np.fft.rfft(s-s.mean()))[1:40].argmax()+1) for q,s in S.items()}
    common=Counter(n.values()).most_common(1)[0][0]; odd=[q for q in n if n[q]!=common]
    print(path.split('/')[-1],'frames',N,'beats per loop:',dict(Counter(n.values())),'-> odd cell:',['ABCDEFGH'[k]+str(r+1) for k,r in odd])
    return S,BR,HU,odd,V
S,BR,HU,odd,V=run(sys.argv[1])
assert len(odd)==1; o=odd[0]; NC=C*R
pct=lambda d:round(100*sorted(d,key=d.get).index(o)/(NC-1))
mv={q:np.abs(np.diff(s)).mean() for q,s in S.items()}
fl={q:np.abs(np.diff(S[q],2)).mean() for q in S}
print('plain-signal percentile (must be 25-75): movement',pct(mv),'brightness',pct(BR),'colour',pct(HU),'flicker',pct(fl))
N=len(V);A=[]
for f in range(0,N,15):
    d={(k,r):np.mean([abs(S[k,r][f]-S[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in S]) for k,r in S}
    A.append(NC-sorted(d,key=d.get).index(o))
print('stills: rank of odd cell by mismatch with neighbours (1 = sticks out most):',A,'| top-1 in',sum(a==1 for a in A),'of',len(A))
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),'normal step',np.abs(V[1]-V[0]).mean().round(2))
if len(sys.argv)>2: run(sys.argv[2])
