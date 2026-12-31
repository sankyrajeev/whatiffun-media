"""SPOT IT 194: 63 lacquered spinning tops (7x9) on near-black, fuchsia -> coral -> tangerine.
Every top wobbles (precesses) in one rotating swirl round a point low on the board: the lean direction turns
as you go round it, so the whole board looks like a slow whirlpool, 6 wobbles per 12 s seamless loop.
Every top spins 18 turns per loop clockwise (seen from above); C8 spins 18 turns the OTHER way.
Same size, colour, lean, wobble and sound as its neighbours; it starts in step. Family of No. 21 tops (897k).
Kind: TURNS THE OTHER WAY. Ticks are the same pattern for every top: no sound clue."""
import sys, math, os
import numpy as np, skia
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../2026-11-05-asmr-samples")
from kit import *
COLS, ROWS = 7, 9
X0, X1, Y0, Y1 = 172, 908, 586, 1472            # tip positions
LOOP=12.0; TOTAL=int(LOOP*FPS); ODD=(2,7)        # C8
cw=(X1-X0)/(COLS-1); rh=(Y1-Y0)/(ROWS-1)
EL=math.radians(27); SE, CE = math.sin(EL), math.cos(EL)
RD, HB, HS = 44, 54, 20                          # disc radius, cone height, stem height
TAU=math.radians(9); PREC=6; SPIN=18; NW=8      # lean, wobbles per loop, turns per loop, wedges
CX, CY = 2.9, 6.1                                # swirl centre (cells)
def theta(c,r): return math.atan2(r-CY, c-CX)+.55*math.hypot(r-CY, c-CX)   # a whirlpool: angle round the centre + a slow spiral outwards
def lean_dir(c,r,t): return 2*math.pi*PREC*t/LOOP - theta(c,r)
def spin(c,r,t):
    s=-1 if (c,r)==ODD else 1
    return -s*2*math.pi*SPIN*t/LOOP + 4*theta(c,r) + 1.7*r     # phase follows the swirl
def axis(c,r,t):
    p=lean_dir(c,r,t); a=np.array([math.sin(TAU)*math.cos(p), .45*math.sin(TAU)*math.sin(p), math.cos(TAU)]); return a/np.linalg.norm(a)   # wobble mostly side to side, as seen from the front
def proj(px,py,P): return px+P[0], py-(P[2]*CE+P[1]*SE)
def frame_uv(a):
    u=np.cross(a,[0,1,0]); u/=np.linalg.norm(u); v=np.cross(a,u); return u,v   # u ~ -x, v ~ +y(away)
STOPS=[(.93,.26,.62),(1.0,.42,.40),(1.0,.60,.22)]     # fuchsia, coral, tangerine: a diagonal sweep
def col(c,r):
    u=(c/(COLS-1)*.5+r/(ROWS-1)*.5)*(len(STOPS)-1); i=min(int(u),len(STOPS)-2); f=u-i
    return tuple(STOPS[i][k]*(1-f)+STOPS[i+1][k]*f for k in range(3))
IVORY=(.97,.93,.86); BRASS=(.93,.73,.42)
BG=background(1010)
HALO={(c,r):glow(col(c,r),34,.20) for c in range(COLS) for r in range(ROWS)}
KNOB=glass_ball((.95,.78,.48),6.5)
def bold(s):
    tf=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"); return font(tf,s)
FH=bold(84); FL=font(TF_SEMI,28); FC=font(TF_SEMI,42)
SH=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(0,0,0,.6),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,6))
def C4(rgb,a=1): return skia.Color4f(*rgb,a).toColor()
def draw_top(c,k,r,t):
    px,py=X0+k*cw,Y0+r*rh; C=col(k,r); a=axis(k,r,t); u,v=frame_uv(a); cen=a*HB
    dark=tuple(x*.28 for x in C); light=tuple(min(1,x*.45+.6) for x in C)
    # floor shadow + glow, offset away from the lean
    c.drawOval(skia.Rect(px-34-a[0]*60,py-7,px+30-a[0]*60,py+9),SH); blit(c,HALO[(k,r)],px,py-20)
    N=72; ang=[2*math.pi*i/N for i in range(N)]
    rim=[proj(px,py,cen+RD*(math.cos(q)*u+math.sin(q)*v)) for q in ang]
    tip=(px,py); TH=10
    low=[proj(px,py,cen-a*TH+RD*.98*(math.cos(q)*u+math.sin(q)*v)) for q in ang]
    def hullpath(points):
        pts=sorted(set(points)); hull=[]
        for seq_ in (pts,pts[::-1]):             # monotone-chain convex hull
            part=[]
            for p_ in seq_:
                while len(part)>=2 and ((part[-1][0]-part[-2][0])*(p_[1]-part[-2][1])-(part[-1][1]-part[-2][1])*(p_[0]-part[-2][0]))<=0: part.pop()
                part.append(p_)
            hull+=part[:-1]
        P=skia.Path(); P.moveTo(*hull[0])
        for p_ in hull[1:]: P.lineTo(*p_)
        P.close(); return P
    lo=min(range(N),key=lambda i:rim[i][0]); hi=max(range(N),key=lambda i:rim[i][0])
    xl,xr=rim[lo][0],rim[hi][0]
    g=skia.GradientShader.MakeLinear([(xl,0),(xr,0)],[C4(dark),C4(tuple(x*.75 for x in C)),C4(light),C4(tuple(x*.75 for x in C)),C4(dark)],[0,.28,.42,.62,1])
    c.drawPath(hullpath([tip]+low),skia.Paint(AntiAlias=True,Shader=g))          # turned wooden cone
    gb=skia.GradientShader.MakeLinear([(xl,0),(xr,0)],[C4(tuple(x*.45 for x in C)),C4(C),C4(light),C4(C),C4(tuple(x*.45 for x in C))],[0,.3,.45,.66,1])
    c.drawPath(hullpath(low+rim),skia.Paint(AntiAlias=True,Shader=gb))          # the disc's thick edge
    c.drawLine(tip[0],tip[1],tip[0],tip[1]-6,skia.Paint(AntiAlias=True,StrokeWidth=3,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*BRASS,1)))
    # top face: wedges turning with the spin
    s0=spin(k,r,t)
    for w in range(NW):
        q0=s0+2*math.pi*w/NW; q1=q0+2*math.pi/NW
        p=skia.Path(); p.moveTo(*proj(px,py,cen))
        for m in range(13):
            q=q0+(q1-q0)*m/12; p.lineTo(*proj(px,py,cen+RD*.97*(math.cos(q)*u+math.sin(q)*v)))
        p.close(); c.drawPath(p,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*(C if w%2==0 else IVORY),1)))
    # lacquer: soft shading + softbox highlight (fixed in the room, not spinning); brighter when leaning to the light
    rimp=skia.Path(); rimp.moveTo(*rim[0])
    for q in rim[1:]: rimp.lineTo(*q)
    rimp.close()
    cx_,cy_=proj(px,py,cen)
    sh=skia.GradientShader.MakeRadial((cx_-RD*.35,cy_-RD*.32*SE*2),RD*1.25,[skia.Color4f(1,1,1,.0).toColor(),skia.Color4f(0,0,0,.0).toColor(),skia.Color4f(0,0,0,.38).toColor()],[0,.6,1])
    c.drawPath(rimp,skia.Paint(AntiAlias=True,Shader=sh))
    lit=.20+.22*max(0,-a[0]/math.sin(TAU)*.7+a[1]/math.sin(TAU)*.3)
    c.drawOval(skia.Rect(cx_-RD*.62,cy_-RD*SE*.78,cx_-RD*.05,cy_-RD*SE*.42),skia.Paint(AntiAlias=True,Color4f=skia.Color4f(1,1,1,lit),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,4)))
    c.drawPath(rimp,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=2.2,Color4f=skia.Color4f(*BRASS,.95)))
    # brass stem + knob
    sx,sy=proj(px,py,cen+a*HS)
    c.drawLine(cx_,cy_,sx,sy,skia.Paint(AntiAlias=True,StrokeWidth=7,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*(x*.6 for x in BRASS),1)))
    c.drawLine(cx_-1.5,cy_,sx-1.5,sy,skia.Paint(AntiAlias=True,StrokeWidth=2.2,StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(1,.92,.75,.9)))
    c.drawCircle(cx_,cy_,6,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*(x*.7 for x in BRASS),1)))
    blit(c,KNOB,sx,sy)
def frame(f):
    t=f/FPS; out=skia.Surface.MakeRaster(INFO)
    with out as c:
        c.drawImage(BG,0,0)
        text(c,"WHICH TOP SPINS",W/2,262,FH,CREAM,.98); text(c,"THE OTHER WAY?",W/2,352,FH,AMBER,1)
        for i in range(COLS): text(c,"ABCDEFG"[i],X0+i*cw,462,FL,AMBER,.85)
        for r in range(ROWS): text(c,str(r+1),96,Y0+r*rh-26,FL,AMBER,.85)
        for r in range(ROWS):
            for k in range(COLS): draw_top(c,k,r,t)
        text(c,"Comment its letter + number",W/2,1585,FC,CREAM,.95); text(c,"@whatiffun",W/2,1636,F_MARK,CREAM,.5)
    return out
def audio(path):
    m=Mix(LOOP); rng=np.random.default_rng(21); PENT=[0,2,4,7,9]
    ck=[glass_click(700*2**((PENT[i%5]+12*(i//5))/12),110,.09,.25) for i in range(ROWS)]
    for r in range(ROWS):
        for k in range(COLS):
            for h in range(PREC):          # a soft tick each time the top leans towards you (same for the odd one)
                tt=((h-.25)*2*math.pi+theta(k,r))/(2*math.pi*PREC)*LOOP%LOOP
                if rng.random()<.55: m.add(ck[ROWS-1-r],tt,.10,X0+k*cw)
    return m.save(path,fade_in=.0,fade_out=.01)
if __name__=="__main__":
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    if sys.argv[1]=="preview":
        for f in map(int,sys.argv[3].split(",")): frame(f).makeImageSnapshot().save(f"{O}/S_{f:04d}.png",skia.kPNG)
    else:
        w=Writer(O+"/silent.mp4")
        for f in range(TOTAL): w.write(frame(f))
        w.close(); print(audio(O+"/a.wav")); print(mux(O+"/silent.mp4",O+"/a.wav",O+"/out.mp4"))
