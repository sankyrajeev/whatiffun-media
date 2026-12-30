// Ink cartoon art kit: every shape is a list of points; outlines are drawn as uneven filled ink, no images, no filters.
const C={ink:'#1A1626',paper:'#F7ECD4',sky:'#4FB3C6',deep:'#2C3F86',sand:'#D7A05F',skin:'#EBAE82',pink:'#EA4470',orange:'#F78A32'};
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
const boot=(x,s=1)=>P([[x-30,-120],[x+30,-120],[x+32,-44],[x+32+s*28,-26],[x+34+s*34,0],[x-34+s*4,0],[x-32,-50]],C.ink,5);
const bootF=(x)=>[P([[x-31,-125],[x+31,-125],[x+30,-40],[x+42,-14],[x+40,0],[x-40,0],[x-42,-14],[x-30,-40]],C.ink,5),L([[x-16,-100],[x-18,-42]],4)].map((i,k)=>k?{...i,lc:C.sand}:i);
const leg=(x,f,t=-390,w=38)=>P([[x-w,t],[x+w,t],[x+w*.82,-105],[x-w*.82,-105]],f,7);
function eye(x,y,w,h,{look=0,lid=.25,m=1}={}){const p=[[x-w,y+h*.15],[x-w*.5,y-h],[x+w*.45,y-h*.95],[x+w,y],[x+w*.4,y+h*.8],[x-w*.5,y+h*.75]].map(a=>[m<0?2*x-a[0]:a[0],a[1]]),r=h*.78;
 if(lid>=1)return[{p,f:C.skin,w:0,c:1},L([[x-w-2,y+h*.1],[x-w*.45,y+h*.62],[x+w*.45,y+h*.62],[x+w+2,y+h*.05]],11)];
 return [P(p,C.paper,5),{...O(x+look*w*.5,y+h*.02,r*.72,r*.95,C.ink,0)},K([[x-w-3,y-h*1.35],[x+w+3,y-h*1.35],[x+w+2,y-h*(1-lid*1.6)],[x-w-2,y-h*(1-lid*1.6)]])]}
const brow=(x,y,w,t,h=13,f=C.ink)=>P([[x-w,y+t],[x+w,y-t],[x+w*.85,y-t-h],[x-w*.8,y+t-h*1.3]],f,f==C.ink?2:5);
const at=(h,x,y,s=1,r=0,sx=1)=>T(h,{x,y,s,r,sx});
const R=(x,y,w,h,f,o=8)=>P([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f,o),FR=(x,y,w,h,f)=>F([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],f);
const line=(s,w,c,sm)=>({...L(s,w,sm),lc:c}),bg=f=>FR(-300,-300,1700,2600,f);


// ---------- things
const tube=(s,w=26,c=C.paper)=>[L(s,w),line(s,w*.5,c)].map(i=>({...i,flat:1}));
const jug=(x,y,s=1,r=0)=>at([P('-34,-30 -16,-52 16,-52 34,-30 34,46 -34,46',C.paper,7),FR(-29,-8,58,49,C.sky),P('-14,-66 14,-66 14,-50 -14,-50',C.pink,5),K('34,-30 34,46 18,46 20,-24')],x,y,s,r);
const balloon=(x,y,r,f=C.paper,t=0)=>at([P('-10,112 10,112 16,132 -16,132',f,6),S('0,-108 74,-80 102,-4 74,70 18,116 -18,116 -74,70 -102,-4 -74,-80',f,9),K('60,-86 102,-4 74,70 18,116 -10,114 46,60 72,-6'),L('-66,-20 -58,-52 -36,-74',7,1)],x,y,r/100,t);
// 42 balloons in rows; knot at 0,0, bunch above it
const BUNCH=(()=>{const o=[];[5,6,7,7,7,6,4].forEach((n,j)=>{for(let i=0;i<n;i++)o.push([(i-(n-1)/2)*122+9*Math.sin(i*5+j*3),-190-j*108-14*Math.abs(i-(n-1)/2)*(j>3?-1:1)*.8+10*Math.sin(i*3+j)])});return o})();
const bunch=(s,{n=42,gone=[],grow=null,r=70,strings=1,sway=1}={})=>{const l=BUNCH.map(([x,y],i)=>({i,x:x+sway*9*Math.sin(s*2.2+i*1.7)+sway*(-y/60)*Math.sin(s*1.3),y:y+sway*7*Math.sin(s*2.7+i)})).filter(b=>b.i<n&&!gone.includes(b.i));const g=i=>grow?grow(i):1;
 return[strings?l.filter(b=>b.y>-380&&g(b.i)>.3).map(b=>L([[b.x,b.y+r*1.2*g(b.i)],[(b.x<0?-132:132)*.72+b.x*.28,b.y*.4],[b.x<0?-132:132,0]],5)):[],l.slice().reverse().map(b=>g(b.i)>.05?balloon(b.x,b.y,r*g(b.i),b.i%5==2?C.sand:C.paper,.06*Math.sin(s*2+b.i)):[])]};
const rag=(x,y,s=1,r=0)=>at(P('0,-30 24,-6 50,-20 34,12 48,40 12,24 -10,48 -16,16 -46,10 -18,-6',C.paper,6),x,y,s,r);

// chair seen from the front: seat centre at 0,0
const web=(x0,y0,x1,y1,n)=>Array.from({length:n},(_,i)=>FR(x0+(x1-x0)*i/n,y0,(x1-x0)/n+1,y1-y0,i%2?C.paper:C.orange));
const chairBack=()=>[web(-128,-392,128,20,7),[-330,-250,-170,-90,-10].map(y=>L([[-128,y],[128,y+3]],6)),tube('-136,20 -136,-396 -110,-410 110,-410 136,-396 136,20',30)];
const chairFront=()=>[tube('-120,30 -150,215 150,215 120,30',26),web(-138,-6,138,34,7),tube('-150,34 150,34',28),[-1,1].map(m=>tube([[m*136,-150],[m*166,-128],[m*160,205]],26)),[-1,1].map(m=>P([[m*122,-176],[m*182,-150],[m*186,-116],[m*122,-140]],C.orange,7))];
const chairF=()=>[chairBack(),chairFront()];
// chair from the side, facing right
const chairS=()=>[tube('70,-10 -110,196 -160,196',24),tube('-120,-6 100,196 150,196',24),tube('-216,-400 -132,4 140,-12',28),line('-206,-350 -140,-36',34,C.orange),line('-206,-350 -140,-36',10,C.paper),tube('-176,-176 -40,-180 116,-176 122,-8',24),P('-60,-200 124,-198 124,-166 -60,-168',C.orange,7)];

// ---------- Larry
const H={};
const lens=(x,w,h,{look=0,lid=0,off=0}={})=>{const y=-122;if(lid>=1)return[P([[x-w,y-h],[x+w,y-h],[x+w*.86,y+h],[x-w*.86,y+h]],C.skin,9),L([[x-w*.6,y+4],[x,y+12],[x+w*.6,y+4]],8)];
 return[P([[x-w,y-h],[x+w,y-h],[x+w*.86,y+h],[x-w*.86,y+h]],C.paper,10),O(x+look*w*.45,y+2,h*.36,h*.46,C.ink,0),lid>0?[F([[x-w*.9,y-h*.85],[x+w*.9,y-h*.85],[x+w*.86,y-h+2*h*lid],[x-w*.86,y-h+2*h*lid]],C.skin),L([[x-w*.88,y-h+2*h*lid],[x+w*.88,y-h+2*h*lid]],7)]:[]]};
H.larry={
 front(e={}){const{look=0,lid=.12,b=4,mouth=0,wind=0,frost=0,specs=1}=e,W=wind;return[
  P([[-84,-60],[-112,-110],[-104,-190],[-84-20*W,-250-14*W],[-46-14*W,-262],[-40-26*W,-300-30*W],[4,-272],[24+10*W,-306-34*W],[50,-262],[92+18*W,-248-20*W],[104,-190],[112,-110],[84,-60]],C.ink,6),
  P('-72,-130 -94,-140 -92,-96 -70,-84',C.skin,6),P('72,-130 94,-140 92,-96 70,-84',C.skin,6),
  P('-62,-204 62,-204 78,-140 72,-56 40,8 16,20 -16,20 -40,8 -72,-56 -78,-140',C.skin,9),K('62,-204 78,-140 72,-56 40,8 16,20 24,2 50,-50 54,-140'),
  P('-80,-140 -88,-206 -58,-244 0,-252 58,-244 88,-206 80,-140 66,-190 40,-178 20,-206 -6,-176 -28,-204 -48,-176 -64,-192',C.ink,3),
  P('-79,-140 -64,-150 -62,-70 -76,-74',C.ink,2),P('79,-140 64,-150 62,-70 76,-74',C.ink,2),
  specs?[lens(-34,30,25,{look,lid}),lens(34,30,25,{look,lid}),L('-6,-128 6,-128',9)]:[eye(-32,-122,20,12,{look,lid}),eye(32,-122,20,12,{look,lid,m:-1})],
  brow(-34,-158,28,b,14),brow(34,-158,28,-b,14),
  mouth==1?[P('-32,-34 32,-34 30,4 14,14 -14,14 -30,4',C.ink,4),F('-24,-32 24,-32 22,-22 -22,-22',C.paper),F('-14,8 0,-4 14,8 8,12 -8,12',C.pink)]:mouth==2?[P('-40,-34 0,-26 40,-34 28,-6 0,2 -28,-6',C.paper,6),L('-34,-20 34,-20',3)]:mouth==3?O(0,-10,10,9,C.ink,3):mouth==4?[P('-32,-28 32,-28 30,-2 -30,-2',C.paper,7),[-16,0,16].map(x=>L([[x,-28],[x,-2]],4)),L('-31,-15 31,-15',4)]:L('-20,-8 0,-12 20,-8',6),
  N('-7,-112 -21,-68 0,-54 21,-68 7,-112',C.skin),K('7,-108 21,-68 2,-56 4,-74'),
  P('0,-54 -24,-60 -56,-40 -66,-14 -46,-20 -22,-28 0,-32 22,-28 46,-20 66,-14 56,-40 24,-60',C.ink,4),
  frost?[[-50,-16],[-30,-24],[30,-24],[50,-16],[8,-30]].map(([x,y],i)=>P([[x-7,y],[x+7,y],[x,y+24+6*(i%2)]],C.sky,4)):[],frost?[[-50,-196],[-8,-204],[36,-200]].map(([x,y])=>P([[x-14,y-6],[x+14,y-6],[x+4,y+16],[x-4,y+16]],C.sky,4)):[]]},
 side(e={}){const{look=.3,lid=.12,b=4,mouth=0,wind=0,specs=1}=e,W=wind;return[
  P([[-30,-40],[-74,-70],[-104,-120],[-108-26*W,-190],[-84-40*W,-240],[-40,-268],[-20-40*W,-296-20*W],[14,-270],[52,-262],[66,-214],[20,-190],[-10,-120]],C.ink,5),
  P('-40,-210 52,-212 64,-168 60,-146 110,-104 102,-88 68,-84 74,-60 66,-50 74,-16 50,14 12,16 -26,-26 -54,-80 -62,-140',C.skin,9),K('12,16 -26,-26 -50,-72 -14,-44 22,-10 50,14'),
  P('62,-214 58,-184 24,-196 -4,-176 -14,-120 -8,-74 -34,-50 -62,-90 -70,-170 -40,-232 20,-244',C.ink,3),O(-28,-112,14,19,C.skin,6),
  specs?[L('-26,-128 40,-134',9),P('34,-152 76,-150 72,-104 38,-106',C.paper,10),lid>=1?[F('38,-146 70,-144 67,-110 42,-112',C.skin),L('42,-124 68,-122',7)]:[O(56+look*12,-126,8,11,C.ink,0),lid>.2?[F([[40,-146],[70,-144],[70,-146+42*lid],[40,-148+42*lid]],C.skin),L([[38,-148+42*lid],[72,-146+42*lid]],6)]:[]]]:eye(46,-126,17,13,{look,lid}),
  brow(50,-172,26,-b*.6,13),mouth==1?[P('26,-44 70,-44 64,-4 34,-2',C.ink,4),F('34,-42 66,-42 64,-32 36,-32',C.paper)]:mouth==2?[P('22,-40 70,-42 60,-14 34,-14',C.paper,6)]:L('36,-22 66,-24',7),
  P('76,-82 90,-66 84,-44 60,-48 34,-34 10,-22 16,-46 40,-74 62,-84',C.ink,4)]}};
const harness=()=>[line('-62,-330 -44,-20',26,C.ink),line('62,-330 44,-20',26,C.ink),L('-60,-190 60,-190',24),P('-22,-210 22,-210 22,-170 -22,-170',C.sand,6)];
const stripes=()=>[P('-113,-240 113,-240 108,-196 -108,-196',C.paper,6)];
// Larry sitting in the chair, from the front. seat centre 0,0; head at 0,-336
const shin=(x,q,sh=C.sand)=>at([P('-32,-6 32,-6 27,150 -27,150',C.deep,8),K('32,-6 27,150 8,150 14,0'),P('-34,140 34,140 46,196 34,214 -34,214 -46,196',sh,8),L('-42,194 42,194',6),L('-14,158 14,158',4)],x,46,1,q);
const armsUp=(o)=>[arm(-108,-292,o.la??-34,o.lb??6,{f:C.pink,cuff:0,hand:o.lh||'fist',hs:o.hs??1.35,u:112,l:104,w:29}),arm(108,-292,o.ra??34,o.rb??-6,{f:C.pink,cuff:0,hand:o.rh||'fist',hs:o.hs??1.35,u:112,l:104,w:29})];
const seatF=(s,o={})=>[at(jug(0,0),-206,70,1.15,.12*Math.sin(s*3)),at(jug(0,0),206,70,1.15,.12*Math.sin(s*3+1)),chairBack(),P('-34,-366 34,-366 40,-316 -40,-316',C.skin,8),
 P('-46,-346 46,-346 124,-312 112,-160 92,10 -92,10 -112,-160 -124,-312',C.pink,10),K('46,-346 124,-312 112,-160 92,10 60,10 74,-160 84,-290'),stripes(),o.har===0?[]:harness(),chairFront(),
 [-1,1].map(m=>[P([[m*4,-34],[m*92,-34],[m*108,30],[m*94,72],[m*14,72],[m*2,30]],C.deep,9)]),shin(-58,.06+(o.k??.16)*Math.sin(s*4)),shin(58,-.06+(o.k??.16)*Math.sin(s*4+.9)),armsUp(o),at(H.larry.front(o),0,-352,o.hz??1.06,o.tilt||0)];
// from the side, facing right; head pivot -86,-352
const seatS=(s,o={})=>[at(jug(0,0),-150,120,1.1,.12*Math.sin(s*3)),chairS(),P('-150,-366 -52,-372 -18,-330 6,-190 -8,-20 -120,-14 -160,-150 -176,-330',C.pink,10),K('-150,-366 -176,-330 -160,-150 -120,-14 -86,-16 -128,-160 -140,-320'),P('-172,-262 -8,-268 0,-222 -166,-216',C.paper,6),
 o.har===0?[]:[line('-120,-368 -70,-16',24,C.ink),L('-162,-180 0,-184',22),P('-206,-330 -160,-340 -140,-170 -190,-160',C.sand,8)],P('-60,-92 120,-88 152,-54 138,10 -110,4 -120,-50',C.deep,9),at([P('-32,-20 34,-20 26,160 -24,160',C.deep,8),P('-28,150 30,150 80,186 88,214 -34,214',C.sand,8),L('-34,198 86,198',6)],114,-20,1,o.leg??.2*Math.sin(s*4)),
 at(H.larry.side(o),-92,-362,1.06,o.tilt||0),arm(-96,-306,o.a??50,o.bb??95,{f:C.pink,hand:o.h||'fist',hs:1.35,u:122,l:112,w:31})];
// ropes from the front chair up to the knot at 0,-760
const ropesF=(y=-690)=>[-1,1].map(m=>[L([[m*136,-402],[m*132,y]],15),L([[m*162,-150],[m*134,y+60]],10)]);
const ropesS=(x=-40,y=-700)=>[[-214,-398],[112,-180]].map(p=>L([p,[x,y]],9));
const rig=(s,o={},b={})=>[bunch(s,b).length?at(bunch(s,b),0,-690):[],ropesF(),[-132,132].map(x=>O(x,-690,17,19,C.sand,6)),seatF(s,o)];
const rigS=(s,o={},b={})=>[at(bunch(s,b),-40,-700),ropesS(),O(-40,-700,16,18,C.sand,6),seatS(s,o)];
const empty=(s,b={})=>[at(bunch(s,b),0,-690),ropesF(),[-132,132].map(x=>O(x,-690,17,19,C.sand,6)),at(jug(0,0),-206,70,1.15,.12*Math.sin(s*3)),at(jug(0,0),206,70,1.15,.12*Math.sin(s*3+1)),chairF()];
// bust for close-ups, neck at 0,0
const bust=(har=0,H1=760)=>[P('-44,-40 44,-40 50,30 -50,30',C.skin,8),K('44,-40 50,30 14,30 18,-30'),P('-58,-4 58,-4 160,36 204,140 226,760 '+`226,${H1} -226,${H1}`+' -226,760 -204,140 -160,36',C.pink,11),K('160,36 204,140 226,760 '+`226,${H1} 140,${H1}`+' 140,760 128,160'),P('-58,-4 0,64 58,-4 34,-8 0,30 -34,-8',C.paper,7),P('-203,210 203,210 206,310 -206,310',C.paper,8),har?[line('-116,20 -80,760',40,C.ink),line('116,20 80,760',40,C.ink),P('-40,370 40,370 40,440 -40,440',C.sand,8),L('-100,404 -40,404',34),L('40,404 100,404',34)]:[]];
// standing front view, feet at 0,0
const stand=(o={})=>[[-1,1].map(m=>[P([[m*50-46,-40],[m*50+46,-40],[m*50+52,-8],[m*50+46,4],[m*50-46,4],[m*50-52,-8]],C.sand,7)]),P('-92,-400 92,-400 98,-36 12,-36 0,-300 -12,-36 -98,-36',C.deep,10),K('92,-400 98,-36 62,-36 58,-400'),P('-46,-706 46,-706 124,-672 104,-540 94,-384 -94,-384 -104,-540 -124,-672',C.pink,10),K('46,-706 124,-672 104,-540 94,-384 60,-384 74,-540 84,-650'),at(stripes(),0,-358),P('-96,-410 96,-410 96,-380 -96,-380',C.ink,4),P('-18,-414 18,-414 18,-376 -18,-376',C.sand,5),P('-34,-728 34,-728 40,-680 -40,-680',C.skin,8),
 arm(-108,-650,o.la??-10,o.lb??4,{f:C.pink,hand:o.lh,hs:1.35,w:30}),arm(108,-650,o.ra??10,o.rb??-4,{f:C.pink,hand:o.rh,hs:1.35,w:30}),at(H.larry.front(o),0,-714,1.06,o.tilt||0)];

// ---------- other people
const ear=(m,y=-136)=>P([[m*70,y],[m*90,y-8],[m*88,y+36],[m*68,y+46]],C.skin,6);
H.pilot=(e={})=>[ear(-1),ear(1),P('-62,-190 62,-190 74,-120 60,-30 24,14 -24,14 -60,-30 -74,-120',C.skin,9),K('62,-190 74,-120 60,-30 24,14 18,0 44,-40 52,-120'),eye(-28,-122,20,e.wide?20:13,e),eye(28,-122,20,e.wide?20:13,{...e,m:-1}),brow(-28,e.wide?-168:-150,24,e.b??2,13,e.hair||C.ink),brow(28,e.wide?-168:-150,24,-(e.b??2),13,e.hair||C.ink),N('-8,-118 -20,-72 2,-60 20,-72 8,-118',C.skin),
 e.tash?P('0,-58 -34,-50 -40,-30 0,-40 40,-30 34,-50',C.sand,6):[],e.mouth?[P('-24,-34 24,-34 20,2 -20,2',C.ink,5),F('-17,-31 17,-31 15,-22 -15,-22',C.paper)]:L('-22,-20 22,-22',7),
 P('-72,-178 -92,-226 -64,-268 0,-286 64,-268 92,-226 72,-178',C.deep,8),P('-74,-172 -76,-204 76,-204 74,-172',C.ink,5),P('-86,-170 86,-170 66,-146 0,-138 -66,-146',C.ink,5),P('0,-262 14,-240 44,-238 20,-220 0,-208 -20,-220 -44,-238 -14,-240',C.orange,5),
 L('-88,-150 -96,-240',10),P('-104,-150 -76,-150 -72,-96 -102,-96',C.ink,5),L('-88,-96 -60,-30 -28,-22',7)];
const shirtP=()=>[P('-46,-20 46,-20 150,24 190,300 -190,300 -150,24',C.paper,10),K('150,24 190,300 130,300 108,60'),P('-14,-4 14,-4 26,200 0,230 -26,200',C.ink,4),[-1,1].map(m=>P([[m*70,16],[m*140,40],[m*134,62],[m*64,38]],C.deep,6))];
H.cop=(e={})=>[ear(-1),ear(1),P('-66,-190 66,-190 76,-110 66,-20 34,18 -34,18 -66,-20 -76,-110',C.skin,9),K('66,-190 76,-110 66,-20 34,18 20,2 50,-30 54,-110'),
 e.shades?[P('-64,-142 -6,-142 -10,-98 -34,-90 -58,-100',C.ink,5),P('64,-142 6,-142 10,-98 34,-90 58,-100',C.ink,5),L('-70,-138 70,-138',8),line('-50,-130 -36,-108',6,C.sky),line('18,-130 32,-108',6,C.sky)]:[eye(-28,-120,19,12,e),eye(28,-120,19,12,{...e,m:-1}),brow(-28,-146,26,-8,15),brow(28,-146,26,8,15)],
 N('-9,-116 -24,-66 0,-52 24,-66 9,-116',C.skin),e.tash?P('0,-52 -30,-50 -44,-20 -26,-24 0,-34 26,-24 44,-20 30,-50',C.sand,6):[],L('-28,-14 28,-14',8),L('-14,4 14,4',4),
 P('-76,-176 -112,-240 -60,-276 0,-288 60,-276 112,-240 76,-176',C.deep,9),K('60,-276 112,-240 76,-176 48,-178 72,-236'),P('-78,-172 -80,-202 80,-202 78,-172',C.ink,5),P('-92,-170 92,-170 74,-144 0,-134 -74,-144',C.ink,5),P('0,-268 14,-246 34,-242 20,-226 0,-208 -20,-226 -34,-242 -14,-246',C.orange,6)];
const copBody=()=>[P('-54,-14 54,-14 178,34 214,700 -214,700 -178,34',C.deep,11),K('178,34 214,700 130,700 116,80'),P('-54,-18 0,40 54,-18 36,-26 0,14 -36,-26',C.paper,6),L('0,40 0,700',6),P('100,150 118,176 150,180 128,204 100,232 72,204 50,180 82,176',C.orange,7),R(-150,150,96,70,C.deep,7),L('-150,172 -54,172',5)];
H.fan=(e={})=>[P('-80,-60 -92,-150 -70,-226 0,-250 70,-226 92,-150 80,-60',C.sand,8),ear(-1),ear(1),P('-60,-196 60,-196 76,-110 70,-20 30,18 -30,18 -70,-20 -76,-110',C.skin,9),K('60,-196 76,-110 70,-20 30,18 20,2 50,-30 54,-120'),eye(-28,-118,21,e.wide?20:14,e),eye(28,-118,21,e.wide?20:14,{...e,m:-1}),brow(-28,e.wide?-164:-146,22,4,12,C.sand),brow(28,e.wide?-164:-146,22,-4,12,C.sand),N('-8,-112 -22,-70 0,-56 22,-70 8,-112',C.skin),e.mouth?O(0,-18,18,20,C.ink,5):L('-22,-22 22,-24',7),P('-66,-190 -60,-226 0,-240 60,-226 66,-190 20,-206 -20,-206',C.sand,5)];
const vest=()=>[P('-50,-16 50,-16 160,40 200,600 -200,600 -160,40',C.skin,10),P('-90,10 -46,-4 -30,90 30,90 46,-4 90,10 110,200 150,600 -150,600 -110,200',C.paper,9)];

// ---------- machines and places
const cloud=(x,y,s,f=C.paper,w=9)=>at(S('-120,40 -150,-20 -90,-80 -20,-70 30,-120 110,-90 130,-20 170,20 110,70 0,60',f,w),x,y,s);
const mod=(a,b)=>((a%b)+b)%b;
const jet=(x,y,s,r=0,sx=1)=>at([P('-250,-40 -380,-220 -300,-226 -150,-60',C.pink,9),P('-420,-20 -360,-60 300,-72 390,-54 452,-6 440,22 380,44 -260,56',C.paper,10),K('-420,-20 -260,56 380,44 440,22 380,20 -260,24'),line('-330,-8 442,-4',18,C.pink),P('340,-52 392,-46 420,-22 350,-22',C.ink,5),Array.from({length:13},(_,i)=>R(-230+i*40,-46,18,24,C.deep,4)),P('60,20 160,20 -60,190 -140,190',C.paper,9),P('10,70 110,70 120,120 0,124',C.sand,8),P('-300,-16 -230,-16 -330,60 -390,60',C.pink,8)],x,y,s,r,sx);
// the ground from very high up: coast, streets, tiny roofs
const land=(y0,s=0,z=1)=>{const H0=2200-y0,o=[FR(-300,y0,1700,H0,C.sand)],n=17,row=k=>y0+H0*Math.pow(k,1.7);
 for(let i=-26;i<=26;i++)o.push(line([[540+i*46*z,y0],[540+i*330*z,2200]],i%4?3:7,C.paper));for(let j=1;j<=n;j++){const y=row((j-(s%1))/n);if(y>y0+3)o.push(line([[-300,y],[1400,y]],(j%3?2:4)+4*(y-y0)/H0,C.paper))}
 for(let j=0;j<n;j++)for(let i=-14;i<14;i++){if(mod(i*5+j*7,5)==0)continue;const y=row((j+.5-(s%1))/n),q=(y-y0)/H0;if(q<.02)continue;const X=540+(i+.5)*(46+284*q)*z;if(X<-60||X>1140)continue;const w=(12+70*q)*z,h=5+20*q;o.push(FR(X-w*.2,y-h*.3,w,h,C.ink),FR(X-w*.5,y-h*.5,w,h,[C.pink,C.paper,C.orange,C.deep][mod(i*7+j*3,4)]))}
 o.push(P([[-300,y0],[330,y0],[250,y0+50],[90,y0+120],[130,y0+230],[-10,y0+370],[-60,y0+560],[-300,y0+700]],C.deep,8),[[40,40,110],[-40,130,90],[-10,230,80]].map(([x,y,w])=>line([[x,y0+y],[x+w,y0+y]],6,C.sky)),L([[-300,y0],[1400,y0]],8));return o};
const palm=(x,y,s,q=0)=>at([P('-20,0 -8,-300 6,-520 26,-516 22,-300 24,0',C.sand,8),[-60,-150,-240,-330,-420].map(t=>L([[-14,t],[20,t+8]],5)),[-2.9,-2.35,-1.75,-1.2,-.6,-.1].map((a,i)=>{const c=Math.cos(a+q),n=Math.sin(a+q),X=16,Y=-524;return P([[X,Y],[X+c*120-n*26,Y+n*120+c*26-20],[X+c*250,Y+n*200+70],[X+c*130+n*20,Y+n*110-c*20+20]],C.deep,7)}),O(16,-520,22,20,C.orange,6)],x,y,s);
const house=(x,y,s,f=C.pink,on=1)=>at([P('-260,0 -260,-210 260,-210 260,0',C.paper,10),K('260,-210 260,0 200,0 200,-190'),P('-310,-200 -210,-330 210,-330 310,-200',f,10),K('210,-330 310,-200 230,-200 160,-330'),R(-200,-150,120,90,on?C.orange:C.ink,8),L('-140,-150 -140,-60',6),R(0,-160,80,160,C.deep,8),O(64,-78,6,6,C.paper,2),R(110,-150,70,70,on?C.orange:C.ink,8)],x,y,s);
const fence=(y,c=C.paper)=>[Array.from({length:14},(_,i)=>P([[-60+i*92,y],[-60+i*92,y-190],[-20+i*92,y-226],[20+i*92,y-190],[20+i*92,y]],c,8))];
const gun=(x,y,s,r=0,sx=1)=>at([P('-40,-22 190,-26 190,6 60,8 56,30 24,30 20,10 -12,10 -34,92 -78,86 -58,0',C.ink,6),line('10,-12 176,-14',7,C.sand),P('-34,16 -14,16 -34,84 -68,80',C.orange,5)],x,y,s,r,sx);
const radio=(x,y,s,r=0)=>at([L('50,-90 90,-290',10),P('-80,-90 80,-90 80,120 -80,120',C.deep,9),K('80,-90 80,120 52,120 52,-90'),R(-58,-68,92,44,C.paper,6),[0,20,40,60].map(t=>L([[-56,10+t],[30,10+t]],7)),O(-36,-46,9,9,C.pink,3)],x,y,s,r);
const sandwich=(x,y,s,r=0)=>at([P('-130,40 130,40 122,84 -122,84',C.sand,8),P('-140,18 -100,44 -60,20 -20,46 20,20 60,46 100,20 142,40 136,4 -136,4',C.pink,6),P('-124,8 0,-90 124,8',C.paper,9),K('0,-90 124,8 84,8 -8,-72')],x,y,s,r);
const spark=(x,y,r,n=6,a0=0)=>Array.from({length:n},(_,i)=>{const a=a0+i*6.283/n;return L([[x+Math.cos(a)*r*.5,y+Math.sin(a)*r*.5],[x+Math.cos(a)*r,y+Math.sin(a)*r]],11)});
const burst=(x,y,r,f=C.orange,n=9,a0=0)=>P(Array.from({length:n*2},(_,i)=>{const a=a0+i*Math.PI/n,k=i%2?r*.55:r*(1+.15*Math.sin(i*5));return[x+Math.cos(a)*k,y+Math.sin(a)*k]}),f,8);
const bolt=(x,y,s,r=0)=>at(P('-10,-130 50,-130 16,-30 60,-30 -40,130 -8,10 -54,10',C.orange,7),x,y,s,r);
// strokes for hand-drawn letters and digits, 100 high, 60 wide
const GL={'$':'50,16 12,16 8,48 52,52 50,86 8,86|30,0 30,100','1':'14,18 32,2 32,98','5':'50,2 12,2 10,42 40,40 52,64 40,94 8,94','0':'30,2 52,26 52,74 30,98 8,74 8,26 30,2',',':'22,86 14,116','E':'50,2 10,2 10,98 50,98|10,48 42,48','F':'50,2 10,2 10,98|10,48 42,48','P':'10,98 10,2 46,6 48,46 10,52','T':'4,2 56,2|30,2 30,98','O':'30,2 52,26 52,74 30,98 8,74 8,26 30,2','Z':'8,2 52,2 8,98 52,98','L':'10,2 10,98 50,98','D':'10,2 34,6 52,36 50,70 34,96 10,98 10,2'};
const word=(t,x,y,h,w,c=C.ink,gap=.78)=>[...t].map((g,i)=>(GL[g]||'').split('|').filter(Boolean).map(q=>line(pts(q).map(([a,b])=>[x+(a/100+i*gap)*h,y+b/100*h]),w,c)));
if(typeof module!='undefined')module.exports={C,draw};
