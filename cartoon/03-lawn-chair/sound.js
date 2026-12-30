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
 S.forEach((t,i)=>i!=15&&drum(t,i==0||i==23?.4:.3));
 // high wind: [shot, loudness, brightness]
 [[1,.09,520],[2,.05,340],[12,.13,800],[13,.12,900],[14,.06,600],[15,.09,700],[16,.05,420],[17,.06,520]].forEach(([i,v,f])=>{const t=S[i-1],d=E(i)-t;hiss(t,v,.12,{f,to:f*1.3,q:1.3,a:.1,h:d-.25})});
 const creak=(t,v=.05,f=300)=>tone(t,f,v,.22,{to:f*1.35,type:'sawtooth',a:.05});
 const pop=(t,v=.34)=>{hiss(t,v,.07,{f:1900,q:.5});tone(t,520,v*.8,.1,{to:90})};
 const squeak=(t,v=.05,f=700)=>tone(t,f,v,.12,{to:f*1.6,type:'triangle',a:.02});
 hiss(S[0]+.1,.2,1.0,{f:300,to:900,q:.6,a:.7,h:.3});tone(S[0]+.2,190,.05,1.6,{to:120,type:'sawtooth',a:.5});creak(S[0]+1.0,.05,340);creak(S[0]+2.0,.04,280);        // jet passes, chair creaks
 hiss(S[1]+.05,.05,.35,{f:3200,q:2,a:.05,h:.1});tone(S[1]+.45,700,.09,.25,{to:1100,type:'triangle'});tone(S[1]+.8,560,.07,.2,{to:900,type:'triangle'});                // radio hiss, double take
 {const t=S[2],d=E(3)-t;tone(t,58,.055,.15,{type:'sawtooth',a:.1,h:d-.3,to:66,sl:d});hiss(t,.035,.1,{f:260,q:.7,a:.1,h:d-.25});[0,.16].forEach(k=>[277,349].forEach(f=>tone(w(3,'truck.')-.05+k*1.6,f,.045,.12,{type:'square',h:.08})))} // engine, horn
 whoosh(S[3]+.25,.1,.5);whoosh(S[3]+.95,.09,.4);tone(S[3]+.1,320,.03,1.1,{to:520,type:'triangle',a:.4});                                                                 // toy plane
 squeak(w(5,'weak')-.15,.06,520);tone(w(5,'pilot.')-.1,160,.12,.4,{type:'square',h:.12,to:150});hiss(w(5,'pilot.')-.1,.12,.08,{f:900});                                  // buzzer
 {const t=w(6,'buys')-.07;clink(t,.12,.6);tone(t,120,.3,.2,{to:60});clink(t+.3,.05,1.4);[.2,.5,.9].forEach(k=>tone(S[5]+k,2600+k*300,.02,.08,{to:3100}))}                   // chair lands, birds
 for(let k=0;k<14;k++)squeak(S[6]+.06+k*.1,.045,420+k*45);
 [w(8,'sandwiches,')+.12,w(8,'radio,')+.08,w(8,'gun.')-.17].forEach((t,i)=>{tone(t,[130,170,110][i],.26,.16,{to:70});i&&clink(t,.07,.7+.3*i)});
 [0,.13,.27,.42,.55].forEach(k=>hiss(S[8]+.06+k,.09,.08,{f:k%.2<.1?2600:2000,q:1.5,a:.02}));pop(w(9,'pop')+.05,.26);tone(w(9,'pop')+.15,700,.05,.5,{to:260,type:'triangle'});  // chalk, pop
 creak(S[9]+.4,.05,260);creak(S[9]+1.3,.045,300);[.3,.9,1.5].forEach(k=>tone(S[9]+k,2500,.02,.08,{to:3000}));
 {const t=w(11,'snaps.')-.02;[.05,.18,.29,.38].forEach(k=>k<t-S[10]&&creak(S[10]+k,.07,240+k*700));hiss(t,.42,.12,{f:1500,q:.5});tone(t,190,.36,.3,{to:52});whoosh(t+.05,.16,.4)}
 {const t=w(12,'He')-.05;creak(S[11]+.2,.06,320);creak(S[11]+.55,.06,380);hiss(t,.3,1.0,{f:400,to:2600,q:.7,a:.15,h:.3});tone(t,150,.12,1.1,{to:900,type:'sawtooth',a:.1})}
 for(let k=0;k<16;k++)tone(S[12]+.1+k*.075,k%2?1700:1950,.035,.03,{type:'square'});tone(w(13,'thin.'),420,.05,.5,{to:300,type:'triangle',a:.1});                              // teeth
 {const c=w(14,'Seven');[w(14,'one.'),w(14,'Two.'),c,c+.13,c+.26,c+.39,c+.52].forEach((t,i)=>pop(t,i<2?.36:.28))}
 tone(S[14]+.5,900,.07,1.0,{to:180,type:'triangle',a:.04});tone(S[14]+.45,300,.08,.1,{to:200});
 tone(S[15]+.1,196,.05,1.3,{type:'triangle',a:.4});creak(S[15]+.8,.03,240);
 tone(S[16]+.1,560,.045,1.2,{to:260,type:'triangle',a:.2});{const t=w(17,'power')-.05;tone(t,90,.34,.4,{to:40});for(let k=0;k<9;k++){hiss(t+k*.09,.2-.012*k,.06,{f:2400+(k%3)*900,q:.8});tone(t+k*.09,120,.12-.008*k,.05,{type:'sawtooth'})}} // zap
 {const t=w(18,'dark')-.05;hiss(S[17]+.05,.03,.1,{f:2200,q:.6,a:.05,h:Math.max(.05,t-S[17]-.2)});tone(t,420,.16,.5,{to:44,type:'sawtooth'});tone(t,90,.24,.3,{to:42});squeak(w(18,'twenty')+.1,.07,520)}                        // power dies
 [0,.17,.34,.51].forEach(k=>clink(S[18]+.06+k,.05,.55));tone(S[18]+.98,110,.32,.18,{to:52});tone(S[18]+1.15,660,.05,.35,{to:990,type:'triangle'});
 [0,.45,.9].forEach(k=>{if(S[19]+k<S[20]-.3){tone(S[19]+k,620,.05,.2,{to:840,type:'square',a:.03});tone(S[19]+k+.22,840,.05,.2,{to:620,type:'square',a:.03})}});[.2,.65].forEach(k=>clink(S[19]+k,.06,1.2));
 {const t=w(21,'Fifteen')-.1;hiss(t,.2,.16,{f:1500,to:700,q:.7});tone(t+.08,100,.36,.35,{to:45});clink(t+.12,.1,1)}
 [.02,.25,.5].forEach(k=>whoosh(S[21]+k,.1,.14));[.35,1.0].forEach(k=>{hiss(S[21]+k,.2,.09,{f:4200,q:.6});tone(S[21]+k+.05,2400,.02,.4,{to:5200})});
 tone(w(23,'around."')+.32,660,.06,.14,{to:990,type:'triangle'});
 creak(S[23]+.25,.05,300);creak(S[23]+.95,.045,260);tone(S[23]+.5,2500,.02,.08,{to:3000});
 // walking bass; silent while the rope goes, up in the cold and in the lines
 const m=n=>440*Math.pow(2,(n-69)/12),B=[45,40,45,40,50,45,50,45,47,42,47,42,40,47,45,40];
 for(let k=0,t=S[2];t<END-1.2;k++,t+=.44){if((t>S[10]-.1&&t<S[13])||(t>S[14]&&t<S[17])||(t>S[22]-.1&&t<S[23]))continue;const n=B[(k>>1)%16];k%2?[12,16,19].forEach(j=>tone(t,m(n+j),.018,.1,{type:'triangle'})):tone(t,m(n),.12,.3,{type:'triangle',to:m(n)*.985})}
 [45,52,57,61].forEach((n,i)=>tone(END-1.0+i*.03,m(n),.07,.9,{type:'triangle',a:.02}));
}