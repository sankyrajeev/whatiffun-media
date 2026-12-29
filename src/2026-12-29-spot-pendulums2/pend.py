"""SPOT IT 189: 72 pendulums in one slow spiral wave. 71 swing 12 times per 12 s loop, one swings 11 times:
it starts and ends in step and is fully opposite its neighbours in the middle. Family of No. 17 / No. 20."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 8, 9
X0, X1, Y0, Y1 = 182, 942, 516, 1428
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(2,5)     # C6
AMP=math.radians(31); cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1); ROD=74; R=15.5
CX, CY = 3.5, 4.35
def polar(c,r): x,y=c-CX,r-CY; return math.hypot(x,y), math.atan2(y,x)
def phase0(c,r): d,a=polar(c,r); return a+.92*d
def theta(c,r,t): return AMP*math.sin(2*math.pi*(11 if (c,r)==ODD else 12)*t/LOOP-phase0(c,r))
STOPS=[(1.0,.70,.26),(.98,.36,.34),(.78,.30,.80),(.36,.44,1.0)]     # amber, coral, violet, blue: one diagonal sweep
def col(c,r):
    u=(c/(COLS-1)*.45+r/(ROWS-1)*.55)*(len(STOPS)-1); i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(985)
BOB={(c,r):glass_ball(col(c,r),R) for c in range(COLS) for r in range(ROWS)}
GLOW={(c,r):glow(col(c,r),R*2.3,.30) for c in range(COLS) for r in range(ROWS)}
PIV=glass_ball((.92,.70,.40),5)
def bold(s):
    for fam in ("Inter Display","InterDisplay","Inter"):
        tf=skia.FontMgr().matchFamilyStyle(fam,skia.FontStyle(800,5,skia.FontStyle.kUpright_Slant))
        if tf and fam.split()[0].lower()[:5] in tf.getFamilyName().lower(): return skia.Font(tf,s)
    return font(TF_SEMI,s)
FH=bold(82); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
def frame(f, plain=False):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"ONE PENDULUM",W/2,262,FH,CREAM,.98); text(c,"IS OUT OF TIME",W/2,350,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFGH"[i],X0+i*cw,452,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),104,Y0+r*rh+ROD*.5,FL,AMBER,.85)
        sh=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(0,0,0,.5),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,5))
        rod=skia.Paint(AntiAlias=True,StrokeWidth=3,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(.90,.70,.40,.95))
        for r in range(ROWS):
            for k in range(COLS):
                px,py=X0+k*cw,Y0+r*rh-14; C=col(k,r)
                P=lambda u:(px+ROD*math.sin(u),py+ROD*math.cos(u))
                bx,by=P(theta(k,r,t))
                for j in range(9,0,-1):                      # soft light trail along the swing
                    x,y=P(theta(k,r,t-j*.022)); a=.16*(1-j/10)
                    c.drawCircle(x,y,R*(1-.05*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*C,a)))
                c.drawCircle(bx+5,by+9,R,sh); blit(c,GLOW[(k,r)],bx,by)
                c.drawLine(px,py,bx,by,rod); blit(c,PIV,px,py); blit(c,BOB[(k,r)],bx,by)
        text(c,"Comment its letter + number",W/2,1580,FC,CREAM,.95); text(c,"@whatiffun",W/2,1632,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(5); PENT=[0,2,4,7,9]
    ck=[glass_click(1250*2**((PENT[i%5]+12*(i//5))/12),95,.09,.18) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            n=11 if (k,r)==ODD else 12
            for h in range(2*n):                             # one soft click at each end of the swing
                t=((h+.5)*math.pi+phase0(k,r))/(2*math.pi*n)*LOOP%LOOP
                if rng.random()<.30: m.add(ck[ROWS-1-r],t,.10,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); audio(O+"/a.wav"); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
