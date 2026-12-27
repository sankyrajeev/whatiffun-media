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
 const S=SHOTS.map(s=>s.a);
 S.forEach((t,i)=>drum(t,i==0||i==21?.42:.32));
 // 2 hammer, 3 footsteps, 4 shove
 for(let k=0;k<4;k++){const t=S[1]+k*.76+.55;if(t<S[2]-.05){tone(t,310,.13,.07,{to:190});hiss(t,.12,.05,{f:1700})}}
 for(let k=0;k<5;k++)step(S[2]+.12+k*.476);
 whoosh(S[3]+.2,.16,.2);tone(S[3]+.4,150,.2,.16,{to:62});tone(S[3]+.5,300,.045,1.2,{to:900,type:'triangle',a:.05});
 [0,.6,1.2].forEach(k=>tone(S[4]+.3+k,1900,.02,.09));                        // price tag
 for(let k=0;k<5;k++)step(S[5]+.1+k*.449,.08);
 whoosh(S[6]+1.8,.13,.16);[2.35,2.42].forEach(k=>step(S[6]+k,.13));          // point, heels
 [1.02,1.92,.28].forEach(k=>tone(S[7]+k,760,.035,.09,{to:980,type:'triangle'})); // eyes
 for(let k=0;k<5;k++){step(S[8]+.0+k*.5+.02,.17);step(S[8]+k*.5+.05,.1)}
 clink(S[9]+.42,.11);clink(S[9]+.45,.06,1.13);hiss(S[9]+.5,.07,.9,{f:5200,q:.6});  // beer
 hiss(S[10]+.12,.13,.4,{f:240,to:520,q:5,a:.08});tone(S[10]+.62,84,.24,.3,{to:50});  // doors
 tone(S[11]+.95,420,.16,.1,{to:1250,type:'triangle'});tone(S[11]+1.05,2600,.04,.3);   // monocle
 [.1,.5,.9,1.3].forEach(k=>[0,.05,.1].forEach(j=>tone(S[12]+k+j,1180,.018,.04)));     // line ringing, then cut
 hiss(S[12]+1.7,.2,.12,{f:3200,q:.7});tone(S[12]+1.7,210,.15,.14,{to:70,type:'sawtooth'});tone(S[12]+1.95,440,.03,.9,{type:'square',h:.05});
 [[.6,0],[.95,1],[1.12,2],[2.35,0],[2.66,1],[2.83,2]].forEach(([k,j])=>clink(S[13]+k,.05,1.25+j*.12));whoosh(S[13],.07);whoosh(S[13]+1.75,.07);
 for(let k=0;k<16;k++)hiss(S[14]+.1+k*.2,.03+.02*(k%3),.11,{f:2600+500*(k%4),to:3600,q:2.2,a:.03});   // pen
 whoosh(S[15]+.12,.13,.18);tone(S[15]+.45,160,.1,.1,{to:80});
 for(let k=0;k<4;k++)tone(S[16]+.1+k*.5,k%2?1500:1900,.05,.03);tone(S[16]+1.45,2400,.03,.3,{to:3000}); // clock, spider
 [.5,1.15,1.7,2.15,2.5,2.8,3.05,3.28,3.48].forEach((k,i)=>hiss(S[17]+k,.1+i*.004,.17,{f:620,to:300,q:.8}));[620,780,930].forEach(f=>tone(S[17]+.95,f,.03,.35,{a:.05,h:.35,type:'triangle'}));
 for(let k=0;k<9;k++)hiss(S[18]+.5+k*.21+(k%3)*.05,.035,.09,{f:3400+300*(k%3),q:1.6,a:.03});tone(S[18]+.35,300,.04,.25,{to:240,type:'triangle'}); // whisper
 tone(S[19]+.02,240,.12,.6,{type:'triangle'});tone(S[19]+.02,363,.06,.5,{type:'triangle'});hiss(S[19]+1.0,.075,.7,{f:1100,q:.5,a:.35,h:.6});hiss(S[19]+1.1,.05,.6,{f:2100,q:.7,a:.3,h:.6});
 [.95,1.1,1.35,1.55,1.75].forEach(k=>whoosh(S[19]+k,.03,.12));
 [.85,1.25].forEach((k,i)=>tone(S[20]+k,520+i*180,.05,.12,{to:880+i*200,type:'triangle'}));
 [1.87,1.95].forEach(k=>{step(S[21]+k,.2);tone(S[21]+k,900,.03,.04)});whoosh(S[21]+1.75,.1,.12);
 // quiet low oom-pah under the caper, silent for the last two lines
 const m=n=>440*Math.pow(2,(n-69)/12),B=[45,40,45,40,43,38,43,38,41,36,41,36,40,35,40,44];
 for(let k=0,t=S[4];t<S[18]-.3;k++,t+=.5){const n=B[(k>>1)%16];if(t>S[15]&&t<S[17])continue;k%2?[12,15,19].forEach(j=>tone(t,m(n+j+(n==40?(j==15?1:0):0)),.012,.1,{type:'triangle'})):tone(t,m(n),.085,.3,{type:'triangle',to:m(n)*.985})}
 [45,52,57,60].forEach((n,i)=>tone(58.95+i*.03,m(n),.075,1.0,{type:'triangle',a:.02}));tone(58.95,55,.25,.9,{to:50});
}
