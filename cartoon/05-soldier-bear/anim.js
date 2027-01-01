const FPS=12,cuts=SHOTS.map((_,i)=>Math.round(TIMES[i].a*FPS)),TOTAL=END,WIPE=[2,14,25];
// camera shake: gentle while falling, hard on hits
const SHK=(i,s,f)=>{const a=i==0?4:i==1?6:i==7&&s>.34&&s<.7?16:i==8?4:i==13&&s>wt('screams.')-.08?8:i==16&&s>=wt('soldier.')&&s<wt('soldier.')+.2?12:i==18?4:i==24&&s>wt('puts')-.05&&s<wt('puts')+.2?12:0;return a?[a*Math.sin(f*2.4),a*Math.cos(f*3.1)]:[0,0]};
function frame(f){const i=cuts.filter(c=>c<=f).length-1,s=(f-cuts[i])/FPS,n=(cuts[i+1]??TOTAL*FPS)-cuts[i],u=(f-cuts[i])/n;SEED=1+Math.floor(f/3)%4;WT=TIMES[i].w;
 let[z,px]=SHOTS[i].cam(u);z*=1+(i?.03*Math.pow(1-cl(s/.25),2):0);const sh=SHK(i,s,f);
 const l=SHOTS[i].f(s,u).flat(9).filter(q=>q.p&&q.p.length).map(q=>{const d=q.d??1,k=1+(z-1)*(.4+.6*d);return{...q,w:q.w*k,p:q.p.map(([x,y])=>[540+(x-540)*k+px*d+sh[0],900+(y-900)*k+sh[1]])}});
 const c=f-cuts[i],e=cuts[i]+n-f,w=k=>{const x=-1500+k*2700;return P([[x,-60],[x+1300,-60],[x+1180,500],[x+1330,1000],[x+1160,1500],[x+1280,1990],[x-120,1990],[x+20,1400],[x-140,900],[x+10,400]],C.ink,8)};
 if(WIPE.includes(i+1)&&e<=2)l.push(w(e==2?.18:.42));if(WIPE.includes(i)&&c<2)l.push(w(c==0?.62:.85));return draw(l)}
