"""SPOT IT 195: 63 slim ceiling fans seen from below (7x9) on near-black: four smoked-glass blades and one lacquered
blade with a glowing tip, brass hub. Every fan turns 8 times per 12 s seamless loop, the coloured blades forming one
flowing wave across the board (aqua -> ice -> periwinkle). A calm sweeps round the board like a radar beam once per loop:
each fan slows, hangs still ~0.7 s, then spins up again (it loses exactly one turn, so the wave closes up behind it).
D2 never stops: same speed outside the calm, same phase, colour and size; it just keeps turning while the calm passes (~8 s).
Kind: ONE NEVER STOPS (No. 43 fans 4.3M; No. 192 40% skip). Ticks are calm-weighted for EVERY fan, D2 included."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 7, 9
X0, X1, Y0, Y1 = 190, 890, 560, 1450
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(3,1)          # D2
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
TURNS=8                                            # turns per loop when never calmed
STILL, RAMP = .7, .8                               # plateau and each ramp (s); integral = STILL+RAMP = 1.5 s = 1 turn lost
CEN=(540, Y0+2.5*rh)                               # radar centre, between D3 and D4
SUB=20; NS=TOTAL*SUB
def pos(c,r): return X0+c*cw, Y0+r*rh
def theta(c,r): x,y=pos(c,r); return math.atan2(y-CEN[1], x-CEN[0])
ARR=8.0
def tarr(c,r): return (ARR+(theta(c,r)-theta(*ODD))/(2*math.pi)*LOOP)%LOOP   # clockwise sweep, reaches D2 at 8 s
def g(d):
    d=abs((d+LOOP/2)%LOOP-LOOP/2)
    if d<STILL/2: return 1.0
    if d<STILL/2+RAMP: return .5*(1+math.cos(math.pi*(d-STILL/2)/RAMP))
    return 0.0
TS=np.arange(NS+1)/(FPS*SUB)
G={}
for c in range(COLS):
    for r in range(ROWS):
        ta=tarr(c,r); gv=np.array([g(t-ta) for t in TS])
        cum=np.concatenate([[0],np.cumsum((gv[1:]+gv[:-1])/2)/(FPS*SUB)])
        G[c,r]=cum*(STILL+RAMP)/cum[-1]             # exactly one turn lost per loop
W0=TURNS/LOOP                                       # turns per second
def phi(c,r): return 2*math.pi*(.32*c/(COLS-1)+.38*r/(ROWS-1)+.05*math.sin(2*math.pi*c/(COLS-1)))   # one gentle diagonal sweep, ~15 deg per cell
def speedfac(c,r,t,odd_aware=True):
    return 1.0 if (odd_aware and (c,r)==ODD) else 1-g(t-tarr(c,r))
def ang(c,r,t,odd_aware=True):
    i=int(round((t%LOOP)*FPS*SUB)); k=math.floor(t/LOOP)
    lost=0.0 if (odd_aware and (c,r)==ODD) else G[c,r][i]+k*(STILL+RAMP)
    return phi(c,r)+2*math.pi*W0*(t-lost)
STOPS=[(.30,.90,.82),(.86,.93,1.0),(.58,.60,1.0)]  # aqua, ice, periwinkle: a sweep top-left to bottom-right
def col(c,r):
    u=(c/(COLS-1)*.45+r/(ROWS-1)*.55)*(len(STOPS)-1)
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
BRASS=(.93,.73,.42)
R_IN, R_OUT, BW = 11, 46, 15
def blade_path():
    p=skia.Path(); p.moveTo(R_IN,-4); p.cubicTo(R_IN+12,-6, R_OUT-14,-BW/2, R_OUT-5,-BW/2)
    p.quadTo(R_OUT+1,-BW/2+1, R_OUT+1,0); p.quadTo(R_OUT+1,BW/2-1, R_OUT-5,BW/2)
    p.cubicTo(R_OUT-14,BW/2, R_IN+12,6, R_IN,4); p.close(); return p
BP=blade_path()
HALO={(c,r):glow(col(c,r),26,.16) for c in range(COLS) for r in range(ROWS)}
TIP={(c,r):glow(col(c,r),7,.9) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
def draw_fan(c,x,y,a,C,ap):
    blit(c,HALO[C],x,y)
    c.save(); c.translate(x,y)
    c.drawCircle(0,0,R_OUT+5,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.0,Color4f=skia.Color4f(*BRASS,.13)))
    for j in range(7,0,-1):                          # light trail of the coloured tip
        aa=ap[j]; c.save(); c.rotate(math.degrees(aa)); 
        c.drawCircle(R_OUT-6,0,5.5*(1-.07*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*col(*C),.10*(1-j/8))))
        c.restore()
    c.rotate(math.degrees(a))
    col3=col(*C)
    for b in range(4):
        c.save(); c.rotate(90*b)
        if b==0:
            sh=skia.GradientShader.MakeLinear([(0,-BW/2),(0,BW/2)],[skia.Color4f(*(min(1,v*.5+.55) for v in col3),1).toColor(),skia.Color4f(*col3,1).toColor(),skia.Color4f(*(v*.35 for v in col3),1).toColor()],[0,.45,1])
            c.drawPath(BP,skia.Paint(AntiAlias=True,Shader=sh))
            c.drawPath(BP,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.0,Color4f=skia.Color4f(1,1,1,.45)))
        else:
            c.drawPath(BP,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*(v*.55 for v in col3),.22)))
            c.drawPath(BP,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.1,Color4f=skia.Color4f(*BRASS,.55)))
        c.drawLine(R_IN-2,0,R_IN+9,0,skia.Paint(AntiAlias=True,StrokeWidth=3,Color4f=skia.Color4f(*BRASS,.9)))   # brass arm
        c.restore()
    c.restore()
    blit(c,TIP[C],x+(R_OUT-6)*math.cos(a),y+(R_OUT-6)*math.sin(a))
    hs=skia.GradientShader.MakeRadial((x-3,y-3),14,[skia.Color4f(1,.93,.75,1).toColor(),skia.Color4f(*BRASS,1).toColor(),skia.Color4f(.35,.24,.1,1).toColor()],[0,.5,1])
    c.drawCircle(x,y,11,skia.Paint(AntiAlias=True,Shader=hs))
    c.drawCircle(x,y,3.2,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(.25,.17,.08,1)))
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH FAN",W/2,262,FH,CREAM,.98); text(c,"NEVER STOPS?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFG"[i],X0+i*cw,472,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),112,Y0+r*rh+10,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS):
                x,y=pos(k,r); a=ang(k,r,t)
                ap={j:ang(k,r,t-j/FPS) for j in range(1,8)}
                draw_fan(c,x,y,a,(k,r),ap)
        text(c,"Comment its letter + number",W/2,1585,FC,CREAM,.95); text(c,"@whatiffun",W/2,1636,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(21)
    ck=[glass_click(note(i,262)*1.0,160,.07,.35) for i in range(COLS)]
    for r in range(ROWS):
        for k in range(COLS):
            prev=None
            for i in range(0,NS):                   # tick each time the coloured blade passes 12 o'clock
                t=i/(FPS*SUB)
                a=(ang(k,r,t,False)+math.pi/2)/(2*math.pi)   # calm-weighted for every fan, D2 included
                n=math.floor(a)
                if prev is not None and n!=prev and rng.random()<.40:
                    m.add(ck[k],t,.11,pos(k,r)[0])
                prev=n
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
