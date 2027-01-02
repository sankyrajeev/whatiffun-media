const FPS=12,cuts=SHOTS.map((_,i)=>Math.round(TIMES[i].a*FPS)),TOTAL=END,WIPE=[2,14,22];
// camera shake: gentle while falling, hard on hits
const SHK=(i,s,f)=>{const hit=(w,d=.25)=>s>=wt(w,99)-.05&&s<wt(w,99)+d;const a=i==0?3:i==3?4:i==7?(hit('breaks',.45)?16:3):i==9&&hit('first.')?10:i==10?6:i==12&&hit('he',.5)?10:i==17?(s<.3?10:0):i==22&&hit('banned')?16:i==24?7:0;return a?[a*Math.sin(f*2.4),a*Math.cos(f*3.1)]:[0,0]};
function frame(f){const i=cuts.filter(c=>c<=f).length-1,s=(f-cuts[i])/FPS,n=(cuts[i+1]??TOTAL*FPS)-cuts[i],u=(f-cuts[i])/n;SEED=1+Math.floor(f/3)%4;WT=TIMES[i].w;
 let[z,px]=SHOTS[i].cam(u);z*=1+(i?.03*Math.pow(1-cl(s/.25),2):0);const sh=SHK(i,s,f);
 const l=SHOTS[i].f(s,u).flat(9).filter(q=>q.p&&q.p.length).map(q=>{const d=q.d??1,k=1+(z-1)*(.4+.6*d);return{...q,w:q.w*k,p:q.p.map(([x,y])=>[540+(x-540)*k+px*d+sh[0],900+(y-900)*k+sh[1]])}});
 const c=f-cuts[i],e=cuts[i]+n-f,w=k=>{const x=-1500+k*2700;return P([[x,-60],[x+1300,-60],[x+1180,500],[x+1330,1000],[x+1160,1500],[x+1280,1990],[x-120,1990],[x+20,1400],[x-140,900],[x+10,400]],C.ink,8)};
 if(WIPE.includes(i+1)&&e<=2)l.push(w(e==2?.18:.42));if(WIPE.includes(i)&&c<2)l.push(w(c==0?.62:.85));return draw(l)}
