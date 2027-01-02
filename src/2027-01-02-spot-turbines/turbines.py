"""SPOT IT 198: 130 wind turbines (10x13) on near-black: a thin steel tower, a small nacelle, two smoked-glass blades
and one glowing lacquered blade with a bright tip and a soft light trail. Every rotor turns in one diamond-shaped wave
(the blade angles ripple out in diamonds from a point beside H9), 6 turns per 12 s seamless loop; coloured blades glow
gold -> tangerine -> ruby across the board. A wind lull drifts across the board from left to right once per loop (its
front is gently wavy, like wind over a field): each rotor slows, hangs still ~0.8 s and spins up again, losing exactly
one turn, so the wave closes up behind it. H9 never stops: same phase, size and colour; it keeps turning while the lull
passes it (~8 s). Kind: ONE NEVER STOPS. Ticks are lull-weighted for EVERY turbine, H9 included (no sound clue)."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 10, 13
X0, X1, Y0, Y1 = 162, 966, 548, 1508
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(7,8)          # H9
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
SW=6; OM=2*math.pi*SW/LOOP
STILL, RAMP = .8, 1.2                              # plateau and each ramp; integral = 2.0 s = exactly 1 turn at 6/12 s
def pos(c,r): return X0+c*cw, Y0+r*rh
WX, WY = X0+6.55*cw, Y0+7.45*rh                    # centre of the diamond wave (beside H9, so neighbours already differ)
V=88.0                                             # lull speed px/s
def front(c,r):                                    # wavy lull front: x minus a gentle sine of y
    x,y=pos(c,r); return x-38*math.sin(2*math.pi*(y-Y0)/560)
T0=8.0-front(*ODD)/V                               # lull reaches the odd turbine at 8 s
def tarr(c,r): return (T0+front(c,r)/V)%LOOP
def g(d):
    d=abs(d)
    if d<STILL/2: return 1.0
    if d<STILL/2+RAMP: return .5*(1+math.cos(math.pi*(d-STILL/2)/RAMP))
    return 0.0
_D=np.linspace(-LOOP/2,LOOP/2,24001); _G=np.array([g(d) for d in _D]); _C=np.cumsum(_G); _C=_C/_C[-1]
def lost(d):                                       # fraction of the one lost turn, 0 -> 1 across the lull
    d=(d+LOOP/2)%LOOP-LOOP/2; return float(np.interp(d,_D,_C))
def phi(c,r):
    x,y=pos(c,r); return 2*math.pi*(abs(x-WX)/cw+abs(y-WY)/rh)*.075     # diamond wave
def ang(c,r,t,odd_aware=True):                     # angle of the coloured blade, clockwise from straight up
    a=OM*t-phi(c,r)
    if not (odd_aware and (c,r)==ODD): a-=2*math.pi*lost(t-tarr(c,r))
    return a
def speed(c,r,t,odd_aware=True):
    return 1.0 if (odd_aware and (c,r)==ODD) else 1-g((t-tarr(c,r)+LOOP/2)%LOOP-LOOP/2)
STOPS=[(1.0,.80,.32),(1.0,.52,.20),(.93,.20,.34)]  # gold, tangerine, ruby: top-left to bottom-right
def col(c,r):
    u=(c/(COLS-1)*.5+r/(ROWS-1)*.5)*(len(STOPS)-1)
    i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
BG=background(1000)
STEEL=(.72,.75,.80)
HUB=-14; RB=31; TOW=29                             # hub above the cell centre, blade length, tower foot below centre
HALO={(c,r):glow(col(c,r),15,.45) for c in range(COLS) for r in range(ROWS)}
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,27); FC=font(TF_SEMI,42)
def P(rgb,a=1,**k): return skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*rgb,a),**k)
def S(rgb,w,a=1): return skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*rgb,a))
def tip(hx,hy,a,rr=RB): return hx+rr*math.sin(a), hy-rr*math.cos(a)
def blade_path(hx,hy,a):
    ux,uy=math.sin(a),-math.cos(a); nx,ny=-uy,ux
    p=skia.Path(); p.moveTo(hx+nx*2.6,hy+ny*2.6)
    p.quadTo(hx+ux*RB*.35+nx*3.8,hy+uy*RB*.35+ny*3.8,hx+ux*RB,hy+uy*RB)
    p.quadTo(hx+ux*RB*.45-nx*1.2,hy+uy*RB*.45-ny*1.2,hx-nx*1.6,hy-ny*1.6); p.close(); return p
def draw_turbine(c,k,r,t):
    x,y=pos(k,r); hx,hy=x,y+HUB; C3=col(k,r)
    tw=skia.Path(); tw.moveTo(hx-1.4,hy+3); tw.lineTo(hx+1.4,hy+3); tw.lineTo(x+2.6,y+TOW); tw.lineTo(x-2.6,y+TOW); tw.close()
    c.drawPath(tw,P(STEEL,.42))
    c.drawLine(x-9,y+TOW+.5,x+9,y+TOW+.5,S(STEEL,1.1,.2))
    a=ang(k,r,t)
    for j in range(1,8):                            # light trail of the coloured tip
        tx,ty=tip(hx,hy,ang(k,r,t-j*1.2/FPS),RB-2); c.drawCircle(tx,ty,3.6,P(C3,.11*(1-j/8)))
    for s in (1,2): c.drawPath(blade_path(hx,hy,a+s*2*math.pi/3),P((.86,.88,.92),.50))
    c.drawPath(blade_path(hx,hy,a),P(C3,1))
    tx,ty=tip(hx,hy,a,RB-3); blit(c,HALO[k,r],tx,ty); c.drawCircle(tx,ty,2.2,P((1,.97,.9),.95))
    c.drawCircle(hx,hy,4.4,P((.22,.24,.28),1)); c.drawCircle(hx,hy,4.4,S(STEEL,1.0,.7)); c.drawCircle(hx-1,hy-1,1.5,P((1,.96,.9),.8))
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH TURBINE",W/2,262,FH,CREAM,.98); text(c,"NEVER STOPS?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFGHIJ"[i],X0+i*cw,478,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),104,Y0+r*rh+9,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS): draw_turbine(c,k,r,t)
        text(c,"Comment its letter + number",W/2,1598,FC,CREAM,.95); text(c,"@whatiffun",W/2,1646,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(41)
    ck=[glass_click(note(i,247),160,.06,.25) for i in range(COLS)]
    SUB=6
    for r in range(ROWS):
        for k in range(COLS):
            prev=None
            for i in range(0,TOTAL*SUB):           # soft tick as the coloured blade passes the top, scaled by rotor speed
                t=i/(FPS*SUB); s=math.sin(ang(k,r,t,False)/2)
                if prev is not None and (s>0)!=(prev>0):
                    a=speed(k,r,t,False)           # lull-weighted for every turbine, H9 included
                    if a>.15 and rng.random()<.2: m.add(ck[k],t,.085*a,pos(k,r)[0])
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
