# procedural surface maps (tileable): paper height + normal/height, and a fine noise map for bump/roughness
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(3);N=1024
def fbm(beta,lo=1):
    f=np.fft.fftfreq(N)*N;r=np.hypot(*np.meshgrid(f,f));r[0,0]=1;a=np.where(r<lo,0,r**-beta)
    x=np.fft.ifft2(a*np.exp(2j*np.pi*rng.random((N,N)))).real;return (x-x.min())/(np.ptp(x))
h=fbm(1.5,4)*.5
S=2;im=np.zeros((N,N),np.float32)
for layer in range(7):                                   # woven fibres, drawn wrapped
    c=Image.new('L',(N*S,N*S),0);d=ImageDraw.Draw(c)
    for _ in range(95):
        x,y=rng.random(2)*N*S;a=rng.random()*6.283;k=rng.normal(0,.012);p=[]
        for _ in range(int(rng.uniform(40,110))): p.append((x,y));x+=6*np.cos(a);y+=6*np.sin(a);a+=k+rng.normal(0,.02)
        w=int(rng.uniform(9,20));v=int(rng.uniform(120,255))
        for ox in(-N*S,0,N*S):
            for oy in(-N*S,0,N*S): d.line([(q+ox,r+oy) for q,r in p],fill=v,width=w,joint='curve')
    a=np.asarray(c.resize((N,N),Image.LANCZOS),np.float32)/255;a=gaussian_filter(a,2.2,mode='wrap');im=np.maximum(im*.86,a*(.55+.07*layer))
im=gaussian_filter(im,2.6,mode='wrap')
h=h*.55+im*.75;h=(h-h.min())/np.ptp(h)
h.astype('<f4').tofile('paper_h.bin')
def nrm(h,s):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;n=np.stack([-gx,-gy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
o=np.dstack([(nrm(h,9)*.5+.5),h]);(o*255).astype('u1').tofile('paper_n.bin')
m=fbm(1.1,10);s=gaussian_filter(rng.random((N,N)),(0.4,40),mode='wrap');s=(s-s.min())/np.ptp(s)
Image.fromarray((m*255).astype('u1')).save('noise.png');Image.fromarray((s*255).astype('u1')).save('brushed.png')
