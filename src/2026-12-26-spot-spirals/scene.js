// 3D SPOT IT: 56 lacquered spiral discs on brass stems, floating on one ripple that rings out from the centre.
// Every disc rises, falls and tilts with the ripple exactly; every spiral seems to pour OUTWARD.
// The odd disc rides the ripple identically and only spins the other way, so its spiral pours INWARD.
// No still frame can give it away (each disc starts at its own random turn). Orthographic camera => 1 unit = 1 px.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const P = window.PARAMS;
const W=1080,H=1920, {COLS,ROWS,X0,X1,Y0,Y1,ODD,PERIOD,SPINS,EL,AMP,TILT,K}=P;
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
// disc: a gently domed lacquered porcelain disc
const pr=[[0,.10],[.5,.09],[.85,.065],[.97,.04],[1,.0],[.97,-.02],[0,-.02]].map(p=>new THREE.Vector2(p[0]*R,p[1]*R));
const pg=new THREE.LatheGeometry(pr.reverse(),96);
{const p=pg.attributes.position,uv=pg.attributes.uv; for(let i=0;i<p.count;i++) uv.setXY(i,.5+p.getX(i)/(2*R),.5+p.getZ(i)/(2*R));}
// two-arm spiral, one bold colour + porcelain cream
function tex(col){const N=512,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d'),im=g.createImageData(N,N);
 const C=new THREE.Color(col), cr=[C.r*255,C.g*255,C.b*255].map(v=>Math.pow(v/255,1/2.2)*255), wh=P.INK;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const dx=(x-N/2)/(N/2),dy=(y-N/2)/(N/2),rr=Math.hypot(dx,dy),th=Math.atan2(dy,dx);
  const u=(th/(2*Math.PI)*P.ARMS+rr*P.TURNS)%1, v=((u%1)+1)%1, k=Math.min(1,Math.max(0,(Math.abs(v-.5)-.25)*40+.5)); // soft anti-aliased edge
  const q=rr<.07?0:k, o=4*(y*N+x); for(let z=0;z<3;z++) im.data[o+z]=cr[z]*q+wh[z]*(1-q); im.data[o+3]=255;}
 g.putImageData(im,0,0); const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
const brass=new THREE.MeshStandardMaterial({color:0xd9a24a,metalness:1,roughness:.24});
const ring=new THREE.TorusGeometry(R*.99,R*.03,10,96), hub=new THREE.SphereGeometry(R*.09,24,16), stick=new THREE.CylinderGeometry(R*.035,R*.035,HT+AMP,16), sleeve=new THREE.CylinderGeometry(R*.07,R*.09,HT-AMP-12,20), foot=new THREE.CylinderGeometry(R*.2,R*.27,R*.1,32);
const G=[]; let seed=11; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
const cc=(COLS-1)/2, cr=(ROWS-1)/2, TX={};
for(let j=0;j<ROWS;j++)for(let i=0;i<COLS;i++){
  const sx=X0+i*cw-W/2, sy=H/2-(Y0+j*rh);
  const dx=i-cc, dy=(j-cr)*rh/cw, rad=Math.hypot(dx,dy);
  const g=new THREE.Group();
  g.position.set(sx,0,-(sy-HT*Math.cos(e))/Math.sin(e));
  const hue=((P.H0+P.HS*rad)%1+1)%1, hk=hue.toFixed(3); TX[hk]=TX[hk]||tex(new THREE.Color().setHSL(hue,P.SAT,P.LUM));
  const m=new THREE.MeshPhysicalMaterial({map:TX[hk],roughness:.3,clearcoat:.85,clearcoatRoughness:.2});
  const pl=new THREE.Group(), sp=new THREE.Group(); const a=new THREE.Mesh(pg,m),b=new THREE.Mesh(ring,brass),c=new THREE.Mesh(hub,brass);
  b.rotation.x=Math.PI/2;b.position.y=R*.0;c.position.y=R*.1;c.scale.y=.5; sp.add(a,b); pl.add(sp);
  const st=new THREE.Mesh(stick,brass);st.position.y=-(HT+AMP)/2-R*.02;pl.add(st);const sl=new THREE.Mesh(sleeve,brass);sl.position.y=(HT-AMP-12)/2;const f=new THREE.Mesh(foot,brass);f.position.y=R*.05;
  g.add(pl,sl,f); g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}}); s.add(g);
  G.push({pl,sp,odd:i==ODD[0]&&j==ODD[1],rad,ux:rad?dx/rad:0,uz:rad?dy/rad:0,p0:rnd()*6.283});
}
const Y=new THREE.Vector3(0,1,0);
window.draw=(t)=>{
  for(const g of G){
    const ph=2*Math.PI*t/PERIOD-K*g.rad, dir=g.odd?-1:1;
    g.pl.position.y=HT+AMP*Math.sin(ph);
    // tilt with the ripple's slope (radially), like a float riding a wave
    const sl=TILT*Math.cos(ph);
    const n=new THREE.Vector3(g.ux*Math.sin(sl),Math.cos(sl),g.uz*Math.sin(sl)).normalize();
    g.pl.quaternion.setFromUnitVectors(Y,n);
    g.sp.rotation.y=dir*2*Math.PI*SPINS*t/PERIOD+g.p0;
  }
  r.render(s,cam);
};
window.grab=(t,q)=>{window.draw(t);return r.domElement.toDataURL('image/jpeg',q||.95);};
window.ready=true;
