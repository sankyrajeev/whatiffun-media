"""SPOT IT 191: 64 lacquered metronomes in one two-armed spiral wave (gold -> rose -> crimson weights, near-black).
63 beat 12 times per 12 s loop, B5 beats 11: it starts and ends in step and is fully opposite in the middle.
Family of No. 20 metronomes (1.51M) and No. 189 pendulums (56k in 21 h). Ticks follow the 12-beat schedule for
every cell (B5 included), so the sound gives nothing away."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 8, 8
X0, X1, PY0, PY1 = 172, 928, 600, 1468            # pivot positions
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(1,4)          # B5
AMP=math.radians(29); cw=(X1-X0)/(COLS-1); rh=(PY1-PY0)/(ROWS-1); NEED=92; WPOS=.60
CX, CY = 1.35, 4.25                                # spiral centre, just beside B5
def polar(c,r): x,y=c-CX,r-CY; return math.hypot(x,y), math.atan2(y,x)
def phase0(c,r): d,a=polar(c,r); return 2*a+.6*d
def beats(c,r): return 11 if (c,r)==ODD else 12
def theta(c,r,t): return AMP*math.sin(2*math.pi*beats(c,r)*t/LOOP-phase0(c,r))
STOPS=[(1.0,.80,.36),(1.0,.42,.50),(.80,.14,.42)]  # gold, rose, crimson-magenta: one diagonal sweep
def col(c,r):
    u=((COLS-1-c)/(COLS-1)*.5+r/(ROWS-1)*.5)*(len(STOPS)-1); i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
BRASS=(.93,.73,.42)
def body_fn(c,rim=BRASS):
    # sprite 120x120, pivot at (60,74)
    p=skia.Path(); p.moveTo(28,92); p.lineTo(46,18); p.quadTo(60,10,74,18); p.lineTo(92,92); p.close()
    sh=skia.GradientShader.MakeLinear([(28,0),(92,0)],[skia.Color4f(.16,.10,.08,1).toColor(),skia.Color4f(.07,.05,.04,1).toColor(),skia.Color4f(.03,.02,.02,1).toColor()],[0,.45,1])
    c.drawPath(p,skia.Paint(AntiAlias=True,Shader=sh))
    hl=skia.Path(); hl.moveTo(35,88); hl.lineTo(49,22); hl.lineTo(52,22); hl.lineTo(40,88); hl.close()   # softbox reflection
    c.drawPath(hl,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,.92,.8,.10)))
    c.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=1.8,Color4f=skia.Color4f(*rim,.9)))
    for j in range(9):                                # fine brass scale on the face
        y=30+j*6.3; w=2.2 if j%2 else 4
        c.drawLine(60-w,y,60+w,y,skia.Paint(AntiAlias=True,StrokeWidth=.9,Color4f=skia.Color4f(*BRASS,.55)))
    c.drawRoundRect(skia.Rect(24,91,96,98),2.5,2.5,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,91),(0,98)],[skia.Color4f(1,.86,.6,1).toColor(),skia.Color4f(.55,.38,.18,1).toColor()])))
BODY={(c,r):sprite(lambda cv,cc=col(c,r):body_fn(cv,tuple(.55*a+.45*b for a,b in zip(cc,BRASS))),120) for c in range(COLS) for r in range(ROWS)}
def weight_fn(colr):
    def fn(c):
        light=tuple(min(1,x*.4+.6) for x in colr); dark=tuple(x*.4 for x in colr)
        p=skia.Path(); p.moveTo(12,9); p.lineTo(28,9); p.lineTo(25,25); p.lineTo(15,25); p.close()
        c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(12,0),(28,0)],[skia.Color4f(*light,1).toColor(),skia.Color4f(*colr,1).toColor(),skia.Color4f(*dark,1).toColor()],[0,.45,1])))
        c.drawLine(15,11,17,23,skia.Paint(AntiAlias=True,StrokeWidth=1.6,Color4f=skia.Color4f(1,1,1,.75)))
    return sprite(fn,40)
WT={(c,r):weight_fn(col(c,r)) for c in range(COLS) for r in range(ROWS)}
GLOW={(c,r):glow(col(c,r),17,.42) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(82); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
SHADOW=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(0,0,0,.55),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,6))
NEEDLE=skia.Paint(AntiAlias=True,StrokeWidth=2.6,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*BRASS,.97))
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"ONE METRONOME",W/2,262,FH,CREAM,.98); text(c,"IS OUT OF TIME",W/2,350,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFGH"[i],X0+i*cw,462,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),104,PY0+r*rh-28,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS):
                px,py=X0+k*cw,PY0+r*rh; C=col(k,r)
                c.drawOval(skia.Rect(px-40,py+20,px+40,py+30),SHADOW)          # contact shadow
                blit(c,BODY[(k,r)],px,py-14)
                P=lambda u,s=1.0:(px+NEED*s*math.sin(u),py-NEED*s*math.cos(u))
                th=theta(k,r,t)
                for j in range(8,0,-1):                                       # soft light trail of the weight
                    x,y=P(theta(k,r,t-j*.024),WPOS); a=.15*(1-j/9)
                    c.drawCircle(x,y,7.5*(1-.05*j),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*C,a)))
                tx,ty=P(th); c.drawLine(px,py,tx,ty,NEEDLE)
                c.drawCircle(px,py,3.2,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,.88,.62,1)))
                wx,wy=P(th,WPOS); blit(c,GLOW[(k,r)],wx,wy)
                c.save(); c.translate(wx,wy); c.rotate(math.degrees(th)); blit(c,WT[(k,r)],0,0,1.45); c.restore()
        text(c,"Comment its letter + number",W/2,1580,FC,CREAM,.95); text(c,"@whatiffun",W/2,1632,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(7); PENT=[0,2,4,7,9]
    ck=[glass_click(1500*2**((PENT[i%5]+12*(i//5))/12)/2,140,.06,.35) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            for h in range(24):                       # a tick at each end of the swing, 12-beat schedule for all
                tt=((h+.5)*math.pi+phase0(k,r))/(2*math.pi*12)*LOOP%LOOP
                if rng.random()<.26: m.add(ck[ROWS-1-r],tt,.10,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
