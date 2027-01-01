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
// ---- PAPER: real displacement + slope masking + ink that soaks the fibres behind the ball
export async function makePaper(){
  const H=new THREE.DataTexture(new Float32Array(await buf('/paper_h.bin')),1024,1024,THREE.RedFormat,THREE.FloatType), Nn=new THREE.DataTexture(new Uint8Array(await buf('/paper_n.bin')),1024,1024,THREE.RGBAFormat);
  for(const t of [H,Nn]){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;} Nn.generateMipmaps=true;Nn.minFilter=THREE.LinearMipmapLinearFilter;Nn.anisotropy=8;H.needsUpdate=Nn.needsUpdate=true;
  const U={hT:{value:H},nT:{value:Nn},scroll:{value:0},inkX:{value:0},inkOn:{value:1},trail:{value:99},pr:{value:1},amp:{value:.11}};
  const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.92,transparent:true});
  m.onBeforeCompile=q=>{Object.assign(q.uniforms,U);
    q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nuniform sampler2D hT;uniform float scroll,amp;varying vec2 vPu;varying vec3 vL;')
      .replace('#include <begin_vertex>','vPu=(position.xy+vec2(scroll,0.))/6.;vec3 transformed=position;float dq=length(position.xy);float press=1.-.75*exp(-dq*dq*14.);transformed.z+=(texture2D(hT,vPu).r-.86)*amp*press;vL=transformed;');
    q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D nT;uniform mat3 normalMatrix;uniform float inkX,inkOn,trail,pr;varying vec2 vPu;varying vec3 vL;float inkM;')
      .replace('#include <color_fragment>',`float rim=length(vL.xy/vec2(12.8,8.8));diffuseColor.a=smoothstep(pr,pr*.7,rim);if(diffuseColor.a<.01)discard;vec4 tx=texture2D(nT,vPu);vec3 ln=normalize(tx.xyz*2.-1.);
        float slope=1.-ln.z; float steep=smoothstep(.06,.42,slope);                       // SLOPE MASK: flat tops stay clean, steep fibre sides go warm and dark
        diffuseColor.rgb=mix(vec3(.70,.67,.61),vec3(.40,.30,.20),steep*.85)*mix(.72,1.05,smoothstep(.1,.75,tx.a));
        float edge=.30+(tx.a-.5)*.16; inkM=inkOn*smoothstep(inkX+.02,inkX-.04,vL.x)*smoothstep(edge+.05,edge-.03,abs(vL.y))*smoothstep(inkX-trail-.08,inkX-trail+.08,vL.x);
        inkM*=mix(1.,.55,steep*smoothstep(.55,.2,tx.a)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.012,.035,.40),inkM);`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness,.30,inkM);')
      .replace('#include <normal_fragment_maps>','normal=normalize(normalMatrix*ln);');};
  const p=new THREE.Mesh(new THREE.PlaneGeometry(26,18,860,600),m);p.rotation.x=-PI/2;p.position.y=-.5;p.receiveShadow=true;p.castShadow=true;p.userData.U=U;return p;}
// ---- GPU INSTANCING: loose fibres standing off the paper, one draw call
export function makeFibres(n=3600){const c=new THREE.CatmullRomCurve3([[-.5,0,0],[-.2,.10,.06],[.15,.13,-.05],[.5,.01,.03]].map(a=>new THREE.Vector3(...a)));const g=new THREE.TubeGeometry(c,22,.0135,6);
  const m=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({color:0xffffff,roughness:.85}),n);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;const D=[];for(let i=0;i<n;i++)D.push([rnd()*26-13,rnd()*18-9,rnd()*6.28,  .3+rnd()*.6,.35+rnd()*.8,rnd()]);
  const o=new THREE.Object3D(),col=new THREE.Color(),W=new THREE.Color(0xb9ae9a),I=new THREE.Color(0x0c2390);
  m.userData.set=(scroll,inkX,on,trail=99,pr=1)=>{for(let i=0;i<n;i++){const d=D[i];let x=((d[0]+13-scroll)%26+26)%26-13;const r=Math.hypot(x,d[1]),band=Math.abs(d[1])<.44&&x<.25&&x>-trail-.3,sq=r<.62||band?.1:1;o.position.set(x,-.535,d[1]);o.rotation.set((d[5]-.5)*.7,d[2],0);const rm=Math.hypot(x/12.8,d[1]/8.8),fa=Math.max(.001,Math.min(1,(pr-rm)/(.25*pr+.001)));o.scale.set(d[3]*fa,d[4]*sq*fa,d[3]*fa);o.updateMatrix();m.setMatrixAt(i,o.matrix);m.setColorAt(i,col.copy(on&&x<inkX&&x>inkX-trail&&Math.abs(d[1])<.44?I:W).multiplyScalar(.82+.3*d[5]));}m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true;};
  return m;}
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
// ---- PROCEDURAL DESTRUCTION: the barrel is broken into Voronoi shards wrapped round the tube, thrown from the hole
export function makeShatter(Ri,Ro,y0,y1,hy,mFace,mEdge,n=250){const P=[],w=2*PI*Ro;for(let i=0;i<n;i++){const near=rnd()<.38;let y=near?hy+(rnd()+rnd()-1)*22:lerp(y0,y1,rnd());y=Math.min(y1-.5,Math.max(y0+.5,y));P.push([rnd()*w-w/2,y]);}
  const all=[];P.forEach(p=>{for(const k of [-1,0,1])all.push([p[0]+k*w,p[1]]);});
  const clip=(poly,nx,ny,c)=>{const o=[];for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],da=a[0]*nx+a[1]*ny-c,db=b[0]*nx+b[1]*ny-c;if(da<=0)o.push(a);if((da<0&&db>0)||(da>0&&db<0)){const k=da/(da-db);o.push([lerp(a[0],b[0],k),lerp(a[1],b[1],k)]);}}return o;};
  const G=new THREE.Group(),sh=[];
  for(const p of P){let c=[[p[0]-w/2,y0],[p[0]+w/2,y0],[p[0]+w/2,y1],[p[0]-w/2,y1]];for(const q of all){const dx=q[0]-p[0],dy=q[1]-p[1];if(!dx&&!dy)continue;if(dx*dx+dy*dy>3600)continue;c=clip(c,dx,dy,(q[0]*q[0]+q[1]*q[1]-p[0]*p[0]-p[1]*p[1])/2);if(c.length<3)break;}if(c.length<3)continue;
    c=c.map(a=>[p[0]+(a[0]-p[0])*.985,p[1]+(a[1]-p[1])*.985]);const cen=new THREE.Vector3(Math.sin(p[0]/Ro)*Ro,p[1],Math.cos(p[0]/Ro)*Ro),f=[],e=[],mp=(a,R)=>[Math.sin(a[0]/Ro)*R-cen.x,a[1]-cen.y,Math.cos(a[0]/Ro)*R-cen.z];
    const x0=Math.min(...c.map(a=>a[0])),x1=Math.max(...c.map(a=>a[0])),st=Math.max(1,Math.ceil((x1-x0)/.9));
    for(let i=0;i<st;i++){let s=clip(c,-1,0,-lerp(x0,x1,i/st));s=clip(s,1,0,lerp(x0,x1,(i+1)/st));for(let k=1;k<s.length-1;k++){f.push(...mp(s[0],Ro),...mp(s[k],Ro),...mp(s[k+1],Ro));f.push(...mp(s[0],Ri),...mp(s[k+1],Ri),...mp(s[k],Ri));}}
    for(let i=0;i<c.length;i++){const a=c[i],b=c[(i+1)%c.length],m=Math.max(1,Math.ceil(Math.abs(b[0]-a[0])/.9));for(let k=0;k<m;k++){const u=[lerp(a[0],b[0],k/m),lerp(a[1],b[1],k/m)],v=[lerp(a[0],b[0],(k+1)/m),lerp(a[1],b[1],(k+1)/m)];e.push(...mp(u,Ro),...mp(u,Ri),...mp(v,Ro),...mp(v,Ro),...mp(u,Ri),...mp(v,Ri));}}
    const mk=(a,m)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(a,3));g.computeVertexNormals();const o=new THREE.Mesh(g,m);return o;};
    const o=new THREE.Group();o.add(mk(f,mFace),mk(e,mEdge));o.position.copy(cen);G.add(o);const dir=new THREE.Vector3(cen.x+(rnd()-.5)*3,(cen.y-hy)*.10+(rnd()-.4)*3.2,cen.z+(rnd()-.5)*3).normalize(),d=Math.abs(cen.y-hy);
    sh.push({o,cen,dir,sp:(26+rnd()*46)*Math.exp(-d/90),ax:new THREE.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),om:(rnd()-.5)*16,del:d/330});}
  G.userData.set=tau=>{for(const s of sh){const t=Math.max(0,tau-s.del),q=(1-Math.exp(-t*2.1))/2.1;s.o.position.copy(s.cen).addScaledVector(s.dir,s.sp*q);s.o.position.y-=9*t*t;s.o.quaternion.setFromAxisAngle(s.ax,s.om*q);}};return G;}
