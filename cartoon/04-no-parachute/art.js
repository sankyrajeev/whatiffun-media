// Ink cartoon art kit: every shape is a list of points; outlines are drawn as uneven filled ink, no images, no filters.
const C={ink:'#13131F',paper:'#F3EDE0',night:'#27386E',slate:'#7D96B8',brown:'#8B5130',skin:'#EDB48C',fire:'#F4532B',pine:'#2E9E83'};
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
// ---------- Nick, the tail gunner
const wide=(x,y,look=0,m=1)=>[P(ell(x,y,27,29,9),C.paper,7),O(x+look*12,y+3,9,11,C.ink,0)];
const mouths=m=>m==1?[P('-32,-46 32,-46 36,-4 18,14 -18,14 -36,-4',C.ink,5),F('-24,-43 24,-43 21,-32 -21,-32',C.paper),F('-20,8 -12,-8 12,-8 20,8',C.fire)]:m==2?[P('-38,-38 0,-30 38,-38 26,-8 0,0 -26,-8',C.paper,6),L('-32,-24 0,-18 32,-24',3)]:m==3?O(0,-20,12,14,C.ink,4):m==4?[P('-34,-38 34,-38 32,-8 -32,-8',C.paper,7),[-17,0,17].map(x=>L([[x,-38],[x,-8]],4)),L('-33,-23 33,-23',4)]:m==5?L('-24,-14 6,-14 32,-30',8,1):L('-22,-18 22,-20',8);
const H={};
H.nick={
 front(e={}){const{look=0,lid=.1,b=2,mouth=0,wind=0,big=0,hurt=0,gog=1}=e,W=wind;return[
  P([[-70,-40],[-98,-120],[-90,-206],[-52,-262],[0,-276],[52,-262],[90,-206],[98,-120],[70,-40],[40,0],[-40,0]],C.brown,10),
  W?[P([[-92,-70],[-150,-96-40*W],[-140,-60-40*W],[-80,-34]],C.brown,7),P([[92,-70],[150,-96+36*W],[140,-60+36*W],[80,-34]],C.brown,7)]:[],
  P('-62,-206 62,-206 70,-130 62,-52 34,14 12,30 -12,30 -34,14 -62,-52 -70,-130',C.skin,8),K('62,-206 70,-130 62,-52 34,14 12,30 22,8 44,-54 50,-130'),
  P('-62,-206 62,-206 56,-178 34,-190 22,-166 2,-190 -14,-168 -34,-190 -56,-178',C.ink,3),
  big?[wide(-30,-122,look),wide(30,-122,look)]:[eye(-30,-120,22,15,{look,lid}),eye(30,-120,22,15,{look,lid,m:-1})],
  brow(-31,big?-172:-150,24,b,13),brow(31,big?-172:-150,24,-b,13),
  mouths(mouth),N('-7,-112 -17,-68 0,-56 17,-68 7,-112',C.skin),[[-46,-72],[-38,-60],[42,-72],[50,-62]].map(([x,y])=>O(x,y,3,3,C.brown,0)),
  hurt?[P('-66,-100 -36,-84 -44,-66 -72,-82',C.paper,5)]:[],
  P('-66,-200 0,-222 66,-200 88,-216 52,-262 0,-276 -52,-262 -88,-216',C.brown,7),K('52,-262 88,-216 66,-200 48,-206 60,-222 30,-268'),
  [-1,1].map(m=>[O(m*86,-104,25,33,C.brown,8),O(m*88,-104,12,17,C.ink,3)]),L('-72,-74 -40,14 0,34 40,14 72,-74',9),
  gog?[P('-92,-222 92,-222 92,-240 -92,-240',C.ink,4),[-1,1].map(m=>[P([[m*8,-252],[m*58,-256],[m*68,-228],[m*52,-202],[m*14,-206]],C.slate,9),line([[m*24,-240],[m*40,-242]],7,C.paper)])]:[]]},
 side(e={}){const{look=.3,lid=.1,b=2,mouth=0}=e;return[
  P('-46,-20 -88,-84 -100,-160 -76,-232 -20,-272 40,-262 70,-214 50,-60 0,0',C.brown,10),
  P('14,-206 62,-210 70,-166 68,-140 112,-96 104,-80 74,-78 80,-56 70,-46 76,-14 54,14 20,18 2,-20 6,-120',C.skin,9),K('20,18 2,-20 6,-70 26,-16 54,6 54,14'),P('12,-206 66,-212 68,-182 48,-192 34,-168 20,-188',C.ink,3),
  eye(48,-126,18,14,{look,lid}),brow(52,-162,24,-b*.6,12),mouth==1?[P('36,-44 74,-46 70,-4 44,-2',C.ink,4),F('42,-42 70,-43 67,-34 46,-33',C.paper)]:mouth==2?[P('32,-40 74,-44 64,-14 44,-14',C.paper,6)]:L('44,-20 72,-24',7),
  P('-14,-268 40,-262 72,-214 14,-200 4,-226',C.brown,7),O(-22,-108,32,40,C.brown,8),O(-22,-108,16,21,C.ink,3),L('-10,-72 24,18 52,22',9),
  P('-100,-216 60,-236 62,-222 -98,-200',C.ink,4),P('30,-258 74,-252 86,-222 66,-200 34,-206',C.slate,9),line('48,-240 62,-238',7,C.paper)]}};
// a leg: hip x,y; angles as for arm. boots on until the fall takes them
function leg2(x,y,a,b,{u=165,l=160,w=40,sock=0,m=1}={}){const A=rad(a),B=rad(b),k=[x+Math.sin(A)*u,y+Math.cos(A)*u],h=[k[0]+Math.sin(B)*l,k[1]+Math.cos(B)*l];const sl=arm(x,y,a,b,{f:C.slate,u,l,w,hand:'fist',cw:8}).slice(1);
 const loc=s=>pts(s).map(([i,j])=>[i*m,j]).map(([i,j])=>[h[0]+Math.cos(B)*i+Math.sin(B)*j,h[1]-Math.sin(B)*i+Math.cos(B)*j]);
 return[sock?[P(loc('-26,-20 26,-20 28,24 72,44 76,66 60,74 -26,74 -32,40'),C.paper,8),[-2,16].map(j=>line(loc(`-24,${j} 26,${j}`),9,C.fire)),L(loc('58,48 56,72'),5)]:[P(loc('-34,-66 34,-66 32,24 78,40 84,74 -36,74 -34,10'),C.ink,6),P(loc('-40,-80 40,-80 40,-50 -40,-50'),C.paper,7),line(loc('-20,-30 -18,20'),5,C.slate)],sl]}
const collar=()=>[P('-72,-22 -108,6 -122,48 -84,86 -30,64 0,104 30,64 84,86 122,48 108,6 72,-22 40,-8 0,40 -40,-8',C.paper,9),L('-90,30 -74,50',4),L('78,46 92,28',4),L('-36,40 -28,24',4)];
const bar=(a,b,w,f=C.slate,o=6)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,n=[(b[1]-a[1])/d*w/2,-(b[0]-a[0])/d*w/2];return P([[a[0]+n[0],a[1]+n[1]],[b[0]+n[0],b[1]+n[1]],[b[0]-n[0],b[1]-n[1]],[a[0]-n[0],a[1]-n[1]]],f,o)};
const straps=()=>[[-1,1].map(m=>[bar([m*82,40],[m*14,196],25),bar([m*14,200],[m*96,316],25)]),O(0,198,31,31,C.paper,8),O(0,198,12,12,C.ink,2)];
const torso=(B=330,hem=1)=>[P(`-46,-8 46,-8 112,22 126,60 112,170 104,${B} -104,${B} -112,170 -126,60 -112,22`,C.brown,10),K(`46,-8 112,22 126,60 112,170 104,${B} 66,${B} 80,170 92,70`),L([[0,60],[0,B-10]],7),hem?P('-108,312 108,312 110,350 -110,350',C.paper,8):[],straps(),collar()];
// a hand pointing straight at the viewer
const you=(x,y,s,f=C.brown,cf=C.paper)=>at([O(20,40,118,122,f,10),O(12,26,100,102,cf,9),P('-78,-50 60,-62 92,-20 92,84 60,112 -58,112 -84,70',C.skin,10),K('92,-20 92,84 60,112 30,112 66,70 70,-10'),P('-10,22 84,16 90,46 -8,50',C.skin,6),P('-12,50 86,46 84,76 -10,80',C.skin,6),P('-14,80 74,78 64,108 -20,110',C.skin,6),P('-84,10 -52,-2 -20,40 -14,88 -46,92 -74,60',C.skin,7),O(-14,-34,56,58,C.skin,11),L(curve([[-44,-52],[-20,-72],[14,-62]]),6)],x,y,s);
const sleeve=(o)=>({f:C.brown,cuff:C.paper,hs:1.35,u:118,l:108,w:33,cw:9,...o});
// whole man from the front, neck at 0,0
const man=(o={})=>[leg2(-50,335,o.ll??-10,o.lk??4,{sock:o.sock,m:-1}),leg2(50,335,o.rl??10,o.rk??-4,{sock:o.sock}),o.behind?[arm(-108,52,o.la,o.lb,sleeve({hand:o.lh})),arm(108,52,o.ra,o.rb,sleeve({hand:o.rh}))]:[],torso(),o.behind||o.front?[]:[arm(-108,52,o.la??-12,o.lb??6,sleeve({hand:o.lh})),arm(108,52,o.ra??12,o.rb??-6,sleeve({hand:o.rh}))],at(H.nick.front(o),0,-14,o.hz??1.06,o.tilt||0),o.front?[arm(-108,52,o.la,o.lb,sleeve({hand:o.lh})),arm(108,52,o.ra,o.rb,sleeve({hand:o.rh}))]:[]];
const flail=(s,o={})=>man({la:-128+26*Math.sin(s*9),lb:-150+34*Math.sin(s*9+1),ra:124+26*Math.sin(s*8+2),rb:152+34*Math.sin(s*8+3),lh:'open',rh:'open',ll:-30+16*Math.sin(s*8),lk:14+26*Math.sin(s*8+1),rl:34+16*Math.sin(s*7+2),rk:-20+26*Math.sin(s*7+3),mouth:1,big:1,b:12,wind:.8*Math.sin(s*16),...o});
// from the side, facing right, neck at 0,0, hips at 0,320
const manS=(o={})=>[arm(10,60,o.fa??30,o.fb??60,sleeve({})),leg2(0,320,o.rl??20,o.rk??-10,{sock:o.sock}),leg2(-6,320,o.ll??0,o.lk??-20,{sock:o.sock}),P('-40,-10 40,-10 78,50 84,180 74,340 -70,340 -80,180 -72,40',C.brown,10),K('-40,-10 -72,40 -80,180 -70,340 -40,340 -52,180 -44,50'),P('-74,310 78,310 80,350 -76,350',C.paper,8),bar([-52,40],[50,200],25),bar([-78,200],[82,200],25),P('-66,-24 40,-30 84,20 62,62 0,40 -72,64 -92,20',C.paper,9),at(H.nick.side(o),-4,-14,1.06,o.tilt||0),arm(-6,62,o.la??20,o.lb??50,sleeve({hand:o.lh}))];

// ---------- things
const star=(x,y,r,a=0)=>F(Array.from({length:8},(_,i)=>{const k=i%2?r*.32:r,t=a+i*Math.PI/4;return[x+k*Math.cos(t),y+k*Math.sin(t)]}),C.paper);
const rnd=(i,k)=>{const v=Math.sin(i*91.7+k*47.3+1.7)*9173.31;return v-Math.floor(v)};
const stars=(s=0,n=40,y1=1500,sd=0)=>Array.from({length:n},(_,i)=>star(rnd(i,sd)*1260-90,rnd(i,sd+20)*(y1+60)-60,6+5*((i*7)%4)+2.5*Math.sin(s*3+i),i%2*.4));
const moon=(x,y,r)=>[F(ell(x,y,r,r,44),C.paper),F(ell(x-r*.3,y-r*.2,r*.16,r*.16),C.slate),F(ell(x+r*.3,y+r*.3,r*.22,r*.22),C.slate),F(ell(x+r*.1,y-r*.5,r*.1,r*.1),C.slate)];
function flames(x,y,w,h,s,n=6,sd=0){const mk=(k,dx,hh)=>{const o=[[x+dx,y+12]];for(let i=0;i<n;i++){const X=x+dx+(w-2*dx)*i/n,W=(w-2*dx)/n,t=hh*(.55+.3*Math.sin(s*11+i*2.3+sd)+.22*Math.sin(s*17+i*4.1+sd));o.push([X+W*.12,y-hh*.12-t*.3],[X+W*.55+W*.35*Math.sin(s*9+i+sd),y-t-hh*.12],[X+W*.8,y-hh*.12-t*.25])}o.push([x+w-dx,y+12]);return o};return[P(mk(1,0,h),C.fire,9),F(mk(1,w*.1,h*.5),C.paper)]}
// flame streaming to the left from x,y
const plume=(x,y,l,h,s,sd=0,r=0)=>at([P([[0,-h*.45],[-l*.3,-h*(.6+.2*Math.sin(s*13+sd))],[-l*.42,-h*.2],[-l*(.75+.1*Math.sin(s*11+sd)),-h*.6],[-l*.62,-h*.05],[-l*(1+.12*Math.sin(s*15+sd)),h*.12],[-l*.6,h*.22],[-l*(.8+.1*Math.sin(s*12+sd+2)),h*.62],[-l*.3,h*.42],[0,h*.45],[46,0]],C.fire,8),F([[24,0],[0,-h*.25],[-l*.3,-h*.3],[-l*(.5+.1*Math.sin(s*14+sd)),-h*.02],[-l*.3,h*.24],[0,h*.25]],C.paper)],x,y,1,r);
const roundel=(x,y,r)=>[O(x,y,r,r,C.night,5),F(ell(x,y,r*.66,r*.66),C.paper),F(ell(x,y,r*.36,r*.36),C.fire)];
const prop=(x,y,r,s)=>[F(ell(x,y,r*.2,r,20),C.paper),L([[x+r*.18*Math.sin(s*40),y-r],[x-r*.18*Math.sin(s*40),y+r]],8),K([[x-10,y-18],[x+26,y],[x-10,y+18]])];
// Lancaster-like bomber from the side, nose right
const bomber=(x,y,s,r=0,t=0,o={})=>at([P('-560,-30 -600,-170 -520,-186 -470,-50',C.ink,8),
 P('-650,-34 -560,-62 -300,-80 180,-96 300,-150 430,-150 470,-104 580,-92 640,-40 640,10 590,44 480,62 100,84 -300,62 -560,26 -650,14',C.slate,10),K('-650,14 -560,26 -300,62 100,84 480,62 590,44 640,10 560,18 100,40 -300,20 -560,-4 -650,-4'),
 P('308,-142 424,-142 456,-106 296,-100',C.paper,7),[340,380,418].map(X=>L([[X,-142],[X+4,-102]],6)),P('586,-88 638,-40 638,6 600,12 580,-30',C.paper,7),L('590,-40 638,-36',5),
 P('-706,-20 -672,-54 -634,-50 -634,26 -672,30 -704,8',C.paper,8),L('-672,-52 -672,28',6),[-14,6].map(Y=>L([[-704,Y],[-800,Y-6]],9)),
 [-150,-60,30,120].map(X=>FR(X,-50,34,22,C.ink)),
 P('-640,-20 -690,-196 -596,-216 -530,-34',C.slate,10),P('-662,-180 -640,-186 -606,-60 -626,-56',C.fire,3),P('-640,-186 -618,-192 -584,-62 -606,-60',C.paper,3),roundel(-330,-8,44),
 [[150,20,.85],[20,74,1.1]].map(([X,Y,z],i)=>at([P('-190,-26 90,-40 130,-18 130,24 80,42 -190,30',i?C.slate:C.ink,8),i?K('-190,30 80,42 130,24 130,10 60,20 -190,12'):[],prop(140,2,104,t+i)],X,Y,z)),
 P('130,10 190,30 60,70 -330,128 -380,120 -150,40',C.slate,9),K('190,30 60,70 -330,128 -360,124 -40,56'),
 o.fire?[plume(-40,30,430,170,t,0),plume(-170,-70,300,120,t,3),plume(120,70,340,130,t,5)]:[]],x,y,s,r);
// tail gun turret seen from behind, centre 0,0
const turret=(s,inner,o={})=>[o.fins===0?[]:[[-1,1].map(m=>[P([[m*560,-420],[m*640,-430],[m*660,340],[m*560,330]],C.slate,11),FR(m*600-34,-330,34,200,C.fire),FR(m*600,-330,34,200,C.paper)]),P('-600,-40 600,-40 600,40 -600,40',C.slate,10),K('-600,14 600,14 600,40 -600,40')],
 O(0,0,440,460,C.slate,12),O(0,0,390,410,C.ink,9),inner,
 [-1,1].map(m=>[P([[m*120,-400],[m*150,-392],[m*176,380],[m*142,392]],C.slate,8)]),P('-372,-190 372,-190 380,-160 -380,-160',C.slate,8),line('-300,-260 -240,-320',14,C.paper),line('-330,-210 -200,-340',7,C.paper)];
const guns=(rec=0,fl=0)=>[-1,1].map(m=>[[250,60],[300,170]].map(([x,y],i)=>{const r=(i?1-rec:rec)*24;return[P([[m*(x-30),y-34],[m*(x+34),y-34],[m*(x+60),y+190-r],[m*(x-10),y+196-r]],C.ink,6),line([[m*(x-14),y-10],[m*(x+12),y+150-r]],8,C.slate),O(m*(x+25),y+196-r,40,24,C.ink,5),O(m*(x+25),y+196-r,18,11,C.slate,3),fl&&(i?1-rec:rec)>.5?burst(m*(x+34),y+240,90,C.fire,7,rec):[]]}));
const chute=(x,y,s,r=0)=>at([[-190,-70,70,190].map(X=>L([[X,-20],[0,230]],7)),P('-200,-20 -190,-120 -110,-200 0,-226 110,-200 190,-120 200,-20 130,-44 66,-16 0,-44 -66,-16 -130,-44',C.paper,10),P('-66,-16 -60,-130 0,-226 60,-130 66,-16 0,-44',C.fire,6),K('110,-200 190,-120 200,-20 150,-38 140,-130')],x,y,s,r);
// parachute pack and the open parachute
const pack=(x,y,s,r=0,burnt=0)=>at([P('-120,-70 -100,-92 100,-92 120,-70 120,74 100,92 -100,92 -120,74',burnt?C.ink:C.pine,10),burnt?[P('-60,-92 -40,-140 -10,-100 20,-150 40,-96 100,-92 60,-40 20,-60 -30,-30',C.paper,7),K('-10,-100 20,-150 40,-96 20,-90')]:[K('100,-92 120,-70 120,74 100,92 70,92 84,60 84,-60'),L('-70,-90 -70,90',18),L('60,-90 60,90',18),line('-70,-90 -70,90',9,C.paper),line('60,-90 60,90',9,C.paper)],O(0,2,66,68,C.paper,7),at(chute(0,0,.27),0,16),burnt?[P('-66,20 -40,10 -20,34 -34,70 -66,60',C.ink,3),P('70,-40 40,-34 30,-60 50,-72',C.ink,3)]:[],P('84,-20 112,-20 112,24 84,24',C.fire,7)],x,y,s,r);
// pines
const pine=(x,y,s,snow=1,f=C.pine)=>at([P('-16,0 16,0 14,-60 -14,-60',f==C.ink?C.ink:C.brown,6),[[-40,120,150],[-130,96,140],[-215,70,130]].map(([Y,w,h])=>[P([[-w,Y],[0,Y-h],[w,Y],[w*.5,Y-12],[w*.2,Y+8],[-w*.2,Y-10],[-w*.5,Y+8]],f,7),K([[w,Y],[0,Y-h],[w*.25,Y-14],[w*.2,Y+8],[w*.5,Y-12]]),snow?P([[-w*.45,Y-h*.5],[0,Y-h],[w*.4,Y-h*.52],[w*.14,Y-h*.6],[0,Y-h*.42],[-w*.2,Y-h*.62]],C.paper,4):[]])],x,y,s);
const spike=(x,y,w,h,f)=>F([[x-w,y],[x,y-h],[x+w,y]],f);
// snowy forest miles below: y0 = horizon
const below=(y0,s=0,z=1)=>{const H=2200-y0,o=[FR(-300,y0,1700,H,C.paper),L([[-300,y0],[1400,y0]],8)],n=11;for(let j=0;j<n;j++){const k=Math.pow((j+(s%1))/n,1.8),y=y0+H*k;for(let i=-9;i<=9;i++){if(mod(i*5+j*3,7)<2)continue;const q=(.12+k)*z,X=540+(i+(j%2)*.5)*(70+330*k);if(X<-90||X>1170)continue;o.push(F([[X-26*q*1.5,y],[X+q*60,y-8*q],[X+q*110,y+20*q],[X,y+14*q]],C.slate),spike(X,y,42*q*1.3,110*q*1.3,C.pine),F([[X,y-143*q],[X+55*q,y],[X+12*q,y]],C.ink))}}return o};
const drift=(y,f=C.paper,sd=0)=>P([[-300,y+20]].concat(Array.from({length:9},(_,i)=>[-150+i*180,y+26*Math.sin(i*1.9+sd)]),[[1400,y],[1400,2300],[-300,2300]]),f,10);
const puff=(x,y,s,f=C.paper)=>S(ell(0,0,60,52,7).map(([a,b],i)=>[x+a*s*(1+.2*(i%2)),y+b*s]),f,8);
const cig=(x,y,s,r=0)=>at([P('-6,-9 96,-9 96,9 -6,9',C.paper,6),FR(84,-9,18,18,C.fire)],x,y,s,r);
// officers: long coats and hats, no badges
H.thin=(e={})=>[P('-52,-200 52,-200 62,-110 46,-10 14,44 -14,44 -46,-10 -62,-110',C.skin,9),K('52,-200 62,-110 46,-10 14,44 6,20 30,-20 42,-110'),[-1,1].map(m=>P([[m*58,-140],[m*78,-150],[m*74,-96],[m*56,-88]],C.skin,6)),
 e.shut?[L('-44,-116 -26,-128 -8,-114',8),L('8,-114 26,-128 44,-116',8)]:[eye(-26,-118,18,11,{lid:.35,...e}),eye(26,-118,18,11,{lid:.35,...e,m:-1})],brow(-26,-148,24,e.b??-8,11),brow(26,-148,24,-(e.b??-8),11),
 e.mouth?[P('-30,-34 30,-34 24,24 0,34 -24,24',C.ink,5),F('-23,-30 23,-30 20,-18 -20,-18',C.paper)]:L('-20,-6 20,-10',7),N('-7,-120 -20,-44 0,-26 20,-44 7,-120',C.skin),
 P('-60,-196 -56,-290 -20,-304 0,-288 20,-304 56,-290 60,-196',C.ink,8),P('-58,-214 58,-214 60,-192 -60,-192',C.fire,5),P('-122,-200 0,-184 122,-200 96,-172 0,-160 -96,-172',C.ink,7)];
H.thinS=(e={})=>[P('-50,-190 30,-200 46,-150 40,-130 118,-70 104,-54 50,-56 58,-34 48,-22 52,8 28,34 -10,30 -46,-20 -62,-110',C.skin,9),K('28,34 -10,30 -46,-20 -56,-70 -20,-10 20,18'),O(-30,-104,13,20,C.skin,6),eye(26,-118,16,11,{lid:.35,look:.5}),brow(28,-146,24,8,11),e.mouth?[P('12,-24 54,-28 48,8 18,8',C.ink,5),F('18,-22 50,-25 47,-15 20,-13',C.paper)]:L('20,-12 48,-16',7),P('-56,-186 -50,-286 -10,-300 30,-288 44,-196',C.ink,8),P('-56,-208 44,-216 46,-194 -58,-184',C.fire,5),P('-120,-176 20,-190 110,-206 90,-176 0,-162 -90,-154',C.ink,7)];
H.wide=(e={})=>[P('-80,-176 80,-176 92,-90 84,-10 44,34 -44,34 -84,-10 -92,-90',C.skin,9),K('80,-176 92,-90 84,-10 44,34 26,22 62,-20 70,-90'),[-1,1].map(m=>P([[m*88,-122],[m*110,-130],[m*106,-76],[m*86,-68]],C.skin,6)),
 e.shut?[L('-54,-100 -34,-112 -14,-98',8),L('14,-98 34,-112 54,-100',8)]:e.big?[wide(-34,-104,e.look),wide(34,-104,e.look)]:[-1,1].map(m=>[O(m*36,-104,30,28,C.paper,8),O(m*36+(e.look||0)*12,-102,8,9,C.ink,0)]),L('-8,-106 8,-106',7),brow(-36,-146,28,e.big?8:-4,14,C.brown),brow(36,-146,28,e.big?-8:4,14,C.brown),
 e.mouth?[P('-42,-28 42,-28 32,22 -32,22',C.ink,5),F('-33,-24 33,-24 30,-12 -30,-12',C.paper)]:e.mouth===0&&e.big?O(0,0,12,14,C.ink,4):L('-24,2 24,0',7),P('0,-88 22,-56 14,-42 -14,-42 -22,-56',C.skin,6),P('0,-40 -34,-36 -44,-20 0,-26 44,-20 34,-36',C.brown,5),
 P('-84,-172 -78,-250 -30,-266 0,-252 30,-266 78,-250 84,-172',C.slate,9),K('78,-250 84,-172 56,-172 60,-240'),P('-138,-178 0,-164 138,-178 110,-148 0,-138 -110,-148',C.slate,8)];
const coat=(f=C.ink,w=1)=>[P([[-50*w,-10],[50*w,-10],[170*w,40],[206*w,160],[220*w,800],[-220*w,800],[-206*w,160],[-170*w,40]],f,11),f==C.ink?[]:K([[50*w,-10],[170*w,40],[206*w,160],[220*w,800],[150*w,800],[136*w,140]]),P([[-20*w,-20],[20*w,-20],[26*w,90],[0,150],[-26*w,90]],C.paper,6),P([[-10,10],[10,10],[16,100],[0,130],[-16,100]],C.fire,5),P([[-52*w,-20],[-20*w,0],[-6,170],[-120*w,110]],f==C.ink?C.night:f,8),P([[52*w,-20],[20*w,0],[6,170],[120*w,110]],f==C.ink?C.night:f,8),L('0,170 0,800',7),[250,380].map(y=>[-1,1].map(m=>O(m*50,y,13,13,C.paper,5)))];
const lamp=(x,y,s,on=1)=>[on?F([[x-90*s,y],[x+90*s,y],[x+640*s,y+1500],[x-640*s,y+1500]],C.paper):[],L([[x,-400],[x,y-90*s]],10),at([P('-30,-100 30,-100 110,0 -110,0',C.pine,9),K('30,-100 110,0 60,0 10,-100')],x,y,s)];
if(typeof module!='undefined')module.exports={C,draw};
