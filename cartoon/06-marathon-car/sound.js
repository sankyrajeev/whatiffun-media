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
 S.forEach((t,i)=>i!=25&&drum(t,i==0?.4:.3));
 const boom=(t,v=.3)=>{tone(t,88,v,.55,{to:34,sl:.3});hiss(t,v*.55,.5,{f:420,to:160,q:.5});hiss(t,v*.35,.06,{f:1800,q:.6})};
 const hum=(i,v,f=70,type='sawtooth')=>{const t=S[i-1],d=E(i)-t;[1,1.51].forEach(k=>tone(t,f*k,v/k,.12,{type,a:.08,h:Math.max(.05,d-.22),to:f*k*1.05,sl:d}))};
 const bed=(i,v,f,q=1.2)=>{const t=S[i-1],d=E(i)-t;hiss(t,v,.12,{f,to:f*1.2,q,a:.06,h:Math.max(.05,d-.2)})};
 const growl=(t,v=.12,e=.4,f=95)=>{[0,.045,.09,.135,.18,.225].forEach(k=>tone(t+k,f,v,e*.3,{to:f*.7,type:'sawtooth'}));hiss(t,v*.4,e,{f:300,q:.8,a:.04})};
 const up=(t,n=3,v=.055)=>[523,659,784,1047].slice(0,n).forEach((f,j)=>tone(t+j*.08,f,v,.3,{type:'triangle'}));
 const putt=(t0_,d,v=.07,r=.1)=>{for(let k=0;k<d-.05;k+=r)tone(t0_+k,76,v,.07,{to:52,type:'sawtooth'});hiss(t0_,v*.5,.1,{f:260,q:.7,a:.05,h:Math.max(.05,d-.2)})};
 const honk=(t,v=.11)=>[0,.17].forEach((k,i)=>{tone(t+k,[330,262][i],v,.13,{type:'sawtooth',a:.01,to:[320,250][i],h:.03});tone(t+k,[495,392][i],v*.5,.12,{type:'square',a:.01})});
 const cheer=(t,d,v=.15)=>{[700,1150,1700].forEach((f,i)=>hiss(t,v/(1+i*.4),.3,{f,to:f*1.15,q:.9,a:.12,h:Math.max(.05,d-.4)}));for(let k=0;k<d*9;k++)tone(t+.05+k*.11,500+((k*137)%420),v*.13,.12,{to:760+((k*91)%300),type:'triangle',a:.03})};
 const gasp=(t,v=.15)=>hiss(t,v,.14,{f:800,to:2400,q:1.3,a:.1});
 const run=(i,g=.24,v=.13,a=0,b=99)=>{for(let t=S[i-1]+.06+a;t<Math.min(E(i)-.05,S[i-1]+b);t+=g)step(t,v)};
 const pant=(t,v=.06)=>{hiss(t,v,.1,{f:1300,q:1.4,a:.05});hiss(t+.2,v*.8,.12,{f:850,q:1.4,a:.05})};
 // 1-2: the car and the men behind it
 putt(S[0]+.02,2.6,.14);honk(S[0]+.12);honk(w(1,'car.')+.28,.12);run(1,.25,.1);[.5,1.1,1.7].forEach(k=>pant(S[0]+k));
 putt(S[1],1.5,.05);squeak(w(2,'running.')+.1,.06,620);run(2,.24,.06);
 // 3-5: the fair, the pack, the cramp
 cheer(S[2]+.05,1.8,.07);[523,659,784,659,880,784].forEach((f,i)=>tone(S[2]+.1+i*.25,f,.035,.2,{type:'triangle'}));
 for(let k=0;k<20;k++)step(S[3]+.03+k*.12+(k%3)*.02,.13);bed(4,.05,500);[.4,1.0,1.6,2.1].forEach(k=>pant(S[3]+k,.05));
 {const t=w(5,'cramps.')-.12;run(5,.24,.16,0,t-S[4]);tone(t,420,.12,.35,{to:140,type:'sawtooth',sl:.3});thump(t+.06,.26)}
 // 6-9: the lift, the wave, the breakdown
 putt(S[5]+.05,1.3,.07);honk(S[5]+.1,.1);{const t=w(6,'lift.')-.1;squeak(t,.07,500);thump(t+.28,.3);squeak(t+.36,.05,800)}
 putt(S[6],1.5,.05);honk(S[6]+.55,.09);gasp(S[6]+.3,.08);
 {const t=w(8,'breaks')-.05;putt(S[7],t-S[7]-.6,.075);for(let k=0;k<5;k++){thump(t-.6+k*.12,.2);hiss(t-.56+k*.13,.14,.05,{f:1500,q:.5})}boom(t,.5);clink(t+.05,.09,.5);hiss(t+.1,.13,.6,{f:3600,q:.6,a:.05,h:.15});[.2,.38,.52].forEach((k,i)=>clink(t+k,.05-.01*i,.7+.2*i))}
 run(9,.19,.17);whoosh(S[8]+.05,.14,.3);
 // 10-14: first place, and the fall
 {const t=w(10,'first.')-.12;run(10,.15,.15,0,t-S[9]);pop(t,.3);cheer(t+.05,E(10)-t,.15)}
 cheer(S[10]-.02,1.5,.2);[.2,.6,1].forEach(k=>tone(S[10]+k,1500,.035,.25,{to:2300,type:'sine',a:.05}));
 {const t=w(12,'crown');cheer(S[11]-.02,1.1,.07);[523,659,784,1047].forEach((f,i)=>tone(t-.4+i*.14,f,.055,.4,{type:'triangle'}))}
 {const t=w(13,'he')-.08;tone(t-.02,900,.07,.3,{to:180,type:'sawtooth',sl:.25});thump(t,.45);gasp(t+.12,.2);honk(t+.45,.07)}
 {const t=w(14,'joke.')-.1;squeak(S[13]+.3,.05,500);[392,370,349,330].forEach((f,i)=>tone(t+i*.13,f,.07,.16,{type:'sawtooth',to:f*.96}));[.18,.3,.42].forEach(k=>thump(t+k,.16))}
 // 15-19: Hicks and the cure
 [.1,.72,1.3,1.95].forEach(k=>{step(S[14]+k,.17);hiss(S[14]+k+.08,.07,.22,{f:700,q:.8,a:.05})});[.4,1.1,1.8].forEach(k=>pant(S[14]+k,.09));
 {const t=w(16,'egg')-.05;hiss(t,.2,.05,{f:3000,q:.5});clink(t+.01,.03,.9);tone(t+.1,500,.08,.4,{to:180,type:'sine'})}
 for(let k=0;k<4;k++)tone(S[16]+.06+k*.13,230+k*22,.13,.08,{to:360,type:'sine'});clink(S[16]+.02,.05,1);
 {const t=w(18,'Rat')-.06;thump(S[17]+.18,.42);clink(S[17]+.2,.06,.6);[65,69].forEach(f=>tone(S[17]+.2,f*2,.07,.7,{type:'sawtooth',a:.05}));squeak(t,.09,1500);squeak(t+.15,.08,1700);tone(t+.5,1500,.07,.3,{to:300,type:'triangle',sl:.28});thump(t+.8,.24)}
 for(let k=0;k<9;k++)tone(S[18]+.03+k*.15,k%2?520:390,.05,.2,{to:k%2?390:560,type:'sine',a:.04});tone(S[18]+.05,140,.07,1.1,{to:210,type:'triangle',a:.2});
 // 20-22
 for(let k=0;k<13;k++)step(S[19]+.05+k*.2,.15);for(let k=0;k<16;k++)hiss(w(20,'legs')+k*.05,.05,.04,{f:1500+(k%2)*600,q:1});gasp(S[19]+.25,.12);cheer(w(20,'line,'),.9,.08);
 cheer(S[20],1.1,.13);clink(w(21,'gold.')-.05,.12,.8);up(w(21,'gold.'),4,.05);
 {const c=w(22,'rotten')-.05,t=w(22,'took')-.12;hiss(S[21]+.25,.16,.07,{f:1400,q:.6});hiss(c,.2,.08,{f:700,q:.6});squeak(c+.12,.07,900);tone(c+.1,180,.08,.4,{to:90,type:'sawtooth'});tone(t+.1,95,.1,.4,{to:130,type:'sawtooth',a:.15});tone(t+.62,900,.04,.25,{to:500,type:'sine',a:.1})}
 // 23-26
 {const a=w(23,'banned')-.06,b=w(23,'forgiven.')-.12;thump(a,.55);clink(a,.15,.35);hiss(a,.18,.3,{f:900,q:.5});squeak(b-.05,.08,330);squeak(b+.1,.06,420);up(b+.15,4,.05)}
 {const t=w(24,'Boston')-.1;run(24,.19,.17,0,t-S[23]);pop(t,.3);cheer(t,E(24)-t,.17)}
 [.06,.3,.54].forEach(k=>thump(S[24]+k,.42));
 {const t=w(26,'joker?')-.1;drum(S[25],.36);honk(S[25]+.12,.09);drum(t,.4);[0,.09,.18,.27].forEach((k,i)=>clink(t+k,.05,1.3+.1*i));up(t+.1,4,.06)}
 // a rag under the story: bass and chord, quiet for the breakdown, the poison and the gate
 const m=n=>440*Math.pow(2,(n-69)/12),Bs=[48,43,48,43,53,48,50,43,45,52,50,45,43,50,48,43],Hi=[72,76,79,76,81,79,76,72,74,77,81,77,79,76,74,72];
 for(let k=0,t=S[2];t<S[25]-.1;k++,t+=.215){if((t>w(8,'breaks')-.6&&t<S[8])||(t>w(13,'he')-.15&&t<w(14,'joke.')-.1)||(t>S[17]-.1&&t<S[19])||(t>w(23,'banned')-.1&&t<w(23,'forgiven.')-.1))continue;const n=Bs[(k>>1)%16];k%2?[12,16,19].forEach(j=>tone(t,m(n+j),.018,.08,{type:'triangle'})):tone(t,m(n),.11,.17,{type:'triangle',to:m(n)*.985});if(k%3!=1)tone(t+.1,m(Hi[k%16]),.016,.12,{type:'triangle'})}
 [48,55,60,64].forEach((n,i)=>tone(END-.95+i*.03,m(n),.07,.85,{type:'triangle',a:.02}));
}