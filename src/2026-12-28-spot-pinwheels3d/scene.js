// 3D SPOT IT: 42 foil pinwheels on brass sticks. A ripple of wind rings out from the centre and every pinwheel sways with it.
// The odd pinwheel sways exactly like the rest and only SPINS the other way (against its own vanes).
// Each starts at its own spin angle, so no still frame can give it away. Orthographic camera: 1 unit = 1 px.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const P = window.PARAMS;
const W=1080,H=1920, {COLS,ROWS,X0,X1,Y0,Y1,ODD,PERIOD,SPINS,R}=P;
const cw=(X1-X0)/(COLS-1), rh=(Y1-Y0)/(ROWS-1);
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.setSize(W,H); document.body.appendChild(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=P.EXPO;
r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.background=new THREE.Color(0x0b0907);
s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.03).texture; s.environmentIntensity=P.ENV;
const e=P.EL*Math.PI/180, cam=new THREE.OrthographicCamera(-W/2,W/2,H/2,-H/2,1,12000);
cam.position.set(0,Math.sin(e)*5000,Math.cos(e)*5000); cam.lookAt(0,0,0);
const key=new THREE.DirectionalLight(0xffe2bd,P.KEY); key.position.set(-1500,1900,2600); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-1600,right:1600,top:1800,bottom:-1800,near:100,far:9000});
key.shadow.mapSize.set(4096,4096); key.shadow.radius=6; key.shadow.bias=-.0005; key.shadow.normalBias=1.5; s.add(key);
const rim=new THREE.DirectionalLight(0x9db8ff,.8); rim.position.set(1400,900,-1500); s.add(rim);
const fill=new THREE.DirectionalLight(0xffd9a8,.5); fill.position.set(1200,-300,2200); s.add(fill);
// dark backdrop wall behind the field to catch soft shadows
const wall=new THREE.Mesh(new THREE.PlaneGeometry(5000,6000),new THREE.MeshLambertMaterial({color:0x1d1813}));
wall.position.z=-260; wall.rotation.x=-e; wall.receiveShadow=true; s.add(wall);
// one vane: a paper triangle (centre, outer corner, half way along the next edge) whose trailing flap curls up towards the viewer
function vane(){
  const N=26, M=18, pos=[], idx=[], uv=[];
  for(let a=0;a<=N;a++)for(let b=0;b<=M;b++){
    const u=a/N, v=b/M;                           // u: centre -> rim, v: leading edge -> trailing (folded) edge
    const th=v*Math.PI/2*0.92, rr=u*R*(1-0.30*v*v); // outer edge pulls in towards the fold
    const lift=P.CUP*R*Math.pow(v,1.6)*Math.sin(Math.PI*Math.min(1,u*1.05))*0.9; // flap curls up, back to the pin
    const pull=Math.pow(v,2.2)*0.35;               // and swings back towards the centre
    const x=rr*Math.cos(th)*(1-pull*u), y=rr*Math.sin(th)*(1-pull*u);
    pos.push(x,y,lift); uv.push(u,v);
  }
  for(let a=0;a<N;a++)for(let b=0;b<M;b++){const i=a*(M+1)+b; idx.push(i,i+M+1,i+1, i+1,i+M+1,i+M+2);}
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}
const VG=vane();
const brass=new THREE.MeshStandardMaterial({color:0xd9a24a,metalness:1,roughness:.22});
const backM=new THREE.MeshPhysicalMaterial({color:P.BACK,roughness:.62,sheen:.4,side:THREE.BackSide});
const pin=new THREE.SphereGeometry(R*.11,24,16), stick=new THREE.CylinderGeometry(R*.035,R*.045,R*P.STEM,16), sock=new THREE.SphereGeometry(R*.1,24,16), plate=new THREE.CylinderGeometry(R*.17,R*.19,R*.06,32), cap=new THREE.CylinderGeometry(R*.07,R*.07,R*.08,24);
const G=[]; let seed=5; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
const cc=(COLS-1)/2, cr=(ROWS-1)/2;
const hx=h=>new THREE.Color(h);
for(let j=0;j<ROWS;j++)for(let i=0;i<COLS;i++){
  const sx=X0+i*cw-W/2, sy=H/2-(Y0+j*rh);
  const dx=i-cc, dy=(j-cr)*rh/cw, rad=Math.hypot(dx,dy), ang=Math.atan2(dy,dx);
  const g=new THREE.Group();
  // head centre lands on its label position; pivot (base of the stick) is one stick length below
  const base=new THREE.Group(); base.position.set(sx, (sy/Math.cos(e)) - R*P.STEM, 0); s.add(base);
  const m=Math.min(1,rad/3.6), col=hx(P.FOIL).lerp(hx(P.FOIL2),m);
  const foil=new THREE.MeshPhysicalMaterial({color:col,metalness:.85,roughness:.28,clearcoat:.6,clearcoatRoughness:.15,side:THREE.FrontSide});
  const gold=new THREE.MeshPhysicalMaterial({color:P.GOLD,metalness:.9,roughness:.25,clearcoat:.6,clearcoatRoughness:.15});
  const head=new THREE.Group(), sp=new THREE.Group(); head.position.y=R*P.STEM; head.add(sp);
  for(let k=0;k<4;k++){const a=new THREE.Mesh(VG,k%2?gold:foil),b=new THREE.Mesh(VG,backM); a.rotation.z=b.rotation.z=k*Math.PI/2; sp.add(a,b);}
  const pn=new THREE.Mesh(pin,brass); pn.position.z=R*.32; pn.scale.z=.7; sp.add(pn);
  const cp=new THREE.Mesh(cap,brass); cp.rotation.x=Math.PI/2; cp.position.z=-R*.06; head.add(cp);
  const st=new THREE.Mesh(stick,brass); st.position.set(0,R*P.STEM*.5,-R*.12); base.add(st); const so=new THREE.Mesh(sock,brass); so.position.z=-R*.12; base.add(so);
  const wp=new THREE.Mesh(plate,brass); wp.rotation.x=Math.PI/2-e; wp.position.set(sx,(sy/Math.cos(e))-R*P.STEM,-R*.2); wp.receiveShadow=true; s.add(wp); base.add(head);
  base.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  G.push({base,sp,odd:i==ODD[0]&&j==ODD[1],rad,ang,p0:rnd()*6.283});
}
window.draw=(t)=>{
  for(const g of G){
    const ph=2*Math.PI*t/PERIOD - P.K*g.rad;      // ripple rings out from the centre
    const a=P.SWAY*Math.sin(ph);
    // sway outward along the ripple direction, plus a gentle nod towards the viewer
    g.base.rotation.z=-a*Math.cos(g.ang)*Math.min(1,g.rad);
    g.base.rotation.x=a*.6*Math.sin(g.ang)*Math.min(1,g.rad)*-1 + .18*Math.cos(ph);
    const dir=g.odd?-1:1;
    g.sp.rotation.z=-dir*(2*Math.PI*SPINS*t/PERIOD + P.GUST*Math.sin(ph))+g.p0;   // the ripple crest is a gust: every pinwheel speeds up as it passes
  }
  r.render(s,cam);
};
window.grab=(t,q)=>{window.draw(t);return r.domElement.toDataURL('image/jpeg',q||.95);};
window.ready=true;
