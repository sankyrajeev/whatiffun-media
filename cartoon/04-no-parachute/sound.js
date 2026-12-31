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
 S.forEach((t,i)=>i!=13&&i!=12&&drum(t,i==0||i==25?.4:.3));
 // wind: [shot, loudness, brightness]
 [[1,.15,700],[2,.12,900],[4,.05,300],[11,.12,700],[12,.035,420],[14,.03,380],[15,.03,340],[23,.04,420],[26,.09,520]].forEach(([i,v,f])=>{const t=S[i-1],d=E(i)-t;hiss(t,v,.12,{f,to:f*1.3,q:1.2,a:.08,h:Math.max(.05,d-.25)})});
 // fire: roar plus crackle
 const fire=(t,d,v=.1)=>{hiss(t,v,.12,{f:420,to:520,q:.6,a:.06,h:Math.max(.05,d-.22)});for(let k=0;k<d*9;k++)hiss(t+k*.11+.03*((k*7)%3),v*.9,.03,{f:1500+(k*617)%2200,q:1.5})};
 fire(S[0],E(1)-S[0],.05);fire(S[6],E(7)-S[6],.14);fire(S[7],E(8)-S[7],.05);fire(S[8]+.35,E(9)-S[8]-.35,.2);fire(S[9],w(10,'Or')-S[9],.12);fire(S[24],E(25)-S[24],.13);fire(S[25],E(26)-S[25],.09);
 // engines: four heavy props
 const eng=(i,v,f=62)=>{const t=S[i-1],d=E(i)-t;[1,1.51].forEach(k=>tone(t,f*k,v/k,.12,{type:'sawtooth',a:.08,h:Math.max(.05,d-.22),to:f*k*1.04,sl:d}))};
 eng(3,.02,48);eng(4,.05);eng(5,.045);eng(7,.05,54);eng(8,.03);
 const pop=(t,v=.3)=>{hiss(t,v,.07,{f:1900,q:.5});tone(t,520,v*.8,.1,{to:90})};
 const thump=(t,v=.36)=>{tone(t,150,v,.26,{to:44});hiss(t,v*.4,.1,{f:600,q:.6})};
 const squeak=(t,v=.05,f=700)=>tone(t,f,v,.12,{to:f*1.6,type:'triangle',a:.02});
 tone(S[0]+.05,1250,.05,2.5,{to:330,type:'triangle',a:.05});tone(S[1]+.05,900,.045,.8,{to:520,type:'triangle',a:.04});squeak(w(2,'purpose.')-.08,.06,420);                    // falling whistle
 thump(S[2]+.34,.14);clink(w(3,'twenty-one.'),.05,1);
 squeak(S[4]+.4,.03,240);squeak(S[4]+1.4,.03,260);                                                                                                                             // turret turning
 {const t=w(6,'attacks.')-.25;tone(S[5]+.05,90,.07,.2,{type:'sawtooth',to:300,sl:E(6)-S[5],a:.4,h:E(6)-S[5]-.6});for(let k=0;k<7;k++){const q=t+k*.105;if(q<E(6)-.05){hiss(q,.3,.05,{f:1200,q:.5});tone(q,170,.24,.07,{to:60})}}}
 thump(S[6]+.02,.4);tone(S[6]+.1,520,.05,1.0,{to:200,type:'sawtooth',a:.1});
 tone(S[7]+.08,660,.06,.3,{to:990,type:'triangle'});clink(w(8,'outside'),.06,.8);
 {const t=w(9,'opens')+.05;whoosh(t,.2,.3);thump(t+.28,.34);tone(w(9,"It's"),220,.09,.6,{to:110,type:'sawtooth',a:.02})}
 for(let k=0;k<5;k++)tone(S[9]+.05+k*.4,72,.26,.12,{to:48});                                                                                                                    // heartbeat
 [0,.3,.55,.85].forEach((k,i)=>whoosh(S[10]+.2+k,.16-.02*i,.2));tone(S[10]+.25,700,.05,1.2,{to:260,type:'triangle',a:.04});
 [0,.4,.8,1.15].forEach((k,i)=>tone(S[11]+.05+k,[523,659,784,988][i],.05,.7,{type:'triangle',a:.05}));
 [0,.25,.5,.8].forEach((k,i)=>tone(S[12]+.1+k,2093+i*330,.025,.35));{const t=w(13,'blacks');tone(w(13,'Then'),420,.09,1.0,{to:70,type:'triangle',a:.05});thump(t+.25,.26)}
 for(let k=0;k<5;k++)tone(S[13]+.08+k*.22,k%2?1500:1900,.05,.035,{type:'square'});                                                                                              // clock
 {const t=w(15,'opens');squeak(t,.06,620);clink(t+.18,.03,1.5)}
 [.12,.45,.82].forEach((k,i)=>{const t=S[15]+k;thump(t,.34-.05*i);[0,.03,.07].forEach(j=>hiss(t+j,.26,.05,{f:1600+j*9000,q:.7}));hiss(t+.05,.12,.3,{f:3800,q:.6})});
 {const t=S[16]+.3;whoosh(S[16]+.02,.14,.25);thump(t,.42);hiss(t+.03,.24,.6,{f:900,to:300,q:.5})}[.75,1.0].forEach(k=>squeak(S[16]+k,.035,500));
 [.2,.75].forEach(k=>squeak(S[17]+k,.045,520));{const t=w(18,'One');hiss(t,.16,.06,{f:2400,q:.8});tone(t,880,.07,.4,{to:330,type:'triangle'});[.35,.7].forEach(k=>tone(t+k,300,.05,.14,{to:220,type:'triangle'}))}
 {const t=w(19,'lights');hiss(t-.06,.16,.4,{f:4200,to:1800,q:.8,a:.01});hiss(w(19,'cigarette.')+.4,.07,.45,{f:900,to:500,q:.8,a:.12})}
 for(let k=0;k<6;k++){tone(S[19]+.05+k*.17,190-k*5,.07,.09,{to:130,type:'sawtooth'});tone(S[19]+.11+k*.17,140,.06,.09,{to:100,type:'sawtooth'})}thump(w(20,'spy.')-.25,.36);    // ha ha, finger
 thump(S[20]+.3,.2);[.5,.72,.94].forEach((k,i)=>squeak(S[20]+k,.045,480+i*120));
 squeak(S[21]+.12,.05,560);tone(w(22,'look,'),660,.05,.25,{to:880,type:'triangle'});
 [.1,.35,.6].forEach(k=>hiss(S[22]+k,.08,.07,{f:900,q:1}));{const t=w(23,'find')-.1;hiss(t,.16,.2,{f:1200,q:.6});thump(t+.1,.24);tone(t+.3,392,.06,.6,{to:196,type:'triangle'})}
 {const t=w(24,'certificate')-.15;hiss(t,.14,.16,{f:2200,to:900,q:.7});thump(t+.14,.26);[523,659,784,1047].forEach((f,i)=>tone(t+.2+i*.09,f,.05,.35,{type:'triangle'}))}
 whoosh(S[24]+.02,.14,.2);thump(S[24]+.22,.3);[.1,.6,1.1,1.6].forEach(k=>tone(S[25]+k,72,.26,.13,{to:48}));
 // walking bass; silent through the fire, the doors, the fall and the snow
 const m=n=>440*Math.pow(2,(n-69)/12),B=[45,40,45,40,50,45,50,45,47,42,47,42,40,47,45,40];
 for(let k=0,t=S[2];t<S[24]-.2;k++,t+=.44){if((t>S[5]-.1&&t<S[7])||(t>S[8]-.1&&t<S[17]))continue;const n=B[(k>>1)%16];k%2?[12,16,19].forEach(j=>tone(t,m(n+j),.018,.1,{type:'triangle'})):tone(t,m(n),.12,.3,{type:'triangle',to:m(n)*.985})}
 [45,52,57,60].forEach((n,i)=>tone(END-.95+i*.03,m(n),.07,.85,{type:'triangle',a:.02}));
}
