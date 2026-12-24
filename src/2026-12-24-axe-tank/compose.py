"""Counter, text and sound on top of the render. Every sound is a real event of the sim.  python3 compose.py"""
import sys, os, json, math, subprocess
import numpy as np, skia
from scipy.signal import butter, sosfilt
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+"/../2026-11-05-asmr-samples")
from kit import *
OUT="/tmp/axe"; M=json.load(open(OUT+"/meta.json")); F=M["frames"]; N=len(F); L=M["L"]; CR=M["CR"]; HOME=N-M["BACK"]+8; LIM=1000
XB=skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
def draw(f, img):
    s=skia.Surface(img); 
    with s as c:
        n=M["counts"][f] if f<L else (LIM if f<HOME else 1); prev=M["counts"][max(0,f-3)] if f<L else n
        k=1+.05*min(1,(n-prev)/max(1,n)*5) if f<L else 1+.12*max(0,1-(f-L)/12); q=n/LIM
        col=(1,.96-.32*q,.88-.62*q) if n>1 else CREAM
        c.save(); c.translate(W/2,330); c.scale(k,k); text(c,f"{n:,}",0,0,font(XB,190),col); c.restore()
        text(c,"THE GLASS BREAKS AT 1,000",W/2,410,font(XB,40),(.98,.70,.28))
        text(c,"@whatiffun",W/2,1652,font(TF_SERIF_I,38),CREAM,.75)
    return s
def noise(d,lo,hi,dec,seed=0):
    r=np.random.default_rng(seed); n=int(d*SR); t=np.arange(n)/SR
    return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),r.standard_normal(n))*np.exp(-t*dec)
def audio():
    D=N/30; m=Mix(D+1.5); ev=[l.split() for l in open(OUT+"/ev.txt")]; last={}
    def whoosh(d): n=int(d*SR); t=np.arange(n)/n; return noise(d,250,1500,0,3)*np.sin(np.pi*t)**3
    th=[x["th"] for x in F]
    for f in range(1,N-1):                                            # swing ends: low wooden tock, then the whoosh through the middle
        if (th[f]-th[f-1])*(th[f+1]-th[f])<0: m.add(mallet(note(-10),.35,.5),f/30,.55,540+260*np.sign(th[f]))
        if th[f-1]*th[f]<0: m.add(whoosh(.34),f/30-.17,1.0,540)
    for e in ev:
        t=float(e[1]); n=int(e[-1])
        if e[0]=="W" and (n<60) : m.add(glass_click(note(9 if n==1 else 7+int(e[3])%6),60,.09,.2),t,.7 if n==1 else .34/math.sqrt(n),float(e[2]))
        if e[0]=="H":
            b=int(t*60); last[b]=last.get(b,0)+1
            if last[b]>3: continue
            g=int(e[3]); a=.34 if n<8 else .27/(n**.27)
            m.add(mallet(note((g*2)%15+2),.9 if n<30 else .35,.9),t,a,float(e[2]))
            if n<12: m.add(noise(.12,1800,7000,40,n),t,.35,float(e[2]))
    t0=L/30; tb=t0+CR/30
    for k in range(9): m.add(noise(.05,2500,9000,90,50+k),t0+k*.033,.35,300+60*k)       # cracks racing out
    m.add(noise(1.3,700,9000,2.6,7),tb,4.2,420); m.add(noise(1.1,1500,11000,3,8),tb+.03,3.6,660)
    n=int(.9*SR); t=np.arange(n)/SR; m.add(np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*9))/9))*np.exp(-t*4),tb,2.4)
    r=np.random.default_rng(6)
    for k in range(150): d=r.exponential(.55); m.add(glass_click(r.uniform(1500,5200),r.uniform(18,50),.2,.2),tb+.05+d,.6*math.exp(-d*.6),r.uniform(120,960))
    for j,q in enumerate((0,2,4,7)): m.add(mallet(note(q),2.2,.6),HOME/30+j*.11,.4,380+110*j)
    n=int(D*SR)
    for ch in (m.L,m.R): ch[:len(ch)-n]+=ch[n:]
    m.L,m.R,m.N=np.tanh(m.L[:n]*.5),np.tanh(m.R[:n]*.5),n; m.save(OUT+"/a.wav",fade_in=0,fade_out=.01); return D
D=audio()
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s","1080x1920","-r","30","-i","-","-i",OUT+"/a.wav","-af","volume=1.5dB,alimiter=limit=0.6:level=false","-ar","48000","-c:v","libx264","-crf","18","-maxrate","16M","-bufsize","28M","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",OUT+"/axe_tank.mp4"],stdin=subprocess.PIPE)
for f in range(N):
    img=skia.Image.open(f"{OUT}/f_{f:04d}.jpg").toarray(colorType=skia.kRGBA_8888_ColorType).copy(); draw(f,img); p.stdin.write(img.tobytes())
p.stdin.close(); print("rc",p.wait(),D)
