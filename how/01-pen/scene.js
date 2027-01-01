// HOW IT WORKS 1: a ballpoint pen. Real 3D, units = millimetres, pen axis = Y, ball centre = origin.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const D=window.DATA, W=1080,H=1920,PI=Math.PI;
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,k)=>a+(b-a)*k, ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k);};
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.0; r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.03).texture; s.environmentIntensity=.62;
const cam=new THREE.PerspectiveCamera(28,W/H,.05,2000);
function bgTex(a,b){const c=document.createElement('canvas');c.width=270;c.height=480;const g=c.getContext('2d'),q=g.createRadialGradient(135,190,10,135,230,330);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(0,0,270,480);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
const BG={warm:bgTex('#ffc46b','#d9731f'),teal:bgTex('#2f9aa0','#0b3c48'),pink:bgTex('#f7a392','#b8434a')};
const key=new THREE.DirectionalLight(0xfff0dc,2.6); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=6; key.shadow.bias=-.0005; s.add(key,key.target);
const rim=new THREE.DirectionalLight(0xbfe0ff,1.3); s.add(rim,rim.target);
function light(c,R){key.position.set(c.x-R*.9,c.y+R*1.3,c.z+R*1.5);key.target.position.copy(c);Object.assign(key.shadow.camera,{left:-R,right:R,top:R,bottom:-R,near:.01,far:R*6});key.shadow.camera.updateProjectionMatrix();key.shadow.normalBias=R*.004;rim.position.set(c.x+R*1.5,c.y+R*.6,c.z-R*1.2);rim.target.position.copy(c);}
// ---------- materials
const M={
 brass:new THREE.MeshStandardMaterial({color:0xe0a850,metalness:1,roughness:.26,side:THREE.DoubleSide}),
 cut:new THREE.MeshStandardMaterial({color:0xf3c878,metalness:.35,roughness:.5,side:THREE.DoubleSide}),
 steel:new THREE.MeshStandardMaterial({color:0xdfe5ec,metalness:1,roughness:.14}),
 ink:new THREE.MeshPhysicalMaterial({color:0x1230d8,roughness:.16,clearcoat:1,clearcoatRoughness:.08,side:THREE.DoubleSide}),
 inkcut:new THREE.MeshStandardMaterial({color:0x0a20b4,roughness:.8,envMapIntensity:.2,side:THREE.DoubleSide}),
 clear:new THREE.MeshPhysicalMaterial({color:0xd8ecff,roughness:.05,clearcoat:1,transparent:true,opacity:.24,depthWrite:false,side:THREE.DoubleSide}),
 tube:new THREE.MeshPhysicalMaterial({color:0xf4f8ff,roughness:.2,transparent:true,opacity:.16,depthWrite:false,side:THREE.DoubleSide}),
 tubecut:new THREE.MeshStandardMaterial({color:0xffffff,roughness:.5,side:THREE.DoubleSide}),
 blue:new THREE.MeshPhysicalMaterial({color:0x1746e0,roughness:.3,clearcoat:.8,side:THREE.DoubleSide}),
 paper:new THREE.MeshStandardMaterial({color:0xfbf7ee,roughness:.95}),
 dark:new THREE.MeshStandardMaterial({color:0x14100c,roughness:.9,side:THREE.DoubleSide}),
 red:new THREE.MeshPhysicalMaterial({color:0xe5322d,roughness:.35,clearcoat:.7}),
 air:new THREE.MeshStandardMaterial({color:0xffffff,emissive:0xbff2ff,emissiveIntensity:.75,roughness:.4}),
 wood:new THREE.MeshStandardMaterial({color:0xb77a42,roughness:.6}),
 flesh:new THREE.MeshPhysicalMaterial({color:0xf08a86,roughness:.42,clearcoat:.45,side:THREE.DoubleSide}),
 fleshcut:new THREE.MeshStandardMaterial({color:0xffb9ae,roughness:.6,side:THREE.DoubleSide}),
};
const mesh=(g,m,sh=true)=>{const o=new THREE.Mesh(g,m);o.castShadow=sh;o.receiveShadow=sh;return o;};
// solid of revolution from a closed [r,y] profile; half=true leaves the front (+z) open and adds the cut faces
function rev(pts,mat,{half=false,cut=M.cut,seg=96}={}){
  const G=new THREE.Group(), p=[...pts,pts[0]].map(a=>new THREE.Vector2(a[0],a[1]));
  // Lathe: x=r sin(phi), z=r cos(phi). Back half = phi from 90 to 270 degrees
  const g=half?new THREE.LatheGeometry(p,seg/2,PI/2,PI):new THREE.LatheGeometry(p,seg); G.add(mesh(g,mat,!mat.transparent));
  if(half) for(const k of [1,-1]){const sh=new THREE.Shape(pts.map(a=>new THREE.Vector2(a[0]*k,a[1])));const f=mesh(new THREE.ShapeGeometry(sh),cut,!mat.transparent);f.position.z=.0005;G.add(f);}
  return G;
}
// ---------- pen parts
const R0=.5, TUBE=[1.15,1.55], BAR=[3.1,4.1], Ytip=10.5, Ytop=118, Yend=128, HOLE=66;
const sockIn=[]; for(let i=0;i<=10;i++){const a=lerp(-.42,.9,i/10);sockIn.push([Math.cos(a)*(R0+.035),Math.sin(a)*(R0+.035)]);}
const coneP=[[.62,-.2],[1.45,6.2],[1.45,7.2],[2.0,7.2],[2.0,9.0],[1.15,9.0],[1.15,Ytip+1.5],[.75,Ytip+1.5],[.75,2.4],[.24,1.35],[.24,.62],...sockIn.slice().reverse().map(a=>[Math.max(a[0],.24),a[1]])];
function inkBody(top,half){ // ink from just above the ball up to `top`
  const arc=(q,a,b,n=8)=>Array.from({length:n+1},(_,i)=>{const z=lerp(a,b,i/n);return [Math.cos(z)*q,Math.sin(z)*q];});
  return rev([...arc(R0+.006,PI/2,.1),...arc(R0+.033,.1,1.1),[.238,.62],[.238,1.35],[.74,2.42],[.73,Ytip+1.5],[TUBE[0]-.01,Ytip+1.5],[TUBE[0]-.01,top-.5],[.7,top-.18],[0,top]],M.ink,{half,cut:M.inkcut});
}
function ballMesh(){ // ball with ink film on most of it and bright metal patches so the roll is visible
  const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d');g.fillStyle='#dfe6ee';g.fillRect(0,0,1024,512);
  let sd=5;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;
  g.fillStyle='#1634dc';for(let i=0;i<46;i++){g.beginPath();g.ellipse(rn()*1024,90+rn()*332,20+rn()*46,10+rn()*26,rn()*3,0,7);g.fill();}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=THREE.RepeatWrapping;
  const G=new THREE.Group(), b=mesh(new THREE.SphereGeometry(R0,64,48),new THREE.MeshPhysicalMaterial({map:t,metalness:.55,roughness:.2,clearcoat:1}));
  b.rotation.x=PI/2; G.add(b); return G; // texture axis along z so rolling about z slides spots past the viewer
}
// full pen (used whole, with clear barrel)
function pen(half){
  const G=new THREE.Group();
  G.add(rev(coneP,M.brass,{half}));
  const ball=ballMesh();G.add(ball);
  if(half){const gc=document.createElement('canvas');gc.width=256;gc.height=4;const gg=gc.getContext('2d'),gr=gg.createLinearGradient(0,0,256,0);gr.addColorStop(0,'#000');gr.addColorStop(.3,'#fff');gr.addColorStop(.86,'#fff');gr.addColorStop(1,'#000');gg.fillStyle=gr;gg.fillRect(0,0,256,4);const f=mesh(new THREE.SphereGeometry(R0+.004,64,48,PI*.42,PI*1.16),new THREE.MeshPhysicalMaterial({color:0x1130d6,alphaMap:new THREE.CanvasTexture(gc),transparent:true,opacity:.9,roughness:.15,clearcoat:1}),false);f.rotation.x=PI/2;f.scale.x=1;G.add(f);G.userData.film=f;}
  const tube=rev([[TUBE[0],Ytip],[TUBE[1],Ytip],[TUBE[1],Ytop-4],[TUBE[0],Ytop-4]],M.tube,{half,cut:M.tubecut});G.add(tube);
  // blue nose that holds the tip in the barrel
  G.add(rev([[2.02,6.6],[2.5,5.6],[4.1,13],[4.1,16],[3.05,16],[3.05,20],[1.62,20],[1.62,9.2],[2.02,9.2]],M.blue,{half,cut:M.blue}));
  // barrel with a real hole: built from a shape rolled round the axis
  const bar=new THREE.Group(); const y0=16,y1=Ytop, seg=128;
  const sh=new THREE.Shape([[-PI,y0],[PI,y0],[PI,y1],[-PI,y1]].map(a=>new THREE.Vector2(a[0]*BAR[1],a[1])));
  bar.add(barrelShell(half)); G.add(bar);
  G.add(rev([[0,Ytop-3],[3.05,Ytop-3],[3.05,Ytop],[4.15,Ytop],[4.15,Yend-2],[3.3,Yend],[0,Yend]],M.blue,{half,cut:M.blue}));
  G.userData.ball=ball; return G;
}
function barrelShell(half){
  const G=new THREE.Group(), hr=.75;
  for(const [rad,op] of [[BAR[1],1],[BAR[0],1]]){
    const g=new THREE.CylinderGeometry(rad,rad,Ytop-16,128,1,true,half?PI/2:0,half?PI:2*PI);g.translate(0,(Ytop+16)/2,0);
    const m=M.clear.clone(); m.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position;');
      sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>\nif(${half?'vP.x>0.0&&length(vec2(vP.z':'vP.z>0.0&&length(vec2(vP.x'},vP.y-${HOLE.toFixed(1)}))<${half?1.1:hr}) discard;`);};
    G.add(mesh(g,m,false));
  }
  if(!half){ // wall of the hole, so it reads as drilled through thick plastic
    const w=mesh(new THREE.CylinderGeometry(hr,hr,1.02,48,1,true),new THREE.MeshPhysicalMaterial({color:0x8fb4d8,roughness:.15,transparent:true,opacity:.75,side:THREE.DoubleSide}),false);w.rotation.x=PI/2;w.position.set(0,HOLE,3.58);G.add(w);
    const t=mesh(new THREE.TorusGeometry(hr+.03,.07,16,64),new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.1,clearcoat:1}),false);t.position.set(0,HOLE,4.08);G.add(t);
  } else for(const [k,a,b] of [[-1,16,Ytop],[1,16,HOLE-1.1],[1,HOLE+1.1,Ytop]]){const f=mesh(new THREE.PlaneGeometry(BAR[1]-BAR[0],b-a),new THREE.MeshStandardMaterial({color:0xe8f4ff,roughness:.3,transparent:true,opacity:.85,side:THREE.DoubleSide}),false);f.position.set(k*(BAR[0]+BAR[1])/2,(a+b)/2,0);G.add(f);}
  return G;
}
function cap(half){ // cap sits over the tip; its closed end points down (-y), with a hole through it
  const h=.95;
  const G=new THREE.Group(); G.add(rev([[h,-6],[1.9,-6],[2.6,-5.2],[5.0,18],[5.2,30],[4.3,30],[4.15,18],[1.9,-3.6],[h,-3.6]],M.blue,{half,cut:new THREE.MeshStandardMaterial({color:0x5f86ff,roughness:.5,side:THREE.DoubleSide})}));
  if(!half){const c=mesh(new THREE.CapsuleGeometry(.95,24,12,28),M.blue);c.scale.z=.7;c.position.set(5.0,16,-3.6);G.add(c);}
  return G;
}
// ---------- props
function arrowDots(n,size){const a=[];for(let i=0;i<n;i++){const o=mesh(new THREE.SphereGeometry(size,16,12),M.air,false);a.push(o);}return a;}
const scenes={}; const add=(n,...o)=>{const g=new THREE.Group();g.add(...o.filter(Boolean));g.visible=false;s.add(g);scenes[n]=g;return g;};
// A whole pen
const penA=pen(false), inkA=inkBody(92,false); penA.add(inkA); const gA=add('whole',penA);
const plug=mesh(new THREE.LatheGeometry([[0,-1.6],[.9,-1.6],[1.12,-1.5],[1.2,-1.3],[1.2,-.5],[1.12,-.35],[.74,-.3],[.64,1.5],[.5,1.6],[0,1.6]].map(a=>new THREE.Vector2(...a)),64),new THREE.MeshPhysicalMaterial({color:0xd3221f,roughness:.5,clearcoat:.3,side:THREE.DoubleSide})); plug.rotation.x=-PI/2; gA.add(plug);
// B cut pen
const penB=pen(true); const gB=add('cut',penB); let inkB=null,inkBtop=-1;
function setInk(top){if(Math.abs(top-inkBtop)<.02)return;if(inkB){penB.remove(inkB);inkB.traverse(o=>o.geometry&&o.geometry.dispose());}inkB=inkBody(top,true);penB.add(inkB);inkBtop=top;}
const dotsB=arrowDots(46,.34); gB.add(...dotsB);
// paper strip + ink line under the ball
const paper=mesh(new THREE.BoxGeometry(60,.5,30),M.paper); paper.position.y=-R0-.25;
const grain=(()=>{const c=document.createElement('canvas');c.width=2048;c.height=1024;const g=c.getContext('2d');g.fillStyle='#fbf7ee';g.fillRect(0,0,2048,1024);let sd=9;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;for(let i=0;i<5200;i++){g.strokeStyle=`rgba(${150+rn()*50|0},${130+rn()*40|0},100,${.1+rn()*.2})`;g.lineWidth=1+rn()*2;const x=rn()*2048,y=rn()*1024,a=rn()*6;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*18,y+Math.sin(a)*18);g.stroke();}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(3,3);t.anisotropy=8;return t;})();
paper.material=new THREE.MeshStandardMaterial({map:grain,roughness:.95});
const line=mesh(new THREE.BoxGeometry(1,.006,.62),M.inkcut); line.position.y=-R0+.004;
const gP=add('paper',paper,line);
// C paint roller on a wall
const roll=new THREE.Group(); {const c=mesh(new THREE.CylinderGeometry(9,9,46,64),new THREE.MeshPhysicalMaterial({color:0x1738e0,roughness:.55,clearcoat:.5}));c.rotation.z=PI/2;const sp=new THREE.Group();sp.add(c);roll.add(sp);roll.userData.sp=sp;
 for(const k of [-1,1]){const e=mesh(new THREE.CylinderGeometry(7.6,7.6,1.4,48),M.tubecut);e.rotation.z=PI/2;e.position.x=k*23.6;roll.add(e);}
 const pts=[V(24,0,0),V(31,0,0),V(33,-3,2),V(33,-20,8),V(30,-27,10),V(4,-32,13),V(0,-37,14),V(0,-46,16)];const w=mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,false,'catmullrom',.2),120,1.3,16),M.steel);roll.add(w);
 const h=mesh(new THREE.CapsuleGeometry(4.2,30,10,32),M.red);h.position.set(0,-66,21.5);h.rotation.x=-.25;roll.add(h);}
const wall=mesh(new THREE.PlaneGeometry(400,500),M.paper); wall.position.z=-10.2; const painted=mesh(new THREE.PlaneGeometry(45,1),M.ink,false); painted.position.z=-10.05; painted.receiveShadow=true;
const gC=add('roller',roll,wall,painted);
// D thick ink stretching off a wooden dipper
const dip=new THREE.Group();{const h=mesh(new THREE.CylinderGeometry(1.5,1.5,70,32),M.wood);h.position.y=46;dip.add(h);for(let i=0;i<6;i++){const d=mesh(new THREE.CylinderGeometry([5,7.4,8.4,8.4,7.4,5][i],[5,7.4,8.4,8.4,7.4,5][i],1.7,48),M.wood);d.position.y=12-i*3.1;dip.add(d);}}
const gD=add('dip',dip); let drip=null; const pool=mesh(new THREE.SphereGeometry(1,64,24),M.ink); gD.add(pool);
const dish=rev([[0,-52],[24,-52],[30,-40],[28.6,-39.6],[22.6,-50.4],[0,-50.4]],new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.25,clearcoat:1,side:THREE.DoubleSide})); gD.add(dish);
function setDrip(t){if(drip){gD.remove(drip);drip.geometry.dispose();}const p=[];const n=70;for(let i=0;i<=n;i++){const y=lerp(13.5,-50,i/n);let q;if(y>-5)q=i==0?0:9.0+Math.sin(y*1.1+.4)*.35-(y>11?(y-11)*1.6:0);else{const k=(-5-y)/45;q=1.15+7.8*Math.exp(-k*7.5)+.5*Math.exp(-Math.pow((k-((t*.16)%1.2))/.07,2))+2.6*Math.exp(-(1-k)*26);}p.push(new THREE.Vector2(Math.max(q,0),y));}drip=mesh(new THREE.LatheGeometry(p,64),M.ink);gD.add(drip);}
// E cap
const capA=cap(false); const gE=add('cap',capA);
// F cap stuck in a windpipe (plain pink tube, cut open), air passing through the hole
const wp=[];{for(let i=0;i<=700;i++){const y=lerp(-90,90,i/700);wp.push([7.2+.55*Math.sin(y*.75),y]);}for(let i=120;i>=0;i--){wp.push([11.5,lerp(-90,90,i/120)]);}}
const capC=cap(true); const dotsF=arrowDots(60,.42); const gF=add('throat',rev(wp,M.flesh,{half:true,cut:M.fleshcut}),capC,...dotsF);
// ---------- camera helper
let SHY=170; // lift the picture so captions sit under it
function look(px,py,pz,tx,ty,tz,f=28,roll=0){cam.position.set(px,py,pz);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.fov=f;const dd=cam.position.distanceTo(V(tx,ty,tz));cam.near=dd/40;cam.far=dd*12;cam.setViewOffset(W,H,0,SHY,W,H);cam.updateProjectionMatrix();cam.lookAt(tx,ty,tz);}
const show=(...n)=>{for(const k in scenes)scenes[k].visible=n.includes(k);};
const reset=()=>{for(const p of [penA,penB]){p.position.set(0,0,0);p.rotation.set(0,0,0);}plug.visible=false;dotsB.forEach(d=>d.visible=false);line.visible=true;gP.position.set(0,0,0);gP.rotation.set(0,0,0);};
function rollOn(x,pen){ // pen has travelled x mm to the right; ball rolls, line trails behind
  pen.userData.ball.rotation.z=-x/R0;}
// air path in the cut pen: in through the hole (right side wall), up outside the tube, over its top, down onto the ink
function airDots(t,inkTop,rate=9){const P=[V(13,HOLE,1),V(4.6,HOLE,.7),V(2.4,HOLE+1.5,.9),V(2.35,90,.9),V(2.2,Ytop-5,.9),V(1.2,Ytop-3.6,.8),V(0,Ytop-5,.9),V(0,inkTop+1.2,1)];
  const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+P[i].distanceTo(P[i-1]));const T=L[L.length-1];
  dotsB.forEach((d,i)=>{const u=((i/dotsB.length)*T+t*rate)%T;let k=1;while(L[k]<u)k++;const q=(u-L[k-1])/(L[k]-L[k-1]);d.position.lerpVectors(P[k-1],P[k],q);d.visible=true;const e=Math.min(1,u/5,(T-u)/3);d.scale.setScalar(Math.max(.01,e)*(1+.18*Math.sin(i*5+t*6)));});}
// ---------- shots: f(k 0..1 through the shot, t seconds in the shot)
const SH={
 hole(k,t){SHY=170;show('whole');s.background=BG.warm;gA.rotation.z=0;penA.rotation.z=PI/2;penA.position.set(HOLE,0,0); // pen lies across the frame, hole in the centre
   const e=ss(.1,.95,k),z=Math.exp(lerp(Math.log(232),Math.log(17),e));light(V(0,0,0),lerp(75,16,e));look(-z*.12,z*.2,z*.97,lerp(2,0,e),0,2,28,lerp(1.02,.42,e)+.03*Math.sin(t*3)*(1-e));},
 stuck(k,t){SHY=200;show('whole');s.background=BG.warm;penA.rotation.z=PI/2;penA.position.set(HOLE,0,0);plug.visible=true;const e=ss(.08,.36,k),b=Math.exp(-Math.max(0,k-.36)*16)*Math.sin(Math.max(0,k-.36)*60)*.25;
   plug.position.set(0,0,lerp(15,4.9,e)+b);light(V(0,0,0),20);look(lerp(-6,-7.5,k),lerp(6,5,k),21,0,0,3,28,.42);},
 writes(k,t){SHY=330;show('whole','paper');s.background=BG.warm;const x=lerp(-16,14,ss(0,1,k));penA.rotation.set(0,0,-.5);penA.position.set(x,0,0);line.scale.x=x+60;line.position.x=(x-60)/2;rollOn(x,penA);
   light(V(0,20,0),70);look(lerp(-16,2,k),lerp(46,13,k),lerp(150,46,k),lerp(14,x+3,k),lerp(38,7,k),0,30);},
 tip(k,t){SHY=520;show('cut','paper');s.background=BG.teal;line.visible=false;setInk(60);paper.visible=true;const e=ss(0,1,k);light(V(0,2,0),8);look(lerp(4.5,1.2,e),lerp(5,1.5,e),lerp(22,8.2,e),0,lerp(3.6,.95,e),0,28);},
 rolls(k,t){SHY=430;show('cut','paper');s.background=BG.teal;setInk(60);const x=t*.95;penB.position.x=0;penB.userData.ball.rotation.z=-x/R0;line.scale.x=12;line.position.x=-6;grain.offset.x=(x/20)%1;
   light(V(0,1,0),6);look(lerp(-1.2,1.4,k),lerp(1.1,.7,k),lerp(8.4,6.6,k),0,lerp(.85,.5,k),0,28);},
 prints(k,t){SHY=430;show('cut','paper');s.background=BG.teal;setInk(60);const x=3+t*.95;penB.userData.ball.rotation.z=-x/R0;line.scale.x=12;line.position.x=-6;grain.offset.x=(x/20)%1;
   const e=ss(.42,.6,k);light(V(0,1,0),6);look(lerp(.5,-1.9,e),lerp(1.9,.15,e),lerp(4.4,4.6,e),lerp(0,-.25,e),lerp(.72,-.1,e),0,28);},
 roller(k,t){SHY=200;show('roller');s.background=BG.warm;const y=lerp(-28,42,ss(0,1,.1+k*.85));roll.position.y=y;roll.userData.sp.rotation.x=-y/9;painted.scale.y=y+150;painted.position.y=(y-150)/2;light(V(0,0,0),130);look(lerp(-34,-20,k),lerp(-34,-20,k),235,0,-14,0,32);},
 thick(k,t){SHY=190;show('dip');s.background=BG.warm;dip.rotation.y=t*.9;dip.position.y=Math.sin(t*1.1)*.6;setDrip(t+1);pool.scale.set(17,3.4+t*.25,17);pool.position.y=-50.4;light(V(0,-15,0),75);look(lerp(20,-8,k),lerp(4,-4,k),lerp(150,128,k),0,-17,0,30);},
 used(k,t){SHY=170;show('cut');s.background=BG.teal;const e=ss(.05,.95,k);setInk(lerp(106,62,e));penB.userData.ball.rotation.z=-t*3;penB.rotation.y=0;light(V(0,80,0),60);look(lerp(14,6,k),lerp(108,100,k),lerp(118,104,k),0,lerp(97,93,k),0,30);},
 air(k,t){SHY=330;show('cut');s.background=BG.teal;setInk(58);airDots(t+2,58,11);light(V(4,68,0),22);const e=ss(.55,1,k);look(lerp(14,8,e),lerp(70,74,e),lerp(44,60,e),lerp(3.6,2,e),lerp(67,72,e),0,30);},
 down(k,t){SHY=170;show('cut');s.background=BG.teal;setInk(lerp(58,49,ss(0,1,k)));airDots(t+5,58,13);light(V(0,60,0),26);look(lerp(10,3,k),lerp(64,57,k),lerp(52,44,k),0,lerp(60,55,k),0,30);},
 cap(k,t){SHY=360;show('cap');s.background=BG.warm;const e=ss(0,.9,k);light(V(0,10,0),40);capA.rotation.set(0,lerp(-.3,1.5,e),0);look(lerp(34,5,e),lerp(6,-27,e),lerp(66,13,e),0,lerp(11,-4.6,e),0,30);},
 life(k,t){SHY=330;show('throat');s.background=BG.pink;capC.position.y=lerp(27,5,ss(0,.5,k))+ (k>.55?Math.sin((k-.55)*50)*Math.exp(-(k-.55)*14)*1.2:0);capC.rotation.z=0;light(V(0,5,0),44);dotsF.forEach(d=>d.visible=false);look(lerp(10,4,k),lerp(16,8,k),lerp(92,76,k),0,6,0,30);},
 breathe(k,t){SHY=330;show('throat');s.background=BG.pink;capC.position.y=5;light(V(0,-5,0),40);const S=70;dotsF.forEach((d,i)=>{const u=((i/60)*S*1.0+t*15)%S,y=38-u;const a=i*2.4,w=y>35?5.4:y>1?lerp(.28,3.0,cl((y-1)/30)):lerp(.3,5,cl((-1-y)/14));d.position.set(Math.cos(a)*w,y,Math.abs(Math.sin(a))*Math.min(w,1.2)*.5+.5);d.visible=true;d.scale.setScalar(Math.min(1,u/5,(S-u)/5)+.01);});
   const e=ss(0,1,k);look(lerp(4,-3,e),lerp(8,4,e),lerp(76,58,e),0,lerp(6,2,e),0,30);},
};
// ---------- captions
const C=document.createElement('canvas');C.width=W;C.height=H;const g2=C.getContext('2d');document.body.appendChild(C);
function caption(t){const c=D.caps.find(c=>t>=c.a&&t<c.b);if(!c)return;const p=Math.min(1,(t-c.a)/.1),sz=92;g2.save();g2.translate(W/2,1460);g2.scale(.86+.14*p,.86+.14*p);g2.font=`800 ${sz}px "Inter Display"`;g2.textBaseline='middle';g2.lineJoin='round';
  const words=c.t.split(' '),sp=24,ws=words.map(w=>g2.measureText(w.replace(/\*/g,'')).width);let tot=ws.reduce((a,b)=>a+b,0)+sp*(words.length-1);const k=Math.min(1,900/tot);g2.scale(k,k);let x=-tot/2;
  words.forEach((w,i)=>{const hi=w.includes('*'),v=w.replace(/\*/g,'');g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=18;g2.shadowOffsetY=6;g2.lineWidth=20;g2.strokeStyle='#16110c';g2.strokeText(v,x,0);g2.shadowColor='transparent';g2.fillStyle=hi?'#ffd23e':'#ffffff';g2.fillText(v,x,0);x+=ws[i]+sp;});g2.restore();}
function label(txt,x,y,a){if(a<=0)return;g2.save();g2.globalAlpha=a;g2.font='800 62px "Inter Display"';const w=g2.measureText(txt).width+56;g2.fillStyle='#ffd23e';g2.beginPath();g2.roundRect(x-w/2,y-50,w,100,26);g2.fill();g2.fillStyle='#16110c';g2.textAlign='center';g2.textBaseline='middle';g2.fillText(txt,x,y+3);g2.restore();}
const scr=v=>{const p=v.clone().project(cam);return [(p.x+1)/2*W,(1-p.y)/2*H];};
function ringAt(v,rad,a){if(a<=0)return;const [x,y]=scr(v);g2.save();g2.globalAlpha=a;g2.lineWidth=13;g2.strokeStyle='#e5322d';g2.beginPath();g2.ellipse(x,y,rad,rad,0,0,7);g2.stroke();g2.restore();}
window.draw=t=>{const i=Math.max(0,D.shots.findLastIndex(q=>t>=q.a)),q=D.shots[i],end=D.shots[i+1]?.a??D.dur,k=cl((t-q.a)/(end-q.a)),u=t-q.a;reset();SH[q.n](k,u);r.render(s,cam);
  g2.clearRect(0,0,W,H);g2.drawImage(r.domElement,0,0);
  if(q.n=='hole')ringAt(V(0,0,4.1),lerp(62,120,ss(0,.5,k)),1-ss(.62,.8,k));
  if(q.n=='air'&&k<.55)ringAt(V(4,HOLE,0),92,1-ss(.45,.55,k));
  if(q.n=='tip'){const a=ss(D.mm-.1,D.mm+.15,t);const [x,y]=scr(V(0,0,.5));g2.save();g2.globalAlpha=a;g2.strokeStyle='#ffd23e';g2.lineWidth=9;g2.lineCap='round';const [xl]=scr(V(-.5,0,.5)),[xr]=scr(V(.5,0,.5)),yy=scr(V(0,-.5,.5))[1]+46;g2.beginPath();g2.moveTo(xl,yy);g2.lineTo(xr,yy);g2.moveTo(xl,yy-20);g2.lineTo(xl,yy+20);g2.moveTo(xr,yy-20);g2.lineTo(xr,yy+20);g2.stroke();g2.restore();label('1 mm',x,yy+90,a);}
  g2.save();g2.font='italic 40px "Instrument Serif"';g2.fillStyle='rgba(255,255,255,.62)';g2.textAlign='center';g2.fillText('@whatiffun',W/2,1590);g2.restore();
  caption(t);};
window.grab=(t,q)=>{window.draw(t);return C.toDataURL('image/jpeg',q||.95);};
document.fonts.ready.then(()=>window.ready=true);
