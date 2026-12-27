// 3D SPOT IT: 56 brass desk fans on a dark floor. Every fan head sweeps left-right and nods in ONE diagonal wave
// (a rolling Mexican wave of fans) while its three lacquered blades spin. The odd fan sweeps exactly with the wave
// and only its blades spin the OTHER way. Each fan starts at its own random blade angle, so no still can show it.
// Orthographic camera => 1 unit = 1 px on screen.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const P = window.PARAMS;
const W=1080,H=1920, {COLS,ROWS,X0,X1,Y0,Y1,ODD,PERIOD,SPINS,EL,R,HT}=P;
const cw=(X1-X0)/(COLS-1), rh=(Y1-Y0)/(ROWS-1);
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.setSize(W,H); document.body.appendChild(r.domElement);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=P.EXPO;
r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
const s=new THREE.Scene(); s.background=new THREE.Color(0x0b0907);
s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),.03).texture; s.environmentIntensity=P.ENV;
const e=EL*Math.PI/180, cam=new THREE.OrthographicCamera(-W/2,W/2,H/2,-H/2,1,12000);
cam.position.set(0,Math.sin(e)*5000,Math.cos(e)*5000); cam.lookAt(0,0,0);
const key=new THREE.DirectionalLight(0xffe2bd,P.KEY); key.position.set(-1200,2200,1400); key.castShadow=true;
Object.assign(key.shadow.camera,{left:-1600,right:1600,top:3000,bottom:-3000,near:100,far:9000});
key.shadow.mapSize.set(4096,4096); key.shadow.radius=4; key.shadow.bias=-.0005; key.shadow.normalBias=1.5; s.add(key);
const rim=new THREE.DirectionalLight(0x9db8ff,.8); rim.position.set(1100,700,-1600); s.add(rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(4000,12000),new THREE.MeshLambertMaterial({color:P.FLOOR}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; s.add(floor);
const brass=new THREE.MeshStandardMaterial({color:0xd9a24a,metalness:1,roughness:.22});
const dbrass=new THREE.MeshStandardMaterial({color:0xa87a36,metalness:1,roughness:.35});
const enamel=new THREE.MeshPhysicalMaterial({color:0x14110f,roughness:.25,clearcoat:1,clearcoatRoughness:.12});
// geometry, shared
const base=new THREE.CylinderGeometry(R*.62,R*.72,R*.16,48), stem=new THREE.CylinderGeometry(R*.06,R*.07,1,16);
const motor=new THREE.SphereGeometry(R*.3,32,20), hub=new THREE.SphereGeometry(R*.17,28,16);
const guardO=new THREE.TorusGeometry(R,R*.05,12,120), guardI=new THREE.TorusGeometry(R*.55,R*.022,8,96), spoke=new THREE.CylinderGeometry(R*.018,R*.018,R*2,6);
// one blade: a broad paddle (rounded teardrop) with a slight twist, in the fan's face plane
function bladeGeo(){const sh=new THREE.Shape(); const L=R*.95, w=R*.42;
 sh.moveTo(R*.12,-w*.35); sh.bezierCurveTo(L*.55,-w*1.25,L*1.02,-w*.9,L,0); sh.bezierCurveTo(L*.98,w*.9,L*.55,w*1.05,R*.12,w*.35); sh.lineTo(R*.12,-w*.35);
 const g=new THREE.ExtrudeGeometry(sh,{depth:R*.025,bevelEnabled:true,bevelThickness:R*.012,bevelSize:R*.012,bevelSegments:2,curveSegments:24});
 const p=g.attributes.position; for(let k=0;k<p.count;k++){const x=p.getX(k),y=p.getY(k); p.setZ(k,p.getZ(k)+y*.38*(x/L));} g.computeVertexNormals(); return g;}
const blade=bladeGeo();
const G=[]; let seed=7; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
const TOP=HT-R*.0; // head centre height
for(let j=0;j<ROWS;j++)for(let i=0;i<COLS;i++){
  const sx=X0+i*cw-W/2, sy=H/2-(Y0+j*rh);
  const g=new THREE.Group(); g.position.set(sx,0,-(sy-TOP*Math.cos(e))/Math.sin(e));
  const hue=((P.H0+P.HS*(i+j))%1+1)%1;
  const lac=new THREE.MeshPhysicalMaterial({color:new THREE.Color().setHSL(hue,P.SAT,P.LUM),roughness:.32,clearcoat:.8,clearcoatRoughness:.28,side:THREE.DoubleSide});
  const b=new THREE.Mesh(base,enamel); b.position.y=R*.08; const rimb=new THREE.Mesh(new THREE.TorusGeometry(R*.68,R*.03,8,64),brass); rimb.rotation.x=Math.PI/2; rimb.position.y=R*.14;
  const st=new THREE.Mesh(stem,brass); const sh=TOP-R*.16-R*.3; st.scale.y=sh; st.position.y=R*.16+sh/2;
  const yaw=new THREE.Group(); yaw.position.y=TOP-R*.3; const nod=new THREE.Group(); yaw.add(nod);
  const head=new THREE.Group(); head.position.y=R*.3; nod.add(head);
  const mo=new THREE.Mesh(motor,enamel); mo.scale.set(1,1,1.35); mo.position.z=-R*.32; head.add(mo);
  const knob=new THREE.Mesh(new THREE.CylinderGeometry(R*.05,R*.05,R*.18,12),brass); knob.position.set(0,R*.3,-R*.36); head.add(knob);
  const spin=new THREE.Group(); spin.position.z=-R*.02; head.add(spin);
  for(let k=0;k<3;k++){const bl=new THREE.Mesh(blade,lac); bl.rotation.z=k*2*Math.PI/3; spin.add(bl);}
  const hb=new THREE.Mesh(hub,brass); hb.scale.z=.6; hb.position.z=R*.03; spin.add(hb);
  const go=new THREE.Mesh(guardO,brass); go.position.z=R*.06; head.add(go);

    g.add(b,rimb,st,yaw); g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}}); s.add(g);
  G.push({yaw,nod,spin,odd:i==ODD[0]&&j==ODD[1],d:i+P.KJ*j*rh/cw,p0:rnd()*6.283});
}
window.draw=(t)=>{
  for(const g of G){
    const ph=2*Math.PI*t/PERIOD-P.K*g.d;
    g.yaw.rotation.y=P.YAW*Math.sin(ph);              // sweep left-right
    g.nod.rotation.x=-P.LEAN-P.NOD*Math.cos(ph);      // tip up toward camera, nodding a quarter-turn behind the sweep
    g.spin.rotation.z=(g.odd?1:-1)*2*Math.PI*SPINS*t/PERIOD+g.p0;
  }
  r.render(s,cam);
};
window.grab=(t,q)=>{window.draw(t);return r.domElement.toDataURL('image/jpeg',q||.95);};
window.ready=true;
