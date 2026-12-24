import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const M=window.META, W=1080,H=1920;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H); document.body.appendChild(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.08; r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.background=new THREE.Color(0x070504);
s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.02).texture; s.environmentIntensity=.36;
const D=960/Math.tan(10*Math.PI/180), cam=new THREE.PerspectiveCamera(20,W/H,100,12000); cam.position.set(0,0,D);
const X=x=>x-540, Y=y=>960-y;
const key=new THREE.DirectionalLight(0xffe6c4,2.6); key.position.set(-700,1300,1500); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-800,right:800,top:900,bottom:-900,near:100,far:4500}); key.shadow.mapSize.set(2048,2048); key.shadow.radius=6; key.shadow.normalBias=1; s.add(key);
const rim=new THREE.DirectionalLight(0x86a8ff,1.1); rim.position.set(1100,-200,500); s.add(rim);
// back wall: warm spotlight falloff
const cv=document.createElement('canvas');cv.width=270;cv.height=480;{const g=cv.getContext('2d'),q=g.createRadialGradient(135,255,20,135,255,250);q.addColorStop(0,'#33241d');q.addColorStop(.55,'#170f0d');q.addColorStop(1,'#050303');g.fillStyle=q;g.fillRect(0,0,270,480);}
const bt=new THREE.CanvasTexture(cv);bt.colorSpace=THREE.SRGBColorSpace;
const wall=new THREE.Mesh(new THREE.PlaneGeometry(W*1.1,H*1.1),new THREE.MeshLambertMaterial({map:bt}));wall.position.z=-150;wall.receiveShadow=true;s.add(wall);
// tank: thick glass ring cut in pieces (they fly when it breaks)
const {CX,CY,HW,HH,RC}=M.tank, pts=[]; {const ix=HW-RC,iy=HH-RC; const arc=(cx,cy,a)=>{for(let k=0;k<=10;k++){const t=a+k/10*Math.PI/2;pts.push([cx+RC*Math.cos(t),cy+RC*Math.sin(t)]);}}; arc(CX+ix,CY+iy,0);arc(CX-ix,CY+iy,Math.PI/2);arc(CX-ix,CY-iy,Math.PI);arc(CX+ix,CY-iy,1.5*Math.PI);}
const path=[]; for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.round(L/36));for(let k=0;k<n;k++)path.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]);}
const glass=new THREE.MeshPhysicalMaterial({color:0x4fa9e6,emissive:0x0d2f4a,roughness:.06,metalness:.0,clearcoat:1,transparent:true,opacity:.5});
const lip=new THREE.MeshBasicMaterial({color:0xcdeaff,transparent:true,opacity:.95});
const NP=path.length, ring=new THREE.InstancedMesh(new THREE.BoxGeometry(1,20,80),glass,NP), li=new THREE.InstancedMesh(new THREE.BoxGeometry(1,3.2,3.2),lip,NP); const lo=new THREE.InstancedMesh(new THREE.BoxGeometry(1,2.6,2.6),lip,NP); s.add(ring,li,lo);
let sd=5;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
const rp=path.map((a,i)=>{const b=path[(i+1)%NP],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,L=Math.hypot(b[0]-a[0],b[1]-a[1]),an=Math.atan2(-(b[1]-a[1]),b[0]-a[0]),dx=mx-CX,dy=my-CY,d=Math.hypot(dx,dy);return{mx,my,L:L+.6,an,nx:dx/d,ny:dy/d,v:300+500*rnd(),vz:200+900*rnd(),w:[rnd()*8-4,rnd()*8-4,rnd()*8-4]};});
// front pane: triangles, invisible until it cracks
const T=M.tris, pane=new THREE.BufferGeometry(), pos=new Float32Array(T.length*9); pane.setAttribute('position',new THREE.BufferAttribute(pos,3)); pane.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(T.length*9),3));
const pm=new THREE.MeshPhysicalMaterial({color:0xd8eeff,roughness:.08,clearcoat:1,transparent:true,opacity:0,side:THREE.DoubleSide,envMapIntensity:3,depthWrite:false}), paneM=new THREE.Mesh(pane,pm);paneM.frustumCulled=false;s.add(paneM);
const eg=new THREE.BufferGeometry(), ep=new Float32Array(T.length*18); eg.setAttribute('position',new THREE.BufferAttribute(ep,3)); const em=new THREE.LineBasicMaterial({color:0xffffff,transparent:true,opacity:0}), el=new THREE.LineSegments(eg,em);el.frustumCulled=false;s.add(el);
const tp=T.map(t=>{const c=[(t[0]+t[2]+t[4])/3,(t[1]+t[3]+t[5])/3],dx=c[0]-CX,dy=c[1]-CY;return{c,vx:dx*(1.1+rnd()),vy:dy*(1.0+rnd())-200*rnd(),vz:500+1500*rnd(),ax:new THREE.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),w:3+7*rnd()};});
// axe
const brass=new THREE.MeshStandardMaterial({color:0xd08a2c,metalness:1,roughness:.24}), steel=new THREE.MeshStandardMaterial({color:0xdfe6ee,metalness:1,roughness:.16});
const axe=new THREE.Group(); axe.position.set(X(M.px),Y(M.py),0); s.add(axe);
const headShape=k=>{const h=new THREE.Shape(),P=[],L=M.len; for(let i=0;i<=16;i++){const t=16+79*i/16;P.push([t,60+105*Math.pow(i/16,1.6)]);} for(let i=1;i<40;i++){const u=165-330*i/40;P.push([150-55*(u/165)**2,u]);} for(let i=16;i>=0;i--){const t=16+79*i/16;P.push([t,-60-105*Math.pow(i/16,1.6)]);}
  const all=[...P,...P.slice().reverse().map(p=>[-p[0],p[1]])]; all.forEach((p,i)=>h[i?'lineTo':'moveTo'](p[0]*k,-L+p[1]*k)); return h;};
const ext=(sh,d,b)=>new THREE.ExtrudeGeometry(sh,{depth:d,bevelEnabled:true,bevelThickness:b,bevelSize:b,bevelOffset:-b,bevelSegments:2});
const hs=new THREE.Mesh(ext(headShape(1),8,20),steel);hs.position.z=36; const hb=new THREE.Mesh(ext(headShape(.62),8,4),brass);hb.position.z=62;
const arm=new THREE.Mesh(new THREE.CylinderGeometry(9,12,M.len+130,20),brass);arm.position.set(0,-(M.len+130)/2,52);
const hubm=new THREE.Mesh(new THREE.CylinderGeometry(34,34,46,40),brass);hubm.rotation.x=Math.PI/2;hubm.position.z=52; const boss=new THREE.Mesh(new THREE.CylinderGeometry(26,30,34,40),steel);boss.rotation.x=Math.PI/2;boss.position.set(0,-M.len,66);
axe.add(hs,hb,arm,hubm,boss); axe.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
// balls
const bm=new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.2,clearcoat:1,clearcoatRoughness:.08}), balls=new THREE.InstancedMesh(new THREE.SphereGeometry(1,20,14),bm,1600); balls.castShadow=true;balls.receiveShadow=true;balls.frustumCulled=false;s.add(balls);
balls.setColorAt(0,new THREE.Color(1,1,1));
const HUE=[0,.13,.09,.05,.0,.95,.90,.84,.78,.70,.62,.55,.48,.40,.33,.26], col=new THREE.Color();
const hero=new THREE.PointLight(0xfff0d8,0,900,1.4); s.add(hero);
const o=new THREE.Object3D(), q=new THREE.Quaternion(), v=new THREE.Vector3(), nn=new THREE.Vector3();
let data=null; window.load=fetch('/frames.bin').then(x=>x.arrayBuffer()).then(b=>{data=new Float32Array(b);window.ready=true;});
window.draw=f=>{
  const F=M.frames[f], n=F.n; let p=F.off;
  axe.rotation.z=F.th;
  for(let i=0;i<n;i++,p+=6){o.position.set(X(data[p]),Y(data[p+1]),data[p+2]);o.scale.setScalar(data[p+3]);o.rotation.set(0,0,0);o.updateMatrix();balls.setMatrixAt(i,o.matrix);
    if(data[p+5]==0){col.setRGB(1,1,1);hero.position.set(X(data[p]),Y(data[p+1]),90);}else col.setHSL(HUE[1+(data[p+4]-1)%15],1,.40);balls.setColorAt(i,col);}
  balls.count=n;balls.instanceMatrix.needsUpdate=true;balls.instanceColor.needsUpdate=true; hero.intensity=F.hero;
  const t=F.tb, g=1500; // seconds since the break (0 = whole)
  for(let i=0;i<NP;i++){const a=rp[i]; o.position.set(X(a.mx+a.nx*(10+a.v*t)),Y(a.my+a.ny*(10+a.v*t)+.5*g*t*t),a.vz*t); o.rotation.set(a.w[0]*t,a.w[1]*t,a.an+a.w[2]*t); o.scale.set(a.L,1,1);o.updateMatrix();ring.setMatrixAt(i,o.matrix);
    o.position.x-=a.nx*10*(t==0);o.position.y+=a.ny*10*(t==0);o.position.z+=40*(t==0);o.updateMatrix();li.setMatrixAt(i,o.matrix);
    o.position.x+=a.nx*20*(t==0);o.position.y-=a.ny*20*(t==0);o.updateMatrix();lo.setMatrixAt(i,o.matrix);}
  ring.instanceMatrix.needsUpdate=true;li.instanceMatrix.needsUpdate=true;lo.instanceMatrix.needsUpdate=true; glass.opacity=.3*F.tank; lip.opacity=.95*F.tank;
  pm.opacity=t>0?.34*F.pane:0; em.opacity=F.crack; paneM.visible=pm.opacity>0; el.visible=em.opacity>0;
  if(F.crack>0||t>0)for(let i=0;i<T.length;i++){const a=tp[i],tr=T[i];q.setFromAxisAngle(a.ax,a.w*t);const w=[];for(let k=0;k<3;k++){v.set(tr[2*k]-a.c[0],-(tr[2*k+1]-a.c[1]),0).applyQuaternion(q);w.push([X(a.c[0]+a.vx*t)+v.x,Y(a.c[1]+a.vy*t+.5*g*t*t)+v.y,46+a.vz*t+v.z]);}
    nn.set(0,0,1).applyQuaternion(q);for(let k=0;k<3;k++){pos.set(w[k],i*9+k*3);pane.attributes.normal.array.set([nn.x,nn.y,nn.z],i*9+k*3);ep.set(w[k],i*18+k*6);ep.set(w[(k+1)%3],i*18+k*6+3);}}
  pane.attributes.position.needsUpdate=true;pane.attributes.normal.needsUpdate=true;eg.attributes.position.needsUpdate=true;
  cam.position.x=F.sx;cam.position.y=F.sy; r.render(s,cam);
};
window.grab=f=>{window.draw(f);return r.domElement.toDataURL('image/jpeg',.94);};
