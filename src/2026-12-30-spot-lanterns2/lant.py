"""SPOT IT 192: 63 glowing paper lanterns (7x9) swinging in one diagonal wave on near-black, violet -> periwinkle -> cyan.
A calm band rolls diagonally across the board once per 12 s loop: every lantern slows, hangs still for ~1.4 s, then
picks up again. F3 never stops: same swing, same phase, same colour, it just keeps its full swing while the band
passes over it (around 6.5-9.5 s). Family of No. 43 fans (one never stops, 4.3M) and No. 33 lanterns (73k).
Sound: soft wooden ticks at the swing ends, weighted by the band for EVERY lantern (F3 included): no sound clue."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 7, 9
X0, X1, PY0, PY1 = 190, 890, 536, 1406            # pivot positions
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(5,2)          # F3
cw=(X1-X0)/(COLS-1); rh=(PY1-PY0)/(ROWS-1)
AMP=math.radians(26); SW=6                         # 6 swings per loop (2 s period)
CORD=22; BH=58; BW=74                              # cord length, body height/width
def u_of(c,r): return (c/(COLS-1)+r/(ROWS-1))/2    # 0 top-left .. 1 bottom-right
def phase0(c,r): return 2.3*u_of(c,r)*2*math.pi/2.3*1.15   # ~1.15 waves across the board
SPAN=1.7; B0=u_of(*ODD)-SPAN*8.0/LOOP              # band reaches F3 at t = 8.0 s
STILL, RAMP = .06, .17
def env(c,r,t):
    d=(u_of(c,r)-(B0+SPAN*t/LOOP)+SPAN/2)%SPAN-SPAN/2
    return ss((abs(d)-STILL)/RAMP)
def amp(c,r,t,odd_aware=True): return 1.0 if (odd_aware and (c,r)==ODD) else env(c,r,t)
def theta(c,r,t,odd_aware=True): return AMP*amp(c,r,t,odd_aware)*math.sin(2*math.pi*SW*t/LOOP-phase0(c,r))
STOPS=[(.66,.42,1.0),(.48,.58,1.0),(.36,.86,.98)]  # violet, periwinkle, cyan along the other diagonal
def col(c,r):
    u=(c/(COLS-1)*.5+(ROWS-1-r)/(ROWS-1)*.5)*(len(STOPS)-1); u=(len(STOPS)-1)-u
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
BRASS=(.93,.73,.42)
S=120  # sprite size, hook at (60, 8)
def lantern_fn(C):
    def fn(c):
        cx=60; top=8+CORD; cy=top+BH/2
        c.drawLine(cx,8,cx,top+2,skia.Paint(AntiAlias=True,StrokeWidth=1.4,Color4f=skia.Color4f(*BRASS,.85)))   # cord
        body=skia.Rect(cx-BW/2,top,cx+BW/2,top+BH)
        light=tuple(min(1,x*.35+.72) for x in C); dark=tuple(x*.28 for x in C)
        sh=skia.GradientShader.MakeRadial((cx,cy+3),BW*.62,[skia.Color4f(1,.97,.9,1).toColor(),skia.Color4f(*light,1).toColor(),skia.Color4f(*C,1).toColor(),skia.Color4f(*dark,1).toColor()],[0,.22,.62,1])
        c.drawOval(body,skia.Paint(AntiAlias=True,Shader=sh))
        c.save(); pth=skia.Path(); pth.addOval(body); c.clipPath(pth,doAntiAlias=True)
        rib=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.1,Color4f=skia.Color4f(*dark,.55))
        for k in (-3,-2,-1,1,2,3):                     # curved paper ribs
            w=abs(k)/3.6*BW/2
            c.drawOval(skia.Rect(cx-w,top,cx+w,top+BH),rib)
        c.drawLine(cx,top,cx,top+BH,rib)
        for j in range(1,5):                           # horizontal bamboo hoops
            y=top+BH*j/5; c.drawLine(cx-BW/2,y,cx+BW/2,y,skia.Paint(AntiAlias=True,StrokeWidth=.7,Color4f=skia.Color4f(*dark,.28)))
        c.drawOval(skia.Rect(cx-BW*.36,top+5,cx-BW*.08,top+BH*.42),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,1,1,.13),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,3)))
        c.restore()
        g=skia.GradientShader.MakeLinear([(0,0),(0,8)],[skia.Color4f(1,.88,.6,1).toColor(),skia.Color4f(.5,.33,.15,1).toColor()])
        c.drawRoundRect(skia.Rect(cx-15,top-3,cx+15,top+4),2,2,skia.Paint(AntiAlias=True,Shader=g))           # brass caps
        c.drawRoundRect(skia.Rect(cx-13,top+BH-4,cx+13,top+BH+3),2,2,skia.Paint(AntiAlias=True,Shader=g))
        c.drawLine(cx,top+BH+3,cx,top+BH+16,skia.Paint(AntiAlias=True,StrokeWidth=2.2,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*C,.9)))  # tassel
        c.drawCircle(cx,8,2.6,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,.88,.62,1)))
    return fn
SPR={(c,r):sprite(lantern_fn(col(c,r)),S) for c in range(COLS) for r in range(ROWS)}
HALO={(c,r):glow(col(c,r),36,.32) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
HOOKBAR=skia.Paint(AntiAlias=True,StrokeWidth=1.2,Color4f=skia.Color4f(*BRASS,.16))
def centre(px,py,th,s=1.0):
    R=(CORD+BH/2)*s; return px+R*math.sin(th), py+R*math.cos(th)
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"ONE LANTERN",W/2,262,FH,CREAM,.98); text(c,"NEVER STOPS",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFG"[i],X0+i*cw,472,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),110,PY0+r*rh+64,FL,AMBER,.85)
        for r in range(ROWS):
            py=PY0+r*rh; c.drawLine(X0-50,py,X1+50,py,HOOKBAR)                     # faint hanging wire per row
            for k in range(COLS):
                px=X0+k*cw; C=col(k,r); th=theta(k,r,t)
                for j in range(7,0,-1):                                              # soft light trail of the glow
                    x,y=centre(px,py,theta(k,r,t-j*.03)); a=.07*(1-j/8)
                    c.drawCircle(x,y,22*(1-.05*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*C,a)))
                x,y=centre(px,py,th); blit(c,HALO[(k,r)],x,y)
                c.save(); c.translate(px,py); c.rotate(-math.degrees(th)); blit(c,SPR[(k,r)],0,S/2-8); c.restore()
        text(c,"Comment its letter + number",W/2,1585,FC,CREAM,.95); text(c,"@whatiffun",W/2,1636,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(11)
    ck=[glass_click(note(i,196)*1.0,170,.07,.45) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            for h in range(2*SW):                     # a soft tick at each end of the swing, band-weighted for all
                tt=((h+.5)*math.pi+phase0(k,r))/(2*math.pi*SW)*LOOP%LOOP
                g=env(k,r,tt)
                if g>.05 and rng.random()<.30: m.add(ck[ROWS-1-r],tt,.10*g,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
