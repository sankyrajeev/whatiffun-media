// HOW IT WORKS 1: a ballpoint pen. Real 3D, units = millimetres, pen axis = Y, ball centre = origin.
import * as THREE from 'three';
import * as FX from '/fx.js';
const D=window.DATA, W=1080,H=1920,PI=Math.PI;
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,k)=>a+(b-a)*k, ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k);};
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.0; r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.environment=FX.studio(r); s.environmentIntensity=.55;
const cam=new THREE.PerspectiveCamera(28,W/H,.05,2000);
function bgTex(a,b){const c=document.createElement('canvas');c.width=270;c.height=480;const g=c.getContext('2d'),q=g.createRadialGradient(135,190,10,135,230,330);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(0,0,270,480);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
const BG={warm:bgTex('#d9822b','#5e2408'),teal:bgTex('#17727c','#04222c'),pink:bgTex('#b5524f','#3a0f18')};
const key=new THREE.DirectionalLight(0xfff0dc,2.1); key.castShadow=true; key.shadow.mapSize.set(4096,4096); key.shadow.radius=6; key.shadow.bias=-.0005; s.add(key,key.target);
const rim=new THREE.DirectionalLight(0xbfe0ff,1.3); s.add(rim,rim.target);
function light(c,R){LC=c.clone();LR=R;key.position.set(c.x-R*.9,c.y+R*1.3,c.z+R*1.5);key.target.position.copy(c);Object.assign(key.shadow.camera,{left:-R,right:R,top:R,bottom:-R,near:.01,far:R*6});key.shadow.camera.updateProjectionMatrix();key.shadow.normalBias=R*.004;rim.position.set(c.x+R*1.5,c.y+R*.6,c.z-R*1.2);rim.target.position.copy(c);}
// ---------- materials (PBR: metalness, roughness and bump from procedural maps)
const [tN,tB,tB2]=await Promise.all([FX.tex('/noise.png',3,3),FX.tex('/brushed.png',1,1),FX.tex('/brushed.png',2,5)]);
const M={
 brass:new THREE.MeshStandardMaterial({color:0xe0a850,metalness:1,roughness:.42,roughnessMap:tB,bumpMap:tB,bumpScale:.6,side:THREE.DoubleSide}),
 cut:new THREE.MeshStandardMaterial({color:0xf3c878,metalness:.75,roughness:.55,roughnessMap:tN,bumpMap:tN,bumpScale:.4,side:THREE.DoubleSide}),
 steel:new THREE.MeshStandardMaterial({color:0xdfe5ec,metalness:1,roughness:.14}),
 ink:new THREE.MeshPhysicalMaterial({color:0x0b22c4,roughness:.16,clearcoat:1,clearcoatRoughness:.08,side:THREE.DoubleSide}),
 inkcut:new THREE.MeshStandardMaterial({color:0x0a20b4,roughness:.8,envMapIntensity:.2,side:THREE.DoubleSide}),
 clear:new THREE.MeshPhysicalMaterial({color:0xd8ecff,roughness:.05,clearcoat:1,transparent:true,opacity:.24,depthWrite:false,side:THREE.DoubleSide}),
 tube:new THREE.MeshPhysicalMaterial({color:0xf4f8ff,roughness:.2,transparent:true,opacity:.16,depthWrite:false,side:THREE.DoubleSide}),
 tubecut:new THREE.MeshStandardMaterial({color:0xffffff,roughness:.5,side:THREE.DoubleSide}),
 blue:new THREE.MeshPhysicalMaterial({color:0x0f38d0,roughness:.36,clearcoat:.7,clearcoatRoughness:.12,side:THREE.DoubleSide}),
 paper:new THREE.MeshStandardMaterial({color:0xfbf7ee,roughness:.95}),
 dark:new THREE.MeshStandardMaterial({color:0x14100c,roughness:.9,side:THREE.DoubleSide}),
 red:new THREE.MeshPhysicalMaterial({color:0xe5322d,roughness:.35,clearcoat:.7}),
 air:new THREE.MeshStandardMaterial({color:0xffffff,emissive:0xbff2ff,emissiveIntensity:.75,roughness:.4}),
 wood:new THREE.MeshStandardMaterial({color:0xb77a42,roughness:.6}),
 flesh:new THREE.MeshPhysicalMaterial({color:0xf08a86,roughness:.5,roughnessMap:tN,bumpMap:tN,bumpScale:5,clearcoat:.8,clearcoatRoughness:.2,side:THREE.DoubleSide}),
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
  return rev([...arc(R0+.006,PI/2,.1),...arc(R0+.033,.1,1.1),[.238,.62],[.238,1.35],[.74,2.42],[.73,Ytip+1.5],[TUBE[0]-.01,Ytip+1.5],...Array.from({length:13},(_,i)=>[Math.cos(i/12*PI/2)*(TUBE[0]-.01),top-.45+.45*Math.sin(i/12*PI/2)])],M.ink,{half,cut:M.inkcut});
}
function ballMesh(){ // ball with ink film on most of it and bright metal patches so the roll is visible
  const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d');g.fillStyle='#dfe6ee';g.fillRect(0,0,1024,512);
  let sd=5;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;
  g.fillStyle='#1634dc';for(let i=0;i<46;i++){g.beginPath();g.ellipse(rn()*1024,90+rn()*332,20+rn()*46,10+rn()*26,rn()*3,0,7);g.fill();}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=THREE.RepeatWrapping;
  const G=new THREE.Group(), b=mesh(new THREE.SphereGeometry(R0,64,48),new THREE.MeshPhysicalMaterial({map:t,metalness:.85,roughness:.34,roughnessMap:tB2,bumpMap:tB2,bumpScale:.5,clearcoat:.6,clearcoatRoughness:.08}));
  b.rotation.x=PI/2; G.add(b); return G; // texture axis along z so rolling about z slides spots past the viewer
}
const nose=[[2.02,6.6],[2.5,5.6]];for(let i=0;i<=72;i++){const y=lerp(6.2,12.8,i/72);nose.push([lerp(2.63,4.1,i/72)+(y>7&&y<12.2?.11*Math.sin((y-7)*PI*2/.86):0),y]);}nose.push([4.1,13.4],[4.1,16],[3.05,16],[3.05,20],[1.62,20],[1.62,9.2],[2.02,9.2]);
// full pen (used whole, with clear barrel)
function pen(half){
  const G=new THREE.Group();
  G.add(rev(coneP,M.brass,{half}));
  const ball=ballMesh();G.add(ball);
  if(half){const gc=document.createElement('canvas');gc.width=256;gc.height=4;const gg=gc.getContext('2d'),gr=gg.createLinearGradient(0,0,256,0);gr.addColorStop(0,'#000');gr.addColorStop(.3,'#fff');gr.addColorStop(.86,'#fff');gr.addColorStop(1,'#000');gg.fillStyle=gr;gg.fillRect(0,0,256,4);const f=mesh(new THREE.SphereGeometry(R0+.004,64,48,PI*.42,PI*1.16),new THREE.MeshPhysicalMaterial({color:0x1130d6,alphaMap:new THREE.CanvasTexture(gc),transparent:true,opacity:.9,roughness:.15,clearcoat:1}),false);f.rotation.x=PI/2;f.scale.x=1;G.add(f);G.userData.film=f;}
  const tube=rev([[TUBE[0],Ytip],[TUBE[1],Ytip],[TUBE[1],Ytop-4],[TUBE[0],Ytop-4]],M.tube,{half,cut:M.tubecut});G.add(tube);
  // blue nose that holds the tip in the barrel
  G.add(rev(nose,M.blue,{half,cut:M.blue}));
  // barrel with a real hole: built from a shape rolled round the axis
  const bar=new THREE.Group(); const y0=16,y1=Ytop, seg=128;
  const sh=new THREE.Shape([[-PI,y0],[PI,y0],[PI,y1],[-PI,y1]].map(a=>new THREE.Vector2(a[0]*BAR[1],a[1])));
  bar.add(barrelShell(half)); G.add(bar); G.userData.bar=bar;
  G.add(rev([[0,Ytop-3],[3.05,Ytop-3],[3.05,Ytop],[4.15,Ytop],[4.15,Yend-2],[3.3,Yend],[0,Yend]],M.blue,{half,cut:M.blue}));
  G.userData.ball=ball; return G;
}
function barrelShell(half){
  const G=new THREE.Group(), hr=.75;
  for(const [rad,op] of half?[[BAR[1],1],[BAR[0],1]]:[[BAR[1],1]]){
    const g=new THREE.CylinderGeometry(rad,rad,Ytop-16,128,1,true,half?PI/2:0,half?PI:2*PI);g.translate(0,(Ytop+16)/2,0);
    const m=half?M.clear.clone():new THREE.MeshPhysicalMaterial({color:0xf2f8ff,roughness:.03,transmission:1,thickness:1.1,ior:1.45,attenuationColor:new THREE.Color(0xd5e6ff),attenuationDistance:14,side:THREE.DoubleSide}); m.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvP=position;');
      sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP;').replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>\nif(${half?'vP.x>0.0&&length(vec2(vP.z':'vP.z>0.0&&length(vec2(vP.x'},vP.y-${HOLE.toFixed(1)}))<${half?1.1:hr}) discard;`);};
    G.add(mesh(g,m,false));
  }
  if(!half){ // wall of the hole, so it reads as drilled through thick plastic
    const w=mesh(new THREE.CylinderGeometry(hr,hr,1.02,48,1,true),new THREE.MeshPhysicalMaterial({color:0x6d93bd,roughness:.15,transparent:true,opacity:.9,side:THREE.DoubleSide}),false);w.rotation.x=PI/2;w.position.set(0,HOLE,3.58);G.add(w);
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
// paper: displaced mesh + instanced fibres
const paper=await FX.makePaper(), fib=FX.makeFibres(); const gP=add('paper',paper,fib);
function setPaper(x,ink,trail=99,pr=1){const U=paper.userData.U;U.scroll.value=x;U.inkOn.value=ink&&trail>.01?1:0;U.trail.value=trail;U.pr.value=pr;fib.userData.set(x,0,ink,trail,pr);}
// shatter
const mFace=new THREE.MeshPhysicalMaterial({color:0xbfd8f2,roughness:.05,clearcoat:1,transparent:true,opacity:.17,depthWrite:false,side:THREE.DoubleSide}), mEdge=new THREE.MeshPhysicalMaterial({color:0xe4f1ff,roughness:.08,transparent:true,opacity:.5,side:THREE.DoubleSide});
const shat=FX.makeShatter(BAR[0],BAR[1],16,Ytop,HOLE,mFace,mEdge); penA.add(shat); shat.visible=false;
const vol=FX.makeVolume(r,W,H); s.add(...vol.objs); const dust=FX.makeDust(); s.add(dust); const stream=FX.makeStream(); s.add(stream); stream.visible=false;
let LC=V(0,0,0),LR=10; const inkMist=FX.makeStream(2600); inkMist.userData.U.col.value.set(.10,.22,1); s.add(inkMist);
// C paint roller on a wall
const roll=new THREE.Group(); {const c=mesh(new THREE.CylinderGeometry(9,9,46,64),new THREE.MeshPhysicalMaterial({color:0x1738e0,roughness:.55,clearcoat:.5}));c.rotation.z=PI/2;const sp=new THREE.Group();sp.add(c);roll.add(sp);roll.userData.sp=sp;
 for(const k of [-1,1]){const e=mesh(new THREE.CylinderGeometry(7.6,7.6,1.4,48),M.tubecut);e.rotation.z=PI/2;e.position.x=k*23.6;roll.add(e);}
 const pts=[V(24,0,0),V(31,0,0),V(33,-3,2),V(33,-20,8),V(30,-27,10),V(4,-32,13),V(0,-37,14),V(0,-46,16)];const w=mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,false,'catmullrom',.2),120,1.3,16),M.steel);roll.add(w);
 const h=mesh(new THREE.CapsuleGeometry(4.2,30,10,32),M.red);h.position.set(0,-66,21.5);h.rotation.x=-.25;roll.add(h);}
const wall=mesh(new THREE.PlaneGeometry(400,500),new THREE.MeshStandardMaterial({color:0xf3ece0,roughness:.95,bumpMap:tN,bumpScale:3,roughnessMap:tN})); wall.position.z=-10.2; const painted=mesh(new THREE.PlaneGeometry(45,1),M.ink,false); painted.position.z=-10.05; painted.receiveShadow=true;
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
let volK=1;
const reset=()=>{for(const p of [penA,penB]){p.position.set(0,0,0);p.rotation.set(0,0,0);}plug.visible=false;dotsB.forEach(d=>d.visible=false);stream.visible=inkMist.visible=false;penA.userData.bar.visible=true;shat.visible=false;volK=1;};
function rollOn(x,pen){ // pen has travelled x mm to the right; ball rolls, line trails behind
  pen.userData.ball.rotation.z=-x/R0;}
// air path in the cut pen: in through the hole (right side wall), up outside the tube, over its top, down onto the ink
function airDots(t,inkTop,rate=9){const U=stream.userData.U;stream.visible=true;stream.userData.path([[15,HOLE+1.5,1.5,3.2],[4.7,HOLE,.1,.75],[2.5,HOLE+1.2,.3,.55],[2.35,88,.3,.5],[2.3,Ytop-4.6,.3,.45],[1.0,Ytop-3.5,.3,.35],[0,Ytop-6,.3,.8],[0,inkTop+.6,.3,.95]]);U.time.value=t;U.rate.value=rate/118;U.size.value=.3;U.col.value.set(.16,.30,.36);}
// ---------- FILM: smooth camera paths instead of cuts (owner, 2027-01-01: "I'd like zooming into the part more seamless")
// Each section has ONE camera path. Sections meet on a matching picture (blue ink fills the frame) and zoom through each other.
const A=n=>D.shots.find(q=>q.n==n).a, T_={roll:A('rolls'),pr:A('prints'),B:A('roller'),C:A('thick'),E:A('used'),air:A('air'),F:A('cap'),G:A('life'),br:A('breathe'),H:A('follow')};
const HK=[0,64,0, 12,8,250,-.6,170]; // first and last frame are the same picture, so the loop is clean
// key: [time, tx,ty,tz, azimuth,elevation (deg), distance, roll, lift]
const PATH={
 A:[[0,...HK],[.25,...HK],[1.65,0,66,3.6,14,6,17.5,-.36,170],[2.6,0,66,3.6,24,10,23,-.33,200],[3.6,0,66,3.6,29,9,25,-.33,200],[4.2,0,65,2,24,8,42,-.4,180],[4.72,0,48,0,16,6,122,-.48,170],[6.1,0,1.7,0,11,8,16,0,420],[7.3,0,1.25,0,10,7,12,0,500],[T_.roll-.2,0,.95,0,8,5,8.5,0,520],[T_.roll+.9,0,.85,0,-7,5,8.5,0,430],[T_.pr-.2,0,.55,0,10,4,7,0,430],[T_.pr+.6,0,.68,0,6,17,4.9,0,430],[T_.pr+1.55,0,.6,0,3,15,4.7,0,430],[T_.pr+2.3,-.3,-.1,0,-22,6,4.7,0,430],[T_.B-.5,-.7,-.35,0,-18,20,3.5,0,380],[T_.B+.05,-1.35,-.5,0,0,55,.95,0,200],[T_.B+.3,-1.35,-.5,0,0,55,.85,0,200]],
 B:[[T_.B-.3,-13,-56,-10,-6,-4,46,0,200],[T_.B-.1,-13,-56,-10,-6,-4,50,0,200],[T_.B+.62,0,-12,0,-8,-7,262,0,200],[T_.B+1.05,0,-10,0,-6,-6,240,0,200],[T_.C+.1,-12,6,-10,-3,-3,70,0,190],[T_.C+.3,-12,6,-10,-3,-3,60,0,190]],
 C:[[T_.C-.3,0,4,0,8,2,32,0,190],[T_.C-.05,0,4,0,8,2,36,0,190],[T_.C+.8,0,-17,0,8,5,160,0,190],[T_.E-.95,0,-17,0,1,1,148,0,190],[T_.E+.1,0,-30,0,0,0,32,0,170],[T_.E+.3,0,-30,0,0,0,29,0,170]],
 E:[[T_.E-.3,0,95,0,3,1,26,0,170],[T_.E,0,95,0,3,1,29,0,170],[T_.E+1,0,97,0,6,4,114,0,170],[T_.air-.45,0,92,0,5,4,102,0,190],[T_.air+.45,3.6,67,0,16,4,47,0,330],[T_.air+1.5,3.6,67,0,14,4,45,0,330],[T_.air+2.6,1.6,72,0,8,3,66,0,300],[T_.F-.75,0,58,0,4,3,48,0,200],[T_.F+.05,0,46,0,0,0,10,0,170],[T_.F+.3,0,46,0,0,0,9,0,170]],
 F:[[T_.F-.3,0,12,4,0,0,13,0,200],[T_.F-.05,0,12,4,4,0,15,0,200],[T_.F+.42,0,6,0,24,4,68,0,330],[T_.G-.12,0,-5.5,0,8,-60,15,0,330],[T_.G+.1,0,-6,0,2,-74,5,0,250],[T_.G+.3,0,-6,0,0,-76,4,0,250]],
 G:[[T_.G-.3,0,6,0,7,7,44,0,300],[T_.G,0,6,0,7,7,50,0,330],[T_.G+.8,0,7,0,7,7,98,0,330],[T_.br,0,6,0,3,5,80,0,330],[T_.H-.1,0,2.5,0,-3,2,58,0,330],[T_.H+.3,0,0,0,-4,2,44,0,330]],
 H:[[T_.H-.3,0,64,0,26,12,105,-.5,170],[T_.H,0,64,0,24,12,120,-.5,170],[T_.H+1.3,0,64,0,15,9,232,-.58,170],[T_.H+2.3,...HK],[D.dur+1,...HK]]};
const ORDER=['A','B','C','E','F','G','H'], START={A:-9,B:T_.B,C:T_.C,E:T_.E,F:T_.F,G:T_.G,H:T_.H}, HALF=.2, FS=120;
const baked={};for(const n in PATH){const K=PATH[n],t0=K[0][0]-.6,t1=K.at(-1)[0]+.6,N=Math.round((t1-t0)*FS),raw=[];
  for(let i=0;i<=N;i++){const t=cl(t0+i/FS,K[0][0],K.at(-1)[0]);let j=1;while(j<K.length-1&&K[j][0]<t)j++;const a=K[j-1],b=K[j],u=cl((t-a[0])/(b[0]-a[0])),la=Math.log(a[6]),lb=Math.log(b[6]),d=Math.exp(lerp(la,lb,u));
    const w=Math.abs(la-lb)>.4?1-(d-b[6])/(a[6]-b[6]):u; raw.push([lerp(a[1],b[1],w),lerp(a[2],b[2],w),lerp(a[3],b[3],w),lerp(a[4],b[4],u),lerp(a[5],b[5],u),lerp(la,lb,u),lerp(a[7],b[7],u),lerp(a[8],b[8],u)]);}
  const S=Math.round(.13*FS),ker=[];for(let k=-3*S;k<=3*S;k++)ker.push(Math.exp(-k*k/2/S/S));const ks=ker.reduce((a,b)=>a+b);
  // target offsets are smoothed relative to the distance, so nothing jumps while the camera is close
  baked[n]={t0,N,v:raw.map((_,i)=>{const o=new Array(8).fill(0);ker.forEach((w,q)=>{const r=raw[Math.min(N,Math.max(0,i+q-3*S))];for(let c=0;c<8;c++)o[c]+=r[c]*w/ks;});return o;})};}
const at=(n,t)=>{const b=baked[n],x=cl((t-b.t0)*FS,0,b.N-1),i=Math.floor(x),f=x-i;return b.v[i].map((v,c)=>lerp(v,b.v[Math.min(b.N,i+1)][c],f));};
let camD=10;
function camera(n,t,zoom=1){const p=at(n,t),az=p[3]*PI/180,el=p[4]*PI/180,d=Math.exp(p[5]);camD=d;SHY=p[7];cam.zoom=zoom;look(p[0]+d*Math.sin(az)*Math.cos(el),p[1]+d*Math.sin(el),p[2]+d*Math.cos(az)*Math.cos(el),p[0],p[1],p[2],28,p[6]);return {T:V(p[0],p[1],p[2]),d};}
const moving=(n,t)=>{const a=at(n,t-.5/30),b=at(n,t+.5/30),d=Math.exp(b[5]);return Math.abs(a[5]-b[5])*.6+Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])/d*1.6+(Math.abs(a[3]-b[3])+Math.abs(a[4]-b[4]))*.008+Math.abs(a[6]-b[6])*.6;};
// background and beam colour, blended between moods
const MOOD={warm:['#d9822b','#5e2408',[1,.82,.52]],teal:['#17727c','#04222c',[.55,.95,1]],pink:['#b5524f','#3a0f18',[1,.8,.72]]}, bgc=document.createElement('canvas');bgc.width=270;bgc.height=480;const bgt=new THREE.CanvasTexture(bgc);bgt.colorSpace=THREE.SRGBColorSpace;let bgKey='';
function mood(a,b,k){const key=a+b+k.toFixed(3);vol.U.col.value.set(...MOOD[a][2].map((v,i)=>lerp(v,MOOD[b][2][i],k)));s.background=bgt;if(key==bgKey)return;bgKey=key;const m=i=>'#'+new THREE.Color(MOOD[a][i]).lerp(new THREE.Color(MOOD[b][i]),k).getHexString(),g=bgc.getContext('2d'),q=g.createRadialGradient(135,190,10,135,230,330);q.addColorStop(0,m(0));q.addColorStop(1,m(1));g.fillStyle=q;g.fillRect(0,0,270,480);bgt.needsUpdate=true;}
// the knife: a plane that slices the whole pen open while the camera dives to the tip
r.localClippingEnabled=true;const knife=new THREE.Plane(V(0,0,-1),1e5);for(const m of [M.brass,M.blue,M.ink,M.tube]){m.clippingPlanes=[knife];m.clipShadows=true;}
const tubeB=penB.children.find(o=>o.children?.[0]?.material===M.tube), BURST=4.6, flow=t=>{const u=Math.max(0,t-T_.roll-.05);return .95*(Math.sqrt(u*u+.25)-.5);};
const SEC={
 A(t,c){gA.visible=true;mood('warm','teal',ss(4.95,6.25,t));const late=t>5.1;gB.visible=late;penB.userData.bar.visible=false;tubeB.visible=false;penA.userData.ball.visible=!late;if(late)setInk(92);
   knife.constant=t<5.1?1e5:Math.max(.02,lerp(4.6,.02,ss(5.2,6.05,t)));
   penA.userData.bar.visible=t<BURST;shat.visible=t>=BURST-.13&&t<6.5;const tau=Math.max(0,t-BURST);shat.userData.set(tau<.16?tau:.16+(tau-.16)*.62);
   const q=ss(2.14,2.8,t),b=Math.exp(-Math.max(0,t-2.8)*7)*Math.sin(Math.max(0,t-2.8)*26)*.22;plug.visible=t>2.1&&t<5.4;plug.position.set(-42*tau,HOLE+16*tau,lerp(15,4.9,q)+b+30*tau);plug.rotation.set(-PI/2+tau*5,0,tau*7);
   const pr=ss(5.15,6.3,t);gP.visible=pr>0;if(pr>0){const x=flow(t);penB.userData.ball.rotation.z=-x/R0;setPaper(x,true,x,pr);}
   light(c.T,Math.max(5.5,Math.min(75,c.d*.5)));},
 B(t){gC.visible=true;mood('warm','warm',0);const k=(t-T_.B)/(T_.C-T_.B),y=lerp(-28,44,ss(-.15,1.1,k));roll.position.y=y;roll.userData.sp.rotation.x=-y/9;painted.scale.y=y+150;painted.position.y=(y-150)/2;light(V(0,0,0),130);},
 C(t){gD.visible=true;mood('warm','warm',0);const u=t-T_.C;dip.rotation.y=u*.9;dip.position.y=Math.sin(u*1.1)*.6;setDrip(u+1);pool.scale.set(17,3.4+u*.25,17);pool.position.y=-50.4;light(V(0,-15,0),75);},
 E(t,c){gB.visible=true;tubeB.visible=true;penB.userData.bar.visible=true;mood('teal','teal',0);const ink=106-46*ss(T_.E+.3,T_.air,t)-3*ss(T_.air,T_.air+2.7,t)-8*ss(T_.air+2.5,T_.F,t);setInk(ink);const a=ss(T_.air-.2,T_.air+.5,t);if(a>0){airDots(t+2,ink,12);stream.userData.U.col.value.multiplyScalar(a);}light(c.T,Math.max(16,Math.min(60,c.d*.52)));},
 F(t){gE.visible=true;mood('warm','warm',0);light(V(0,6,0),36);},
 G(t){gF.visible=true;mood('pink','pink',0);dotsF.forEach(d=>d.visible=false);const u=t-T_.G;capC.position.y=lerp(19,5,ss(-.1,1.35,u))+(u>1.35?Math.sin((u-1.35)*18)*Math.exp(-(u-1.35)*5)*1.1:0);light(V(0,3,0),44);const a=ss(T_.br-.25,T_.br+.45,t);if(a>0){const U=stream.userData.U;stream.visible=true;stream.userData.path([[0,60,1.2,5.5],[0,44,1.2,5],[0,22,1,2.4],[0,2.6,.5,.62],[0,-1.5,.5,.55],[0,-10,1,2.6],[0,-24,1.4,5.2],[0,-60,1.4,5.6]]);U.time.value=t;U.rate.value=.17;U.size.value=.6;U.col.value.set(.26*a,.32*a,.36*a);}},
 H(t,c){gA.visible=true;mood('warm','warm',0);const tau=1-ss(.1,1.35,t-T_.H);const whole=hWhole??(tau<=.001);penA.userData.bar.visible=whole;shat.visible=!whole;shat.userData.set(tau);light(c.T,75);}};
let hWhole=null;
function render3d(n,t,zoom){const tv=n=='H'?t-D.dur:t; // the end card runs its haze and dust up to second 0, so the loop matches
 for(const k in scenes)scenes[k].visible=false;reset();knife.constant=1e5;penA.userData.ball.visible=true;const c=camera(n,t,zoom);SEC[n](t,c);
  const px=H/2/Math.tan(cam.fov*PI/360)*zoom,du=dust.material.uniforms;du.C.value.copy(c.T);du.R.value=c.d*.3;du.time.value=tv+5;du.px.value=px;stream.userData.U.px.value=px;LC=c.T.clone();vol.render(cam,c.T,c.d*.34,tv,1);r.render(s,cam);}
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return [c,c.getContext('2d')];}, [X1,x1]=mk(),[X2,x2]=mk();
function section(n,t,zf,ctx){const m=moving(n,t)+Math.abs(Math.log(zf(t+.5/30)/zf(t-.5/30)))*.6,N=Math.min(7,Math.max(1,Math.ceil(m/.02)));for(let i=0;i<N;i++){const u=Math.max(0,t+((i+.5)/N-.5)*.5/30);render3d(n,u,zf(u));ctx.globalAlpha=1/(i+1);ctx.drawImage(r.domElement,0,0);}ctx.globalAlpha=1;return N;}
window.cur=t=>{let i=0;while(i<ORDER.length-1&&START[ORDER[i+1]]<=t)i++;return i;};
function film(t){const i=window.cur(t),n=ORDER[i];let o=null,e=null,b=0;if(i<ORDER.length-1&&START[ORDER[i+1]]-t<HALF){o=n;e=ORDER[i+1];b=START[e];}else if(i>0&&t-START[n]<HALF){o=ORDER[i-1];e=n;b=START[n];}
  if(n=='H'&&t>T_.H+1.25&&t<T_.H+1.65){hWhole=false;section(n,t,()=>1,x1);hWhole=true;section(n,t,()=>1,x2);hWhole=null;x1.globalAlpha=ss(T_.H+1.25,T_.H+1.65,t);x1.drawImage(X2,0,0);x1.globalAlpha=1;return n;}
  if(!o){section(n,t,()=>1,x1);return n;}
  const p=u=>cl((u-b)/HALF*.5+.5);section(e,t,u=>1/(1+.5*Math.pow(1-p(u),2)),x2);section(o,t,u=>1+.9*Math.pow(p(u),2),x1);const k=ss(.12,.88,p(t));x1.globalAlpha=k;x1.drawImage(X2,0,0);x1.globalAlpha=1;return k>.5?e:o;}
// ---------- captions
const C=document.createElement('canvas');C.width=W;C.height=H;const g2=C.getContext('2d');document.body.appendChild(C);
function caption(t){const c=D.caps.find(c=>t>=c.a&&t<c.b);if(!c)return;const p=Math.min(1,(t-c.a)/.1),sz=92;g2.save();g2.translate(W/2,1460);g2.scale(.86+.14*p,.86+.14*p);g2.font=`800 ${sz}px "Inter Display"`;g2.textBaseline='middle';g2.lineJoin='round';
  const words=c.t.split(' '),sp=24,ws=words.map(w=>g2.measureText(w.replace(/\*/g,'')).width);let tot=ws.reduce((a,b)=>a+b,0)+sp*(words.length-1);const k=Math.min(1,900/tot);g2.scale(k,k);let x=-tot/2;
  words.forEach((w,i)=>{const hi=w.includes('*'),v=w.replace(/\*/g,'');g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=18;g2.shadowOffsetY=6;g2.lineWidth=20;g2.strokeStyle='#16110c';g2.strokeText(v,x,0);g2.shadowColor='transparent';g2.fillStyle=hi?'#ffd23e':'#ffffff';g2.fillText(v,x,0);x+=ws[i]+sp;});g2.restore();}
function label(txt,x,y,a){if(a<=0)return;g2.save();g2.globalAlpha=a;g2.font='800 62px "Inter Display"';const w=g2.measureText(txt).width+56;g2.fillStyle='#ffd23e';g2.beginPath();g2.roundRect(x-w/2,y-50,w,100,26);g2.fill();g2.fillStyle='#16110c';g2.textAlign='center';g2.textBaseline='middle';g2.fillText(txt,x,y+3);g2.restore();}
const scr=v=>{const p=v.clone().project(cam);return [(p.x+1)/2*W,(1-p.y)/2*H];};
function ringAt(v,rad,a){if(a<=0)return;const [x,y]=scr(v);g2.save();g2.globalAlpha=a;g2.lineWidth=rad>150?20:13;g2.strokeStyle='#e5322d';g2.beginPath();g2.ellipse(x,y,rad,rad,0,0,7);g2.stroke();g2.restore();}
const B=document.createElement('canvas');B.width=W/4;B.height=H/4;const b2=B.getContext('2d');
function post(){g2.clearRect(0,0,W,H);g2.drawImage(X1,0,0);b2.filter='brightness(.6) contrast(2.4) blur(7px)';b2.drawImage(X1,0,0,W/4,H/4);g2.globalCompositeOperation='screen';g2.globalAlpha=.26;g2.drawImage(B,0,0,W,H);g2.globalAlpha=1;g2.globalCompositeOperation='multiply';const v=g2.createRadialGradient(W/2,H*.43,H*.25,W/2,H*.46,H*.68);v.addColorStop(0,'#fff');v.addColorStop(1,'#8f8a92');g2.fillStyle=v;g2.fillRect(0,0,W,H);g2.globalCompositeOperation='source-over';}
function followCard(u){const a=ss(.1,.35,u);if(a<=0)return;g2.save();g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const tx=(txt,y,sz,f,d)=>{const q=ss(d,d+.22,u),o=1+.12*Math.sin(q*PI);g2.save();g2.globalAlpha=q;g2.translate(W/2,y);g2.scale((.7+.3*q)*o,(.7+.3*q)*o);g2.font=`800 ${sz}px "Inter Display"`;g2.shadowColor='rgba(0,0,0,.5)';g2.shadowBlur=24;g2.shadowOffsetY=8;g2.lineWidth=26;g2.strokeStyle='#16110c';g2.strokeText(txt,0,0);g2.shadowColor='transparent';g2.fillStyle=f;g2.fillText(txt,0,0);g2.restore();};
  tx('Follow us',1180,150,'#ffffff',.12);tx('for more',1335,150,'#ffd23e',.3);tx('@whatiffun',1480,64,'#ffffff',.55);g2.restore();}
window.draw=t=>{const n=film(t);post();camera(n,t,1);cam.updateMatrixWorld();
  if(n=='A')ringAt(V(0,HOLE,4.1),lerp(58,120,ss(.2,1.2,t)),1-ss(1.15,1.5,t));
  if(n=='E')ringAt(V(4,HOLE,0),92,ss(T_.air+.25,T_.air+.5,t)*(1-ss(T_.air+1.5,T_.air+1.8,t)));
  if(n=='A'&&t>D.mm-.1&&t<T_.roll+.1){const a=ss(D.mm-.1,D.mm+.15,t)*(1-ss(T_.roll-.25,T_.roll,t));const [x]=scr(V(0,0,.5));g2.save();g2.globalAlpha=a;g2.lineCap='round';const [xl]=scr(V(-.5,0,.5)),[xr]=scr(V(.5,0,.5)),yy=scr(V(0,-.5,.5))[1]+46;g2.beginPath();g2.moveTo(xl,yy);g2.lineTo(xr,yy);g2.moveTo(xl,yy-20);g2.lineTo(xl,yy+20);g2.moveTo(xr,yy-20);g2.lineTo(xr,yy+20);g2.strokeStyle='#16110c';g2.lineWidth=20;g2.stroke();g2.strokeStyle='#ffd23e';g2.lineWidth=9;g2.stroke();g2.restore();label('1 mm',x,yy+90,a);}
  if(t>=T_.H){followCard(t-T_.H);return;}
  g2.save();g2.font='italic 40px "Instrument Serif"';g2.fillStyle='rgba(255,255,255,.62)';g2.textAlign='center';g2.fillText('@whatiffun',W/2,1590);g2.restore();
  caption(t);};
// cover picture: shown before the video plays (1080x1920, the words stay inside Instagram's 3:4 grid crop)
window.thumb=()=>{PATH.T=1;baked.T={t0:0,N:2,v:Array(3).fill([0,66,3.6,16,8,Math.log(36),-.5,-330])};SEC.T=(t,c)=>{gA.visible=true;mood('warm','warm',0);light(c.T,22);};render3d('T',0,1);x1.globalAlpha=1;x1.drawImage(r.domElement,0,0);post();camera('T',0,1);cam.updateMatrixWorld();ringAt(V(0,HOLE,4.1),190,1);
  const q=g2.createLinearGradient(0,150,0,900);q.addColorStop(0,'rgba(20,8,2,.55)');q.addColorStop(1,'rgba(20,8,2,0)');g2.fillStyle=q;g2.fillRect(0,0,W,900);g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';
  for(const [x,y,z,f] of D.cover){g2.font=`800 ${z}px "Inter Display"`;g2.shadowColor='rgba(0,0,0,.5)';g2.shadowBlur=26;g2.shadowOffsetY=8;g2.lineWidth=30;g2.strokeStyle='#16110c';g2.strokeText(x,W/2,y);g2.shadowColor='transparent';g2.fillStyle=f;g2.fillText(x,W/2,y);}return C.toDataURL('image/jpeg',.95);};
window.grab=(t,q)=>{window.draw(t);return C.toDataURL('image/jpeg',q||.95);};
document.fonts.ready.then(()=>window.ready=true);
