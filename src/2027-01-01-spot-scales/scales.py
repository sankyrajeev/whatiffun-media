"""SPOT IT 196: 63 slim steel balance scales (7x9) on near-black, each with two glowing glass pans on fine threads.
Every beam rocks in one chevron wave (a V pointing down the board, its fold between columns B and C), 6 rocks per
12 s seamless loop; pans glow chartreuse -> gold -> copper across the board. A calm band drifts down the board once
per loop: each scale rocks smaller, hangs level ~0.8 s, then picks up again. B6 never settles: same phase, size,
colour and threads; it just keeps rocking while the calm passes over its row (~8 s).
Kind: ONE NEVER STOPS (the only kind RESET rule 5 still allows). Ticks are calm-weighted for EVERY scale, B6 included."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 7, 9
X0, X1, Y0, Y1 = 178, 902, 560, 1450
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(1,5)          # B6
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
ROCKS=6; AMP=math.radians(19)
STILL, RAMP = .8, .85
ARR=8.0                                            # calm reaches the odd row at 8 s
ROWDT=LOOP/ROWS*0.92                               # band moves down ~1.2 s per row
def pos(c,r): return X0+c*cw, Y0+r*rh
def tarr(c,r): return (ARR+(r-ODD[1])*ROWDT + .10*(c-3))%LOOP   # slight slant so the band is not a ruler line
def g(d):
    d=abs((d+LOOP/2)%LOOP-LOOP/2)
    if d<STILL/2: return 1.0
    if d<STILL/2+RAMP: return .5*(1+math.cos(math.pi*(d-STILL/2)/RAMP))
    return 0.0
def phi(c,r): return 2*math.pi*(.13*abs(c-1.5)+.085*r)    # chevron: fold between B and C
def amp(c,r,t,odd_aware=True):
    return AMP if (odd_aware and (c,r)==ODD) else AMP*(1-g(t-tarr(c,r)))
def tilt(c,r,t,odd_aware=True):
    return amp(c,r,t,odd_aware)*math.sin(2*math.pi*ROCKS*t/LOOP - phi(c,r))
STOPS=[(.74,.96,.36),(1.0,.80,.32),(.96,.50,.30)]  # chartreuse, gold, copper: top-left to bottom-right
def col(c,r):
    u=(c/(COLS-1)*.4+r/(ROWS-1)*.6)*(len(STOPS)-1)
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
STEEL=(.80,.84,.90)
BL=38; HANG=33; PW=13                              # half beam, thread length, pan half width
PIV=-24                                            # pivot height above cell centre
HALO={(c,r):glow(col(c,r),24,.27) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
def P(rgb,a=1,**k): return skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*rgb,a),**k)
def S(rgb,w,a=1): return skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*rgb,a))
PAN=skia.Path(); PAN.moveTo(-PW,0); PAN.cubicTo(-PW+2,9, PW-2,9, PW,0); PAN.close()
def pan(c,x,y,C,trail):
    col3=col(*C)
    for j,(tx,ty) in enumerate(trail):             # soft light trail of the pan
        c.drawCircle(tx,ty+4,6.5,P(col3,.07*(1-j/len(trail))))
    blit(c,HALO[C],x,y+3)
    c.drawLine(x,y-HANG,x-PW+1,y,S(STEEL,.9,.55)); c.drawLine(x,y-HANG,x+PW-1,y,S(STEEL,.9,.55))
    c.save(); c.translate(x,y)
    sh=skia.GradientShader.MakeLinear([(0,-1),(0,8)],[skia.Color4f(*(min(1,v*.4+.62) for v in col3),1).toColor(),skia.Color4f(*col3,1).toColor(),skia.Color4f(*(v*.35 for v in col3),1).toColor()],[0,.4,1])
    c.drawPath(PAN,skia.Paint(AntiAlias=True,Shader=sh))
    c.drawLine(-PW,0,PW,0,S((1,1,1),1.3,.7))
    c.restore()
def draw_scale(c,k,r,t):
    x,y=pos(k,r); a=tilt(k,r,t); px,py=x,y+PIV
    dk=(.22,.24,.28)
    # base + post
    bs=skia.GradientShader.MakeLinear([(x-18,0),(x+18,0)],[skia.Color4f(*dk,1).toColor(),skia.Color4f(*STEEL,1).toColor(),skia.Color4f(*dk,1).toColor()],[0,.45,1])
    rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x-17,y+42,x+17,y+48),3,3); c.drawRRect(rr,skia.Paint(AntiAlias=True,Shader=bs))
    c.drawLine(x,py,x,y+43,S(STEEL,3.0,.85)); c.drawLine(x-.8,py,x-.8,y+43,S((1,1,1),.8,.5))
    # pointer needle (hangs from the pivot, turns with the beam)
    c.drawLine(px,py,px-14*math.sin(a),py+14*math.cos(a),S((1,.95,.85),1.4,.8))
    # beam
    ex,ey=BL*math.cos(a),BL*math.sin(a)
    c.drawLine(px-ex,py-ey,px+ex,py+ey,S(STEEL,3.2,.95)); c.drawLine(px-ex,py-ey-1,px+ex,py+ey-1,S((1,1,1),.9,.6))
    for s in (-1,1): c.drawCircle(px+s*ex,py+s*ey,2.6,P(STEEL,1))
    fs=skia.GradientShader.MakeRadial((px-1.5,py-9),7,[skia.Color4f(1,1,1,1).toColor(),skia.Color4f(*STEEL,1).toColor(),skia.Color4f(*dk,1).toColor()],[0,.5,1])
    c.drawCircle(px,py-7,4.2,skia.Paint(AntiAlias=True,Shader=fs))   # finial
    c.drawCircle(px,py,3.4,P(dk,1)); c.drawCircle(px,py,1.6,P((1,.95,.85),.9))
    for s in (-1,1):
        tr=[]
        for j in range(1,6):
            aj=tilt(k,r,t-j*1.5/FPS); tr.append((px+s*BL*math.cos(aj),py+s*BL*math.sin(aj)+HANG))
        pan(c,px+s*ex,py+s*ey+HANG,(k,r),tr)
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH SCALE",W/2,262,FH,CREAM,.98); text(c,"NEVER SETTLES?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFG"[i],X0+i*cw,472,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),112,Y0+r*rh+10,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS): draw_scale(c,k,r,t)
        text(c,"Comment its letter + number",W/2,1585,FC,CREAM,.95); text(c,"@whatiffun",W/2,1636,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(31)
    ck=[glass_click(note(i,330),190,.06,.25) for i in range(COLS)]
    SUB=10
    for r in range(ROWS):
        for k in range(COLS):
            prev=None
            for i in range(0,TOTAL*SUB):           # soft tick each time a beam passes level, scaled by its swing
                t=i/(FPS*SUB); s=math.sin(2*math.pi*ROCKS*t/LOOP-phi(k,r))
                if prev is not None and (s>0)!=(prev>0):
                    a=amp(k,r,t,False)/AMP        # calm-weighted for every scale, B6 included
                    if a>.15 and rng.random()<.35: m.add(ck[k],t,.10*a,pos(k,r)[0])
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
