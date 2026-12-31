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
