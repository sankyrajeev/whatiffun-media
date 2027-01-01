import json,base64,subprocess,re,math
src=open('shots.js').read();L=[]
for m in re.finditer(r"""^\{line:(["'])((?:\\.|(?!\1).)*)\1""",src,re.M):L.append(m.group(2).replace("\\'","'").replace('\\"','"'))
text=' '.join(L);assert text==' '.join(open('script.txt').read().split()),'shots differ from the script'
W=json.load(open('voice.words.json'))['words'];n=lambda t:re.sub(r"[^a-z0-9]","",t.lower())
SAY=json.load(open('say.json'))
exp=[];j=0
for t in text.split():
    want=SAY.get(t,[n(t)]);got=[]
    for w in want:
        assert n(W[j]['word'])==w,(t,w,W[j]);got.append(W[j]);j+=1
    exp.append((t,got[0]['start'],got[-1]['end']))
assert j==len(W)
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.mp3']));END=math.ceil((dur+.7)*12)/12
TIMES=[];k=0
for i,l in enumerate(L):
    m=len(l.split());a=0 if i==0 else round((exp[k][1]-.06)*12)/12
    TIMES.append({'a':a,'w':{t.strip('"'):round(s-a,3) for t,s,e in exp[k:k+m]}});k+=m
starts=[t['a'] for t in TIMES]
G=open('subs.txt').read().strip().split('|');assert ' '.join(G)==text.replace('"',''),'subtitle text differs'
subs=[];k=0
for g in G:
    m=len(g.split());assert m<=5;subs.append([exp[k][1],exp[k+m-1][2],g]);k+=m
subs[0][0]=0
for a,c in zip(subs,subs[1:]+[[99]]):
    a[1]=min(c[0],a[1]+.35)
    for q in starts:
        if abs(a[0]-q)<.14:a[0]=q
    nx=[q for q in starts if q>a[0]+.05]
    if nx:a[1]=min(a[1],nx[0])
subs[-1][1]=END
for i,t in enumerate(TIMES):print(i+1,round(t['a'],2),round((starts+[END])[i+1]-t['a'],2),L[i])
font=subprocess.check_output(['fc-match','-f','%{file}','Archivo Black']).decode();chars=''.join(sorted(set(text+'123')))
subprocess.run(['pyftsubset',font,'--text='+chars,'--flavor=woff','--output-file=/tmp/f.woff'],check=True)
b64=lambda f:base64.b64encode(open(f,'rb').read()).decode()
rd=lambda f:open(f).read().split("if(typeof module")[0]
art='\n'.join([rd('art.js'),rd('shots.js'),'const TIMES='+json.dumps(TIMES)+',END='+str(END)+';',rd('anim.js'),rd('sound.js')])
html='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>The bear who joined the army</title>
<meta name="claude:search" content="A 50-second vintage ink cartoon about Wojtek, the bear who became a Polish soldier in the Second World War. Press Play for a countdown, then the film runs once with narration, yellow subtitles and sound effects, and stops on its last frame. Vertical animated short drawn in SVG.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
@font-face{font-family:Cap;src:url(data:font/woff;base64,'''+b64('/tmp/f.woff')+''')}
html,body{height:100%;margin:0;background:#1C1420;overflow:hidden;color-scheme:dark}
#stage{position:fixed;inset:0;margin:auto;width:min(100vw,56.25vh);width:min(100vw,56.25dvh);aspect-ratio:9/16;overflow:hidden;background:#1C1420}
#stage>svg{position:absolute;inset:0;width:100%;height:100%;display:block}#stage>#grain{inset:-3%;width:106%;height:106%;opacity:.5;pointer-events:none;will-change:transform}
text{font-family:Cap,"Arial Black",Impact,sans-serif;text-anchor:middle;fill:#F4C543;stroke:#1C1420;stroke-width:26;stroke-linejoin:round;paint-order:stroke}
#play{position:absolute;left:50%;top:50%;width:34%;aspect-ratio:1;transform:translate(-50%,-50%);border:0;padding:0;background:none;cursor:pointer}#play svg{width:100%;display:block}#play:focus-visible{outline:4px solid #F8ECD2;border-radius:50%}[hidden]{display:none!important}
</style></head><body><div id="stage"><svg viewBox="0 0 1080 1920" aria-label="The Bear Who Joined the Army, an ink cartoon" role="img"><g id="pic"></g><g id="sub"></g></svg>
<svg id="grain" viewBox="0 0 1080 1920" aria-hidden="true"><filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .09 0 0 0 0 .07 0 0 0 0 .05 0 0 0 1.1 -.42"/></filter><rect x="-40" y="-40" width="1160" height="2000" filter="url(#gr)"/></svg>
<button id="play" aria-label="Play"><svg viewBox="0 0 200 200"><path d="M100 6 172 30 196 104 166 172 96 195 28 168 5 96 34 26Z" fill="#F4C543" stroke="#1C1420" stroke-width="10"/><path d="M74 52 154 102 76 150Z" fill="#1C1420"/></svg></button></div>
<script>{'''+art+'''
const SUBS='''+json.dumps(subs,ensure_ascii=False)+''',VOICE="'''+b64('voice.mp3')+'''";
const $=i=>document.getElementById(i),pic=$('pic'),sub=$('sub');
const say=t=>{const w=t.split(' ');if(t.length<=16)return[t];let b=null;for(let i=1;i<w.length;i++){const a=w.slice(0,i).join(' '),c=w.slice(i).join(' '),m=Math.max(a.length,c.length);if(!b||m<b[0])b=[m,a,c]}return[b[1],b[2]]};
const caption=t=>{const c=SUBS.find(s=>t>=s[0]-.02&&t<s[1]-.001);if(!c)return'';const l=say(c[2]),n=Math.max(...l.map(x=>x.length)),z=Math.min(104,1500/n);return l.map((x,i)=>`<text x="540" y="${1565+(i-(l.length-1)/2)*z*1.12}" font-size="${z}">${x}</text>`).join('')};
let last=-1;const show=f=>{if(f==last)return;last=f;pic.innerHTML=frame(f);sub.innerHTML=caption(f/FPS);$('grain').style.transform=`translate(${(f>>1)%3-1}%,${(f>>1)*2%3-1}%)`};
const voice=async c=>c.decodeAudioData(Uint8Array.from(atob(VOICE),x=>x.charCodeAt(0)).buffer);
const mix=(c,buf,t0)=>{const m=c.createDynamicsCompressor();m.threshold.value=-8;m.ratio.value=6;const o=c.createGain();o.gain.value=.74;m.connect(o);o.connect(c.destination);const fx=c.createGain();fx.gain.value=1.4;fx.connect(m);if(buf){const v=c.createBufferSource();v.buffer=buf;v.connect(m);v.start(t0)}sound(c,fx,t0);return fx};
window.film={show,cuts,frames:FPS*TOTAL,wav:async(v=1)=>{const c=new OfflineAudioContext(2,44100*TOTAL,44100);mix(c,v?await voice(c):null,0);const b=await c.startRendering();return[...new Int16Array(Float32Array.from(b.getChannelData(0)).map(x=>Math.max(-1,Math.min(1,x))*32767))]}};
let busy=false;
const start=async()=>{if(busy)return;busy=true;$('play').hidden=true;let c=null,buf=null;try{c=new(window.AudioContext||window.webkitAudioContext)();c.resume();buf=await voice(c)}catch(e){}
 const live=c&&c.state=='running',clock=live?()=>c.currentTime:()=>performance.now()/1000,t0=clock()+3.05;if(c&&buf)mix(c,buf,live?t0:c.currentTime+3.05);
 if(live)[0,1,2].forEach(k=>{const o=c.createOscillator(),n=c.createGain(),t=t0-3+k;o.frequency.value=196;n.gain.setValueAtTime(.2,t);n.gain.exponentialRampToValueAtTime(.001,t+.15);o.connect(n);n.connect(c.destination);o.start(t);o.stop(t+.2)});
 let cd=0;(function tick(){const t=clock()-t0;if(t<0){const k=Math.min(3,Math.ceil(-t));if(k!=cd){cd=k;last=-1;pic.innerHTML=draw([bg(k==2?C.fire:C.plum),{...F(ell(540,900,360,360,50),C.paper)},{...P(ell(540,900,300,300,40),null,12)}]);sub.innerHTML=`<text x="540" y="1040" font-size="400">${k}</text>`}return requestAnimationFrame(tick)}
  const f=Math.floor(t*FPS);if(f<FPS*TOTAL-1){show(f);requestAnimationFrame(tick)}else{show(FPS*TOTAL-1);busy=false}})()};
$('play').onclick=start;show(0);sub.innerHTML='';last=-1;
}</script></body></html>'''
open('cartoon.html','w').write(html);print(len(html)//1024,'KB')
