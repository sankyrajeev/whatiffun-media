// Effects kit: image based lighting studio, displaced paper with slope mask, volumetric light, GPU particles, procedural shatter
import * as THREE from 'three';
const PI=Math.PI, lerp=(a,b,k)=>a+(b-a)*k;
export const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(77);
const buf=async u=>await (await fetch(u)).arrayBuffer();
export const tex=async(u,rx=1,ry=1,srgb=false)=>{const t=await new THREE.TextureLoader().loadAsync(u);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t;};
// ---- IMAGE BASED LIGHTING: a photo studio built from glowing softboxes, baked to a PMREM environment
export function studio(r){const s=new THREE.Scene();s.add(new THREE.Mesh(new THREE.SphereGeometry(50,32,16),new THREE.MeshBasicMaterial({color:0x2c2a30,side:THREE.BackSide})));
  const box=(x,y,z,w,h,c,i)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:THREE.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m);};
  box(-16,15,12,13,20,0xfff1dd,9);box(20,6,8,4,26,0xcfe4ff,10);box(0,26,-4,26,8,0xffffff,7);box(4,-3,26,24,5,0xffd9b0,1.6);box(-22,-2,-10,5,24,0xffc890,5);box(14,2,-22,16,16,0x9fc8ff,2.2);
  const t=new THREE.PMREMGenerator(r).fromScene(s,.012).texture;return t;}
// ---- WOVEN TAPE: real displacement (dense mesh, height map) + slope masking (thread sides darker and warmer than thread tops)
export function tapeMaterial(nT,hT,col){const U={nT:{value:nT},rep:{value:new THREE.Vector2(1/7,1/7)}};
  const m=new THREE.MeshStandardMaterial({color:col,roughness:.93,displacementMap:hT,displacementScale:.16,displacementBias:-.08,side:THREE.DoubleSide});
  m.onBeforeCompile=q=>{Object.assign(q.uniforms,U);q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vW;').replace('#include <uv_vertex>','#include <uv_vertex>\nvW=uv;');
    q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D nT;varying vec2 vW;float steepM;vec3 fN;')
     .replace('#include <color_fragment>',`#include <color_fragment>\nfN=normalize(texture2D(nT,vW).xyz*2.-1.);steepM=smoothstep(.05,.45,1.-fN.z);
        diffuseColor.rgb*=mix(1.08,.42,steepM);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.15,.85,.6),steepM*.5);`)   // SLOPE MASK
     .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize(normal+ (gl_FrontFacing?1.:-1.)*vec3(fN.xy*.9,0.));');};
  return m;}
// a back face seen through a clipping cut is painted flat, so a sliced solid reads as solid, not hollow
export function cutify(m,col){m.side=THREE.DoubleSide;const prev=m.onBeforeCompile;m.onBeforeCompile=(q,r)=>{prev&&prev.call(m,q,r);q.fragmentShader=q.fragmentShader.replace('#include <dithering_fragment>',`#include <dithering_fragment>\nif(!gl_FrontFacing){gl_FragColor=vec4(${col.map(v=>v.toFixed(3)).join(',')},1.);}`);};m.customProgramCacheKey=()=>'cut'+col.join();return m;}
// ---- PROCEDURAL DESTRUCTION (flat): a convex plate broken into Voronoi shards that fly off, plus loose rigid parts
export function makePlateShatter(poly,z0,th,mat,loose,hit,n=70){const G=new THREE.Group(),sh=[];const P=[];const bx=[Math.min(...poly.map(p=>p[0])),Math.max(...poly.map(p=>p[0]))],by=[Math.min(...poly.map(p=>p[1])),Math.max(...poly.map(p=>p[1]))];
  while(P.length<n){const p=[lerp(bx[0],bx[1],rnd()),lerp(by[0],by[1],rnd())];const near=Math.hypot(p[0]-hit[0],p[1]-hit[1]);if(rnd()<Math.exp(-near/9)+.35)P.push(p);}
  const clip=(c,nx,ny,k)=>{const o=[];for(let i=0;i<c.length;i++){const a=c[i],b=c[(i+1)%c.length],da=a[0]*nx+a[1]*ny-k,db=b[0]*nx+b[1]*ny-k;if(da<=0)o.push(a);if((da<0&&db>0)||(da>0&&db<0)){const t=da/(da-db);o.push([lerp(a[0],b[0],t),lerp(a[1],b[1],t)]);}}return o;};
  let cw=0;for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];cw+=(b[0]-a[0])*(b[1]+a[1]);} const pl=cw>0?poly.slice().reverse():poly;
  for(const p of P){let c=pl.slice();for(const q of P){if(q===p)continue;const dx=q[0]-p[0],dy=q[1]-p[1];c=clip(c,dx,dy,(q[0]*q[0]+q[1]*q[1]-p[0]*p[0]-p[1]*p[1])/2);if(c.length<3)break;}if(c.length<3)continue;
    const cx=c.reduce((s,a)=>s+a[0],0)/c.length,cy=c.reduce((s,a)=>s+a[1],0)/c.length;const shp=new THREE.Shape(c.map(a=>new THREE.Vector2(cx+(a[0]-cx)*.97,cy+(a[1]-cy)*.97)));
    const g=new THREE.ExtrudeGeometry(shp,{depth:th,bevelEnabled:true,bevelThickness:.08,bevelSize:.08,bevelSegments:1});g.translate(-cx,-cy,-th/2);const o=new THREE.Mesh(g,mat);o.castShadow=o.receiveShadow=true;G.add(o);
    const cen=new THREE.Vector3(cx,cy,z0+th/2),d=Math.hypot(cx-hit[0],cy-hit[1]);sh.push({o,cen,dir:new THREE.Vector3((cx-hit[0])*.9+(rnd()-.5)*3,(cy-hit[1])*.9+(rnd()-.5)*3,1.5+rnd()*2.5),ax:new THREE.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),om:(rnd()-.5)*9,del:d/60});}
  for(const o of loose){G.add(o);sh.push({o,cen:o.position.clone(),q0:o.quaternion.clone(),dir:new THREE.Vector3((rnd()<.5?-1:1)*(6+rnd()*4),-3-rnd()*3,.6+rnd()),ax:new THREE.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),om:(rnd()-.5)*4,del:.06});}
  const qa=new THREE.Quaternion();
  G.userData.set=tau=>{for(const s of sh){const t=Math.max(0,tau-s.del),q=(1-Math.exp(-t*1.6))/1.6*9;s.o.position.copy(s.cen).addScaledVector(s.dir,q);s.o.position.y-=6*t*t;qa.setFromAxisAngle(s.ax,s.om*q*.35);if(s.q0)s.o.quaternion.copy(s.q0).premultiply(qa);else s.o.quaternion.copy(qa);}};return G;}
// ---- VOLUMETRIC LIGHT: ray-marched beams with drifting haze, marched at quarter size then added behind and lightly over the scene
const NOISE=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
export function makeVolume(r,W,H){const rt=new THREE.WebGLRenderTarget(W/4,H/4,{type:THREE.HalfFloatType}),U={iP:{value:new THREE.Matrix4()},mW:{value:new THREE.Matrix4()},cP:{value:new THREE.Vector3()},C:{value:new THREE.Vector3()},R:{value:10},time:{value:0},col:{value:new THREE.Color(1,.85,.6)}};
  const vs='varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,.99999,1.);}',quad=new THREE.PlaneGeometry(2,2);
  const sc=new THREE.Scene(),q=new THREE.Mesh(quad,new THREE.ShaderMaterial({uniforms:U,vertexShader:vs,depthTest:false,fragmentShader:`varying vec2 vU;uniform mat4 iP,mW;uniform vec3 cP,C,col;uniform float R,time;${NOISE}
   void main(){vec4 v=iP*vec4(vU*2.-1.,1.,1.);vec3 d=normalize((mW*vec4(v.xyz/v.w,0.)).xyz);vec3 L=C+R*vec3(-1.5,2.3,-.6),A=normalize(C+R*vec3(.25,-.5,-.2)-L);vec3 e1=normalize(cross(A,vec3(0,0,1))),e2=cross(A,e1);
    float t0=max(0.,dot(C-cP,d)-R*2.2),st=R*4.4/34.,a=0.;t0+=st*h3(vec3(vU*900.,1.));
    for(int i=0;i<34;i++){vec3 p=cP+d*(t0+st*float(i))-L;float z=dot(p,A);vec2 k=vec2(dot(p,e1),dot(p,e2))/max(z,.001);float cone=smoothstep(.62,.12,length(k));
      float g=1.7*smoothstep(.46,.66,n3(vec3(k*7.5,time*.12)))+.05;float hz=.45+.9*n3(p/R*2.6+vec3(time*.16,-time*.07,0.));a+=cone*g*hz*smoothstep(0.,R*.5,z)*exp(-z/(R*3.2));}
    gl_FragColor=vec4(col*a/34.*2.6,1.);}`}));q.frustumCulled=false;sc.add(q);
  const add=(op,test)=>{const m=new THREE.Mesh(quad,new THREE.ShaderMaterial({uniforms:{t:{value:rt.texture},o:{value:op}},vertexShader:vs,fragmentShader:'varying vec2 vU;uniform sampler2D t;uniform float o;void main(){gl_FragColor=vec4(texture2D(t,vU).rgb*o,1.);\n#include <colorspace_fragment>\n}',transparent:!test,blending:THREE.AdditiveBlending,depthTest:test,depthWrite:false}));m.frustumCulled=false;m.renderOrder=test?-5:99;return m;};
  const back=add(.19,true),front=add(.07,false);
  return {objs:[back,front],U,render(cam,C,R,t,k=1){cam.updateMatrixWorld();U.iP.value.copy(cam.projectionMatrixInverse);U.mW.value.copy(cam.matrixWorld);U.cP.value.copy(cam.position);U.C.value.copy(C);U.R.value=R;U.time.value=t;back.material.uniforms.o.value=.19*k;front.material.uniforms.o.value=.07*k;r.setRenderTarget(rt);r.render(sc,cam);r.setRenderTarget(null);}};}
// ---- GPU PARTICLES: positions computed in the vertex shader
const PF='varying float vA;uniform vec3 col;void main(){float d=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,0.,d);gl_FragColor=vec4(col*(a*a*vA),1.);\n#include <colorspace_fragment>\n}';
const pmat=(U,vs)=>new THREE.ShaderMaterial({uniforms:U,vertexShader:vs,fragmentShader:PF,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false});
function pgeo(n){const g=new THREE.BufferGeometry(),a=new Float32Array(n*3),b=new Float32Array(n);for(let i=0;i<n;i++){a[i*3]=rnd();a[i*3+1]=rnd();a[i*3+2]=rnd();b[i]=rnd();}g.setAttribute('position',new THREE.BufferAttribute(a,3));g.setAttribute('sd',new THREE.BufferAttribute(b,1));return g;}
export function makeDust(n=620){const U={C:{value:new THREE.Vector3()},R:{value:10},time:{value:0},col:{value:new THREE.Color(1,.92,.78)},px:{value:1}};
  const p=new THREE.Points(pgeo(n),pmat(U,`attribute float sd;uniform vec3 C;uniform float R,time,px;varying float vA;void main(){vec3 q=fract(position+vec3(.011,.017,-.006)*time*(1.+sd)+.02*sin(time*.7+sd*40.));vec3 w=C+(q-.5)*R*vec3(2.4,3.4,2.4);vec4 mv=viewMatrix*vec4(w,1.);gl_Position=projectionMatrix*mv;float z=-mv.z;gl_PointSize=clamp(px*R*(.004+.016*sd*sd*sd*sd)/z,1.5,46.);vec3 e=smoothstep(0.,.1,q)*smoothstep(1.,.9,q);vA=e.x*e.y*e.z*(.25+.75*sd)*(.55+.45*sin(time*2.+sd*60.))*.5;}`));p.frustumCulled=false;p.renderOrder=20;return p;}
export function makeStream(n=9000){const K=8,U={P:{value:Array.from({length:K},()=>new THREE.Vector4())},S:{value:new Array(K).fill(0)},time:{value:0},rate:{value:.1},size:{value:.2},px:{value:1},col:{value:new THREE.Color(.75,.95,1)}};
  const p=new THREE.Points(pgeo(n),pmat(U,`attribute float sd;uniform vec4 P[${K}];uniform float S[${K}],time,rate,size,px;varying float vA;void main(){float u=fract(sd+time*rate*(.9+.2*position.z));vec4 a=P[0],b=P[1];float k=0.;
   for(int i=1;i<${K};i++){if(u>=S[i-1]&&u<=S[i]){a=P[i-1];b=P[i];k=(u-S[i-1])/max(S[i]-S[i-1],.0001);}}
   vec4 c=mix(a,b,k);float an=position.x*6.2832+time*(1.5+position.z*2.),r=sqrt(position.y)*c.w;vec3 d=normalize(b.xyz-a.xyz+.0001),e1=normalize(cross(d,vec3(.13,.2,.97))),e2=cross(d,e1);vec3 w=c.xyz+(e1*cos(an)+e2*sin(an))*r;
   vec4 mv=viewMatrix*vec4(w,1.);gl_Position=projectionMatrix*mv;gl_PointSize=clamp(px*size*(.5+position.z)/-mv.z,1.5,40.);vA=smoothstep(0.,.05,u)*smoothstep(1.,.96,u)*(.35+.65*position.z)*.6;}`));
  p.frustumCulled=false;p.renderOrder=30;p.userData={U,path(a){let L=[0];for(let i=1;i<K;i++)L.push(L[i-1]+Math.hypot(a[i][0]-a[i-1][0],a[i][1]-a[i-1][1],a[i][2]-a[i-1][2]));a.forEach((v,i)=>{U.P.value[i].set(...v);U.S.value[i]=L[i]/L[K-1];});}};return p;}
