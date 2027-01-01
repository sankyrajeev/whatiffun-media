// Every effect is synthesised. sound(ctx, out, t0) books the whole film against t0, live or offline.
function sound(ctx,out0,t0){
 const sr=ctx.sampleRate,N=ctx.createBuffer(1,sr*2,sr),d=N.getChannelData(0);let r=7;for(let i=0;i<d.length;i++){r=(r*16807)%2147483647;d[i]=r/1073741823.5-1}
 const g=(v,p)=>{const n=ctx.createGain();n.gain.value=v;n.connect(p||out0);return n};
 const env=(n,t,a,h,v,e)=>{const q=n.gain;q.setValueAtTime(.0001,t);q.linearRampToValueAtTime(v,t+a);q.setValueAtTime(v,t+a+h);q.exponentialRampToValueAtTime(.0001,t+a+h+e)};
 const tone=(t,f,v,e,{type='sine',to=f,a=.004,h=0,sl=e}={})=>{t+=t0;const o=ctx.createOscillator(),n=g(0);o.type=type;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(to,t+sl);env(n,t,a,h,v,e);o.connect(n);o.start(t);o.stop(t+a+h+e+.05)};
 const hiss=(t,v,e,{f=2000,to=f,q=1,type='bandpass',a=.003,h=0}={})=>{t+=t0;const s=ctx.createBufferSource(),b=ctx.createBiquadFilter(),n=g(0);s.buffer=N;s.loop=true;b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,t);b.frequency.exponentialRampToValueAtTime(to,t+a+h+e);env(n,t,a,h,v,e);s.connect(b);b.connect(n);s.start(t,(t*.37)%1);s.stop(t+a+h+e+.05)};
 const drum=(t,v=.34)=>{tone(t,118,v,.34,{to:46,sl:.12});hiss(t,v*.22,.07,{f:700,q:.7})};
 const step=(t,v=.09)=>{tone(t,92,v,.07,{to:60});hiss(t,v*.9,.05,{f:900,q:.8})};
 const clink=(t,v,k=1)=>[2150,3320,4710].forEach((f,i)=>tone(t,f*k,v/(i+1),.28-.05*i));
 const whoosh=(t,v=.12,e=.22)=>hiss(t,v,e,{f:500,to:2600,q:1.1,a:.07});
 const S=TIMES.map(t=>t.a),w=(i,k)=>S[i-1]+(TIMES[i-1].w[k]??0),E=i=>S[i]??END;
 const pop=(t,v=.3)=>{hiss(t,v,.07,{f:1900,q:.5});tone(t,520,v*.8,.1,{to:90})};
 const thump=(t,v=.36)=>{tone(t,150,v,.26,{to:44});hiss(t,v*.4,.1,{f:600,q:.6})};
 const squeak=(t,v=.05,f=700)=>tone(t,f,v,.12,{to:f*1.6,type:'triangle',a:.02});
 S.forEach((t,i)=>i!=29&&drum(t,i==0?.4:.3));
 const boom=(t,v=.3)=>{tone(t,88,v,.55,{to:34,sl:.3});hiss(t,v*.55,.5,{f:420,to:160,q:.5});hiss(t,v*.35,.06,{f:1800,q:.6})};
 const hum=(i,v,f=70,type='sawtooth')=>{const t=S[i-1],d=E(i)-t;[1,1.51].forEach(k=>tone(t,f*k,v/k,.12,{type,a:.08,h:Math.max(.05,d-.22),to:f*k*1.05,sl:d}))};
 const bed=(i,v,f,q=1.2)=>{const t=S[i-1],d=E(i)-t;hiss(t,v,.12,{f,to:f*1.2,q,a:.06,h:Math.max(.05,d-.2)})};
 const growl=(t,v=.12,e=.4,f=95)=>{[0,.045,.09,.135,.18,.225].forEach(k=>tone(t+k,f,v,e*.3,{to:f*.7,type:'sawtooth'}));hiss(t,v*.4,e,{f:300,q:.8,a:.04})};
 const up=(t,n=3,v=.055)=>[523,659,784,1047].slice(0,n).forEach((f,j)=>tone(t+j*.08,f,v,.3,{type:'triangle'}));
 // 1-2: the war, then his calm breathing
 hum(1,.03,64);bed(1,.06,300);[.02,.95,1.5].forEach((k,i)=>boom(S[0]+k,.3-.05*i));for(let k=0;k<5;k++)step(S[0]+.1+k*.42,.16);tone(S[0]+.5,1500,.035,.5,{to:420,type:'triangle'});
 hum(2,.04,78);[.12,.5,1.05].forEach(k=>boom(S[1]+k,.24));growl(S[1]+.75,.07,.5,80);
 // 3-6: desert, cub, milk, name
 hum(3,.05,52);bed(3,.05,700);squeak(S[2]+.5,.03,300);
 {const t=w(4,'with');hiss(t-.1,.14,.12,{f:1700,q:.8});squeak(t,.08,760);squeak(t+.2,.06,900)}
 for(let k=0;k<7;k++){tone(S[4]+.15+k*.24,300+k*14,.07,.09,{to:520,type:'sine'});hiss(S[4]+.2+k*.24,.05,.05,{f:900,q:2})}clink(S[4]+.08,.05,.8);
 {const t=w(6,'Wojtek.');squeak(t,.07,820);up(t+.05,4);[0,.28,.56].forEach(k=>thump(t+k,.14))}
 // 7-10
 {const b=w(7,'grows.')-.05;tone(S[6]+.12,160,.12,.3,{to:420,type:'triangle',sl:.25});thump(S[6]+.3,.22);tone(b,110,.16,.45,{to:330,type:'triangle',sl:.35});thump(b+.2,.4);squeak(b+.35,.05,500)}
 tone(S[7],700,.05,.34,{to:180,type:'triangle'});boom(S[7]+.34,.4);tone(S[7]+.38,240,.08,.6,{to:1300,type:'triangle',sl:.5});squeak(S[7]+.4,.05,900);
 [.05,.3,.55,.8,1.02].forEach((k,i)=>{thump(S[8]+k,.2);whoosh(S[8]+k-.04,.08,.14)});growl(S[8]+.15,.08,.5,110);
 clink(S[9]+.1,.06,.9);for(let k=0;k<6;k++)tone(S[9]+.34+k*.14,210+k*22,.11,.08,{to:340,type:'sine'});
 // 11-14: showers and the spy
 bed(11,.13,3400,.5);squeak(S[10]+.3,.04,600);squeak(S[10]+.8,.04,700);
 {const t=w(12,'use');[0,.12,.24,.36].forEach((k,i)=>squeak(t+k,.06,420+70*i));hiss(t+.42,.14,.15,{f:3200,q:.5,a:.05,h:Math.max(.05,E(12)-t-.62)})}
 [.1,.5,.9,1.3,1.7,2.05].forEach((k,i)=>tone(S[12]+k,i%2?1500:1900,.05,.07,{to:900}));[.95,1.3,1.65].forEach(k=>boom(S[12]+k,.16));tone(S[12]+.9,110,.07,.9,{to:150,type:'sawtooth',a:.3});
 {const t=w(14,'screams.')-.08;[1,1.5,2.02].forEach((k,i)=>tone(t,760*k,.1/(i+1),.5,{to:1150*k,type:'sawtooth',a:.03,sl:.25}));hiss(t,.07,.45,{f:2600,q:1.5})}
 // 15-18: ship and enlistment
 [110,165].forEach(f=>tone(S[14]+.08,f,.09,.5,{type:'sawtooth',a:.08,h:.45}));bed(15,.07,600,.6);
 thump(S[15]+.15,.28);tone(S[15]+.3,300,.07,.25,{to:150,type:'sawtooth'});tone(S[15]+.6,420,.05,.4,{to:220,type:'triangle'});
 {const t=w(17,'soldier.');whoosh(t-.2,.1,.18);thump(t,.5);hiss(t,.16,.06,{f:900,q:.6})}
 [w(18,'rank,')-.05,w(18,'number.')-.05].forEach((t,i)=>{clink(t,.09,.8+.2*i);thump(t,.16)});up(w(18,'number.')+.1,4,.04);
 // 19-22: Monte Cassino
 hum(19,.035,58);[.05,.45,.95,1.4,1.8].forEach((k,i)=>boom(S[18]+k,.3-.03*(i%3)));
 [0,1,2].forEach(k=>{thump(S[19]+k+.1,.24);hiss(S[19]+k+.35,.09,.1,{f:700,q:.8});thump(S[19]+k+.58,.2)});boom(S[19]+.7,.16);boom(S[19]+1.6,.16);
 [0,.35,.7].forEach(k=>tone(S[20]+.1+k,72,.24,.13,{to:48}));boom(S[20]+.5,.1);
 {const t=w(22,'copies')+.05;whoosh(t-.32,.14,.28);thump(t,.5);hiss(t+.02,.12,.1,{f:800,q:.7});growl(t+.25,.07,.3,120);boom(t+.45,.16)}
 // 23-25
 {const a=w(23,'full,')-.06,b=w(23,'empty?')-.06;thump(a,.26);clink(a+.04,.09,.7);thump(b,.26);tone(b+.1,330,.06,.35,{to:165,type:'triangle'})}
 for(let k=0;k<6;k++)tone(S[23]+.06+k*.17,k%2?150:235,.07,.1,{to:k%2?190:170,type:'sawtooth'});
 {const t=w(25,'puts')-.05;whoosh(t-.2,.16,.2);thump(t,.5);clink(t+.03,.08,.7);up(t+.12,4,.05)}
 // 26-30: the zoo is quiet, then the war comes back
 bed(26,.035,500);[.5,.66,1.5,1.66].forEach(k=>tone(S[25]+k,2300,.022,.09,{to:2900}));
 for(let k=0;k<5;k++)step(S[26]+.05+k*.2,.13);clink(S[26]+1.1,.03,1.2);
 [392,440,494].forEach((f,i)=>tone(S[27]+.25+i*.2,f,.045,.35,{type:'triangle'}));
 {const t=w(29,'looks');[523,659,784,1047].forEach((f,i)=>tone(t+.05+i*.09,f,.06,.55,{type:'triangle'}));tone(t-.05,300,.05,.3,{to:640,type:'sine'})}
 {const t=w(30,'soldier?')-.1;drum(S[29],.3);drum(t,.42);boom(t+.05,.3);boom(t+.75,.16);thump(t+.18,.2)}
 // oom-pah: a small march under the story; silent for the spy, the battle and the end
 const m=n=>440*Math.pow(2,(n-69)/12),Bs=[43,38,43,38,48,43,48,43,45,38,45,38,43,38,43,43];
 for(let k=0,t=S[2];t<S[28]-.1;k++,t+=.25){if((t>S[12]-.1&&t<S[14])||(t>S[18]-.1&&t<S[24]))continue;const q=t>S[25]?.55:1,n=Bs[(k>>1)%16];k%2?[12,16,19].forEach(j=>tone(t,m(n+j),.017*q,.09,{type:'triangle'})):tone(t,m(n),.11*q,.2,{type:'triangle',to:m(n)*.985})}
 [43,50,55,59].forEach((n,i)=>tone(END-.95+i*.03,m(n),.07,.85,{type:'triangle',a:.02}));
}