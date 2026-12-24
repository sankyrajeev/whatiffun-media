// 3D SPOT IT: 56 lacquered plates spinning on brass sticks. Every plate wobbles in one travelling swirl.
// The odd plate wobbles exactly like the rest and only SPINS the other way, so no still frame can give it away.
// Orthographic camera => 1 unit = 1 px, so the 2D labels line up exactly.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const P = window.PARAMS;
const W=1080,H=1920, {COLS,ROWS,X0,X1,Y0,Y1,ODD,TILT,PERIOD,SPINS,EL}=P;
const cw=(X1-X0)/(COLS-1), rh=(Y1-Y0)/(ROWS-1), R=P.R, HT=P.HT;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.setSize(W,H); document.body.appendChild(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=P.EXPO;
r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.background=new THREE.Color(0x0b0907);
s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.03).texture; s.environmentIntensity=P.ENV;
const e=EL*Math.PI/180, cam=new THREE.OrthographicCamera(-W/2,W/2,H/2,-H/2,1,8000);
cam.position.set(0,Math.sin(e)*3000,Math.cos(e)*3000); cam.lookAt(0,0,0);
const key=new THREE.DirectionalLight(0xffe2bd,P.KEY); key.position.set(-900,1700,300); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-1100,right:1100,top:1300,bottom:-1300,near:100,far:4500});
key.shadow.mapSize.set(4096,4096); key.shadow.radius=5; key.shadow.bias=-.0006; key.shadow.normalBias=1.5; s.add(key);
const rim=new THREE.DirectionalLight(0x9db8ff,.7); rim.position.set(900,500,-1200); s.add(rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(3000,5000),new THREE.MeshLambertMaterial({color:P.FLOOR}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; s.add(floor);
// plate: porcelain-thin lathe with a raised lip
const pr=[[0,0],[.52,0],[.60,.035],[.93,.13],[1,.155],[1,.185],[.93,.17],[.60,.075],[.52,.045],[0,.045]].map(p=>new THREE.Vector2(p[0]*R,p[1]*R));
const pg=new THREE.LatheGeometry(pr,96);
// colour by direction on the disc (planar UV) so wedges are crisp
{const p=pg.attributes.position,uv=pg.attributes.uv; for(let i=0;i<p.count;i++) uv.setXY(i,.5+p.getX(i)/(2*R),.5+p.getZ(i)/(2*R));}
function tex(){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');
 for(let k=0;k<6;k++){g.fillStyle=k%2?'#ffffff':P.DARK;g.beginPath();g.moveTo(256,256);g.arc(256,256,300,k*Math.PI/3,(k+1)*Math.PI/3+.004);g.fill();}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
const T=tex(), brass=new THREE.MeshStandardMaterial({color:0xd9a24a,metalness:1,roughness:.24});
const ring=new THREE.TorusGeometry(R*.985,R*.026,10,96), hub=new THREE.SphereGeometry(R*.12,24,16), stick=new THREE.CylinderGeometry(R*.035,R*.05,HT,16), foot=new THREE.CylinderGeometry(R*.2,R*.27,R*.1,32);
const G=[]; let seed=7; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
const cc=(COLS-1)/2, cr=(ROWS-1)/2;
for(let j=0;j<ROWS;j++)for(let i=0;i<COLS;i++){
  const sx=X0+i*cw-W/2, sy=H/2-(Y0+j*rh);
  const dx=i-cc, dy=j-cr, ang=Math.atan2(dy,dx), rad=Math.hypot(dx,dy);
  const g=new THREE.Group();
  // put the plate centre (height HT) exactly on its label position
  g.position.set(sx,0,-(sy-HT*Math.cos(e))/Math.sin(e));
  const h=((ang/(2*Math.PI)+.55+.05*rad)%1+1)%1;
  const m=new THREE.MeshPhysicalMaterial({map:T,color:new THREE.Color().setHSL(h,P.SAT,P.LUM),roughness:.32,clearcoat:1,clearcoatRoughness:.12,side:THREE.DoubleSide});
  const pl=new THREE.Group(), sp=new THREE.Group(); const a=new THREE.Mesh(pg,m),b=new THREE.Mesh(ring,brass),c=new THREE.Mesh(hub,brass);
  b.rotation.x=Math.PI/2;b.position.y=R*.17;c.position.y=R*.05;c.scale.y=.6; sp.add(a,b,c); pl.add(sp); pl.position.y=HT;
  const st=new THREE.Mesh(stick,brass);st.position.y=HT/2;const f=new THREE.Mesh(foot,brass);f.position.y=R*.05;
  g.add(pl,st,f); g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}}); s.add(g);
  G.push({pl,sp,odd:i==ODD[0]&&j==ODD[1],ph:ang+P.TWIST*rad,p0:rnd()*6.283});
}
const d0=0;
const Y=new THREE.Vector3(0,1,0);
window.draw=(t)=>{
  for(const g of G){
    const th=2*Math.PI*t/PERIOD+g.ph+d0, q=th, dir=g.odd?-1:1;
    const n=new THREE.Vector3(Math.sin(TILT)*Math.cos(q),Math.cos(TILT),Math.sin(TILT)*Math.sin(q));
    g.pl.quaternion.setFromUnitVectors(Y,n);
    g.sp.rotation.y=-(dir*2*Math.PI*SPINS*t/PERIOD)+g.p0;
  }
  r.render(s,cam);
};
window.grab=(t,q)=>{window.draw(t);return r.domElement.toDataURL('image/jpeg',q||.95);};
window.ready=true;
