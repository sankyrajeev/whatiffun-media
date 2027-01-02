# procedural maps (tileable): woven fabric height + normal for the zip tape; noise + brushed metal are copied from the pen
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(5);N=512;K=32  # K threads each way
y,x=np.mgrid[0:N,0:N]/N
u=x*K;v=y*K
# plain weave: warp over weft on alternate cells; each thread is a rounded ridge
wa=np.abs(np.sin(np.pi*u))**.6; we=np.abs(np.sin(np.pi*v))**.6
over=((np.floor(u)+np.floor(v))%2==0)
ph=np.cos(np.pi*(v-np.floor(v)-.5))*.5+.5; pw=np.cos(np.pi*(u-np.floor(u)-.5))*.5+.5
h=np.where(over,wa*(.55+.45*ph),we*(.55+.45*pw))
h+=gaussian_filter(rng.random((N,N)),1.2,mode='wrap')*.25   # fuzz
h=gaussian_filter(h,.8,mode='wrap');h=(h-h.min())/np.ptp(h)
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*6;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*6
n=np.stack([-gx,gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype('u1'),'RGB').save('fabric_n.png');Image.fromarray((h*255).astype('u1')).save('fabric_h.png')
