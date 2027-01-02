"""SPOT IT 197: 108 playground swings (9x12) seen from the side on near-black: a thin steel A-frame, two fine chains
and one glowing lacquered seat. Every seat swings in one serpentine wave (the wave front snakes across the board),
6 swings per 12 s seamless loop; seats glow cobalt -> magenta -> coral across the board. A calm ring spreads out from
the middle of the board once per loop: each swing dies down, hangs still ~0.8 s, then picks up again. G4 never stops:
same phase, size, colour and chains; it keeps swinging while the calm ring passes it (~8 s).
Kind: ONE NEVER STOPS. Ticks are calm-weighted for EVERY swing, G4 included (no sound clue)."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 9, 12
X0, X1, Y0, Y1 = 178, 938, 545, 1490
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(6,3)          # G4
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
SW=6; AMP=math.radians(32)
STILL, RAMP = .8, .9
CX, CY = X0+3.6*cw, Y0+6.2*rh                      # centre of the calm ring
def pos(c,r): return X0+c*cw, Y0+r*rh
_ox,_oy=X0+ODD[0]*cw, Y0+ODD[1]*rh
DODD=math.hypot(_ox-CX,_oy-CY); V=64.0             # ring speed px/s
T0=8.0-DODD/V                                      # ring reaches the odd swing at 8 s
def tarr(c,r):
    x,y=pos(c,r); return (T0+math.hypot(x-CX,y-CY)/V)%LOOP
def g(d):
    d=abs((d+LOOP/2)%LOOP-LOOP/2)
    if d<STILL/2: return 1.0
    if d<STILL/2+RAMP: return .5*(1+math.cos(math.pi*(d-STILL/2)/RAMP))
    return 0.0
def phi(c,r): return 2*math.pi*(.065*r + .13*math.sin(math.pi*c/4.0))   # serpentine wave front
def amp(c,r,t,odd_aware=True):
    return AMP if (odd_aware and (c,r)==ODD) else AMP*(1-g(t-tarr(c,r)))
def ang(c,r,t,odd_aware=True):
    return amp(c,r,t,odd_aware)*math.sin(2*math.pi*SW*t/LOOP - phi(c,r))
STOPS=[(.30,.45,1.0),(.95,.30,.80),(1.0,.52,.40)]  # cobalt, magenta, coral: top-left to bottom-right
def col(c,r):
    u=(c/(COLS-1)*.45+r/(ROWS-1)*.55)*(len(STOPS)-1)
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
STEEL=(.70,.74,.80)
APEX=-35; LEG=34; SPL=35; ROPE=52; SEAT=14         # apex above centre, leg bottom, leg splay, chain length, half seat
HALO={(c,r):glow(col(c,r),22,.30) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,27); FC=font(TF_SEMI,42)
def P(rgb,a=1,**k): return skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*rgb,a),**k)
def S(rgb,w,a=1): return skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*rgb,a))
def seatpt(x,y,a): return x+ROPE*math.sin(a), y+APEX+ROPE*math.cos(a)
def draw_swing(c,k,r,t):
    x,y=pos(k,r); ax,ay=x,y+APEX; C3=col(k,r)
    # A-frame (dim steel, thin), with a small ground line
    for s in (-1,1): c.drawLine(ax,ay,x+s*SPL,y+LEG,S(STEEL,2.0,.55))
    c.drawLine(x-SPL-5,y+LEG+1,x+SPL+5,y+LEG+1,S(STEEL,1.2,.22))
    a=ang(k,r,t); sx,sy=seatpt(x,y,a)
    # light trail of the seat
    for j in range(1,7):
        tx,ty=seatpt(x,y,ang(k,r,t-j*1.4/FPS)); c.drawCircle(tx,ty,5.5,P(C3,.08*(1-j/7)))
    blit(c,HALO[k,r],sx,sy)
    # two fine chains from the top bar to the seat ends
    ux,uy=math.cos(a),-math.sin(a)                  # along the seat (perpendicular to the chain)
    for s in (-1,1): c.drawLine(ax+s*1.5*ux,ay,sx+s*(SEAT-2)*ux,sy+s*(SEAT-2)*uy,S((.86,.88,.92),1.0,.75))
    # seat: a glowing lacquered plank, turns with the chains
    c.save(); c.translate(sx,sy); c.rotate(-math.degrees(a))
    sh=skia.GradientShader.MakeLinear([(0,-3),(0,4)],[skia.Color4f(*(min(1,v*.45+.6) for v in C3),1).toColor(),skia.Color4f(*C3,1).toColor(),skia.Color4f(*(v*.4 for v in C3),1).toColor()],[0,.45,1])
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-SEAT,-4,SEAT,4.5),3,3),skia.Paint(AntiAlias=True,Shader=sh))
    c.drawLine(-SEAT+2.5,-3.4,SEAT-2.5,-3.4,S((1,1,1),1.0,.65))
    c.restore()
    # top bar end cap (a small steel bolt)
    c.drawCircle(ax,ay,3.6,P((.25,.27,.31),1)); c.drawCircle(ax,ay,1.7,P((1,.96,.9),.85))
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH SWING",W/2,262,FH,CREAM,.98); text(c,"NEVER STOPS?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFGHI"[i],X0+i*cw,478,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),106,Y0+r*rh+9,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS): draw_swing(c,k,r,t)
        text(c,"Comment its letter + number",W/2,1590,FC,CREAM,.95); text(c,"@whatiffun",W/2,1640,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(37)
    ck=[glass_click(note(i,262),170,.06,.25) for i in range(COLS)]
    SUB=10
    for r in range(ROWS):
        for k in range(COLS):
            prev=None
            for i in range(0,TOTAL*SUB):           # soft tick as a seat passes the bottom, scaled by its swing
                t=i/(FPS*SUB); s=math.sin(2*math.pi*SW*t/LOOP-phi(k,r))
                if prev is not None and (s>0)!=(prev>0):
                    a=amp(k,r,t,False)/AMP        # calm-weighted for every swing, G4 included
                    if a>.15 and rng.random()<.22: m.add(ck[k],t,.09*a,pos(k,r)[0])
                prev=s
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
