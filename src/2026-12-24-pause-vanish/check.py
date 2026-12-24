"""1) after Instagram-style recompression (720p, 1.5 Mbps) can the shape still be read from motion?  2) can any still reveal it?"""
import subprocess,sys,cv2,numpy as np
from vanish import *
L="/tmp/vanish/ig.mp4"; subprocess.run(["ffmpeg","-v","error","-y","-i",OUT+"/vanish.mp4","-vf","scale=720:-2","-c:v","libx264","-b:v","1500k","-maxrate","1800k","-bufsize","3000k","-an",L],check=True)
v=cv2.VideoCapture(L); F=[]
while True:
    ok,f=v.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32); k=720/1080
    g=cv2.warpAffine(g,np.float32([[1/k/C,0,-X0/C-.5+.5],[0,1/k/C,-Y0/C-.5+.5]]),(GW,GH),flags=cv2.INTER_AREA); F.append(g)
mp=[]
for s,(_,_,sf,sb) in enumerate(LV):
    A=0
    for f in range(s*SEG+45,s*SEG+90):
        d=6; a,b=F[f],F[f+d]; r=d//sf; l=-(d//sb) if sb else 0
        er=cv2.blur(abs(np.roll(a,r,1)-b),(7,7)); eb=cv2.blur(abs(np.roll(a,l,1)-b),(7,7)); A=A+(eb-er)
    est=A>0; m=cells(s*SEG+68)[1]; print(LV[s][0],'motion IoU after compression',round((est&m).sum()/(est|m).sum(),2))
    g=F[s*SEG+68]; print('   still: brightness inside/outside',round(g[m].mean(),1),round(g[~m].mean(),1),' sharpness',round(np.abs(np.diff(g,axis=1))[m[:,1:]].mean(),1),round(np.abs(np.diff(g,axis=1))[~m[:,1:]].mean(),1))
    mp.append(cv2.resize(np.clip(A/abs(A).max()*127+128,0,255).astype(np.uint8),None,fx=4,fy=4))
cv2.imwrite("/tmp/vanish/est.png",np.hstack(mp))
v=cv2.VideoCapture(L); v.set(1,190); cv2.imwrite("/tmp/vanish/igstill.png",v.read()[1][320:1020,30:690])
