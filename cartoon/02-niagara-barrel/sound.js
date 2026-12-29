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
 S.forEach((t,i)=>i!=12&&drum(t,i==0||i==23?.4:.3));
 // water: a low roar whose weight follows the shot; [shot, loudness, brightness]
 [[1,.15,520],[9,.08,700],[10,.075,700],[11,.13,650],[12,.12,420],[13,.07,480],[14,.24,800],[15,.05,420],[23,.11,520]].forEach(([i,v,f])=>{const t=S[i-1],d=E(i)-t;hiss(t,v,.12,{f,to:f*1.15,q:.45,a:.08,h:d-.2});hiss(t,v*.35,.12,{f:f*4,to:f*4.5,q:.5,a:.1,h:d-.2})});
 [.1,.75,1.4].forEach(k=>tone(k,170,.06,.2,{to:120,type:'triangle'}));whoosh(1.7,.14,.6);
 hiss(w(2,'birthday.')-.05,.16,.5,{f:1300,to:2600,q:.8,a:.08});[0,.1,.2].forEach(k=>tone(S[1]+.12+k,900+k*2000,.03,.25));          // candles
 const cb=w(3,'broke.')-.25;clink(cb+.5,.1,1.1);clink(cb+.97,.06,1.1);clink(cb+1.3,.03,1.1);whoosh(cb-.35,.08,.15);                    // purse, coin
 tone(S[3]+.35,260,.05,.7,{to:420,type:'sawtooth',a:.08});tone(S[3]+.2,73,.12,1.2,{a:.2});hiss(S[3]+.1,.04,.6,{f:500,to:900,q:2,a:.4,h:.5}); // door creak, wind
 for(let k=0;k<3;k++){const t=S[4]+.19+k*.62;if(t<S[5]-.05){tone(t,240,.24,.14,{to:150});clink(t,.05,.7)}}                            // hammer
 [0,.09,.18,.27].forEach((k,j)=>{clink(w(6,'iron,')+k+.1,.05,.6+j*.08)});tone(w(6,'mattress.'),130,.12,.2,{to:85});const an=w(6,'anvil');whoosh(an,.1,.25);tone(an+.3,80,.42,.5,{to:36,sl:.15});clink(an+.3,.13,.45); // hoops, mattress, anvil
 const mew=(t,v,a,b,e)=>{tone(t,a,v,e,{to:b,type:'sawtooth',a:.05,h:.08});tone(t,a*2.02,v*.4,e,{to:b*2,type:'triangle',a:.05,h:.08})};mew(w(7,'cat.')+.12,.045,620,460,.28);
 hiss(S[7]+.35,.14,.4,{f:2600,to:1500,q:.8,a:.03,h:.1});mew(S[7]+.9,.045,380,300,.3);[.12,.65].forEach(k=>tone(S[7]+k,1250,.03,.06,{to:1900}));  // wet shake
 for(let k=0;k<3;k++){hiss(S[8]+.25+k*.92,.09,.3,{f:700,to:380,q:1,a:.08});tone(S[8]+.2+k*.92,190,.035,.12,{to:140,type:'sawtooth'})}      // oars
 for(let k=0;k<4;k++){const t=S[9]+.1+k*.42;if(t<w(10,'push')-.1)hiss(t,.1,.12,{f:k%2?1500:900,to:k%2?900:1700,q:1.6,a:.09})}
 tone(w(10,'cork,'),420,.2,.09,{to:900});tone(w(10,'cork,')+.02,140,.2,.12,{to:80});whoosh(w(10,'let'),.09,.4);
 [.1,.5,.9].forEach(k=>{hiss(S[10]+k,.16,.35,{f:900,to:420,q:.7,a:.05});tone(S[10]+k+.05,110,.16,.18,{to:62})});
 [.1,.42,.8,1.15,1.5].forEach((k,i)=>{tone(S[11]+k,130-8*i,.2,.15,{to:58});hiss(S[11]+k,.08,.18,{f:600,q:.8})});
 tone(S[12]+.1,520,.03,1.0,{to:640,type:'triangle',a:.3});[.45,.72,.95].forEach(k=>tone(S[12]+k,210,.05,.12,{to:160,type:'sawtooth'}));             // teeter
 tone(S[13],880,.07,1.45,{to:190,type:'triangle',a:.05});tone(S[13]+1.47,70,.36,.6,{to:32,sl:.2});hiss(S[13]+1.47,.22,.5,{f:900,to:300,q:.4});           // fall, hit
 [0,.75].forEach(k=>{tone(S[14]+.5+k*1,58,.16,.12,{to:45});tone(S[14]+.68+k*1,52,.12,.12,{to:42})});                                                   // heartbeat
 for(let k=0;k<7;k++)hiss(S[15]+.06+k*.205,.1,.09,{f:k%2?2400:1700,to:k%2?1700:2500,q:1.5,a:.05});
 tone(S[16]+.05,300,.16,.12,{to:900});[0,4,7,12].forEach((n,i)=>tone(S[16]+.1+i*.05,392*Math.pow(2,n/12),.045,.6,{type:'triangle'}));hiss(S[16]+.15,.05,.5,{f:1300,q:.5,a:.1,h:.2});
 [.55,1.0,1.4].forEach(k=>hiss(S[1]+k,.05,.12,{f:2600+k*300,q:1.4,a:.04}));[.15,.62,1.09].forEach(k=>step(S[17]+k,.07));
 tone(S[17]+.15,700,.03,.3,{to:500,type:'triangle'});whoosh(w(18,"Don't")-.1,.12,.18);
 for(let k=0;k<9;k++)clink(S[18]+.05+k*.13,.035,1+.09*(k%4));
 for(let k=0;k<10;k++){const t=S[19]+.02+k*.205;if(t<S[20]-.06)step(t,.18)}
 clink(S[20]+.5,.05,1.2);for(let k=0;k<6;k++)tone(w(21,'For')-.1+k/6,k%2?1200:1500,.04,.04);
 hiss(S[21]+.2,.09,.8,{f:420,to:600,q:2,a:.5,h:.6});
 tone(w(24,'easy')+.3,660,.05,.12,{to:990,type:'triangle'});clink(w(24,'easy')+.75,.07,1.3);
 // light bass line under the story; silent from the edge until she is found alive, and for the empty chair
 const m=n=>440*Math.pow(2,(n-69)/12),B=[43,38,43,38,48,43,48,43,45,40,45,40,38,45,43,38];
 for(let k=0,t=S[2];t<S[22];k++,t+=.46){if((t>S[11]+1&&t<S[16])||(t>S[21]-.2))continue;const n=B[(k>>1)%16];k%2?[12,16,19].forEach(j=>tone(t,m(n+j),.018,.1,{type:'triangle'})):tone(t,m(n),.12,.3,{type:'triangle',to:m(n)*.985})}
 [43,50,55,59].forEach((n,i)=>tone(END-1.0+i*.03,m(n),.07,.9,{type:'triangle',a:.02}));
}
