// 3D SPOT IT: 56 lacquered spinning tops on a dark floor. Every top leans and precesses in ONE two-armed swirl.
// The odd top precesses exactly like the rest and only SPINS the other way (its helical stripes flow the other way).
// Every top starts at its own random spin angle, so no still frame can give it away. Orthographic camera: 1 unit = 1 px.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const P = window.PARAMS;
const W=1080,H=1920, {COLS,ROWS,X0,X1,Y0,Y1,ODD,TILT,PERIOD,SPINS,EL,R}=P;
const cw=(X1-X0)/(COLS-1), rh=(Y1-Y0)/(ROWS-1);
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.setSize(W,H); document.body.appendChild(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=P.EXPO;
r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.background=new THREE.Color(0x0b0907);
s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.03).texture; s.environmentIntensity=P.ENV;
const e=EL*Math.PI/180, cam=new THREE.OrthographicCamera(-W/2,W/2,H/2,-H/2,1,12000);
cam.position.set(0,Math.sin(e)*5000,Math.cos(e)*5000); cam.lookAt(0,0,0);
const key=new THREE.DirectionalLight(0xffe2bd,P.KEY); key.position.set(-1300,2300,1200); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-1600,right:1600,top:3200,bottom:-3200,near:100,far:9000});
key.shadow.mapSize.set(4096,4096); key.shadow.radius=5; key.shadow.bias=-.0005; key.shadow.normalBias=1.5; s.add(key);
const rim=new THREE.DirectionalLight(0x9db8ff,.9); rim.position.set(1200,700,-1800); s.add(rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(5000,14000),new THREE.MeshLambertMaterial({color:P.FLOOR}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; s.add(floor);
// top profile (radius, height) in units of R: steel tip, cone, broad shoulder, dome, handle
const prof=[[0,0],[.06,.03],[.12,.1],[.45,.48],[.8,.8],[.97,.95],[1,1.01],[.96,1.09],[.82,1.17],[.55,1.24],[.24,1.28],[.13,1.3]];
const body=new THREE.LatheGeometry(prof.map(p=>new THREE.Vector2(p[0]*R,p[1]*R)),128,0,2*Math.PI);
// UVs: u = around, v = arc length along profile, so helical stripes have constant width
{const L=[0];for(let k=1;k<prof.length;k++)L.push(L[k-1]+Math.hypot(prof[k][0]-prof[k-1][0],prof[k][1]-prof[k-1][1]));
 const uv=body.attributes.uv; const n=prof.length; for(let i=0;i<uv.count;i++){const k=i%n; uv.setY(i,L[k]/L[n-1]);}}
function tex(LAC){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');
 const N=P.NSTR, img=g.createImageData(512,512);
 const a=[...LAC], b=[parseInt(P.IVORY.slice(1,3),16),parseInt(P.IVORY.slice(3,5),16),parseInt(P.IVORY.slice(5,7),16)];
 for(let y=0;y<512;y++)for(let x=0;x<512;x++){const u=x/512,v=1-y/512; const f=(N*(u+P.HEL*v))%1; const sm=Math.min(1,Math.max(0,(Math.abs(f-.5)-.22)*40+.5));
  // sm: 1 = lacquer, 0 = ivory (soft edge)
  const o=(y*512+x)*4; for(let k=0;k<3;k++) img.data[o+k]=a[k]*sm+b[k]*(1-sm); img.data[o+3]=255;}
 g.putImageData(img,0,0); const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=8; t.wrapS=THREE.RepeatWrapping; return t;}
const hx=h=>[1,3,5].map(k=>parseInt(h.slice(k,k+2),16)); const C1=hx(P.LAC),C2=hx(P.LAC2);
const brass=new THREE.MeshStandardMaterial({color:0xd9a24a,metalness:1,roughness:.22});
const steel=new THREE.MeshStandardMaterial({color:0xcfd3d8,metalness:1,roughness:.2});
const band=new THREE.TorusGeometry(R*.995,R*.035,12,128), handle=new THREE.CylinderGeometry(R*.09,R*.11,R*.42,24), knob=new THREE.SphereGeometry(R*.12,24,16), tip=new THREE.ConeGeometry(R*.065,R*.11,16);
const G=[]; let seed=11; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
const cc=(COLS-1)/2, cr=(ROWS-1)/2, CH=P.CH*R;
for(let j=0;j<ROWS;j++)for(let i=0;i<COLS;i++){
  const sx=X0+i*cw-W/2, sy=H/2-(Y0+j*rh);
  const dx=i-cc, dy=(j-cr)*rh/cw, ang=Math.atan2(dy,dx), rad=Math.hypot(dx,dy);
  const g=new THREE.Group(); g.position.set(sx,0,-(sy-CH*Math.cos(e))/Math.sin(e));
  const ph=P.ARMS*ang+P.TWIST*rad, m=(1+Math.cos(ph))/2;   // colour follows the swirl arms: cobalt -> crimson
  const lac=new THREE.MeshPhysicalMaterial({map:tex(C1.map((c,k)=>Math.round(c*(1-m)+C2[k]*m))),roughness:.3,clearcoat:1,clearcoatRoughness:.08});
  const pl=new THREE.Group(), sp=new THREE.Group(); pl.add(sp);
  const b=new THREE.Mesh(body,lac); const bd=new THREE.Mesh(band,brass); bd.rotation.x=Math.PI/2; bd.position.y=R*.98;
  const h=new THREE.Mesh(handle,brass); h.position.y=R*1.48; const kn=new THREE.Mesh(knob,brass); kn.position.y=R*1.71; kn.scale.y=.7;
  const tp=new THREE.Mesh(tip,steel); tp.rotation.x=Math.PI; tp.position.y=R*.05;
  sp.add(b,bd,h,kn,tp); g.add(pl); g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}}); s.add(g);
  G.push({pl,sp,odd:i==ODD[0]&&j==ODD[1],ph,p0:rnd()*6.283});
}
const Y=new THREE.Vector3(0,1,0);
window.draw=(t)=>{
  for(const g of G){
    const q=2*Math.PI*t/PERIOD+g.ph;   // precession: the lean direction sweeps round (same way for every top)
    const n=new THREE.Vector3(Math.sin(TILT)*Math.cos(q),Math.cos(TILT),Math.sin(TILT)*Math.sin(q));
    g.pl.quaternion.setFromUnitVectors(Y,n);
    g.sp.rotation.y=(g.odd?1:-1)*2*Math.PI*SPINS*t/PERIOD+g.p0;
  }
  r.render(s,cam);
};
window.grab=(t,q)=>{window.draw(t);return r.domElement.toDataURL('image/jpeg',q||.95);};
window.ready=true;
