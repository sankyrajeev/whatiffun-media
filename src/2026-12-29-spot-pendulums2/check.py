"""Finds the odd pendulum from the finished file: track each bob, count swings per loop. Also: how odd does it look in single frames?"""
import sys,subprocess,numpy as np
from math import *
X0,X1,Y0,Y1=182,942,516,1428;C,R=8,9;cw=(X1-X0)/7;rh=(Y1-Y0)/8
W,H=540,960
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
V=np.frombuffer(b,np.uint8).reshape(-1,H,W,3).astype(np.float32).max(3);N=len(V);S={}
for r in range(R):
    for k in range(C):
        px=(X0+k*cw)/2;py=(Y0+r*rh-14)/2
        x0,x1=int(px-24),int(px+25);y0,y1=int(py+24),int(py+46)
        a=np.clip(V[:,y0:y1,x0:x1]-150,0,None)**2;xs=np.arange(x0,x1)-px
        S[k,r]=(a.sum(1)*xs).sum(1)/(a.sum((1,2))+1e-6)
n={q:int(np.abs(np.fft.rfft(s-s.mean()))[1:40].argmax()+1) for q,s in S.items()}
from collections import Counter
print('frames',N,Counter(n.values()));odd=[q for q in n if n[q]!=Counter(n.values()).most_common(1)[0][0]]
print('odd cell:',['ABCDEFGH'[k]+str(r+1) for k,r in odd])
# plain looks: amount of movement and brightness should not give it away
o=odd[0]
mv={q:np.abs(np.diff(s)).mean() for q,s in S.items()};rk=lambda d:sorted(d,key=d.get).index(o)+1
print('movement rank',rk(mv),'of 72')
# visible mismatch with neighbours, frame by frame (what an eye scanning for a break in the wave sees)
A=[]
for f in range(0,N,10):
    d={(k,r):np.mean([abs(S[k,r][f]-S[a,b][f]) for a,b in((k-1,r),(k+1,r),(k,r-1),(k,r+1)) if (a,b) in S]) for k,r in S}
    A.append(73-rk(d))
print('neighbour-mismatch rank per frame (1 = sticks out most):',A)
print('loop jump',np.abs(V[0]-V[-1]).mean().round(2),'normal step',np.abs(V[1]-V[0]).mean().round(2))
