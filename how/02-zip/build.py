# data: beat times, camera path and captions from the word timings. `python3 build.py data` | `python3 build.py mux out.mp4`
import json,sys,subprocess,numpy as np
w=json.load(open('../../story/how-zip/voice.words.json'))['words']
T=lambda i:w[i]['start']; DUR=36.0; FOLLOW=33.15
k=dict(cover=T(9)-.05,bump=T(16),hollow=T(22),offset=T(26),up=T(34)-.1,ychan=T(38),click=T(50),down=T(56)-.1,wedge=T(61),why=T(69),prong=T(79),drops=T(88),tab=T(100)-.1,follow=FOLLOW)
YS0=-2.0
# camera keys: [time, tx,ty,tz, azimuth,elevation (deg), distance, roll, lift]; ty rides with the slider
HK=[0,YS0+6,0, 20,10,185,-.3,190]
A=lambda t,*v:[round(t,3),*v]
path=[A(0,*HK),A(.35,*HK),A(k['cover']-.6,0,YS0+2,1,15,8,150,-.24,200),A(k['cover']+.35,0,YS0+2,1,10,7,105,-.18,210),
 A(k['bump']-.75,0,YS0+5,1,4,9,60,-.06,230),A(k['bump']+.1,-5.9,17.4,1.1,0,4,17,0,250),A(k['offset']-.25,-5.9,17.0,1.1,-3,4,17.5,0,250),
 A(k['offset']+1.2,0,15,0,-8,12,72,.04,210),A(k['up']-.1,0,10,0,-4,10,90,0,200),
 A(k['up']+1.1,0,YS0+1,1.5,0,8,75,0,220),A(k['ychan']+2.2,0,YS0,1.5,6,14,58,0,220),A(k['click']-.35,0,YS0-3,1.2,2,8,38,0,230),A(k['down']-.2,0,YS0-3,1.2,-2,7,34,0,230),
 A(k['down']+.9,0,YS0+5,1.5,-6,12,45,0,230),A(k['why']-.3,0,YS0+4,1.5,4,10,50,0,230),
 A(k['why']+1.7,0,YS0+2,0,18,8,170,-.24,200),A(k['prong']-.2,0,YS0+2,0,-12,8,150,-.1,210),
 A(k['prong']+1.3,-5.75,YS0+4,.6,-86,8,27,0,300),A(k['drops']+1.9,-5.75,YS0+3.6,.6,-82,6,21,0,300),A(k['tab']+.5,-5.75,YS0+2,1.5,-70,16,32,0,300),
 A(FOLLOW+.15,-4,YS0+2,1,-35,12,70,-.1,260),A(FOLLOW+1.9,*HK),A(DUR+1,*HK)]
G=[(0,3,'See this *little* *slider*'),(4,6,'on your zip?'),(7,8,"It's actually"),(9,11,'a tiny *machine.*'),(12,14,'Each tooth has'),(15,19,'a *bump* on one side'),(20,25,'and a *hollow* on the other.'),
   (26,30,'The two rows sit *offset,*'),(31,33,'like your fingers.'),(34,36,'*Pull* *up* and'),(37,41,'a *Y-shaped* *channel* inside'),(42,44,'*squeezes* them together'),(45,47,'at an angle,'),
   (48,51,'so every bump *clicks*'),(52,55,'into the next hollow.'),(56,58,'*Pull* *down* and'),(59,61,'a little *wedge*'),(62,64,'in the middle'),(65,68,'pushes them *apart* again.'),
   (69,73,'But why doesn\'t a zip'),(74,78,'slide *open* on its own?'),(79,81,'Many sliders hide'),(82,86,'a tiny *spring-loaded* *prong.*'),(87,91,'It *drops* between the teeth'),(92,94,'and *locks* them,'),
   (95,97,'and only *lifts*'),(98,102,'when you pull the *tab.*')]
caps=[]
for n,(a,b,t) in enumerate(G):
    st=max(0,T(a)-.05); en=T(G[n+1][0])-.05 if n+1<len(G) else FOLLOW-.05
    caps.append(dict(a=st,b=min(en,w[b]['end']+.45),t=t))
jb=36  # the left tooth whose bump and hollow get circled
json.dump(dict(dur=DUR,k=k,jb=jb,path=json.dumps(path),caps=caps,tcam=[0,YS0-4,1,18,8,120,-.3,-300],
  cover=[['WHAT\'S INSIDE',390,116,'#ffffff'],['THIS LITTLE',530,124,'#ffffff'],['ZIP SLIDER?',690,150,'#ffd23e']]),open('data.json','w'),indent=0)
if sys.argv[1]=='data': sys.exit()
SR=44100;N=int(DUR*SR);mix=np.zeros((N,2))
def put(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:max(0,N-i)];mix[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2);mix[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
tt=lambda d:np.arange(int(d*SR))/SR
def mar(f,d=.7):t=tt(d);return (np.sin(2*np.pi*f*t)+.28*np.sin(2*np.pi*f*4*t)*np.exp(-t*18))*np.exp(-t*6.5)*np.minimum(1,t/.004)
# very quiet marimba under the voice (our own); a new chord loop in D major
ch=[[146.8,185,220],[123.5,146.8,185],[196,246.9,293.7],[164.8,220,277.2]];beat=.3
for i in range(int(DUR/beat)):
    c=ch[(i//8)%4];put(mar(c[[0,2,1,2,0,1,2,1][i%8]]*(2 if i%8 in(3,6) else 1)),i*beat,.05 if i%4 else .075,[-.3,.3,-.1,.2][i%4])
    if i%8==0:put(mar(c[0]/2,1.4),i*beat,.11)
# NO sound effects (owner, 2027-01-01: "The background noise is too much! Remove it!"). Voice + very quiet music only.
mix*=10**(-7/20); import wave
o=wave.open('/tmp/zip/music.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes());o.close()
out=sys.argv[2]; fd=int((FOLLOW+.3)*1000)
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i','/tmp/zip/f_%04d.jpg','-i','voice.mp3','-i','/tmp/zip/music.wav','-i','follow.mp3','-filter_complex',f'[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad[v];[3:a]aresample=44100,loudnorm=I=-15:TP=-1.5,aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={fd}:all=1,apad[w];[v][2:a][w]amix=3:duration=shortest:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=44100[a]','-map','0:v','-map','[a]','-t',str(DUR),'-c:v','libx264','-crf','18','-preset','medium','-maxrate','11M','-bufsize','22M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
