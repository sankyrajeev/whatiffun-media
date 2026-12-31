"""SPOT IT 193: 63 brass coil springs (7x9) on near-black, each holding a lacquered lab weight, all bouncing in one
ripple of arcs that rises up the board from below (8 bounces per 12 s seamless loop), mint -> pearl -> rose.
A calm arc rolls up the board once per loop: every spring slows, hangs still ~1 s, then picks up again.
E7 never stops: same bounce, same phase, same colour, it just keeps its full bounce while the calm passes (~7-9 s).
Kind: ONE NEVER STOPS (No. 43 fans 4.3M, No. 192 lanterns 39% skip). Frame 1 already shows the calm arc on the
board (top), so the rule reads at a glance. Ticks are calm-weighted for EVERY spring, E7 included: no sound clue."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 7, 9
X0, X1, PY0, PY1 = 190, 890, 520, 1430            # hook positions
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(4,6)          # E7
cw=(X1-X0)/(COLS-1); rh=(PY1-PY0)/(ROWS-1)
SRC=(540,1610)                                     # ripple source, below the board
BOUNCE=8; L0=42; A=21                              # bounces per loop, rest coil length, amplitude (px)
K=0.0095                                           # rad per px of distance from the source
def dist(c,r): return math.hypot(X0+c*cw-SRC[0], PY0+r*rh-SRC[1])
DMIN=min(dist(c,r) for c in range(COLS) for r in range(ROWS)); DMAX=max(dist(c,r) for c in range(COLS) for r in range(ROWS))
def u_of(c,r): return (dist(c,r)-DMIN)/(DMAX-DMIN)           # 0 bottom-centre .. 1 top corners
SPAN=1.2; ARR=7.8; B0=u_of(*ODD)-SPAN*ARR/LOOP                 # the calm reaches E7 at t = 7.8 s
STILL, RAMP = .055, .16
def env(c,r,t):
    d=(u_of(c,r)-(B0+SPAN*t/LOOP)+SPAN/2)%SPAN-SPAN/2
    return ss((abs(d)-STILL)/RAMP)
def amp(c,r,t,odd_aware=True): return 1.0 if (odd_aware and (c,r)==ODD) else env(c,r,t)
def ext(c,r,t,odd_aware=True): return L0+A*amp(c,r,t,odd_aware)*math.sin(2*math.pi*BOUNCE*t/LOOP-K*dist(c,r))
STOPS=[(.20,.78,.58),(.96,.84,.58),(.95,.36,.56)]  # emerald, champagne, rose: a sweep from left to right with a little tilt
def col(c,r):
    u=(c/(COLS-1)*.8+(ROWS-1-r)/(ROWS-1)*.2)*(len(STOPS)-1)
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
BRASS=(.93,.73,.42)
WW, WH = 40, 24                                    # weight width/height
S=96
def weight_fn(C):
    def fn(c):
        cx=48; top=14                              # weight top face centre at (48, top)
        dark=tuple(x*.30 for x in C); light=tuple(min(1,x*.4+.65) for x in C)
        g=skia.GradientShader.MakeLinear([(cx-WW/2,0),(cx+WW/2,0)],[skia.Color4f(*dark,1).toColor(),skia.Color4f(*C,1).toColor(),skia.Color4f(*light,1).toColor(),skia.Color4f(*C,1).toColor(),skia.Color4f(*dark,1).toColor()],[0,.25,.42,.62,1])
        body=skia.Path(); body.moveTo(cx-WW/2,top); body.lineTo(cx-WW/2,top+WH)
        body.arcTo(skia.Rect(cx-WW/2,top+WH-5,cx+WW/2,top+WH+5),180,-180,False); body.lineTo(cx+WW/2,top); body.close()
        c.drawPath(body,skia.Paint(AntiAlias=True,Shader=g))
        for y in (top+WH*.55,):          # two fine brass bands
            c.drawArc(skia.Rect(cx-WW/2,y-5,cx+WW/2,y+5),0,180,False,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.3,Color4f=skia.Color4f(*BRASS,.75)))
        tg=skia.GradientShader.MakeLinear([(cx-WW/2,top-7),(cx+WW/2,top+7)],[skia.Color4f(*light,1).toColor(),skia.Color4f(*C,1).toColor()])
        c.drawOval(skia.Rect(cx-WW/2,top-5,cx+WW/2,top+5),skia.Paint(AntiAlias=True,Shader=tg))   # top face
        c.drawOval(skia.Rect(cx-WW/2,top-5,cx+WW/2,top+5),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.2,Color4f=skia.Color4f(1,.9,.7,.6)))
        c.drawRect(skia.Rect(cx-WW*.36,top+4,cx-WW*.26,top+WH+2),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,1,1,.30),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,1.5)))  # softbox streak
        c.drawOval(skia.Rect(cx-6,top-3,cx+6,top+3),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(.55,.38,.18,1)))   # brass hook boss
    return fn
SPR={(c,r):sprite(weight_fn(col(c,r)),S) for c in range(COLS) for r in range(ROWS)}
HALO={(c,r):glow(col(c,r),30,.30) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
ROD=skia.Paint(AntiAlias=True,StrokeWidth=2.0,Color4f=skia.Color4f(*BRASS,.22))
NCOIL=6; CR=9
PB=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.3,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*(x*.55 for x in BRASS),.9))
PF=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.9,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*BRASS,1))
PH=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=.8,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(1,.95,.8,.8))
def draw_spring(c,px,py,L):
    top=py+5; bot=py+L-4; n=NCOIL*24
    back=skia.Path(); front=skia.Path(); hl=skia.Path()
    prev=None
    for i in range(n+1):
        ph=2*math.pi*NCOIL*i/n; x=px+CR*math.sin(ph); y=top+(bot-top)*i/n+2.6*math.cos(ph)
        isfront=math.cos(ph)>0
        if prev:
            p=front if isfront else back
            p.moveTo(*prev); p.lineTo(x,y)
            if isfront and math.sin(ph)<-.2: hl.moveTo(prev[0],prev[1]-.6); hl.lineTo(x,y-.6)
        prev=(x,y)
    c.drawLine(px,py,px,top,PF); c.drawLine(px,bot,px,py+L+2,PF)
    c.drawPath(back,PB); c.drawPath(front,PF); c.drawPath(hl,PH)
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH SPRING",W/2,262,FH,CREAM,.98); text(c,"NEVER STOPS?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFG"[i],X0+i*cw,462,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),112,PY0+r*rh+54,FL,AMBER,.85)
        for r in range(ROWS):
            py=PY0+r*rh; c.drawLine(X0-52,py,X1+52,py,ROD)
            for k in range(COLS):
                px=X0+k*cw; C=col(k,r); L=ext(k,r,t)
                for j in range(6,0,-1):                                    # soft light trail of the weight's glow
                    y=py+ext(k,r,t-j*.03)+WH/2+6; a=.06*(1-j/7)
                    c.drawCircle(px,y,20*(1-.05*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*C,a)))
                blit(c,HALO[(k,r)],px,py+L+WH/2+8)
                c.drawCircle(px,py,3.0,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,.86,.6,1)))   # hook
                draw_spring(c,px,py,L)
                blit(c,SPR[(k,r)],px,py+L+7+(S/2-14))
        text(c,"Comment its letter + number",W/2,1585,FC,CREAM,.95); text(c,"@whatiffun",W/2,1636,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(12)
    ck=[glass_click(note(i,220)*1.0,150,.08,.4) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            for h in range(BOUNCE):                   # a soft tick at the bottom of each bounce, calm-weighted for all
                tt=((h+.25)*2*math.pi+K*dist(k,r))/(2*math.pi*BOUNCE)*LOOP%LOOP
                g=env(k,r,tt)
                if g>.05 and rng.random()<.45: m.add(ck[ROWS-1-r],tt,.10*g,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
