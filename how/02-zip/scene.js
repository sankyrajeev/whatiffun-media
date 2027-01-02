// HOW IT WORKS 2: a zip. Real 3D, units = millimetres, zip runs along Y, front = +z, slider centre at (0,ys,0).
import * as THREE from 'three';
import * as FX from '/fx.js';
const D=window.DATA, K=D.k, W=1080,H=1920,PI=Math.PI;
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,k)=>a+(b-a)*k, ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k);};
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); r.setSize(W,H);
r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.0; r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap; r.localClippingEnabled=true;
const s=new THREE.Scene(); s.environment=FX.studio(r); s.environmentIntensity=1.25;
const cam=new THREE.PerspectiveCamera(28,W/H,.05,2000);
const key=new THREE.DirectionalLight(0xfff0dc,2.2); key.castShadow=true; key.shadow.mapSize.set(4096,4096); key.shadow.radius=5; key.shadow.bias=-.0004; s.add(key,key.target);
const rim=new THREE.DirectionalLight(0xe8c8ff,1.4); s.add(rim,rim.target);
let LC=V(0,0,0),LR=10;
function light(c,R){LC=c.clone();LR=R;key.position.set(c.x-R*.8,c.y+R*1.2,c.z+R*1.7);key.target.position.copy(c);Object.assign(key.shadow.camera,{left:-R,right:R,top:R,bottom:-R,near:.01,far:R*6});key.shadow.camera.updateProjectionMatrix();key.shadow.normalBias=R*.003;rim.position.set(c.x+R*1.6,c.y+R*.5,c.z-R*1.0);rim.target.position.copy(c);}
// ---------- materials (PBR)
const [tN,tB,fN,fH]=await Promise.all([FX.tex('/noise.png',2,2),FX.tex('/brushed.png',1,3),FX.tex('/fabric_n.png'),FX.tex('/fabric_h.png')]);
const knife=new THREE.Plane(V(1,0,0),1e5), KN=[knife];
const brass=()=>new THREE.MeshPhysicalMaterial({color:0xe9b45a,metalness:1,roughness:.32,roughnessMap:tB,bumpMap:tN,bumpScale:.25,clearcoat:.35,clearcoatRoughness:.15,clippingPlanes:KN,clipShadows:true});
const M={
 tooth:FX.cutify(brass(),[1.0,.80,.42]), slider:FX.cutify(new THREE.MeshPhysicalMaterial({color:0xe4e8ee,metalness:1,roughness:.3,roughnessMap:tB,bumpMap:tN,bumpScale:.2,clearcoat:.5,clearcoatRoughness:.1,clippingPlanes:KN,clipShadows:true}),[.93,.95,1.0]),
 cover:new THREE.MeshPhysicalMaterial({color:0xe4e8ee,metalness:1,roughness:.3,roughnessMap:tB,bumpMap:tN,bumpScale:.2,clearcoat:.5,clearcoatRoughness:.1,side:THREE.DoubleSide}),
 tab:new THREE.MeshPhysicalMaterial({color:0xe8ebf0,metalness:1,roughness:.34,roughnessMap:tB,clearcoat:.6,clearcoatRoughness:.08}),
 red:new THREE.MeshPhysicalMaterial({color:0xe5322d,roughness:.3,clearcoat:.8}),
 spring:new THREE.MeshPhysicalMaterial({color:0xffc94a,metalness:.9,roughness:.2,emissive:0x4a3000,emissiveIntensity:.6}),
};
const tape=FX.tapeMaterial(fN,fH,0x17935c); tape.clippingPlanes=KN; FX.cutify(tape,[.15,.62,.40]);
const mesh=(g,m,sh=true)=>{const o=new THREE.Mesh(g,m);o.castShadow=sh;o.receiveShadow=sh;return o;};
const ext=(pts,depth,m,bev=.14,holes=[])=>{const sh=new THREE.Shape(pts.map(a=>new THREE.Vector2(...a)));holes.forEach(h=>sh.holes.push(new THREE.Path(h.map(a=>new THREE.Vector2(...a)))));const g=new THREE.ExtrudeGeometry(sh,{depth:depth-2*bev,bevelEnabled:bev>0,bevelThickness:bev,bevelSize:bev,bevelSegments:3,curveSegments:24});g.translate(0,0,-(depth-2*bev)/2);return mesh(g,m);};
const arc=(cx,cy,R,a0,a1,n=12)=>Array.from({length:n+1},(_,i)=>{const a=lerp(a0,a1,i/n);return [cx+R*Math.cos(a),cy+R*Math.sin(a)];});
// ---------- the zip: P = tooth pitch on one side; the other side sits half a pitch up (offset, like fingers)
const P=3.2, TH=1.6, Y0=-100, Y1=92, NT=Math.floor((Y1-Y0)/P);
// tooth outline (left side; x across the zip, y along it): neck clamped on the cord, head with a BUMP on top and a HOLLOW underneath
const toothPts=[[-5.0,-.8],...arc(-4.6,-.8,0,0,0,0).slice(1),[-.55,-.8],...arc(0,-.8,.55,PI,0,14).slice(1,-1),[.55,-.8],[1.35,-.8],...arc(1.35,0,.8,-PI/2,PI/2,12).slice(1,-1),[1.35,.8],[.55,.8],...arc(0,.8,.55,0,PI,14).slice(1,-1),[-.55,.8],[-5.0,.8]];
function toothGeo(k){const pts=toothPts.map(([x,y])=>[x*k,y]);if(k<0)pts.reverse();const sh=new THREE.Shape(pts.map(a=>new THREE.Vector2(...a)));const g=new THREE.ExtrudeGeometry(sh,{depth:1.9,bevelEnabled:true,bevelThickness:.16,bevelSize:.12,bevelSegments:3,curveSegments:16});g.translate(0,0,-.95);return g;}
const teeth={};for(const k of [-1,1]){const m=new THREE.InstancedMesh(toothGeo(k),M.tooth,NT);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;teeth[k]=m;s.add(m);}
// the slider geometry sets where the rows meet: joined below YJ, a straight Y-shaped channel up to the top, then an open V
const SL=7, YJ=-6, SEP0=6.4, OPEN=.425;
const sep=u=>{if(u<YJ)return 0;if(u<SL)return SEP0*(u-YJ)/(SL-YJ);const x=SEP0+OPEN*(u-SL);return x<30?x:30+(x-30)/(1+(x-30)/14);};
let ys=0;
const dsep=u=>(sep(u+.05)-sep(u-.05))/.1;
// row frame: centre line at x=k*sep/2; a point at local (lx across, along y) is rotated with the row
function rowPt(k,y,lx){const sp=sep(y-ys),th=k*Math.atan(dsep(y-ys)/2)*-1;const c=Math.cos(th),sn=Math.sin(th);return [k*sp/2+lx*c,y+lx*sn,th];}
const o3=new THREE.Object3D();
function setTeeth(){for(const k of [-1,1])for(let j=0;j<NT;j++){const y=Y0+2+j*P+(k>0?TH:0);const [x,yy,th]=rowPt(k,y,0);o3.position.set(x,yy,0);o3.rotation.set(0,0,th);o3.updateMatrix();teeth[k].setMatrixAt(j,o3.matrix);}teeth[-1].instanceMatrix.needsUpdate=teeth[1].instanceMatrix.needsUpdate=true;}
// tapes: two woven sheets per side (front and back) with a round cord where the teeth clamp
const TW=20, NX=18, NY=420;
function bulge(lx){const d=Math.abs(lx)-4.35;return .13+(Math.abs(d)<.78?Math.sqrt(.78*.78-d*d)*.95:0);}
const tapes=[];
for(const k of [-1,1])for(const f of [1,-1]){const g=new THREE.BufferGeometry(),n=(NX+1)*(NY+1),pos=new Float32Array(n*3),nor=new Float32Array(n*3),uv=new Float32Array(n*2),idx=[];
  for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){const q=j*(NX+1)+i,lx=k*lerp(3.6,3.6+TW,Math.pow(i/NX,1.6));uv[q*2]=lx/7;uv[q*2+1]=lerp(Y0-6,Y1+6,j/NY)/7;nor[q*3+2]=f;}
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const a=j*(NX+1)+i,b=a+1,c=a+NX+1,d=c+1;if(f*k>0)idx.push(a,b,c,b,d,c);else idx.push(a,c,b,b,c,d);}
  g.setIndex(idx);g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nor,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));
  const m=mesh(g,tape);m.frustumCulled=false;m.userData={k,f};tapes.push(m);s.add(m);}
function setTapes(){for(const m of tapes){const {k,f}=m.userData,p=m.geometry.attributes.position.array,nr=m.geometry.attributes.normal.array;
  for(let j=0;j<=NY;j++){const y=lerp(Y0-6,Y1+6,j/NY);for(let i=0;i<=NX;i++){const q=j*(NX+1)+i,lx=k*lerp(3.6,3.6+TW,Math.pow(i/NX,1.6));const [x,yy]=rowPt(k,y,lx);const z=bulge(lx),z2=bulge(lx+.05*k);p[q*3]=x;p[q*3+1]=yy;p[q*3+2]=f*z;const sl=(z2-z)/.05;nr[q*3+2]=f;}}
  m.geometry.attributes.position.needsUpdate=true;m.geometry.attributes.normal.needsUpdate=true;}}
// end stops
const stopB=ext([[-6.2,-2],[6.2,-2],[6.2,2],[-6.2,2]],3.4,M.tooth,.5); s.add(stopB);
const stopT={};for(const k of [-1,1]){stopT[k]=ext([[-1.6,-1.4],[1.6,-1.4],[1.6,1.4],[-1.6,1.4]],2.8,M.tooth,.45);s.add(stopT[k]);}
function setStops(){stopB.position.set(0,Y0-2,0);for(const k of [-1,1]){const y=Y0+2+(NT-1)*P+(k>0?TH:0)+2.4;stopT[k].position.set(...rowPt(k,y,k*4.35).slice(0,2),0);stopT[k].rotation.z=rowPt(k,y,0)[2];}}
// ---------- the slider
const slider=new THREE.Group(); s.add(slider);
const half=u=>sep(u)/2+5.75, outl=[[-half(-SL),-SL],[half(-SL),-SL],[half(SL),SL],[-half(SL),SL]];
const plate=z=>{const o=ext(outl,1.05,M.slider,.3);o.position.z=z;return o;};
slider.add(plate(-1.88));
for(const k of [-1,1]){const a=[k*half(-SL),-SL],b=[k*half(SL),SL];const L=Math.hypot(b[0]-a[0],b[1]-a[1]);const lip=ext([[-.55,-L/2],[.55,-L/2],[.55,L/2],[-.55,L/2]],1.2,M.slider,.25);lip.position.set((a[0]+b[0])/2-k*.5,0,-1.0);lip.rotation.z=Math.atan2(b[0]-a[0],b[1]-a[1])*-1;slider.add(lip);}
// the wedge between the two arms of the Y
const WEDGE=[...arc(0,5.9,.92,-.15,PI+.15,20),[0,1.2]];const wedge=ext(WEDGE,2.9,M.slider,.2);slider.add(wedge);
// cover: front plate, front lips, bridge, pull tab, spring and the locking prong (the part that shatters away)
const PX=-5.75, PY=4;
const front=ext(outl,1.05,M.slider,.3,[[[PX-.75,PY-.6],[PX-.75,PY+.6],[PX+.75,PY+.6],[PX+.75,PY-.6]]]);front.position.z=1.88;
const lips=[];for(const k of [-1,1]){const a=[k*half(-SL),-SL],b=[k*half(SL),SL];const L=Math.hypot(b[0]-a[0],b[1]-a[1]);const lip=ext([[-.55,-L/2],[.55,-L/2],[.55,L/2],[-.55,L/2]],1.2,M.slider,.25);lip.position.set((a[0]+b[0])/2-k*.5,0,1.0);lip.rotation.z=-Math.atan2(b[0]-a[0],b[1]-a[1]);lips.push(lip);}
const bridge=new THREE.Group();{const b=mesh(new THREE.TorusGeometry(2.2,.55,16,40,PI),M.slider);b.rotation.y=PI/2;b.rotation.z=PI/2;b.position.set(0,1.6,2.4);b.scale.set(1,1,.9);bridge.add(b);}
const tabH=new THREE.Group(), tabP=new THREE.Group(); tabH.position.set(0,1.6,3.35); tabH.add(tabP);
{const tp=[...arc(0,-17.5,4.2,PI,2*PI,16),[4.2,-3],[3.0,1.2],...arc(0,1.2,3.0,0,PI,14).slice(1,-1),[-3.0,1.2],[-4.2,-3]];
 const slot=[...arc(0,-14,1.5,PI,2*PI,10),...arc(0,-7,1.5,0,PI,10)].reverse();const t=ext(tp,1.0,M.tab,.3,[slot]);t.position.set(0,0,.0);tabP.add(t);const pin=mesh(new THREE.CylinderGeometry(.55,.55,6.6,20),M.tab);pin.rotation.z=PI/2;tabP.add(pin);
 const dot=mesh(new THREE.CylinderGeometry(1.1,1.1,.3,32),M.red);dot.rotation.x=PI/2;dot.position.set(0,-17.4,.55);tabP.add(dot);}
const prongH=new THREE.Group(), prong=new THREE.Group(); prongH.position.set(PX,PY,0); prongH.add(prong);
{const b=ext([[-.62,-.45],[.62,-.45],[.62,.45],[-.62,.45]],2.9,M.spring,.12);b.position.z=1.05;prong.add(b);const tip=mesh(new THREE.ConeGeometry(.62,.9,4,1),M.spring);tip.rotation.x=-PI/2;tip.rotation.y=PI/4;tip.position.z=-.75;tip.scale.set(1,.72,1);prong.add(tip);}
const springH=new THREE.Group(); let springM=null;
function setSpring(lift){if(springM){springH.remove(springM);springM.geometry.dispose();}const e=V(PX,PY,2.95+lift);const c=new THREE.CatmullRomCurve3([V(1.2,1.6,3.3+lift*.6),V(0,1.9,4.1+lift*.9),V(-2.6,2.8,3.9+lift*.9),V(-4.6,3.6,3.3+lift),e]);springM=mesh(new THREE.TubeGeometry(c,60,.32,12),M.spring);springH.add(springM);}
setSpring(0);
const hit=[-1,-1];
const cover=FX.makePlateShatter(outl,1.35,1.05,M.cover,[...lips,bridge,tabH,springH,prongH],hit,64);
cover.children.forEach(o=>o.material===M.cover&&(o.material=M.cover));
slider.add(cover); slider.add(front);
// ---------- effects
const vol=FX.makeVolume(r,W,H); s.add(...vol.objs); const dust=FX.makeDust(); s.add(dust);
// ---------- camera helper
let SHY=170;
function look(px,py,pz,tx,ty,tz,f=28,roll=0){cam.position.set(px,py,pz);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.fov=f;const dd=cam.position.distanceTo(V(tx,ty,tz));cam.near=dd/40;cam.far=dd*14;cam.setViewOffset(W,H,0,SHY,W,H);cam.updateProjectionMatrix();cam.lookAt(tx,ty,tz);}
// ---------- one continuous camera path (owner, 2027-01-01: "I'd like zooming into the part more seamless")
const YS0=-2.0, UP=6*P, DN=UP;   // slider rests where the prong sits in a gap between teeth
const ysAt=t=>YS0+UP*ss(K.up+.3,K.down-.5,t)-DN*ss(K.down+.2,K.why-.2,t);
const HK=[0,YS0+13,0, 20,10,92,-.32,200];
// key: [time, tx,ty,tz, azimuth,elevation (deg), distance, roll, lift]   (ys is added to ty where marked by PATH_REL)
const PATH=eval('('+D.path+')');
const FS=120, baked=(()=>{const Kp=PATH,t0=Kp[0][0]-.6,t1=Kp.at(-1)[0]+.6,N=Math.round((t1-t0)*FS),raw=[];
  for(let i=0;i<=N;i++){const t=cl(t0+i/FS,Kp[0][0],Kp.at(-1)[0]);let j=1;while(j<Kp.length-1&&Kp[j][0]<t)j++;const a=Kp[j-1],b=Kp[j],u=cl((t-a[0])/(b[0]-a[0])),la=Math.log(a[6]),lb=Math.log(b[6]),d=Math.exp(lerp(la,lb,u));
    const w=Math.abs(la-lb)>.4?1-(d-b[6])/(a[6]-b[6]):u; raw.push([lerp(a[1],b[1],w),lerp(a[2],b[2],w),lerp(a[3],b[3],w),lerp(a[4],b[4],u),lerp(a[5],b[5],u),lerp(la,lb,u),lerp(a[7],b[7],u),lerp(a[8],b[8],u)]);}
  const S=Math.round(.16*FS),ker=[];for(let k=-3*S;k<=3*S;k++)ker.push(Math.exp(-k*k/2/S/S));const ks=ker.reduce((a,b)=>a+b);
  return {t0,N,v:raw.map((_,i)=>{const o=new Array(8).fill(0);ker.forEach((w,q)=>{const rr=raw[Math.min(N,Math.max(0,i+q-3*S))];for(let c=0;c<8;c++)o[c]+=rr[c]*w/ks;});return o;})};})();
const at=t=>{const b=baked,x=cl((t-b.t0)*FS,0,b.N-1),i=Math.floor(x),f=x-i;return b.v[i].map((v,c)=>lerp(v,b.v[Math.min(b.N,i+1)][c],f));};
const follow=t=>ysAt(t)-YS0; // the camera rides with the slider while it moves
function camera(t){const p=at(t),az=(D.dbgA??p[3])*PI/180,el=p[4]*PI/180,d=Math.exp(p[5])*(D.dbg||1);SHY=p[7];const ty=p[1]+follow(t);look(p[0]+d*Math.sin(az)*Math.cos(el),ty+d*Math.sin(el),p[2]+d*Math.cos(az)*Math.cos(el),p[0],ty,p[2],28,p[6]);return {T:V(p[0],ty,p[2]),d};}
const moving=t=>{const a=at(t-.5/30),b=at(t+.5/30),d=Math.exp(b[5]);return Math.abs(a[5]-b[5])*.6+Math.hypot(a[0]-b[0],a[1]-b[1]+follow(t+.5/30)-follow(t-.5/30),a[2]-b[2])/d*1.6+(Math.abs(a[3]-b[3])+Math.abs(a[4]-b[4]))*.008+Math.abs(a[6]-b[6])*.6;};
// background + beam colour, blended between moods
const MOOD={plum:['#9a55b4','#230a33',[1,.8,1]],gold:['#e6a544','#4f2206',[1,.85,.55]]}, bgc=document.createElement('canvas');bgc.width=270;bgc.height=480;const bgt=new THREE.CanvasTexture(bgc);bgt.colorSpace=THREE.SRGBColorSpace;let bgKey='';
function mood(a,b,k){const kk=a+b+k.toFixed(3);vol.U.col.value.set(...MOOD[a][2].map((v,i)=>lerp(v,MOOD[b][2][i],k)));s.background=bgt;if(kk==bgKey)return;bgKey=kk;const m=i=>'#'+new THREE.Color(MOOD[a][i]).lerp(new THREE.Color(MOOD[b][i]),k).getHexString(),g=bgc.getContext('2d'),q=g.createRadialGradient(135,190,10,135,230,330);q.addColorStop(0,m(0));q.addColorStop(1,m(1));g.fillStyle=q;g.fillRect(0,0,270,480);bgt.needsUpdate=true;}
// ---------- the state of the zip at time t
const tabLift=t=>ss(K.tab-.1,K.tab+.45,t)*(1-ss(K.follow+.5,K.follow+1.1,t));
const coverTau=t=>t<K.cover-.05?0:t<K.why?Math.min(3,(t-K.cover)*1.2):1.29*(1-ss(K.why+.1,K.why+1.5,t));
function state(t){ys=ysAt(t);setTeeth();setTapes();setStops();slider.position.set(0,ys,0);
  const tau=coverTau(t);front.visible=tau<=.001;cover.visible=true;cover.children.forEach(o=>{if(o.material===M.cover&&!lips.includes(o))o.visible=tau>.001;});cover.userData.set(tau);cover.visible=tau<1.3;
  const lf=tabLift(t);tabP.rotation.x=-1.15*lf;prong.position.z=1.7*ss(.15,.7,lf);setSpring(1.7*ss(.15,.7,lf));
  const cut=ss(K.prong-.35,K.prong+.5,t)*(1-ss(K.follow,K.follow+.9,t));knife.constant=cut>0?lerp(32,-PX+.02,cut):1e5;
  mood('plum','gold',ss(K.cover,K.cover+1.0,t)*(1-ss(K.why,K.why+1.2,t)));}
function render3d(t){state(t);const c=camera(t);light(c.T,Math.max(10,Math.min(80,c.d*.5)));const px=H/2/Math.tan(cam.fov*PI/360),du=dust.material.uniforms;du.C.value.copy(c.T);du.R.value=c.d*.3;du.time.value=(t%D.dur)+5;du.px.value=px;vol.render(cam,c.T,c.d*.34,t%D.dur,1);r.render(s,cam);return c;}
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return [c,c.getContext('2d')];}, [X1,x1]=mk();
function section(t){const m=moving(t),N=Math.min(7,Math.max(1,Math.ceil(m/.02)));for(let i=0;i<N;i++){const u=Math.max(0,t+((i+.5)/N-.5)*.5/30);render3d(u);x1.globalAlpha=1/(i+1);x1.drawImage(r.domElement,0,0);}x1.globalAlpha=1;return N;}
// ---------- captions and overlays
const C=document.createElement('canvas');C.width=W;C.height=H;const g2=C.getContext('2d');document.body.appendChild(C);
function caption(t){const c=D.caps.find(c=>t>=c.a&&t<c.b);if(!c)return;const p=Math.min(1,(t-c.a)/.1),sz=92;g2.save();g2.translate(W/2,1460);g2.scale(.86+.14*p,.86+.14*p);g2.font=`800 ${sz}px "Inter Display"`;g2.textBaseline='middle';g2.lineJoin='round';
  const words=c.t.split(' '),sp=24,ws=words.map(w=>g2.measureText(w.replace(/\*/g,'')).width);let tot=ws.reduce((a,b)=>a+b,0)+sp*(words.length-1);const k=Math.min(1,900/tot);g2.scale(k,k);let x=-tot/2;
  words.forEach((w,i)=>{const hi=w.includes('*'),v=w.replace(/\*/g,'');g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=18;g2.shadowOffsetY=6;g2.lineWidth=20;g2.strokeStyle='#16110c';g2.strokeText(v,x,0);g2.shadowColor='transparent';g2.fillStyle=hi?'#ffd23e':'#ffffff';g2.fillText(v,x,0);x+=ws[i]+sp;});g2.restore();}
function label(txt,x,y,a){if(a<=0)return;g2.save();g2.globalAlpha=a;g2.font='800 58px "Inter Display"';const w=g2.measureText(txt).width+52;g2.fillStyle='#ffd23e';g2.beginPath();g2.roundRect(x-w/2,y-46,w,92,24);g2.fill();g2.fillStyle='#16110c';g2.textAlign='center';g2.textBaseline='middle';g2.fillText(txt,x,y+3);g2.restore();}
const scr=v=>{const p=v.clone().project(cam);return [(p.x+1)/2*W,(1-p.y)/2*H];};
function ringAt(v,rad,a){if(a<=0)return;const [x,y]=scr(v);g2.save();g2.globalAlpha=a;g2.lineWidth=rad>150?20:13;g2.strokeStyle='#e5322d';g2.beginPath();g2.ellipse(x,y,rad,rad,0,0,7);g2.stroke();g2.restore();}
function yLine(a,draw){if(a<=0)return;const Lp=[[V(-SEP0/2-1.2,ys+SL+4,2.6),V(0,ys+YJ,2.6)],[V(SEP0/2+1.2,ys+SL+4,2.6),V(0,ys+YJ,2.6)],[V(0,ys+YJ,2.6),V(0,ys-SL-3,2.6)]];g2.save();g2.globalAlpha=a;g2.lineCap='round';g2.lineJoin='round';
  for(const [w,c] of [[26,'#16110c'],[12,'#ffd23e']]){g2.lineWidth=w;g2.strokeStyle=c;g2.beginPath();Lp.forEach(([p,q],i)=>{const k=cl(draw*3-(i==2?1:0));if(k<=0)return;const [x0,y0]=scr(p),[x1_,y1_]=scr(q);g2.moveTo(x0,y0);g2.lineTo(lerp(x0,x1_,k),lerp(y0,y1_,k));});g2.stroke();}g2.restore();}
const Bc=document.createElement('canvas');Bc.width=W/4;Bc.height=H/4;const b2=Bc.getContext('2d');
function post(){g2.clearRect(0,0,W,H);g2.drawImage(X1,0,0);b2.filter='brightness(.6) contrast(2.4) blur(7px)';b2.drawImage(X1,0,0,W/4,H/4);g2.globalCompositeOperation='screen';g2.globalAlpha=.24;g2.drawImage(Bc,0,0,W,H);g2.globalAlpha=1;g2.globalCompositeOperation='multiply';const v=g2.createRadialGradient(W/2,H*.43,H*.25,W/2,H*.46,H*.68);v.addColorStop(0,'#fff');v.addColorStop(1,'#8f8a92');g2.fillStyle=v;g2.fillRect(0,0,W,H);g2.globalCompositeOperation='source-over';}
function followCard(u){const a=ss(.1,.35,u);if(a<=0)return;g2.save();g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const tx=(txt,y,sz,f,d)=>{const q=ss(d,d+.22,u),o=1+.12*Math.sin(q*PI);g2.save();g2.globalAlpha=q;g2.translate(W/2,y);g2.scale((.7+.3*q)*o,(.7+.3*q)*o);g2.font=`800 ${sz}px "Inter Display"`;g2.shadowColor='rgba(0,0,0,.5)';g2.shadowBlur=24;g2.shadowOffsetY=8;g2.lineWidth=26;g2.strokeStyle='#16110c';g2.strokeText(txt,0,0);g2.shadowColor='transparent';g2.fillStyle=f;g2.fillText(txt,0,0);g2.restore();};
  tx('Follow us',1180,150,'#ffffff',.12);tx('for more',1335,150,'#ffd23e',.3);tx('@whatiffun',1480,64,'#ffffff',.55);g2.restore();}
const toothAt=(k,j)=>{const y=Y0+2+j*P+(k>0?TH:0);const [x,yy]=rowPt(k,y,0);return V(x,yy,1.1);};
window.draw=t=>{section(t);post();state(t);camera(t);cam.updateMatrixWorld();
  ringAt(V(0,ys-2,3),lerp(150,200,ss(.1,1.0,t)),ss(.05,.3,t)*(1-ss(K.cover-.3,K.cover,t)));                       // the slider
  const jb=D.jb;{const tb=toothAt(-1,jb);const [x,y]=rowPt(-1,Y0+2+jb*P,0);                                         // bump and hollow on one tooth
    const bu=V(x,y+1.05,1.1),ho=V(x,y-.55,1.1);const a1=ss(K.bump,K.bump+.3,t)*(1-ss(K.offset-.2,K.offset+.1,t)),a2=ss(K.hollow,K.hollow+.3,t)*(1-ss(K.offset-.2,K.offset+.1,t));
    ringAt(bu,70,a1);ringAt(ho,70,a2);if(a1>0){const [sx,sy]=scr(bu);label('BUMP',sx,sy-140,a1);}if(a2>0){const [sx,sy]=scr(ho);label('HOLLOW',sx,sy+140,a2);}}
  yLine(ss(K.ychan,K.ychan+.3,t)*(1-ss(K.click-.2,K.click+.2,t)),ss(K.ychan,K.ychan+.9,t));
  ringAt(V(0,ys+4.6,1.6),95,ss(K.wedge,K.wedge+.3,t)*(1-ss(K.wedge+1.9,K.wedge+2.3,t)));
  ringAt(V(PX,ys+PY,0),105,ss(K.prong+.5,K.prong+.8,t)*(1-ss(K.drops+1.6,K.drops+2.0,t)));
  if(t>=K.follow){followCard(t-K.follow);return;}
  g2.save();g2.font='italic 40px "Instrument Serif"';g2.fillStyle='rgba(255,255,255,.62)';g2.textAlign='center';g2.fillText('@whatiffun',W/2,1590);g2.restore();
  caption(t);};
window.thumb=()=>{state(0);const p=D.tcam;SHY=p[7];const az=p[3]*PI/180,el=p[4]*PI/180,d=p[5];look(p[0]+d*Math.sin(az)*Math.cos(el),p[1]+d*Math.sin(el),p[2]+d*Math.cos(az)*Math.cos(el),p[0],p[1],p[2],28,p[6]);mood('plum','plum',0);light(V(p[0],p[1],p[2]),30);vol.render(cam,V(p[0],p[1],p[2]),d*.34,3,1);r.render(s,cam);x1.drawImage(r.domElement,0,0);post();cam.updateMatrixWorld();ringAt(V(0,ys-2,3),230,1);
  const q=g2.createLinearGradient(0,150,0,900);q.addColorStop(0,'rgba(20,6,26,.6)');q.addColorStop(1,'rgba(20,6,26,0)');g2.fillStyle=q;g2.fillRect(0,0,W,900);g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';
  for(const [x,y,z,f] of D.cover){g2.font=`800 ${z}px "Inter Display"`;g2.shadowColor='rgba(0,0,0,.5)';g2.shadowBlur=26;g2.shadowOffsetY=8;g2.lineWidth=30;g2.strokeStyle='#16110c';g2.strokeText(x,W/2,y);g2.shadowColor='transparent';g2.fillStyle=f;g2.fillText(x,W/2,y);}return C.toDataURL('image/jpeg',.95);};
window.grab=(t,q)=>{window.draw(t);return C.toDataURL('image/jpeg',q||.95);};
document.fonts.ready.then(()=>window.ready=true);
