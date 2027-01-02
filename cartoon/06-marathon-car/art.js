// Ink cartoon art kit: every shape is a list of points; outlines are drawn as uneven filled ink, no images, no filters.
const C={ink:'#191B2A',paper:'#FFF1D6',sky:'#86CBDD',dust:'#DB9F63',leaf:'#4C7C4E',skin:'#F3BE95',red:'#E0402F',blue:'#2C5AA8'};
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
const burst=(x,y,r,f=C.red,n=9,a0=0)=>P(Array.from({length:n*2},(_,i)=>{const a=a0+i*Math.PI/n,k=i%2?r*.55:r*(1+.15*Math.sin(i*5));return[x+Math.cos(a)*k,y+Math.sin(a)*k]}),f,8);
// ---------- helpers
const rnd=(i,k)=>{const v=Math.sin(i*91.7+k*47.3+1.7)*9173.31;return v-Math.floor(v)};
const wide=(x,y,look=0,r=1)=>[P(ell(x,y,27*r,29*r,9),C.paper,7),O(x+look*12*r,y+3,9*r,11*r,C.ink,0)];
const bar=(a,b,w,f=C.leaf,o=6)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,n=[(b[1]-a[1])/d*w/2,-(b[0]-a[0])/d*w/2];return P([[a[0]+n[0],a[1]+n[1]],[b[0]+n[0],b[1]+n[1]],[b[0]-n[0],b[1]-n[1]],[a[0]-n[0],a[1]-n[1]]],f,o)};
const star=(x,y,r,a=0,f=C.paper)=>F(Array.from({length:8},(_,i)=>{const k=i%2?r*.32:r,t=a+i*Math.PI/4;return[x+k*Math.cos(t),y+k*Math.sin(t)]}),f);
const sun=(x,y,r,f=C.paper)=>F(ell(x,y,r,r,50),f);
const puff=(x,y,s,f=C.paper,w=8)=>S(ell(0,0,60,52,7).map(([a,b],i)=>[x+a*s*(1+.2*(i%2)),y+b*s]),f,w);
const ground=(y,f=C.dust,sd=0,a=14)=>P([[-300,y+20]].concat(Array.from({length:9},(_,i)=>[-150+i*180,y+a*Math.sin(i*1.9+sd)]),[[1400,y],[1400,2300],[-300,2300]]),f,10);
const rays=(x,y,s,f,n=12)=>Array.from({length:n},(_,i)=>{const q=6.283/n,a=i*q+s*.12;return F([[x,y],[x+1900*Math.cos(a),y+1900*Math.sin(a)],[x+1900*Math.cos(a+q/2),y+1900*Math.sin(a+q/2)]],f)});
const LITE='#A9DCE8',SAND='#EBBE86',DARK='#1F4079';
// ---------- faces. m: 0 smirk 1 shout 2 grin 3 small o 4 clenched 5 sad 6 panting tongue
const mth=(m,z=1)=>T(m==1?[P('-34,-46 30,-50 40,-4 20,20 -18,18 -38,-6',C.ink,5),F('-25,-42 23,-45 20,-32 -20,-30',C.paper),F('-20,10 -10,-6 12,-6 20,10',C.red)]:m==2?[P('-48,-44 -20,-36 20,-36 48,-44 38,-10 12,4 -12,4 -38,-10',C.paper,7),L('-42,-24 0,-16 42,-24',3),[-22,0,22].map(x=>L([[x,-36],[x,0]],3))]:m==3?O(0,-20,12,15,C.ink,4):m==4?[P('-36,-38 36,-34 32,-6 -34,-10',C.paper,7),[-18,0,18].map(x=>L([[x,-38],[x,-8]],4)),L('-34,-23 34,-20',4)]:m==5?L(curve([[-32,-8],[-12,-26],[12,-26],[32,-8]]),8):m==6?[P('-30,-44 30,-44 34,-10 -34,-10',C.ink,5),P('-16,-20 16,-20 18,26 0,38 -18,26',C.red,5),L('0,-16 0,18',3)]:L(curve([[-32,-20],[-8,-14],[18,-22],[36,-38]]),8),{s:z});
const spiral=(x,y,r,a)=>[O(x,y,r,r,C.paper,6),L(Array.from({length:26},(_,i)=>{const q=a+i*.55;return[x+Math.cos(q)*r*.9*i/26,y+Math.sin(q)*r*.9*i/26]}),6)];
const eyes=(e,x,y,t=0)=>{const dx=t*22,L1=-x+dx,R1=x+dx,n=e.look??0;return e.spin!=null?[spiral(L1,y,30,e.spin),spiral(R1,y,30,-e.spin)]:e.shut?[L1,R1].map(c=>L([[c-20,y+5],[c,y-9],[c+20,y+5]],8)):e.big?[wide(L1,y,n),wide(R1,y,n)]:[eye(L1,y,21,14,{look:n,lid:e.lid??.12}),eye(R1,y,21,14,{look:n,lid:e.lid??.12,m:-1})]};
const brows=(e,x,y,f,t=0)=>{const dx=t*22,u=e.big?20:0;return[brow(-x+dx,y-u,26,e.b??2,14,f),brow(x+dx,y-u,26,-(e.b??2),14,f)]};
const ear=(x,y)=>P([[x-16,y-26],[x+14,y-28],[x+16,y+18],[x-8,y+30]],C.skin,7);
const nose=(t,y,z=1)=>{const d=t<-.15?-1:1;return N([[-7*d,-46],[10*d,-44],[34*d,8],[6*d,18],[-10*d,10]].map(([a,b])=>[a*z+t*26,y+b*z]),C.skin)};
const H={};
// Fred: wedge face, tall ginger quiff, freckles
H.fred=(e={})=>{const t=e.t||0;return[t<.55?ear(66+4*t,-96):[],t>-.55?ear(-68+4*t,-96):[],P('-60,-190 60,-190 70,-108 58,-22 26,36 -26,36 -58,-22 -70,-108',C.skin,9),K('60,-190 70,-108 58,-22 26,36 12,36 42,-26 54,-106'),
 [-1,1].map(m=>P([[m*52,-196],[m*70,-180],[m*68,-112],[m*52,-136]],C.red,6)),
 P('-74,-166 -88,-236 -50,-296 20,-330 104,-312 74,-284 112,-258 72,-226 74,-166 44,-186 -30,-190',C.red,9),K('112,-258 72,-226 74,-166 44,-186 50,-226 74,-284'),L('-52,-216 -30,-262 16,-290',7,1),L('-18,-214 6,-250 44,-266',6,1),
 [[-44,-62],[-32,-54],[-48,-48],[44,-62],[34,-54],[48,-48]].map(([x,y])=>O(x+t*16,y,3.4,3.4,C.red,0)),eyes(e,31,-116,t),brows(e,32,-150,C.red,t),at(mth(e.m??0,.86),t*20,18),nose(t,-76,1.05)]};
// Hicks: long hollow face, flat black hair falling forward, bags
H.hicks=(e={})=>{const t=e.t||0;return[t<.55?ear(58,-100):[],t>-.55?ear(-60,-100):[],P('-54,-206 54,-206 62,-130 46,-58 42,0 16,44 -16,44 -42,0 -46,-58 -62,-130',C.skin,9),K('54,-206 62,-130 46,-58 42,0 16,44 2,44 26,-6 32,-62 46,-130'),
 P('-66,-130 -74,-212 -40,-252 36,-254 76,-214 68,-130 52,-172 38,-196 20,-150 4,-194 -14,-140 -30,-196 -52,-170',C.ink,6),line('-44,-226 30,-232',6,C.blue),
 eyes(e,27,-108,t),brows({b:12,...e},28,-138,C.ink,t),[-1,1].map(m=>L([[m*27+t*22-16,-82],[m*27+t*22,-76],[m*27+t*22+16,-82]],5)),L('-40,-40 -32,-14',5),L('40,-40 32,-14',5),at(mth(e.m??6,.72),t*18,24),nose(t,-62,.9)]};
// Carvajal: round face, beret, curled moustache
H.felix=(e={})=>{const t=e.t||0;return[ear(84,-90),ear(-86,-90),P('-74,-180 74,-180 88,-96 74,-10 34,30 -34,30 -74,-10 -88,-96',C.skin,9),K('74,-180 88,-96 74,-10 34,30 14,30 54,-18 68,-96'),[-1,1].map(m=>P([[m*66,-186],[m*88,-170],[m*84,-104],[m*66,-130]],C.ink,4)),
 eyes(e,35,-106,t),brows(e,36,-138,C.ink,t),e.m?at(mth(e.m,.8),t*18,30):[],nose(t,-66,1),P([[0,-46],[-34,-50],[-62,-34],[-96,-58],[-84,-22],[-44,-14],[0,-26],[44,-14],[84,-22],[96,-58],[62,-34],[34,-50]].map(([a,b])=>[a*.86+t*20,b+4]),C.ink,4),
 P('-92,-170 -128,-214 -90,-262 0,-272 92,-250 120,-204 88,-166 0,-188',C.blue,9),K('92,-250 120,-204 88,-166 30,-182 84,-206'),bar([0,-270],[10,-296],14,C.blue,6)]};
// two other runners: Otto (sandy curls, short beard) and Pete (crew cut, headband)
H.otto=(e={})=>{const t=e.t||0;return[t<.55?ear(74,-94):[],t>-.55?ear(-76,-94):[],P('-66,-180 66,-180 78,-100 66,-10 30,34 -30,34 -66,-10 -78,-100',C.skin,9),K('66,-180 78,-100 66,-10 30,34 14,34 46,-14 58,-100'),P('-74,-78 -50,-34 -30,-46 30,-46 50,-34 74,-78 70,4 36,50 -36,50 -70,4',C.dust,7),eyes(e,31,-114,t),brows(e,32,-144,C.dust,t),at(mth(e.m??0,.8),t*16,26),nose(t,-66,.95),S('-80,-150 -104,-196 -76,-232 -40,-250 -4,-270 40,-254 78,-236 104,-196 82,-148 56,-172 20,-186 -20,-180 -56,-174',C.dust,9)]};
H.pete=(e={})=>{const t=e.t||0;return[t<.55?ear(64,-96):[],t>-.55?ear(-66,-96):[],P('-56,-190 56,-190 66,-110 72,-30 40,30 -40,30 -72,-30 -66,-110',C.skin,9),K('56,-190 66,-110 72,-30 40,30 24,30 52,-34 46,-110'),P('-62,-170 -66,-232 -40,-250 40,-250 66,-232 62,-170',C.ink,7),P('-64,-196 64,-196 66,-162 -66,-162',C.red,6),eyes(e,30,-110,t),brows(e,31,-138,C.ink,t),at(mth(e.m??0,.85),t*18,18),nose(t,-64,1.15)]};
const bowler=(f=C.ink,b=C.red)=>[P('-74,-176 -70,-240 -36,-276 36,-276 70,-240 74,-176',f,8),P('-74,-202 74,-202 76,-176 -76,-176',b,5),P('-112,-182 -80,-172 80,-172 112,-182 92,-156 -92,-156',f,8)];
const boater=(b=C.blue)=>[P('-66,-184 -64,-250 64,-250 66,-184',C.paper,8),P('-67,-210 67,-210 67,-184 -67,-184',b,5),P('-118,-188 118,-188 118,-164 -118,-164',C.paper,8)];
const topper=(b=C.red)=>[P('-64,-180 -76,-330 76,-330 64,-180',C.ink,8),P('-66,-212 66,-212 64,-182 -64,-182',b,5),P('-112,-190 112,-190 96,-160 -96,-160',C.ink,8)];
// trainers
H.bert=(e={})=>{const t=e.t||0;return[ear(88,-90),ear(-90,-90),P('-78,-180 78,-180 92,-90 82,0 44,40 -44,40 -82,0 -92,-90',C.skin,9),K('78,-180 92,-90 82,0 44,40 20,40 60,-10 70,-90'),eyes(e,36,-108,t),brows(e,37,-136,C.dust,t),e.m?at(mth(e.m,.9),t*18,42):[],P([[0,-52],[-50,-46],[-74,4],[-44,-4],[-20,10],[0,-10],[20,10],[44,-4],[74,4],[50,-46]].map(([a,b])=>[a+t*20,b]),C.dust,8),nose(t,-74,1.15),bowler()]};
H.ned=(e={})=>{const t=e.t||0;return[ear(56,-98),ear(-58,-98),P('-52,-186 52,-186 58,-100 56,0 28,30 -28,30 -56,0 -58,-100',C.skin,9),K('52,-186 58,-100 56,0 28,30 14,30 36,-6 40,-100'),[-1,1].map(m=>P([[m*48,-180],[m*64,-176],[m*64,-20],[m*40,-36]],C.ink,4)),eyes(e,27,-112,t),brows(e,28,-142,C.ink,t),at(mth(e.m??0,.74),t*16,14),nose(t,-64,1.15),boater(C.red)]};
H.driver=(e={})=>{const t=e.t||0;return[ear(66,-92),ear(-68,-92),P('-62,-180 62,-180 72,-96 58,-8 24,32 -24,32 -58,-8 -72,-96',C.skin,9),K('62,-180 72,-96 58,-8 24,32 10,32 42,-16 54,-96'),[-1,1].map(m=>[O(m*31+t*22,-108,31,29,C.ink,6),O(m*31+t*22,-108,22,20,LITE,0),O(m*31+t*22+8*(e.look||0),-106,7,9,C.ink,0)]),at(mth(e.m??0,.8),t*18,16),P('-40,-44 -12,-54 0,-46 12,-54 40,-44 24,-32 0,-36 -24,-32',C.ink,3),nose(t,-72,.85),P('-76,-160 -84,-214 -40,-250 50,-250 86,-210 78,-160',C.leaf,8),K('50,-250 86,-210 78,-160 50,-160 58,-210'),P('-60,-170 90,-170 128,-142 60,-148 -60,-150',C.ink,5),e.soot?[[-40,-60],[30,-30],[46,-76],[-20,-10]].map(([x,y],i)=>F(ell(x,y,16+i*3,10,7),C.ink)):[]]};
// the shouter: bald dome, huge black beard
H.shout=(e={})=>{const t=e.t||0;return[ear(80,-110),ear(-82,-110),P('-70,-200 -40,-240 40,-240 70,-200 84,-110 70,-10 -70,-10 -84,-110',C.skin,9),K('40,-240 70,-200 84,-110 70,-10 50,-10 62,-110 50,-196'),P('-86,-96 -62,-58 0,-66 62,-58 86,-96 96,10 60,80 20,110 0,84 -24,112 -62,78 -96,10',C.ink,8),at(mth(e.m??1,1.15),t*14,24),eyes({lid:.1,...e},34,-124,t),brows({b:-14,...e},36,-154,C.ink,t),nose(t,-82,1.1),L('-34,-206 34,-206',5),L('-26,-222 26,-222',4)]};
// Alice: piled hair, huge blue hat with a red feather
H.alice=(e={})=>{const t=e.t||0;return[P('-84,-120 -100,-196 -60,-240 60,-240 100,-196 84,-120 60,-60 -60,-60',C.dust,8),P('-54,-186 54,-186 62,-100 38,-10 12,28 -12,28 -38,-10 -62,-100',C.skin,8),K('54,-186 62,-100 38,-10 12,28 2,28 24,-16 46,-100'),eyes(e,27,-102,t),brows({b:3,...e},28,-130,C.dust,t),[-1,1].map(m=>L([[m*(27+18)+t*22,-108],[m*(27+32)+t*22,-118]],5)),e.m?at(mth(e.m,.62),t*16,8):P([[-18,-22],[-6,-30],[0,-26],[6,-30],[18,-22],[0,-10]].map(([a,b])=>[a+t*16,b]),C.red,3),nose(t,-58,.62),P('-60,-170 -76,-190 -60,-140',C.dust,5),
 P('-170,-196 -60,-176 60,-176 176,-204 120,-164 0,-152 -120,-158',C.blue,9),P('-80,-184 -70,-262 20,-282 84,-250 84,-186',C.blue,9),P('-82,-212 84,-214 84,-186 -82,-184',C.paper,5),P('40,-210 60,-300 130,-350 190,-330 160,-310 196,-286 150,-270 168,-242 110,-240 76,-200',C.red,7),L('66,-214 100,-276 150,-318',5,1)]};
// crowd people, cheap: i picks looks. mood 0 cheer 1 angry 2 shock
const bystander=(i,mood=0,s=0)=>{const w=54+22*rnd(i,1),hat=i%5,f=[C.blue,C.leaf,C.red,C.ink,C.dust][(i*3)%5],j=Math.sin(s*12+i*2)*.5+.5,up=mood==0;
 return[up?[arm(-90,70,-158-10*j,-176,{f,u:110,l:100,w:28,hand:'open',hs:1.2}),arm(90,70,158+10*j,176,{f,u:110,l:100,w:28,hand:'open',hs:1.2})]:mood==1?arm(90,70,150,176+18*j,{f,u:110,l:100,w:28,hs:1.3}):[],P([[-40,-10],[40,-10],[120,40],[130,420],[-130,420],[-120,40]],f,9),P('-30,-10 30,-10 0,70',C.paper,5),
 P([[-w,-170],[w,-170],[w+8,-90],[w*.7,24],[-w*.7,24],[-w-8,-90]],C.skin,8),K([[w,-170],[w+8,-90],[w*.7,24],[w*.4,24],[w*.75,-90]]),eyes({big:mood==2,look:mood==0?0:.5,lid:0},26,-104),brows({b:mood==1?-12:6,big:mood==2},27,-136,C.ink),at(mth(mood==1?1:mood==2?3:i%2?1:2,.8),0,10),i%3==1?P('-36,-44 0,-54 36,-44 44,-28 0,-36 -44,-28',C.ink,3):[],nose(.2,-66,.8),
 hat==0?boater(C.red):hat==1?bowler(C.ink,C.blue):hat==2?boater(C.blue):hat==3?topper():[P('-70,-140 -84,-200 -40,-236 50,-234 84,-196 72,-140 50,-172 -50,-172',C.ink,6),P('-130,-200 0,-180 130,-204 60,-170 -70,-168',C.red,7)]]};
// ---------- bodies
function leg(x,y,a,b,{u=140,l=140,w=34,f=C.blue,m=1,sock=C.ink,ft=0,k:sc=1}={}){const A=rad(a),B=rad(b),k=[x+Math.sin(A)*u,y+Math.cos(A)*u],h=[k[0]+Math.sin(B)*l,k[1]+Math.cos(B)*l],g=B+rad(ft),q=(p,c,d)=>[p[0]+Math.cos(c)*d,p[1]-Math.sin(c)*d],loc=s=>pts(s).map(([i,j])=>[i*m*sc,j*sc]).map(([i,j])=>[h[0]+Math.cos(g)*i+Math.sin(g)*j,h[1]-Math.sin(g)*i+Math.cos(g)*j]),z=[x+Math.sin(A)*u*.62,y+Math.cos(A)*u*.62];
 return[P(loc('-26,-26 26,-26 28,10 70,24 88,42 84,56 -30,56 -32,16'),C.ink,6),P(loc('-32,54 86,54 84,66 -32,66'),C.dust,4),arm(x,y,a,b,{f:C.skin,u,l,w:w*.86,cw:8}).slice(1),P(loc('-29,-50 29,-50 29,-18 -29,-18'),sock,6),
 P([q([x,y],A,-w*1.2),q([x,y],A,w*1.2),q(z,A,w*1.3),q(z,A,-w*1.3)],f,8)]}
// arm that reaches a point: shoulder, target, bend side
const reach=(x,y,X,Y,o={})=>{const u=o.u||120,l=o.l||110,hk=34*(o.hs||1),dx=X-x,dy=Y-y,D0=Math.hypot(dx,dy),d=Math.min(u+l-2,Math.max(Math.abs(u-l)+2,D0-hk)),A=Math.atan2(dx,dy),q=Math.acos(Math.max(-1,Math.min(1,(u*u+d*d-l*l)/(2*u*d)))),a=A+(o.bend||1)*q,tx=x+Math.sin(A)*d,ty=y+Math.cos(A)*d,ex=x+Math.sin(a)*u,ey=y+Math.cos(a)*u;let b=Math.atan2(tx-ex,ty-ey);while(b-a>Math.PI)b-=2*Math.PI;while(a-b>Math.PI)b+=2*Math.PI;return arm(x,y,a*180/Math.PI,b*180/Math.PI,{...o,u,l})};
// kit colours per runner: [vest, band, shorts]
const V={fred:[C.paper,C.blue,C.blue],hicks:[C.paper,C.red,C.ink],a:[C.leaf,C.paper,C.ink],b:[C.sky,C.ink,C.red],c:[C.red,C.paper,C.ink],felix:[C.paper,C.paper,C.ink]};
const legs=(p)=>{const th=10+44*Math.sin(p),b=14+84*Math.max(0,Math.cos(p));return[th,th-b]};
// side runner facing right, neck at 0,0, soles near y 590. p = phase
const runner=(h,v,p,o={})=>{const[a1,b1]=o.L1||legs(p),[a2,b2]=o.L2||legs(p+Math.PI),sw=46*Math.sin(p),sl=o.sleeve?v[0]:C.skin,A=o.A||{},y=o.still?0:-16*Math.abs(Math.cos(p));
 return T([arm(16,44,A.fa??sw-6,A.fb??sw+84,{f:sl,u:108,l:100,w:27,hs:1.2,hand:A.fh||'fist'}),leg(8,244,a2,b2,{f:v[2]}),leg(-6,244,a1,b1,{f:v[2]}),
 P('-48,-10 40,-14 72,36 66,130 58,256 -64,256 -70,130 -68,36',v[0],10),K('-48,-10 -68,36 -70,130 -64,256 -36,256 -44,130 -44,40'),v[1]==v[0]?[]:P('-70,104 67,98 64,146 -69,152',v[1],6),P('-24,-20 20,-22 30,10 -4,28 -32,10',C.skin,6),
 at(h({t:.8,...o}),14,-16,1,o.tilt??.05),o.over||[],arm(-10,48,A.na??-sw-6,A.nb??-sw+84,{f:sl,u:108,l:100,w:29,hs:1.25,hand:A.nh||'fist'})],{y,r:o.lean??.1})};
// front figure, neck at 0,0
const fbody=(v,o={})=>[o.legs===0?[]:[leg(-42,262,o.ll??-6,o.lk??2,{f:v[2],m:-1}),leg(42,262,o.rl??6,o.rk??-2,{f:v[2]})],P('-50,-10 50,-10 102,20 92,120 82,280 -82,280 -92,120 -102,20',v[0],10),K('50,-10 102,20 92,120 82,280 50,280 62,120 66,30'),v[1]==v[0]?[]:P('-92,106 92,106 90,158 -90,158',v[1],6),P('-40,-16 40,-16 44,8 0,44 -44,8',C.skin,6)];
const front=(h,v,o={})=>[o.behind?arms(v,o):[],fbody(v,o),at(h(o),0,-22,1.02,o.tilt||0),o.behind?[]:arms(v,o)];
const arms=(v,o)=>{const f=o.sleeve?v[0]:C.skin;return[arm(-92,44,o.la??-14,o.lb??6,{f,u:116,l:106,w:29,hs:1.3,hand:o.lh||'fist'}),arm(92,44,o.ra??14,o.rb??-6,{f,u:116,l:106,w:29,hs:1.3,hand:o.rh||'fist'})]};
// suit front
const suit=(f=C.leaf,W=1,o={})=>[P([[-46,-10],[46,-10],[124*W,26],[132*W,150],[122*W,420],[-122*W,420],[-132*W,150],[-124*W,26]],f,10),K([[46,-10],[124*W,26],[132*W,150],[122*W,420],[80*W,420],[92*W,150]]),P('-40,-16 40,-16 16,150 -16,150',C.paper,6),P('-16,0 0,-10 16,0 10,18 20,100 0,126 -20,100 -10,18',o.tie||C.red,5),P('-46,-16 -80,60 -16,170 -22,40',f,7),P('46,-16 80,60 16,170 22,40',f,7)];
const trouser=(f=C.ink,a=0,b=0)=>[bar([-50,400],[-58+a,700],78,f,8),bar([50,400],[58+b,700],78,f,8),[[-58+a,-1],[58+b,1]].map(([x,m])=>P([[x-34,690],[x+34,690],[x+34+m*26,730],[x-34+m*26,730]],C.ink,5))];
// ---------- the car. ground at y 0, faces right, about 940 long
const wheel=(x,y,r,a)=>[{...O(x,y,r,r,null,30)},O(x,y,r*.84,r*.84,null,6),Array.from({length:5},(_,i)=>{const q=a+i*Math.PI/5;return line([[x+r*.9*Math.cos(q),y+r*.9*Math.sin(q)],[x-r*.9*Math.cos(q),y-r*.9*Math.sin(q)]],11,C.dust)}),Array.from({length:5},(_,i)=>{const q=a+.1+i*Math.PI/5;return L([[x+r*.9*Math.cos(q),y+r*.9*Math.sin(q)],[x-r*.9*Math.cos(q),y-r*.9*Math.sin(q)]],4)}),O(x,y,r*.2,r*.2,C.paper,7)];
const car=(a=0,o={})=>[P('-420,-150 430,-150 430,-104 -420,-104',C.ink,6),
 P('-400,-330 -424,-520 -380,-540 -340,-400 -340,-330',C.ink,7),o.back||[],P('-40,-330 -62,-500 -24,-514 10,-390 10,-330',C.ink,7),o.driver||[],bar([170,-300],[110,-440],14,C.dust,5),O(106,-446,16,56,null,13),
 P('-430,-400 -70,-360 -50,-150 -400,-150',C.red,11),K('-420,-206 -56,-206 -50,-150 -400,-150'),line('-392,-366 -100,-332',8,C.paper),
 P('-50,-340 60,-330 90,-230 190,-230 210,-150 -50,-150',C.red,11),K('-50,-190 200,-190 210,-150 -50,-150'),
 o.hood?at([P('0,0 210,10 200,-20 20,-34',C.red,9)],190,-318,1,-o.hood):[],o.hood?P('186,-300 400,-290 400,-240 186,-240',C.ink,6):[],P(o.hood?'180,-270 410,-270 420,-150 190,-150':'180,-320 380,-306 412,-270 420,-150 190,-150',C.red,11),K('186,-196 418,-196 420,-150 190,-150'),[250,290,330].map(x=>L([[x,-268],[x,-214]],7)),
 P('404,-290 440,-290 440,-140 404,-140',C.dust,8),O(452,-330,40,44,C.dust,9),O(468,-330,20,32,C.paper,5),
 o.nofront?[]:wheel(310,-112,112,a),wheel(-270,-112,112,a),P('-420,-170 -380,-250 -270,-268 -160,-250 -110,-170 -130,-170 -190,-226 -270,-240 -360,-222 -396,-170',C.ink,5),o.nofront?[]:P('170,-170 210,-250 310,-268 410,-250 450,-176 430,-170 390,-226 310,-240 230,-222 196,-170',C.ink,5)];
// Fred lounging in the back seat
const lounge=(e={},o={})=>{const w=o.w??0;return[leg(-130,-360,78,86,{f:C.blue,u:130,l:120,ft:20}),arm(-296,-470,-150,-215,{f:C.skin,u:110,l:96,w:27,hs:1.2}),P('-330,-500 -250,-516 -180,-470 -130,-330 -190,-300 -330,-310',C.paper,10),P('-334,-430 -166,-420 -146,-376 -334,-380',C.blue,6),P('-300,-514 -256,-520 -246,-490 -280,-470',C.skin,6),at(H.fred({t:.5,m:2,b:6,lid:.2,...e}),-280,-524,.98,e.tilt??-.16),arm(-196,-452,o.a??138,o.b??176+w,{f:C.skin,u:112,l:104,w:29,hs:1.45,hand:'open'})]};
// two legs hung over the side of the car
const dangling=(s=0)=>[leg(-216,-348,64,8+6*Math.sin(s*5),{f:C.blue,u:112,l:104}),leg(-170,-352,70,-2+6*Math.sin(s*5+1.5),{f:C.blue,u:112,l:104})];
const driver=(e={},a=0)=>at([suit(C.leaf,.86),at(H.driver({t:.8,...e}),6,-22,.95,e.tilt||0),arm(-60,60,66,96,{f:C.leaf,cuff:C.paper,u:96,l:84,w:28,hs:1.15})],20,-486,.86);
const wreath=(x,y,s=1,r=0)=>at([O(0,0,92,42,null,10),Array.from({length:16},(_,i)=>{const a=i*.3927;return at(P('0,0 14,-26 0,-58 -14,-26',C.leaf,6),92*Math.cos(a),42*Math.sin(a),.95,a+Math.PI/2+.5)})],x,y,s,r);
const bottle=(x,y,s=1,r=0,f=C.dust,inner=[])=>at([P('-22,-170 22,-170 24,-110 62,-60 62,140 -62,140 -62,-60 -24,-110',f,10),K('24,-110 62,-60 62,140 34,140 36,-50'),P('-26,-200 26,-200 26,-162 -26,-162',C.red,7),P('-50,-36 50,-36 50,100 -50,100',C.paper,6),inner],x,y,s,r);
// rat, facing the viewer, feet at 0,0
const rat=(o={})=>[L(curve([[40,-20],[120,-10],[160,-60],[220,-40]]),12),P('-60,0 -76,-90 -40,-150 40,-150 76,-90 60,0',C.dust,9),K('40,-150 76,-90 60,0 30,0 44,-90'),P('-30,-10 -36,-80 0,-110 36,-80 30,-10',SAND,5),[-1,1].map(m=>O(m*62,-262,40,42,C.dust,8)),[-1,1].map(m=>O(m*62,-260,22,24,C.skin,4)),P('-62,-230 62,-230 66,-180 20,-118 -20,-118 -66,-180',C.dust,9),o.dead?[-1,1].map(m=>[L([[m*30-14,-206],[m*30+14,-178]],8),L([[m*30+14,-206],[m*30-14,-178]],8)]):[wide(-30,-192,0,.8),wide(30,-192,0,.8)],O(0,-126,14,11,C.red,5),P('-12,-112 12,-112 10,-92 -10,-92',C.paper,4),[-1,1].map(m=>[L([[m*20,-136],[m*90,-150]],4),L([[m*20,-130],[m*92,-126]],4)]),o.up?[bar([-60,-110],[-110,-190+(o.j||0)],24,C.dust,7),bar([60,-110],[110,-190-(o.j||0)],24,C.dust,7)]:[]];
const tree=(x,y,s)=>at([P('-50,0 -34,-420 40,-420 60,0',C.dust,11),K('40,-420 60,0 20,0 14,-420'),S('-330,-420 -360,-620 -220,-800 0,-870 220,-800 350,-620 320,-430 160,-380 0,-420 -160,-370',C.leaf,12),[[-190,-560],[-60,-720],[110,-640],[210,-500],[-90,-480]].map(([a,b])=>apple(a,b,.62))],x,y,s);
const apple=(x,y,s=1,o={})=>at([S('0,-44 40,-60 70,-20 50,46 0,56 -50,46 -70,-20 -40,-60',o.f||C.red,8),L('0,-44 10,-84',8),P('10,-74 50,-96 46,-66',C.leaf,5),o.rot?[F(ell(-24,10,22,18,8),C.ink),F(ell(28,-16,12,10,8),C.ink)]:line('-44,-22 -46,10',7,C.paper),o.worm!=null?[bar([44,-10],[86,-40-10*Math.sin(o.worm)],24,C.skin,6),O(92,-46-10*Math.sin(o.worm),17,16,C.skin,6),O(97,-50-10*Math.sin(o.worm),4,5,C.ink,0)]:[]],x,y,s);
const medal=(x,y,s,r=0)=>at([P('-30,-110 30,-110 22,-34 -22,-34',C.red,7),O(0,18,58,58,C.dust,9),star(0,18,40,0,C.paper)],x,y,s,r);
// big wheel of the 1904 fair
const ferris=(x,y,r,a)=>[P([[x-r*.55,y+r*1.25],[x-16,y-10],[x+16,y-10],[x+r*.55,y+r*1.25],[x+r*.42,y+r*1.25],[x,y+50],[x-r*.42,y+r*1.25]],C.ink,4),O(x,y,r,r,null,18),O(x,y,r*.86,r*.86,null,8),Array.from({length:6},(_,i)=>{const q=a+i*Math.PI/6;return L([[x+r*Math.cos(q),y+r*Math.sin(q)],[x-r*Math.cos(q),y-r*Math.sin(q)]],7)}),O(x,y,34,34,C.red,8),Array.from({length:12},(_,i)=>{const q=a+i*Math.PI/6,X=x+r*Math.cos(q),Y=y+r*Math.sin(q);return P([[X-34,Y],[X+34,Y],[X+30,Y+46],[X-30,Y+46]],i%2?C.red:C.paper,6)})];
const flag=(x,y,s,f,t=0)=>at([bar([0,0],[0,-260],12,C.ink,2),P([[6,-256],[70,-250+14*Math.sin(t)],[140,-256+18*Math.sin(t+1)],[110,-216+14*Math.sin(t+1)],[140,-176+18*Math.sin(t+1)],[70,-170+14*Math.sin(t)],[6,-176]],f,7)],x,y,s);
const stadium=(x,y,s,t=0)=>at([P('-520,0 -520,-190 520,-190 520,0',SAND,10),Array.from({length:9},(_,i)=>P([[-480+i*110,0],[-480+i*110,-90],[-445+i*110,-130],[-410+i*110,-90],[-410+i*110,0]],C.ink,4)),P('-550,-230 550,-230 540,-180 -540,-180',C.paper,8),[-480,-240,0,240,480].map((X,i)=>flag(X,-226,.8,[C.red,C.blue][i%2],t*6+i))],x,y,s);
const bubble=(x,y,s,inner=[],m=1)=>at([P([[-260,-170],[250,-184],[286,-20],[250,150],[60,150],[m*-100,270],[-60,150],[-250,146],[-284,-10]],C.paper,12),inner],x,y,s);
const tape=(y,dx=0)=>P([[-100,y],[540+dx,y+Math.abs(dx)*.1],[1180,y-10],[1180,y+34],[540+dx,y+46+Math.abs(dx)*.1],[-100,y+44]],C.red,8);
if(typeof module!='undefined')module.exports={C,draw};
