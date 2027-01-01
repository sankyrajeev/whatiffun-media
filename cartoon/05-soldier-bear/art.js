// Ink cartoon art kit: every shape is a list of points; outlines are drawn as uneven filled ink, no images, no filters.
const C={ink:'#1C1420',paper:'#F8ECD2',plum:'#5B2C5E',olive:'#7F8745',brown:'#8F4F2D',skin:'#E8AE7C',fire:'#F2762E',mint:'#58C2A6'};
let SEED=1;
const hash=n=>{const s=Math.sin(n*127.1+SEED*311.7)*43758.5453;return s-Math.floor(s)};
const noise=x=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return hash(i)*(1-u)+hash(i+1)*u};
const pts=s=>Array.isArray(s)?s:s.trim().split(/\s+/).map(a=>a.split(',').map(Number));
function curve(p,closed){const o=[],n=p.length;for(let i=0;i<(closed?n:n-1);i++){const g=k=>closed?p[(k+n)%n]:p[Math.max(0,Math.min(n-1,k))];
 const[a,b,c,d]=[g(i-1),g(i),g(i+1),g(i+2)];for(let j=0;j<7;j++){const t=j/7,h=t*t,q=h*t;o.push([0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*h+(3*b[k]-a[k]-3*c[k]+d[k])*q)))}}if(!closed)o.push(p[n-1]);return o}
// P filled+outlined shape, S smooth version, K solid ink shape, F fill without outline, L tapered ink line
const P=(s,f,w=7)=>({p:pts(s),f,w,c:1}),S=(s,f,w=7)=>({p:curve(pts(s),1),f,w,c:1}),K=(s,sm)=>({p:sm?curve(pts(s),1):pts(s),f:C.ink,w:0,c:1}),
N=(s,f)=>[{p:pts(s),f,w:0,c:1},{p:pts(s),w:8,c:0}],F=(s,f)=>({p:pts(s),f,w:0,c:1}),L=(s,w=6,sm)=>({p:sm?curve(pts(s)):pts(s),w,c:0});
const ell=(x,y,a,b=a,n=18)=>Array.from({length:n},(_,i)=>[x+a*Math.cos(i/n*6.2832),y+b*Math.sin(i/n*6.2832)]);
const O=(x,y,a,b,f,w=6)=>({p:ell(x,y,a,b),f,w,c:1});
function T(l,{x=0,y=0,s=1,sx=1,r=0}){const c=Math.cos(r),n=Math.sin(r);return [l].flat(9).map(i=>({...i,w:i.w*s,p:i.p.map(([a,b])=>{a*=s*sx;b*=s;return[x+a*c-b*n,y+a*n+b*c]})}))}
// true long shadow: every filled shape projected on the ground
const shadow=(l,kx=1.05,ky=.2,f=C.ink)=>l.flat(9).filter(i=>i.c&&(i.w||i.f==C.ink)).map(i=>({c:1,w:0,f,p:i.p.map(([a,b])=>[a-b*kx,b*ky])}));
function resample(p,closed,step){const o=[],n=p.length;for(let i=0;i<(closed?n:n-1);i++){const a=p[i],b=p[(i+1)%n],d=Math.hypot(b[0]-a[0],b[1]-a[1]),k=Math.max(1,Math.round(d/step));for(let j=0;j<k;j++)o.push([a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k])}if(!closed)o.push(p[n-1]);return o}
const D=p=>'M'+p.map(a=>a[0].toFixed(1)+' '+a[1].toFixed(1)).join('L');
let uid=0;
function ink(it){const{c,w}=it,p=resample(it.p,c,Math.max(9,w*2.2)),n=p.length,A=[],B=[],k0=(++uid%97)*7.3;
 for(let i=0;i<n;i++){const a=c?p[(i-1+n)%n]:p[Math.max(0,i-1)],b=c?p[(i+1)%n]:p[Math.min(n-1,i+1)];
  let tx=b[0]-a[0],ty=b[1]-a[1],l=Math.hypot(tx,ty)||1;const nx=ty/l,ny=-tx/l;
  let h=w*.5*(.62+.85*noise(i*.33+k0));if(c){let dir=(nx*.6+ny*.8);h*=1+.28*dir*it.o}else h*=Math.min(1,.18+2.6*Math.min(i,n-1-i)/n);
  const j=(noise(i*.5+k0+50)-.5)*w*.35;A.push([p[i][0]+nx*(h+j),p[i][1]+ny*(h+j)]);B.push([p[i][0]-nx*(h-j),p[i][1]-ny*(h-j)])}
 return c?D(A)+'Z'+D(B)+'Z':D(A.concat(B.reverse()))+'Z'}
function area(p){let s=0;p.forEach((a,i)=>{const b=p[(i+1)%p.length];s+=a[0]*b[1]-b[0]*a[1]});return s}
function draw(list){uid=0;return list.flat(9).map(i=>{let s='';if(i.f)s+=`<path d="${D(i.p)}Z" fill="${i.f}"/>`;if(i.w){i.o=i.c?Math.sign(area(i.p)):1;s+=`<path d="${ink(i)}" fill="${i.lc||C.ink}" fill-rule="evenodd"/>`}return s}).join('')}

// ---------- parts
const rad=a=>a*Math.PI/180;
// arm: shoulder x,y; upper and lower angles in degrees (0 = down, + = towards +x)
function arm(x,y,a,b,{f,cuff,glove=C.skin,u=125,l=115,w=30,hand='fist',cw=8,hs=1}){a=rad(a);b=rad(b);const e=[x+Math.sin(a)*u,y+Math.cos(a)*u],h=[e[0]+Math.sin(b)*l,e[1]+Math.cos(b)*l];
 const q=(p,g,d)=>[p[0]+Math.cos(g)*d,p[1]-Math.sin(g)*d],m=(a+b)/2;
 const sl=[q([x,y],a,-w),q(e,m,-w*.92),q(h,b,-w*.86),q(h,b,w*.86),q(e,m,w*.92),q([x,y],a,w)];
 const loc=(s,z=hs)=>pts(s).map(([i,j])=>[i*z,j*z]).map(([i,j])=>[h[0]+Math.cos(b)*i+Math.sin(b)*j,h[1]-Math.sin(b)*i+Math.cos(b)*j]);
 const H={fist:[P(loc('-22,-6 22,-6 27,26 14,44 -14,45 -27,24'),glove,6),L(loc('-8,24 -7,42'),4),L(loc('7,24 8,41'),4)],
  point:[P(loc('-22,-6 22,-6 26,22 14,36 7,38 6,86 -8,86 -9,38 -24,24'),glove,6),L(loc('8,18 20,30'),4)],
  open:[P(loc('-20,-6 20,-6 27,22 38,44 27,48 18,38 15,68 4,70 1,46 -5,70 -16,67 -14,42 -26,56 -33,48 -25,20'),glove,6)]}[hand];
 return [H,P(sl,f,cw),cuff?P(loc(`${-w*.98},-34 ${w*.98},-34 ${w*.98},2 ${-w*.98},2`,1),cuff,6):[],K([q(e,m,w*.9),q(h,b,w*.8),q([h[0]-Math.sin(b)*l*.75,h[1]-Math.cos(b)*l*.75],b,w*.35)])]}
function eye(x,y,w,h,{look=0,lid=.25,m=1}={}){const p=[[x-w,y+h*.15],[x-w*.5,y-h],[x+w*.45,y-h*.95],[x+w,y],[x+w*.4,y+h*.8],[x-w*.5,y+h*.75]].map(a=>[m<0?2*x-a[0]:a[0],a[1]]),r=h*.78;
 if(lid>=1)return[{p,f:C.skin,w:0,c:1},L([[x-w-2,y+h*.1],[x-w*.45,y+h*.62],[x+w*.45,y+h*.62],[x+w+2,y+h*.05]],11)];
 return [P(p,C.paper,5),{...O(x+look*w*.5,y+h*.02,r*.72,r*.95,C.ink,0)},K([[x-w-3,y-h*1.35],[x+w+3,y-h*1.35],[x+w+2,y-h*(1-lid*1.6)],[x-w-2,y-h*(1-lid*1.6)]])]}
const brow=(x,y,w,t,h=13,f=C.ink)=>P([[x-w,y+t],[x+w,y-t],[x+w*.85,y-t-h],[x-w*.8,y+t-h*1.3]],f,f==C.ink?2:5);
const at=(h,x,y,s=1,r=0,sx=1)=>T(h,{x,y,s,r,sx});
const R=(x,y,w,h,f,o=8)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,o),FR=(x,y,w,h,f)=>F([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f);
const line=(s,w,c,sm)=>({...L(s,w,sm),lc:c}),bg=f=>FR(-300,-300,1700,2600,f);


const cloud=(x,y,s,f=C.paper,w=9)=>at(S('-120,40 -150,-20 -90,-80 -20,-70 30,-120 110,-90 130,-20 170,20 110,70 0,60',f,w),x,y,s);
const mod=(a,b)=>((a%b)+b)%b;
const spark=(x,y,r,n=6,a0=0)=>Array.from({length:n},(_,i)=>{const a=a0+i*6.283/n;return L([[x+Math.cos(a)*r*.5,y+Math.sin(a)*r*.5],[x+Math.cos(a)*r,y+Math.sin(a)*r]],11)});
const burst=(x,y,r,f=C.fire,n=9,a0=0)=>P(Array.from({length:n*2},(_,i)=>{const a=a0+i*Math.PI/n,k=i%2?r*.55:r*(1+.15*Math.sin(i*5));return[x+Math.cos(a)*k,y+Math.sin(a)*k]}),f,8);
// ---------- helpers
const rnd=(i,k)=>{const v=Math.sin(i*91.7+k*47.3+1.7)*9173.31;return v-Math.floor(v)};
const wide=(x,y,look=0,r=1)=>[P(ell(x,y,27*r,29*r,9),C.paper,7),O(x+look*12*r,y+3,9*r,11*r,C.ink,0)];
const bar=(a,b,w,f=C.olive,o=6)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,n=[(b[1]-a[1])/d*w/2,-(b[0]-a[0])/d*w/2];return P([[a[0]+n[0],a[1]+n[1]],[b[0]+n[0],b[1]+n[1]],[b[0]-n[0],b[1]-n[1]],[a[0]-n[0],a[1]-n[1]]],f,o)};
const star=(x,y,r,a=0,f=C.paper)=>F(Array.from({length:8},(_,i)=>{const k=i%2?r*.32:r,t=a+i*Math.PI/4;return[x+k*Math.cos(t),y+k*Math.sin(t)]}),f);
const stars=(s=0,n=40,y1=1500,sd=0)=>Array.from({length:n},(_,i)=>star(rnd(i,sd)*1260-90,rnd(i,sd+20)*(y1+60)-60,6+5*((i*7)%4)+2.5*Math.sin(s*3+i),i%2*.4));
const sun=(x,y,r,f=C.paper)=>F(ell(x,y,r,r,50),f);
const puff=(x,y,s,f=C.paper)=>S(ell(0,0,60,52,7).map(([a,b],i)=>[x+a*s*(1+.2*(i%2)),y+b*s]),f,8);
const ground=(y,f=C.brown,sd=0,a=14)=>P([[-300,y+20]].concat(Array.from({length:9},(_,i)=>[-150+i*180,y+a*Math.sin(i*1.9+sd)]),[[1400,y],[1400,2300],[-300,2300]]),f,10);
const rays=(x,y,s,f,n=12)=>Array.from({length:n},(_,i)=>{const q=6.283/n,a=i*q+s*.12;return F([[x,y],[x+1900*Math.cos(a),y+1900*Math.sin(a)],[x+1900*Math.cos(a+q/2),y+1900*Math.sin(a+q/2)]],f)});
const blast=(x,y,r,t,f=C.paper)=>{const q=Math.min(1,t/.18),k=Math.max(0,1-(t-.18)/.9);return t<0?[]:[[0,1,2,3,4].map(i=>puff(x+(i-2)*r*.42*(1+t*.5),y-r*(.3+.5*(i%2))*q-120*t,r/95*q*(.8+.25*(i%3)),C.ink)),k>.35?[burst(x,y-r*.35,r*q*k*1.1,C.fire,10,i0(t)),burst(x,y-r*.35,r*.6*q*k,f,9,1)]:[],[0,1,2,3,4,5].map(i=>{const a=-.4-i*.46,d=r*(.6+2.4*t);return t<.8?P(ell(x+Math.cos(a)*d,y+Math.sin(a)*d*1.3+900*t*t,11,9,5),C.ink,0):[]})]};
const i0=t=>Math.floor(t*12)*.6;
const mouths=(m,z=1)=>T(m==1?[P('-32,-46 32,-46 36,-4 18,14 -18,14 -36,-4',C.ink,5),F('-24,-43 24,-43 21,-32 -21,-32',C.paper),F('-20,8 -12,-8 12,-8 20,8',C.fire)]:m==2?[P('-38,-38 0,-30 38,-38 26,-8 0,0 -26,-8',C.paper,6),L('-32,-24 0,-18 32,-24',3)]:m==3?O(0,-20,12,14,C.ink,4):m==4?[P('-34,-38 34,-38 32,-8 -32,-8',C.paper,7),[-17,0,17].map(x=>L([[x,-38],[x,-8]],4)),L('-33,-23 33,-23',4)]:L('-22,-16 22,-20',8),{s:z});

// ---------- Wojtek. neck at 0,0
const beye=(x,y,{look=0,ly=0,lid=.15,big=0,m=1}={})=>{const w=big?31:25,h=big?31:21;if(lid>=1)return L([[x-w,y+6],[x-w*.4,y-9],[x+w*.4,y-9],[x+w,y+6]],12);
 return[P(ell(x,y,w,h,9),C.paper,7),O(x+look*w*.45,y+ly*h*.4,big?12:13,big?14:15,C.ink,0),F(ell(x+look*w*.45+4,y+ly*h*.4-6,4,4,6),C.paper),lid>.02?[F([[x-w-4,y-h-8],[x+w+4,y-h-8],[x+w+4,y-h+2*h*lid],[x-w-4,y-h+2*h*lid]],C.brown),L([[x-w-2,y-h+2*h*lid],[x+w+2,y-h+2*h*lid]],8)]:[]]};
const B={
 head(e={}){const{look=0,ly=0,lid=.15,b=0,mouth=0,big=0,ear=0,wet=0}=e,ey={look,ly,lid,big};return[
  [-1,1].map(m=>[P([[m*64,-238],[m*84,-300-ear*16],[m*126,-312-ear*16],[m*158,-280-ear*10],[m*156,-232],[m*122,-198]],C.brown,10),P([[m*88,-246],[m*102,-280-ear*12],[m*126,-284-ear*12],[m*136,-250],[m*116,-226]],C.skin,5)]),K('118,-316 130,-292 146,-300 140,-318'),
  P('-60,-276 60,-276 112,-240 134,-176 130,-120 158,-84 128,-70 136,-34 100,-28 66,20 -66,20 -100,-28 -136,-34 -128,-70 -158,-84 -130,-120 -134,-176 -112,-240',C.brown,11),
  K('60,-276 112,-240 134,-176 130,-120 158,-84 128,-70 136,-34 100,-28 66,20 36,20 84,-50 98,-120 96,-190'),
  beye(-52,-164,ey),beye(52,-164,ey),brow(-54,big?-216:-198,30,b,16),brow(54,big?-216:-198,30,-b,16),
  P('-46,-138 46,-138 84,-96 90,-40 56,4 -56,4 -90,-40 -84,-96',C.skin,9),
  mouth==1?[P('-54,-58 54,-58 58,-10 30,34 -30,34 -58,-10',C.ink,7),F('-46,-54 -28,-54 -36,-32',C.paper),F('46,-54 28,-54 36,-32',C.paper),P('-28,26 -18,2 18,2 28,26',C.fire,4)]:mouth==2?[L(curve([[-66,-62],[-44,-32],[0,-50],[44,-32],[66,-62]]),9),P('-22,-38 22,-38 18,-2 0,8 -18,-2',C.fire,6)]:mouth==3?[P('-62,-62 62,-62 50,-20 -50,-20',C.paper,7),[-30,-10,10,30].map(x=>L([[x,-60],[x,-22]],4))]:L(curve(mouth==4?[[-46,-22],[-24,-46],[0,-50],[24,-46],[46,-22]]:[[-52,-40],[-26,-28],[0,-50],[26,-28],[52,-40]]),9),
  L('0,-90 0,-50',8),P('-44,-136 44,-136 38,-104 0,-82 -38,-104',C.ink,6),F('-28,-129 4,-129 -4,-119 -24,-119',C.paper),[[-62,-56],[-54,-74],[62,-56],[54,-74]].map(([x,y])=>O(x,y,3,3,C.ink,0)),
  L('-20,-262 0,-236 20,-262',6),wet?[[-90,-226],[30,-250],[96,-130],[-120,-110]].map(([x,y],i)=>P([[x-9,y],[x,y-26],[x+9,y],[x,y+10]],C.mint,5)):[]]},
 // facing right
 side(e={}){const{look=.3,ly=0,lid=.15,b=0,mouth=0,big=0,ear=0}=e;return[
  P([[-40,-236],[-40,-296-ear*16],[0,-318-ear*16],[38,-290-ear*8],[40,-236]],C.brown,10),P([[-20,-240],[-20,-282-ear*12],[2,-294-ear*12],[22,-272],[22,-240]],C.skin,5),
  P('-70,30 -124,-70 -112,-180 -60,-244 10,-262 66,-238 104,-180 120,-146 116,-60 70,10 20,44',C.brown,11),K('-70,30 -124,-70 -118,-120 -70,-40 -10,10 20,44'),
  mouth==1?[P('84,-60 200,-66 196,-20 120,24 70,10',C.skin,9),P('96,-66 192,-70 180,-34 110,-20',C.ink,5),F('150,-70 178,-70 166,-48',C.paper)]:[],
  P(mouth==1?'96,-150 176,-146 214,-122 216,-80 196,-64 96,-62':'96,-150 176,-146 214,-122 216,-70 190,-30 110,-6 72,-40',C.skin,9),mouth==1?[]:L('206,-62 156,-50 118,-62',8,1),
  P('172,-150 216,-136 224,-106 200,-96 176,-116',C.ink,6),O(132,-80,3,3,C.ink,0),O(146,-94,3,3,C.ink,0),beye(44,-176,{look,ly,lid,big}),brow(46,big?-226:-211,30,-b*.7,15)]}};
// thick limb with a paw. angles as for arm(). pad=1 shows the pads
function limb(x,y,a,b,{u=130,l=120,w=50,pad=0,f=C.brown,foot=0,m=1,sh=1}={}){const A=rad(a),Bb=rad(b),e=[x+Math.sin(A)*u,y+Math.cos(A)*u],h=[e[0]+Math.sin(Bb)*l,e[1]+Math.cos(Bb)*l],q=(p,g,d)=>[p[0]+Math.cos(g)*d,p[1]-Math.sin(g)*d],M=(A+Bb)/2;
 const loc=s=>pts(s).map(([i,j])=>[i*m*w/50,j*w/50]).map(([i,j])=>[h[0]+Math.cos(Bb)*i+Math.sin(Bb)*j,h[1]-Math.sin(Bb)*i+Math.cos(Bb)*j]);
 const paw=foot?[P(loc('-54,-24 54,-24 62,20 100,40 104,70 -58,70 -64,20'),f,9),[30,58,86].map(i=>P(loc(`${i-9},52 ${i+9},52 ${i+8},80 ${i-4},80`),C.ink,2))]:[[-38,-13,13,38].map(i=>P(loc(`${i-9},44 ${i+9},44 ${i},${pad?86:80}`),pad?C.ink:C.paper,5)),P(loc('-50,-22 50,-22 62,20 48,58 18,66 -18,66 -48,58 -62,20'),f,9),pad?[P(loc('-26,-6 26,-6 30,18 0,30 -30,18'),C.skin,5),[-36,-12,12,36].map(i=>P(loc(`${i-9},34 ${i+9},34 ${i+7},52 ${i-7},52`),C.skin,4))]:[-18,18].map(i=>L(loc(`${i},36 ${i},62`),5))];
 return[foot?paw:[],P([q([x,y],A,-w*1.05),q(e,M,-w),q(h,Bb,-w*.95),q(h,Bb,w*.95),q(e,M,w),q([x,y],A,w*1.05)],f,9),sh?K([q(e,M,w*.95),q(h,Bb,w*.9),q([h[0]-Math.sin(Bb)*l*.75,h[1]-Math.cos(Bb)*l*.75],Bb,w*.4)]):[],foot?[]:paw,F(ell(...e,w*.8,w*.8,12),f)]}
const bbody=()=>[P('-84,-20 84,-20 150,30 196,160 204,330 160,470 90,510 -90,510 -160,470 -204,330 -196,160 -150,30',C.brown,11),K('84,-20 150,30 196,160 204,330 160,470 90,510 40,510 130,420 156,300 146,160'),P('-58,60 0,110 58,60 84,90 0,168 -84,90',C.skin,7),[[-90,250],[-50,330],[30,280],[60,380],[-100,400],[0,420]].map(([x,y])=>L([[x-13,y-10],[x,y+10],[x+13,y-10]],6))];
// whole bear from the front: o.la.. arm angles, o.ll.. leg angles, head options
const bear=(o={})=>[limb(-90,470,o.ll??-6,o.lk??0,{u:70,l:80,w:58,foot:1,m:-1}),limb(90,470,o.rl??6,o.rk??0,{u:70,l:80,w:58,foot:1}),o.behind?[limb(-150,80,o.la,o.lb,{pad:o.pad}),limb(150,80,o.ra,o.rb,{pad:o.pad})]:[],bbody(),o.hold||[],o.behind||o.noarm?[]:[limb(-150,80,o.la??-14,o.lb??8,{pad:o.pad}),limb(150,80,o.ra??14,o.rb??-8,{pad:o.pad})],at(B.head(o),0,-6,1.02,o.tilt||0),o.over||[]];
// upright from the side, facing right
const bearS=(o={})=>[limb(40,80,o.fa??40,o.fb??80,{pad:0}),limb(40,450,o.rl??14,o.rk??-8,{u:80,l:90,w:58,foot:1}),O(-166,400,36,34,C.brown,9),limb(-40,450,o.ll??-10,o.lk??-14,{u:80,l:90,w:58,foot:1}),P('-70,-20 60,-20 130,70 176,220 168,370 110,480 -90,490 -160,400 -166,220 -130,60',C.brown,11),K('-70,-20 -130,60 -166,220 -160,400 -90,490 -40,490 -110,390 -118,220 -84,70'),P('96,40 138,90 130,130 84,90',C.skin,6),[[-20,240],[20,330],[-50,370],[70,260]].map(([x,y])=>L([[x-13,y-10],[x,y+10],[x+13,y-10]],6)),at(B.side(o),0,-10,1.02,o.tilt||0),o.hold||[],limb(-10,90,o.la??36,o.lb??84,{})];
// the cub: same head, big on a small body
const cub=(o={})=>[limb(-34,140,-18,-4,{u:26,l:30,w:28,foot:1,m:-1}),limb(34,140,18,4,{u:26,l:30,w:28,foot:1}),P('-50,-20 50,-20 84,60 76,150 40,176 -40,176 -76,150 -84,60',C.brown,10),K('50,-20 84,60 76,150 40,176 20,176 54,130 58,60'),P('-32,24 0,50 32,24 46,42 0,84 -46,42',C.skin,6),o.noarm?[]:[limb(-62,30,o.la??-20,o.lb??6,{u:44,l:38,w:25,pad:o.pad}),limb(62,30,o.ra??20,o.rb??-6,{u:44,l:38,w:25,pad:o.pad})],at(B.head({big:1,lid:0,...o}),0,6,.84,o.tilt||0)];

// ---------- people. heads: chin near 0,20
const H={};
const beret=(f=C.olive,m=1)=>T([P('-76,-196 -84,-226 -40,-270 50,-276 116,-236 126,-196 84,-188 70,-204',f,8),K('50,-276 116,-236 126,-196 84,-188 92,-226'),P('-78,-206 74,-214 76,-190 -76,-182',C.ink,4),P('-44,-250 -20,-250 -18,-226 -32,-214 -46,-226',C.paper,5)],{sx:m});
const ears=(w,y=-112)=>[-1,1].map(m=>P([[m*(w-4),y-18],[m*(w+18),y-28],[m*(w+14),y+24],[m*(w-6),y+30]],C.skin,6));
const eyes=(e,x,y)=>e.shut?[-1,1].map(m=>L([[m*(x-20),y+5],[m*x,y-9],[m*(x+20),y+5]],8)):e.big?[wide(-x,y,e.look||0),wide(x,y,e.look||0)]:[eye(-x,y,20,13,{look:e.look,lid:e.lid??.12}),eye(x,y,20,13,{look:e.look,lid:e.lid??.12,m:-1})];
const brows=(e,x,y,f)=>[brow(-x,y-(e.big?20:0),25,e.b??2,13,f),brow(x,y-(e.big?20:0),25,-(e.b??2),13,f)];
// Stan: long thin face, moustache
H.stan=(e={})=>{const g=e.old?C.paper:C.ink;return[ears(56),P('-54,-206 54,-206 62,-120 50,-24 20,34 -20,34 -50,-24 -62,-120',C.skin,9),K('54,-206 62,-120 50,-24 20,34 8,30 32,-30 44,-120'),[-1,1].map(m=>P([[m*52,-196],[m*64,-190],[m*60,-120],[m*48,-140]],g,4)),eyes(e,26,-126),brows(e,27,-156,g),e.old?[L('-50,-96 -36,-88',5),L('50,-96 36,-88',5),L('-24,-178 24,-178',5)]:[],
 at(mouths(e.mouth||0,.72),0,18),N('8,-122 24,-54 0,-38 -24,-54 -8,-122',C.skin),P('0,-44 -26,-46 -62,-22 -40,-18 0,-26 40,-18 62,-22 26,-46',g,6),e.old?cap(C.plum):e.hat===0?[]:beret()]};
// Bolek: wide, square, stubble
H.bolek=(e={})=>[ears(82,-100),P('-78,-196 78,-196 88,-100 84,-14 48,28 -48,28 -84,-14 -88,-100',C.skin,9),K('78,-196 88,-100 84,-14 48,28 28,24 64,-24 70,-100'),e.old?P('-88,-90 -60,-60 60,-60 88,-90 92,0 50,56 -50,56 -92,0',C.paper,8):[[-56,-10],[-44,6],[-60,-28],[48,8],[58,-10],[-28,14],[30,18]].map(([x,y])=>L([[x,y],[x+4,y+9]],4)),eyes(e,36,-112),brows(e,37,-144,e.old?C.paper:C.brown),N('16,-104 30,-58 0,-44 -30,-58 -16,-104',C.skin),at(mouths(e.mouth||0,.95),0,14),e.old?cap(C.mint,1.25):e.hat===0?P('-82,-188 -70,-232 0,-244 70,-232 82,-188 30,-200 -30,-200',C.brown,7):at(beret(C.olive,-1),0,46,1.22)];
const cap=(f,k=1)=>T([P('-74,-190 -80,-226 -40,-252 40,-252 82,-222 76,-190',f,8),K('40,-252 82,-222 76,-190 50,-190 56,-220'),P('-84,-196 84,-196 104,-172 0,-180 -104,-172',C.ink,5)],{sx:k,s:1});
H.boy=(e={})=>[ears(64,-96),P('-64,-180 64,-180 68,-96 50,-20 16,20 -16,20 -50,-20 -68,-96',C.skin,9),K('64,-180 68,-96 50,-20 16,20 6,16 36,-30 50,-100'),[wide(-32,-98,e.look||0,.9),wide(32,-98,e.look||0,.9)],brow(-30,-142,22,e.b??5,12),brow(30,-142,22,-(e.b??5),12),N('5,-76 15,-54 0,-46 -15,-54',C.skin),at(mouths(e.mouth??2,.7),0,4),P('-76,-130 -92,-196 -50,-246 -20,-228 10,-256 40,-226 80,-214 82,-130 62,-160 40,-176 20,-152 -4,-178 -28,-152 -52,-170',C.ink,6)];
H.spy=(e={})=>[ears(56),P('-54,-200 54,-200 60,-110 40,-16 10,38 -10,38 -40,-16 -60,-110',C.skin,9),K('54,-200 60,-110 40,-16 10,38 4,30 24,-20 42,-110'),e.glass===0?eyes({big:1,...e},28,-120):[P('-60,-142 -6,-142 -10,-104 -50,-100',C.ink,5),P('60,-142 6,-142 10,-104 50,-100',C.ink,5),L('-8,-134 8,-134',7),line('-48,-132 -34,-112',6,C.paper),line('18,-132 32,-112',6,C.paper)],N('6,-106 20,-58 0,-46 -20,-58 -6,-106',C.skin),at(mouths(e.mouth??0,e.mouth==1?1:.7),0,14),P('-42,-40 -14,-48 0,-42 14,-48 42,-40 0,-32',C.ink,3),at([P('-60,-184 -54,-284 -14,-300 0,-284 14,-300 54,-284 60,-184',C.plum,9),P('-60,-206 60,-206 62,-180 -62,-180',C.fire,5),P('-128,-184 0,-172 128,-184 100,-156 0,-146 -100,-156',C.plum,8)],0,e.hop||0)];
H.officer=(e={})=>[ears(70,-104),P('-68,-196 68,-196 76,-100 66,-20 34,30 -34,30 -66,-20 -76,-100',C.skin,9),K('68,-196 76,-100 66,-20 34,30 20,26 48,-30 58,-100'),eyes(e,32,-118),brows({b:-9,...e},33,-148),at(mouths(e.mouth||0,.8),0,20),N('9,-116 20,-60 0,-50 -20,-60 -9,-116',C.skin),P('0,-54 -50,-62 -74,-40 -56,-16 0,-32 56,-16 74,-40 50,-62',C.fire,6),P('-80,-204 -116,-262 -50,-300 50,-300 116,-262 80,-204',C.olive,9),K('50,-300 116,-262 80,-204 50,-204 76,-256'),P('-80,-212 80,-212 82,-184 -82,-184',C.ink,5),P('-84,-188 84,-188 66,-160 -66,-160',C.ink,5),star(0,-244,24,0)];
// battledress. neck at 0,0
const jacket=(f=C.olive,W=1)=>[P([[-46,-8],[46,-8],[112*W,22],[128*W,66],[112*W,190],[104*W,320],[-104*W,320],[-112*W,190],[-128*W,66],[-112*W,22]],f,10),K([[46,-8],[112*W,22],[128*W,66],[112*W,190],[104*W,320],[66*W,320],[82*W,190],[92*W,70]]),P('-44,-14 0,60 44,-14 22,-26 -22,-26',C.paper,6),P('-46,-16 -74,18 -40,66 0,56',f,7),P('46,-16 74,18 40,66 0,56',f,7),L('0,60 0,290',7),[-1,1].map(m=>[P([[m*28,118],[m*88*W,118],[m*86*W,186],[m*28,186]],f,6),L([[m*28,138],[m*86*W,138]],5),O(m*58,152,5,5,C.ink,0)]),P([[-106*W,288],[106*W,288],[106*W,326],[-106*W,326]],C.ink,6),P('-20,286 20,286 20,328 -20,328',C.paper,6)];
function lg(x,y,a,b,{u=150,l=140,w=40,m=1,f=C.olive}={}){const A=rad(a),Bb=rad(b),k=[x+Math.sin(A)*u,y+Math.cos(A)*u],h=[k[0]+Math.sin(Bb)*l,k[1]+Math.cos(Bb)*l],loc=s=>pts(s).map(([i,j])=>[i*m,j]).map(([i,j])=>[h[0]+Math.cos(Bb)*i+Math.sin(Bb)*j,h[1]-Math.sin(Bb)*i+Math.cos(Bb)*j]);
 return[P(loc('-32,-30 32,-30 32,24 76,40 82,72 -36,72 -34,10'),C.ink,6),arm(x,y,a,b,{f,u,l,w,cw:8}).slice(1),P(loc('-38,-44 38,-44 38,-14 -38,-14'),C.paper,6)]}
const slv=o=>({f:C.olive,hs:1.35,u:118,l:108,w:33,cw:9,...o});
const sol=(h,o={})=>{const W=o.W||1,f=o.f||C.olive,A=()=>[arm(-108*W,56,o.la??-12,o.lb??6,slv({f,hand:o.lh})),arm(108*W,56,o.ra??12,o.rb??-6,slv({f,hand:o.rh}))];return[o.bust?[]:[lg(-48*W,310,o.ll??-8,o.lk??3,{m:-1,f}),lg(48*W,310,o.rl??8,o.rk??-3,{f})],o.behind?A():[],jacket(f,W),o.behind||o.front?[]:A(),at(h(o),0,-22,o.hz??1.08,o.tilt||0),o.front?A():[]]};
const stan=(o={})=>sol(H.stan,o),bolek=(o={})=>sol(H.bolek,{W:1.22,...o});
// long civilian coat
const coat=(f=C.plum,w=1)=>[P([[-50*w,-10],[50*w,-10],[150*w,34],[180*w,160],[190*w,800],[-190*w,800],[-180*w,160],[-150*w,34]],f,11),K([[50*w,-10],[150*w,34],[180*w,160],[190*w,800],[130*w,800],[120*w,140]]),P([[-50*w,-20],[50*w,-20],[24*w,80],[0,120],[-24*w,80]],C.paper,6),P([[-54*w,-22],[-20*w,0],[0,150],[-100*w,90]],f,8),P([[54*w,-22],[20*w,0],[0,150],[100*w,90]],f,8),L('0,150 0,800',7),[230,350].map(y=>O(-34,y,12,12,C.paper,5))];
const boyBody=()=>[P('-36,-8 36,-8 86,20 100,120 110,420 -110,420 -100,120 -86,20',C.paper,10),K('36,-8 86,20 100,120 110,420 70,420 66,120'),L('0,0 0,90',6),P('-102,230 102,230 104,264 -104,264',C.fire,7)];

// ---------- things
// artillery shell lying along x, centre 0,0, 420 long
const shell=(x,y,s=1,r=0)=>at([P('-210,-62 60,-62 140,-44 200,-14 210,0 200,14 140,44 60,62 -210,62',C.olive,10),K('-210,24 70,26 150,18 210,0 200,14 140,44 60,62 -210,62'),P('-210,-62 -150,-62 -150,62 -210,62',C.fire,8),P('60,-62 84,-58 84,58 60,62',C.paper,6),P('150,-40 200,-14 210,0 200,14 150,40',C.fire,7),line('-130,-38 40,-38',8,C.paper)],x,y,s,r);
const crate=(x,y,s=1,r=0,o={})=>at([P('-170,-90 170,-90 170,90 -170,90',C.skin,11),K('-170,58 170,58 170,90 -170,90'),L('-170,-30 170,-30',6),L('-170,28 170,28',6),[-1,1].map(m=>[P([[m*118,-96],[m*152,-96],[m*152,96],[m*118,96]],C.brown,7),O(m*135,-60,5,5,C.ink,0),O(m*135,60,5,5,C.ink,0)]),o.plain?[]:at(shell(0,0,.38),0,0)],x,y,s,r);
// an open crate tipped towards us: full=1 shows shells
const openCrate=(x,y,s,full,r=0)=>at([P('-190,-120 190,-120 210,-10 -210,-10',C.ink,10),full?[-130,-45,40,125].map(X=>at([P('-34,70 -34,-60 -18,-118 0,-136 18,-118 34,-60 34,70',C.olive,8),K('10,-128 18,-118 34,-60 34,70 14,70 16,-60'),P('-22,-106 0,-136 22,-106 14,-98 -14,-98',C.fire,6)],X,-60,1)):[line('-60,-80 -20,-50',6,C.skin),line('70,-90 40,-60',6,C.skin)],P('-210,-14 210,-14 196,170 -196,170',C.skin,11),K('-200,130 200,130 196,170 -196,170'),L('-206,50 206,50',6),[-1,1].map(m=>P([[m*150,-18],[m*186,-18],[m*176,174],[m*142,174]],C.brown,7))],x,y,s,r);
const bottle=(x,y,s=1,r=0,f=C.paper,lv=.7,up=0)=>at([P('-20,-150 20,-150 20,-96 48,-50 48,120 -48,120 -48,-50 -20,-96',C.mint,9),up?F([[-14,-140],[14,-140],[14,-92],[38,-46],[38,-46+156*lv],[-38,-46+156*lv],[-38,-46],[-14,-92]],f):F([[-38,110-150*lv],[38,110-150*lv],[38,110],[-38,110]],f),P('-24,-172 24,-172 24,-146 -24,-146',C.ink,5),P('-40,-10 40,-10 40,50 -40,50',C.fire,6),star(0,20,20,0),line('-32,-44 -32,-20',6,C.paper)],x,y,s,r);
// army truck from the side, facing right
const wheel=(x,y,r,a)=>[O(x,y,r,r,C.ink,8),O(x,y,r*.55,r*.55,C.skin,6),[0,1,2].map(i=>L([[x+r*.5*Math.cos(a+i*2.1),y+r*.5*Math.sin(a+i*2.1)],[x,y]],6))];
const truck=(x,y,s,a=0,inside=[],r=0)=>at([P('-420,20 430,20 430,70 -420,70',C.ink,8),inside,P('-430,-260 -400,-300 90,-300 110,-260 110,30 -430,30',C.olive,11),K('-430,-20 110,-20 110,30 -430,30'),[-310,-190,-70,40].map(X=>L([[X,-296],[X,-30]],6)),P('120,-230 260,-230 310,-110 430,-90 440,30 120,30',C.olive,11),K('120,-10 440,-10 440,30 120,30'),P('160,-206 246,-206 282,-116 160,-116',C.paper,8),star(-170,-130,58,0),O(430,-40,20,24,C.paper,6),wheel(-300,80,78,a),wheel(-110,80,78,a),wheel(320,80,78,a)],x,y,s,r);
const ruin=(x,y,s)=>at([P('-300,0 -290,-170 -240,-150 -230,-250 -170,-230 -160,-130 -90,-190 -60,-130 -40,-300 20,-330 50,-260 70,-140 140,-180 160,-90 230,-210 260,-180 290,0',C.paper,9),K('20,-330 50,-260 70,-140 140,-180 160,-90 230,-210 260,-180 290,0 180,0 150,-50 60,-90 20,-250'),[[-250,-90],[-190,-100],[-110,-80],[-10,-200],[0,-90],[90,-80],[210,-90]].map(([X,Y])=>P([[X-16,Y+40],[X-16,Y-10],[X,Y-28],[X+16,Y-10],[X+16,Y+40]],C.ink,3))],x,y,s);
const castle=(x,y,s,f=C.plum)=>at([P('-420,60 -360,-60 -250,-90 -240,-210 -200,-210 -200,-190 -170,-190 -170,-210 -130,-210 -130,-150 -20,-150 -20,-270 10,-270 10,-250 40,-250 40,-270 80,-270 80,-130 210,-130 210,-180 290,-180 290,-90 380,-20 440,60',f,9),[[-185,-150],[30,-210],[150,-80],[250,-130],[-70,-100]].map(([X,Y])=>FR(X-9,Y,18,34,C.skin))],x,y,s);
const helmet=(x,y,s=1)=>at([P('-84,0 -76,-54 -30,-84 30,-84 76,-54 84,0',C.olive,8),K('30,-84 76,-54 84,0 50,0 50,-50'),P('-112,8 -84,-10 84,-10 112,8 84,18 -84,18',C.olive,8)],x,y,s);
const wire=(y,s=1)=>[[-40,1],[340,-1],[740,1],[1120,-1]].map(([x,m],i,q)=>[bar([x,y],[x+14*m,y-170*s],22,C.ink,2),i<3?[40,120].map(k=>[line(curve([[x+10*m,y-k*s],[(x+q[i+1][0])/2,y-k*s+34],[q[i+1][0],y-k*s]]),7,C.ink),[.2,.4,.6,.8].map(t=>{const X=x+(q[i+1][0]-x)*t,Y=y-k*s+30*Math.sin(t*3.14);return[L([[X-12,Y-12],[X+12,Y+12]],6),L([[X+12,Y-12],[X-12,Y+12]],6)]})]):[]]);
const tiles=(f=C.mint)=>[bg(f),Array.from({length:9},(_,i)=>line([[i*150-60,-100],[i*150-60,1500]],6,C.paper)),Array.from({length:11},(_,i)=>line([[-100,i*150-40],[1200,i*150-40]],6,C.paper))];
const showerHead=(x,y)=>[bar([x,-200],[x,y-50],30,C.paper,8),P([[x-34,y-60],[x+34,y-60],[x+96,y],[x-96,y]],C.paper,9),K([[x+34,y-60],[x+96,y],[x+50,y],[x+14,y-60]])];
const water=(x,y,s,n=16,w=240,h=1400,f=C.paper)=>Array.from({length:n},(_,i)=>{const k=(rnd(i,4)-.5)*2,q=(rnd(i,8)+s*1.7)%1,y0=y+q*h;return line([[x+k*(70+w*q),y0],[x+k*(76+w*(q+.07)),y0+h*.11]],17,f)});
const medal=(x,y,s,r=0)=>at([P('-26,-90 26,-90 20,-20 -20,-20',C.fire,7),star(0,20,52,0,C.ink),star(0,20,40,0,C.paper)],x,y,s,r);
// paw print
const paw=(x,y,s,f=C.ink,r=0)=>at([F(ell(0,20,52,42),f),[[-62,-34],[-22,-66],[22,-66],[62,-34]].map(([a,b])=>F(ell(a,b,19,25),f))],x,y,s,r);
// speech bubble
const bubble=(x,y,s,inner=[],m=1)=>at([P([[-230,-170],[230,-180],[262,-20],[226,150],[40,150],[m*-90,250],[-70,150],[-226,146],[-258,-10]],C.paper,11),inner],x,y,s);
if(typeof module!='undefined')module.exports={C,draw};
