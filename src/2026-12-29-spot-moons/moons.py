"""SPOT IT 190: 60 moons orbiting their planets in one ripple that rings out from the centre.
62 moons go round anticlockwise (left in front, right behind... seen from above); D4's goes the other way.
It starts in step and passes its neighbours' expected spot twice per orbit, so no still shows it."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 6, 10
X0, X1, Y0, Y1 = 190, 890, 540, 1452
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(3,3); N=4      # D4, 4 orbits per loop
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
A, B = 47, 22            # orbit ellipse (tilted ring seen from just above)
RP, RM = 23, 9         # planet, moon
CX, CY = 2.6, 4.8        # ripple centre
def phase0(c,r): return 2.0*math.hypot(c-CX, r-CY)
def phi(c,r,t):
    w=2*math.pi*N*t/LOOP
    return (-w if (c,r)==ODD else w) - phase0(c,r)
def moon(c,r,t):
    p=phi(c,r,t); return A*math.cos(p), B*math.sin(p), math.sin(p)>0   # (dx, dy, in front)
STOPS=[(.20,.78,.58),(.22,.66,.86),(.78,.88,1.0)]    # jade -> teal-blue -> ice
def col(c,r):
    u=(r/(ROWS-1)*.65+c/(COLS-1)*.35)*(len(STOPS)-1); i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
MC=(1.0,.90,.70)          # warm moon
BG=background(990)
PLAN={(c,r):glass_ball(col(c,r),RP) for c in range(COLS) for r in range(ROWS)}
PGLO={(c,r):glow(col(c,r),RP*2.4,.22) for c in range(COLS) for r in range(ROWS)}
MOON=glass_ball(MC,RM); MGLO=glow(MC,RM*3.0,.45)
def bold(s):
    for fam in ("Inter Display","InterDisplay","Inter"):
        tf=skia.FontMgr().matchFamilyStyle(fam,skia.FontStyle(800,5,skia.FontStyle.kUpright_Slant))
        if tf and fam.split()[0].lower()[:5] in tf.getFamilyName().lower(): return skia.Font(tf,s)
    return font(TF_SEMI,s)
FH=bold(82); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"ONE MOON ORBITS",W/2,262,FH,CREAM,.98); text(c,"THE WRONG WAY",W/2,350,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEF"[i],X0+i*cw,470,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),100,Y0+r*rh+10,FL,AMBER,.85)
        ring=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.6)
        for r in range(ROWS):
            for k in range(COLS):
                px,py=X0+k*cw,Y0+r*rh; C=col(k,r)
                ring.setColor4f(skia.Color4f(*C,.36)); c.drawOval(skia.Rect(px-A,py-B,px+A,py+B),ring)
                def draw_moon(front):
                    for j in range(12,0,-1):                 # light trail along the orbit
                        dx,dy,fr=moon(k,r,t-j*.028)
                        if fr!=front: continue
                        c.drawCircle(px+dx,py+dy,RM*(1-.045*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*MC,.20*(1-j/13))))
                    dx,dy,fr=moon(k,r,t)
                    if fr==front: blit(c,MGLO,px+dx,py+dy); blit(c,MOON,px+dx,py+dy)
                draw_moon(False)
                blit(c,PGLO[(k,r)],px,py); blit(c,PLAN[(k,r)],px,py)
                draw_moon(True)
        text(c,"Comment its letter + number",W/2,1580,FC,CREAM,.95); text(c,"@whatiffun",W/2,1632,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(9); PENT=[0,2,4,7,9]
    ck=[glass_click(900*2**((PENT[i%5]+12*(i//5))/12),80,.10,.15) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            for h in range(N):        # a soft chime as the moon passes the front of its planet (odd one: same times as a normal one)
                t=((h+.25)*2*math.pi+phase0(k,r))/(2*math.pi*N)*LOOP%LOOP
                if rng.random()<.55: m.add(ck[ROWS-1-r],t,.10,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); audio(O+"/a.wav"); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
