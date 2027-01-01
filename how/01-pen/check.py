# frame-by-frame check: finds any frame that jumps compared with the frames around it. python3 check.py video.mp4
import subprocess,numpy as np,sys
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=108:192,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout
f=np.frombuffer(b,'u1').reshape(-1,192,108,3).astype(float)[:,:135];d=np.abs(np.diff(f,axis=0)).mean((1,2,3))
bad=[]
for i in range(len(d)):
    n=np.r_[d[max(0,i-3):i],d[i+1:i+4]]
    if d[i]>6 and d[i]>1.8*n.max(): bad.append((i+1,round(d[i],1),round(n.max(),1)))
still=[i+1 for i in range(len(d)) if d[i]<.05]
print(len(f),'frames; biggest step',round(d.max(),1),'at',d.argmax()+1,'; jumps:',bad or 'none','; frozen frames:',len(still),still[:6],'; loop step',round(np.abs(f[0]-f[-1]).mean(),1))
