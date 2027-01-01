# data: shot times and captions from the word timings. `python3 build.py data` | `python3 build.py mux`
import json,sys,subprocess,numpy as np
from scipy.signal import butter,lfilter
w=[x for s in json.load(open('../../story/how-pen/voice.words.json'))['segments'] for x in s['words']] if 'words' not in (d:=json.load(open('../../story/how-pen/voice.words.json'))) else d['words']
T=lambda i:w[i]['start']; DUR=38.6;VE=35.55; L=.08
shots=[('hole',0),('stuck',T(7)-L),('writes',T(14)-L),('tip',T(20)-L),('rolls',T(34)-L),('prints',T(43)-L),('roller',T(56)-L),('thick',T(61)-L),('used',T(73)-L),('air',T(85)-L),('down',T(95)-L),('cap',T(102)-L),('life',T(108)-L),('breathe',T(118)-L),('follow',35.5)]
G=[(0,3,'See this *tiny* *hole*'),(4,6,'in your pen?'),(7,8,'*Without* it,'),(9,10,'the ink would'),(12,13,'get *stuck.*'),(14,16,"Here's how a"),(17,19,'pen *really* works.'),(20,22,'At the tip'),(23,26,'is a *metal* *ball,*'),(27,29,'about 1 mm wide,'),(30,33,'sitting in a *socket.*'),(34,36,'When you write,'),(37,38,'the *paper*'),(39,42,'makes the ball *roll.*'),(43,44,'The *top*'),(45,47,'picks up *ink,*'),(48,50,'and the *bottom*'),(51,55,'prints it on the page,'),(56,58,'like a tiny'),(59,60,'*paint* *roller.*'),(61,63,'The ink is'),(64,67,'as thick as *honey,*'),(68,70,"so it doesn't"),(71,72,'pour out.'),(73,75,'But as it'),(76,78,'gets used up,'),(79,81,'*air* has to'),(82,84,'take its place.'),(85,86,"That's what"),(87,90,'*this* *hole* is for.'),(91,94,'It lets *air* in,'),(95,97,'so the ink'),(98,101,'can keep moving down.'),(102,104,'And the hole'),(105,107,'in the *cap?*'),(108,110,'That one could'),(111,113,'*save* your life.'),(114,115,'If someone'),(116,118,'chokes on it,'),(119,121,'a little *air*'),(122,125,'can still get through.')]
caps=[]
for n,(a,b,t) in enumerate(G):
    st=max(0,T(a)-.05); en=T(G[n+1][0])-.05 if n+1<len(G) else 35.45
    caps.append(dict(a=st,b=min(en,w[b]['end']+.45),t=t))
json.dump(dict(dur=DUR,mm=T(28),shots=[dict(n=n,a=max(0,a)) for n,a in shots],caps=caps,cover=[['WHY IS THERE',390,118,'#ffffff'],['A HOLE IN',530,138,'#ffffff'],['YOUR PEN?',690,158,'#ffd23e']]),open('data.json','w'),indent=0)
if sys.argv[1]=='data': sys.exit()
SR=44100;N=int(DUR*SR);S={n:a for n,a in shots};mix=np.zeros((N,2));rng=np.random.default_rng(4)
def put(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:max(0,N-i)];mix[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);mix[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def bp(x,lo,hi):b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band');return lfilter(b,a,x)
tt=lambda d:np.arange(int(d*SR))/SR
def whoosh(d=.45,lo=300,hi=2400):x=bp(rng.standard_normal(int(d*SR)),lo,hi);return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def noise(d,lo,hi,mod=0):x=bp(rng.standard_normal(int(d*SR)),lo,hi);e=np.minimum(1,np.minimum(tt(d)/.15,(d-tt(d))/.15));return x*e*(1+mod*np.sin(2*np.pi*3.1*tt(d)))
def pop(f=420,d=.16):t=tt(d);return np.sin(2*np.pi*(f*t-f*1.4*t*t))*np.exp(-t*32)
def mar(f,d=.7):t=tt(d);return (np.sin(2*np.pi*f*t)+.28*np.sin(2*np.pi*f*4*t)*np.exp(-t*18))*np.exp(-t*6.5)*np.minimum(1,t/.004)
# light marimba pulse under everything (our own)
ch=[[220,277.2,329.6],[185,220,277.2],[146.8,185,220],[164.8,207.7,246.9]];beat=.3
for i in range(int(DUR/beat)):
    c=ch[(i//8)%4];put(mar(c[[0,2,1,2,0,1,2,1][i%8]]*(2 if i%8 in(3,6) else 1)),i*beat,.05 if i%4 else .075,[-.3,.3,-.1,.2][i%4])
    if i%8==0:put(mar(c[0]/2,1.4),i*beat,.11)
# NO sound effects (owner, 2027-01-01: "The background noise is too much! Remove it!"). Voice + very quiet music only.
mix*=10**(-7/20); import wave
o=wave.open('/tmp/pen2/fx.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes());o.close()
out=sys.argv[2]
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i','/tmp/pen2/f_%04d.jpg','-i','voice.mp3','-i','/tmp/pen2/fx.wav','-i','follow.mp3','-filter_complex','[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad[v];[3:a]aresample=44100,loudnorm=I=-15:TP=-1.5,aresample=44100,pan=stereo|c0=c0|c1=c0,adelay=35800:all=1,apad[w];[v][2:a][w]amix=3:duration=shortest:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=44100[a]','-map','0:v','-map','[a]','-t',str(DUR),'-c:v','libx264','-crf','18','-preset','medium','-maxrate','11M','-bufsize','22M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
