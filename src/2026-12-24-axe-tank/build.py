"""Runs the sim, adds the glass break and the return to one ball, writes frames.bin + meta.json.  python3 build.py ANGLE SPEED"""
import subprocess, sys, json, math, numpy as np
from scipy.spatial import Delaunay
OUT="/tmp/axe"; ANG, SP = float(sys.argv[1]), float(sys.argv[2])
print(subprocess.run(["/tmp/axesim","run",sys.argv[1],sys.argv[2],OUT+"/sim.bin",OUT+"/ev.txt"],capture_output=True,text=True).stdout)
d=np.fromfile(OUT+"/sim.bin",np.float32); i=0; S=[]
while i<len(d):
    n=int(d[i]); S.append((float(d[i+1]),d[i+2:i+2+5*n].reshape(n,5))); i+=2+5*n
CX,CY,HW,HH,RC=540,1010,425,530,150; fps=30
out=[];frames=[];off=0
def add(a,th,tb=0,tank=1,pane=0,crack=0,hero=0,sx=0,sy=0):
    global off
    a=np.asarray(a,np.float32); out.append(a.ravel()); frames.append(dict(n=len(a),off=off,th=round(th,5),tb=round(tb,4),tank=round(tank,3),pane=round(pane,3),crack=round(crack,3),hero=round(hero,3),sx=round(sx,2),sy=round(sy,2))); off+=a.size
z=lambda n:np.zeros(n)
for th,a in S:
    n=len(a); add(np.c_[a[:,0],a[:,1],z(n),a[:,2],a[:,3],a[:,4]],th,hero=max(0,1-n/12)*16000)
L=len(S); th0,a=S[-1]; pr=S[-2][1]; n=len(a); rng=np.random.default_rng(4)
v=np.zeros((n,3)); m=min(n,len(pr)); v[:m,:2]=(a[:m,:2]-pr[:m,:2])*fps; v[m:,:2]=rng.normal(0,400,(n-m,2))
CR=9                                                             # frames of crack: everything nearly frozen, cracks race out
for k in range(CR):
    a=a.copy(); a[:,:2]+=v[:,:2]*.12/fps; sh=7*(1-k/CR); add(np.c_[a[:,0],a[:,1],z(n),a[:,2],a[:,3],a[:,4]],th0,crack=min(1,(k+1)/4),sx=sh*math.sin(k*2.6),sy=sh*math.cos(k*3.1))
FALL=int(2.1*fps); BACK=int(1.5*fps)
p=np.c_[a[:,0],a[:,1],z(n)].astype(float); hid=int(np.where(a[:,4]==0)[0][0]); dr=p[:,:2]-[CX,CY]
v[:,0]=v[:,0]*.5+dr[:,0]*1.5+rng.normal(0,120,n); v[:,1]=v[:,1]*.5+dr[:,1]*1.0-260+rng.normal(0,160,n); v[:,2]=rng.uniform(100,1500,n)
# the axe swings on and arrives back at its starting point exactly at the loop
th_prev=S[-2][0]; ph=math.acos(max(-1,min(1,th0/.46)))/math.pi
if th0>th_prev: ph=2-ph
T=(CR and 0)+FALL+BACK; end=2*math.ceil((ph+3.2)/2); rate0=1/(.52*fps); 
def phase(k):
    u=k/T; h=np.array([1,0,0,0]); m0=rate0*T; m1=T/(.86*fps)
    return (2*u**3-3*u*u+1)*ph+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*end+(u**3-u*u)*m1
W0=None; v[hid]=[260,420,120]; k0=None               # the white ball drops below the axe first, then glides home under it
for k in range(1,T):
    t=k/fps; p+=v/fps; v[:,1]+=1700/fps; w=p[hid].copy()
    if k0 is None: hero_pos=w; hv=v[hid].copy()
    else:                                                        # the white ball escapes the fall and glides home
        u=(k-k0)/(T-k0); dt=(T-k0)/fps; H0,H1=np.array(W0),np.array([540,1330,0.]); V0,V1=np.array([WV[0]*.5,60,0])*dt,np.array([SP*math.cos(ANG),SP*math.sin(ANG),0])*dt
        hero_pos=(2*u**3-3*u*u+1)*H0+(u**3-2*u*u+u)*V0+(-2*u**3+3*u*u)*H1+(u**3-u*u)*V1
    if k0 is None and w[1]>1345: W0,WV,k0=w,hv,k
    if k0 and k>k0: hero_pos=np.array([hero_pos[0],max(hero_pos[1],1315),hero_pos[2]])
    axx=540+585*math.sin(.46*math.cos(math.pi*phase(k)))
    mn=min(globals().get('mn',1e9),math.hypot(hero_pos[0]-axx,max(0,hero_pos[1]-1255))) if k0 else 1e9
    keep=(p[:,1]<2150)&(p[:,2]<3200); keep[hid]=False
    r0=a[hid,2]; rr=r0+(26-r0)*min(1,k/(T*.6))
    A=np.r_[np.c_[hero_pos[None],[[rr,0,0]]],np.c_[p[keep],a[keep][:,2:]]]
    tank=1 if k<8 else max(0,1-(k-FALL*.55)/12) if k<FALL else 0
    tb=t
    if k>=FALL: tb=0; tank=min(1,(k-FALL)/(BACK*.7))
    sh=10*max(0,1-k/14)
    add(A,.46*math.cos(math.pi*phase(k)),tb=tb,tank=tank,pane=max(0,1-k/(FALL*.95)),crack=max(0,1-k/18) if k<18 else 0,hero=16000*min(1,k/(T*.5)),sx=sh*math.sin(k*2.6),sy=sh*math.cos(k*3.1))
np.concatenate(out).astype(np.float32).tofile(OUT+"/frames.bin")
# crack pattern: rings and spokes round an impact point, jittered
P=[(CX+60,CY-40)]; 
for R,N in ((55,7),(125,11),(230,15),(360,18),(520,22),(700,26)):
    for q in range(N): g=2*math.pi*(q+rng.uniform(-.3,.3))/N; P.append((CX+60+R*math.cos(g)*rng.uniform(.85,1.15),CY-40+R*math.sin(g)*rng.uniform(.85,1.15)))
P=np.array(P)
def clampin(x,y):
    ix,iy=HW-RC,HH-RC; dx,dy=x-CX,y-CY; dx=max(-HW,min(HW,dx)); dy=max(-HH,min(HH,dy)); qx,qy=abs(dx)-ix,abs(dy)-iy
    if qx>0 and qy>0:
        l=math.hypot(qx,qy)
        if l>RC: qx*=RC/l; qy*=RC/l; dx=math.copysign(ix+qx,dx); dy=math.copysign(iy+qy,dy)
    return CX+dx,CY+dy
P=np.array([clampin(*q) for q in P]); P=np.unique(np.round(P,1),axis=0); tr=Delaunay(P).simplices
tris=[P[t].ravel().round(1).tolist() for t in tr if abs(np.linalg.det(np.array([P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]])))>200]
counts=[len(x[1]) for x in S]
json.dump(dict(tank=dict(CX=CX,CY=CY,HW=HW,HH=HH,RC=RC),px=540,py=505,len=585,tris=tris,frames=frames,L=L,CR=CR,FALL=FALL,BACK=BACK,counts=counts),open(OUT+"/meta.json","w"))
print("frames",len(frames),"sec",len(frames)/fps,"limit at",L/fps,"tris",len(tris)); print([ (k/2,counts[k*15]) for k in range(0,(L-1)//15+1)])

print('white ball turns at',k0,'closest to axe after that',round(mn),'max y',max(1,1))
