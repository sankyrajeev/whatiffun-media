import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const M = window.META, W = 1080, H = 1920, C = M.C, LIM = C.LIM;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.appendChild(r.domElement);
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const s = new THREE.Scene(); s.background = new THREE.Color(0x060403);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .02).texture; s.environmentIntensity = .55;
const D = 960 / Math.tan(10 * Math.PI / 180), cam = new THREE.PerspectiveCamera(20, W / H, 100, 14000); cam.position.set(0, 0, D);
const X = x => x - 540, Y = y => 960 - y;
let sd = 7; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const { CX, CY, RC, HL, HWD } = C, cx = X(CX), cy = Y(CY);
const zs = (x, y) => Math.sqrt(Math.max(0, RC * RC - (x - CX) ** 2 - (y - CY) ** 2));   // the front of the glass sphere above a frame point
// lights: warm key with soft shadows, cool rim, a spot that follows the action
const key = new THREE.DirectionalLight(0xffe2bd, 2.1); key.position.set(-700, 1300, 1600); key.castShadow = true;
Object.assign(key.shadow.camera, { left: -700, right: 700, top: 800, bottom: -800, near: 100, far: 4500 }); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.normalBias = 1;
key.target.position.set(cx, cy, 0); s.add(key, key.target);
const rim = new THREE.DirectionalLight(0x8eaaff, 1.0); rim.position.set(1100, -300, 600); s.add(rim);
const spot = new THREE.SpotLight(0xffd7a0, 1.4e6, 4200, .32, .7, 2); spot.position.set(0, 900, 1800); s.add(spot, spot.target);
// room wall: dim warm falloff
const cv = document.createElement('canvas'); cv.width = 270; cv.height = 480; { const g = cv.getContext('2d'), q = g.createRadialGradient(135, 250, 20, 135, 250, 260); q.addColorStop(0, '#2c1e17'); q.addColorStop(.55, '#130c0a'); q.addColorStop(1, '#040302'); g.fillStyle = q; g.fillRect(0, 0, 270, 480); }
const bt = new THREE.CanvasTexture(cv); bt.colorSpace = THREE.SRGBColorSpace;
const room = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.6, H * 1.6), new THREE.MeshLambertMaterial({ map: bt })); room.position.z = -700; room.receiveShadow = true; s.add(room);
const brass = new THREE.MeshStandardMaterial({ color: 0xd99a3c, metalness: 1, roughness: .22 });
const walnut = new THREE.MeshPhysicalMaterial({ color: 0x3a2214, roughness: .42, clearcoat: .9, clearcoatRoughness: .15 });
// the water: the back of the globe seen through it, deep teal with a lighter heart
{ const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), q = g.createRadialGradient(N * .45, N * .4, 10, N / 2, N / 2, N / 2);
  q.addColorStop(0, '#2f7f95'); q.addColorStop(.55, '#154a63'); q.addColorStop(.9, '#0a2234'); q.addColorStop(1, '#06121c'); g.fillStyle = q; g.fillRect(0, 0, N, N);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const back = new THREE.Mesh(new THREE.SphereGeometry(RC, 96, 48, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshStandardMaterial({ map: t, roughness: .6, side: THREE.BackSide, emissive: 0x0b3242, emissiveIntensity: .5 }));
  back.rotation.x = Math.PI / 2; back.position.set(cx, cy, 0); back.receiveShadow = true; window.backG = back; s.add(back);
  // a snowy mound round the windmill's foot
  const mound = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.MeshStandardMaterial({ color: 0xf2f4f8, roughness: .85 })); mound.scale.set(300, 70, 120); mound.position.set(cx, Y(CY + RC) + 18, -160); s.add(mound); }
// the base: a fat walnut drum with a brass band, the globe sitting in a brass collar
const base = new THREE.Group(); s.add(base);
{ const yb = Y(CY + RC - 22);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(300, 350, 170, 96), walnut); drum.position.set(cx, yb - 85 - 14, 0); drum.castShadow = drum.receiveShadow = true;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(318, 326, 26, 96), brass); band.position.set(cx, yb - 70, 0);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(232, 22, 24, 96), brass); collar.rotation.x = Math.PI / 2; collar.position.set(cx, yb - 6, 0);
  const foot = new THREE.Mesh(new THREE.CylinderGeometry(360, 366, 18, 96), brass); foot.position.set(cx, yb - 190, 0);
  base.add(drum, band, collar, foot); }
// the glass: almost invisible, a fresnel rim and a catch-light arc say it is there; it bulges, cracks, then bursts into shards
const globe = new THREE.Group(); globe.position.set(cx, cy, 0); s.add(globe);
const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .07, roughness: .02, metalness: 0, clearcoat: 1, envMapIntensity: 2.6, depthWrite: false });
const glass = new THREE.Mesh(new THREE.SphereGeometry(RC + 4, 96, 48, 0, Math.PI * 2, 0, Math.PI / 2), glassM); glass.rotation.x = Math.PI / 2; globe.add(glass);
{ const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.translate(256, 256);
  const q = g.createRadialGradient(0, 0, 150, 0, 0, 232); q.addColorStop(0, 'rgba(160,220,255,0)'); q.addColorStop(.8, 'rgba(160,220,255,.10)'); q.addColorStop(.97, 'rgba(220,240,255,.55)'); q.addColorStop(1, 'rgba(220,240,255,0)');
  g.fillStyle = q; g.fillRect(-256, -256, 512, 512);
  const l = g.createLinearGradient(-200, -200, 120, 120); l.addColorStop(0, 'rgba(255,255,255,.95)'); l.addColorStop(.5, 'rgba(255,255,255,.12)'); l.addColorStop(1, 'rgba(255,255,255,0)');
  g.strokeStyle = l; g.lineCap = 'round'; g.lineWidth = 30; g.beginPath(); g.arc(0, 0, 200, Math.PI * .98, Math.PI * 1.42); g.stroke(); g.lineWidth = 10; g.beginPath(); g.arc(0, 0, 176, Math.PI * 1.03, Math.PI * 1.3); g.stroke();
  window.shine = new THREE.Mesh(new THREE.PlaneGeometry(2 * (RC + 4) * 256 / 232, 2 * (RC + 4) * 256 / 232), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: .5, blending: THREE.AdditiveBlending, depthWrite: false }));
  shine.position.z = RC + 6; globe.add(shine); }
// snow: flecks swirling in the water, stirred harder as the globe fills
const NF = 240, flk = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .8, depthWrite: false }), NF); flk.frustumCulled = false; s.add(flk);
const FP = Array.from({ length: NF }, () => ({ a: rnd() * 6.28, rr: Math.sqrt(rnd()) * (RC - 30), z: (rnd() - .5) * 500, w: (.3 + rnd() * .7) * (rnd() < .5 ? -1 : 1), bob: rnd() * 6.28, sz: 2.5 + rnd() * 4.5 }));
const stir = []; { let a = 0; for (const F of M.frames) { if (F.phase == 0) a += (1 + F.count / 60) / 30; if (F.phase == 1) a += .3 / 30; stir.push(a); } const end = stir[stir.length - 1], b0 = M.frames.findIndex(F => F.phase == 3), s0 = stir[b0 - 1];
  for (let f = b0; f < M.frames.length; f++) { const u = (f - b0 + 1) / (M.frames.length - b0), w = u * u * (3 - 2 * u); stir[f] = s0 + (Math.ceil(s0 / 6.2831853) * 6.2831853 - s0) * w; } }
// cracks on the glass: segments that appear as the count passes their threshold (first at 25 %, spreading at 50 % and 75 %, everywhere in the hold)
const segs = [];
function grow(x, y, a, len, t0, t1, depth) {
  const n = Math.max(2, Math.round(len / 24)); let px = x, py = y;
  for (let k = 0; k < n; k++) { a += (rnd() - .5) * .5; const L = 18 + 12 * rnd(), nx = px + Math.cos(a) * L, ny = py + Math.sin(a) * L;
    if (Math.hypot(nx - CX, ny - CY) > RC - 6) break; segs.push([px, py, nx, ny, t0 + (t1 - t0) * k / n, depth]); px = nx; py = ny;
    if (depth < 2 && rnd() < .22) grow(px, py, a + (rnd() < .5 ? -1 : 1) * (.5 + .5 * rnd()), len * .45, t0 + (t1 - t0) * k / n, t1 + .03, depth + 1); }
  return [px, py, a];
}
function web(ix, iy, R0, t0, t1, rays) {
  const ends = [];
  for (let i = 0; i < rays; i++) { const a = Math.atan2(CY - iy, CX - ix) + (i / rays - .5) * 2.6 + (rnd() - .5) * .3; ends.push(grow(ix, iy, a, R0 * (.6 + .6 * rnd()), t0, t1, 0)); }
  for (const f of [.35, .7]) for (let i = 0; i + 1 < rays; i++) { const a = ends[i], b = ends[i + 1], ax = ix + (a[0] - ix) * f, ay = iy + (a[1] - iy) * f, bx = ix + (b[0] - ix) * f, by = iy + (b[1] - iy) * f;
    const mx = (ax + bx) / 2 + (rnd() - .5) * 14, my = (ay + by) / 2 + (rnd() - .5) * 14, tt = t0 + (t1 - t0) * (.5 + f * .5); segs.push([ax, ay, mx, my, tt, 1], [mx, my, bx, by, tt, 1]); }
  return ends;
}
const imp = (a, k = .9) => [CX + Math.cos(a) * RC * k, CY + Math.sin(a) * RC * k];
{ const A = imp(-.7), B = imp(-2.5), Cc = imp(.55, .85);
  const ea = web(...A, 210, .25, .33, 6); for (const e of ea) { const g = grow(e[0], e[1], e[2], 150, .5, .58, 1); grow(g[0], g[1], g[2], 150, .75, .83, 1); }
  const eb = web(...B, 230, .5, .58, 6); for (const e of eb) grow(e[0], e[1], e[2], 170, .75, .83, 1);
  web(...Cc, 240, .75, .83, 5);
  for (let i = 0; i < 2; i++) { const a = rnd() * 6.28, p = imp(a, .5 + .4 * rnd()); grow(p[0], p[1], rnd() * 6.28, 180, 1.0, 1.22, 0); } }
const NSG = segs.length;
const cmat = new THREE.MeshBasicMaterial({ color: 0xc4d8ee, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
const crk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), cmat, NSG), crkG = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), cmat.clone(), NSG);
crk.frustumCulled = crkG.frustumCulled = false; s.add(crkG, crk);
const o = new THREE.Object3D(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
function setCracks(c, bul, vis) { for (let i = 0; i < NSG; i++) { const [x0, y0, x1, y1, t, d] = segs[i]; if (!vis || c < t) { crk.setMatrixAt(i, zero); crkG.setMatrixAt(i, zero); continue; }
    const L = Math.hypot(x1 - x0, y1 - y0) + 1.5, w = d == 0 ? 2.6 : 1.5, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    o.position.set(cx + (X(mx) - cx) * bul, cy + (Y(my) - cy) * bul, (zs(mx, my) + 6) * bul); o.rotation.set(0, 0, -Math.atan2(y1 - y0, x1 - x0));
    o.scale.set(L, w, 1); o.updateMatrix(); crk.setMatrixAt(i, o.matrix); o.scale.set(L, w * 2.5, 1); o.updateMatrix(); crkG.setMatrixAt(i, o.matrix); }
  crk.instanceMatrix.needsUpdate = crkG.instanceMatrix.needsUpdate = true; }
// shards: the front of the sphere cut into curved wedges; each a thin slab with a bright glint as it turns
const shards = [], shardM = new THREE.MeshPhysicalMaterial({ color: 0xd8ecff, transparent: true, opacity: .22, roughness: .03, metalness: .1, clearcoat: 1, envMapIntensity: 2.6, side: THREE.DoubleSide, depthWrite: false });
{ const NA = 20, rings = [0, .25, .45, .62, .77, .9, 1.0];
  const P = rings.map((f, j) => Array.from({ length: NA }, (_, i) => { const a = (i + (j % 2) * .5) / NA * 2 * Math.PI + (j && j < rings.length - 1 ? (rnd() - .5) * .18 : 0), rr = f * (RC + 4) * (j && j < rings.length - 1 ? .94 + .1 * rnd() : 1); return [Math.cos(a) * rr, Math.sin(a) * rr]; }));
  const tri = (a, b, c) => { const m = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3], zm = zs(CX + m[0], CY - m[1]);
    const g = new THREE.BufferGeometry(), pts = [a, b, c].map(p => [p[0] - m[0], p[1] - m[1], zs(CX + p[0], CY - p[1]) - zm]);
    g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flat(), 3)); g.computeVertexNormals();
    const glint = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const mA = new THREE.Mesh(g, shardM), mB = new THREE.Mesh(g, glint), eg = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: 0xe8f4ff, transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false }));
    mA.visible = mB.visible = eg.visible = false; s.add(mA, mB, eg);
    const d = Math.hypot(m[0], m[1]) + 30;
    shards.push({ mA, mB, eg, glint, c: m, z0: zm, v: [m[0] / d * (300 + 900 * rnd()), m[1] / d * (300 + 900 * rnd())], vz: 900 + 3000 * rnd(), w: [(rnd() - .5) * 16, (rnd() - .5) * 16, (rnd() - .5) * 10], ph: rnd() * 6.28 }); };
  for (let j = 0; j + 1 < rings.length; j++) for (let i = 0; i < NA; i++) { const a = P[j][i], b = P[j][(i + 1) % NA], c = P[j + 1][i], d = P[j + 1][(i + 1) % NA]; if (j > 0) tri(a, b, d); tri(a, d, c); } }
// the windmill: a cream tower with a dark cap behind four red-lacquer lattice sails on a brass hub
const mill = new THREE.Group(); mill.position.set(cx, cy, 0); s.add(mill);
{ const towerM = new THREE.MeshPhysicalMaterial({ color: 0xefe6d6, roughness: .5, clearcoat: .5 });
  const h = RC - 10, tw = new THREE.Mesh(new THREE.CylinderGeometry(30, 40, h, 8), towerM); tw.position.set(0, -h / 2, -30); tw.castShadow = tw.receiveShadow = true;
  const cap = new THREE.Mesh(new THREE.SphereGeometry(52, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0x2b1a12, roughness: .35, clearcoat: 1 })); cap.position.set(0, 20, -34); cap.scale.set(1, 1.1, .9);
  const door = new THREE.Mesh(new THREE.BoxGeometry(26, 44, 4), new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: .5 })); door.position.set(0, -h + 40, 10);
  const win = new THREE.Mesh(new THREE.BoxGeometry(16, 22, 4), new THREE.MeshStandardMaterial({ color: 0xffc46a, emissive: 0xffa040, emissiveIntensity: .9 })); win.position.set(0, -h * .45, 6);
  mill.add(tw, cap, door, win); }
window.sailGlow = new THREE.MeshPhysicalMaterial({ color: 0xc41a1a, roughness: .25, clearcoat: 1, clearcoatRoughness: .08, emissive: new THREE.Color(1, .35, .1), emissiveIntensity: 0 });
const sails = new THREE.Group(); sails.position.z = 18; mill.add(sails);
{ const canvasM = new THREE.MeshPhysicalMaterial({ color: 0xf4ead6, roughness: .55, side: THREE.DoubleSide, sheen: .5 });
  for (let k = 0; k < 4; k++) { const g = new THREE.Group(); g.rotation.z = -k * Math.PI / 2;
    const stock = new THREE.Mesh(new THREE.BoxGeometry(HL + 10, 12, 12), brass); stock.position.x = (HL + 10) / 2; stock.castShadow = true; g.add(stock);
    const x0 = 62, x1 = HL + 4, w = 2 * HWD;
    for (const yy of [-w / 2, w / 2]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 7, 9), sailGlow); rail.position.set((x0 + x1) / 2, yy, 2); rail.castShadow = true; g.add(rail); }
    for (let q = 0; q <= 7; q++) { const xx = x0 + (x1 - x0) * q / 7, bar = new THREE.Mesh(new THREE.BoxGeometry(5, w, 7), sailGlow); bar.position.set(xx, 0, 2); g.add(bar); }
    const cl = new THREE.Mesh(new THREE.PlaneGeometry((x1 - x0) * .62, w - 8), canvasM); cl.position.set(x0 + (x1 - x0) * .36, 0, -2); g.add(cl);
    sails.add(g); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(30, 34, 34, 32), brass); hub.rotation.x = Math.PI / 2; hub.position.z = 8; sails.add(hub);
  const cap2 = new THREE.Mesh(new THREE.SphereGeometry(16, 24, 12), brass); cap2.scale.z = .6; cap2.position.z = 26; sails.add(cap2); }
// dice: rounded glossy cubes with pips; squashed as they split, trails when fast
const pipT = [1, 2, 3, 4, 5, 6].map(nn => { const N = 128, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, N, N);
  const P = { 1: [[.5, .5]], 2: [[.27, .27], [.73, .73]], 3: [[.25, .25], [.5, .5], [.75, .75]], 4: [[.27, .27], [.73, .27], [.27, .73], [.73, .73]], 5: [[.25, .25], [.75, .25], [.5, .5], [.25, .75], [.75, .75]], 6: [[.27, .23], [.73, .23], [.27, .5], [.73, .5], [.27, .77], [.73, .77]] }[nn];
  g.fillStyle = '#111'; for (const [u, v] of P) { g.beginPath(); g.arc(u * N, v * N, N * .1, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; });
const diceM = [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshPhysicalMaterial({ map: pipT[[0, 5, 1, 4, 2, 3][i]], roughness: .18, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: 1.0 }));
const MAXC = 400, dieG = new RoundedBoxGeometry(1.5, 1.5, 1.5, 3, .22), dice = new THREE.InstancedMesh(dieG, diceM, MAXC);
dice.castShadow = true; dice.receiveShadow = true; dice.frustumCulled = false; s.add(dice);
const tm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .2, depthWrite: false }), trail = new THREE.InstancedMesh(dieG, tm, MAXC * 2); trail.frustumCulled = false; s.add(trail);
const spk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), 300); spk.frustumCulled = false; s.add(spk);
const fl = new THREE.PointLight(0xffc080, 0, 700, 2); s.add(fl);
const gc = document.createElement('canvas'); gc.width = gc.height = 128; { const g = gc.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,245,225,1)'); q.addColorStop(.25, 'rgba(255,190,110,.55)'); q.addColorStop(1, 'rgba(255,130,50,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }
const fs = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); s.add(fs);
const PAL = [[.95, .1, .22], [1, .5, .04], [1, .8, .06], [.12, .78, .25], [.04, .62, .95], [.28, .3, 1], [.65, .2, 1], [1, .25, .68], [1, .36, .12], [.08, .88, .66]];
const col = new THREE.Color(), m4 = new THREE.Matrix4(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), mS = new THREE.Matrix4(), mR = new THREE.Matrix4(), e = new THREE.Euler(), qq = new THREE.Quaternion();
let data = null, sdata = null;
window.load = Promise.all([fetch('/frames.bin').then(x => x.arrayBuffer()), fetch('/sparks.bin').then(x => x.arrayBuffer())]).then(([a, b]) => { data = new Float32Array(a); sdata = new Float32Array(b); window.ready = true; });
window.draw = f => {
  const F = M.frames[f], n = F.n, tb = F.tb, g = 1700; let p = F.off;
  let nt = 0;
  for (let i = 0; i < n; i++, p += 12) {
    const x = data[p], y = data[p + 1], z = data[p + 2], rr = data[p + 3], gen = data[p + 4], id = data[p + 5], rot = data[p + 6], age = data[p + 7], ax = data[p + 8], vx = data[p + 9], vy = data[p + 10];
    const sp = age < .6 ? 1 - Math.exp(-age * 13) * Math.cos(age * 30) : 1, st = .45 + .55 * sp, sn = 1 + .25 * (1 - sp);
    e.set(.6 * Math.sin(rot * .8 + id), .6 * Math.cos(rot * .6 + id * 1.7), rot); qq.setFromEuler(e); mR.makeRotationFromQuaternion(qq);
    mA.makeRotationZ(-ax); mB.makeRotationZ(ax); mS.makeScale(sn, st, 1);
    const k = rr * .9; m4.makeScale(k, k, k).premultiply(mR).premultiply(mB).premultiply(mS).premultiply(mA); m4.setPosition(X(x), Y(y), z); dice.setMatrixAt(i, m4);
    if (id == 0) col.setRGB(.97, .96, .94, THREE.SRGBColorSpace); else { const c = PAL[(gen - 1) % PAL.length]; col.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); }
    dice.setColorAt(i, col);
    const spd = Math.hypot(vx, vy);
    if (spd > 12 && nt < MAXC * 2 - 2) for (const kk of [.55, 1.1]) { m4.makeScale(k * .9, k * .9, k * .9).premultiply(mR); m4.setPosition(X(x - vx * kk), Y(y - vy * kk), z - 2); trail.setMatrixAt(nt, m4); trail.setColorAt(nt, col); nt++; }
  }
  dice.count = n; trail.count = nt; dice.instanceMatrix.needsUpdate = true; dice.instanceColor.needsUpdate = true;
  if (nt) { trail.instanceMatrix.needsUpdate = true; trail.instanceColor.needsUpdate = true; }
  let q = F.soff; const ns = Math.min(300, F.ns);
  for (let i = 0; i < ns; i++, q += 6) { const vx = sdata[q + 3], vy = sdata[q + 4], b = sdata[q + 5], v = Math.hypot(vx, vy), L = Math.max(8, v / 30 * 1.6);
    o.position.set(X(sdata[q]), Y(sdata[q + 1]), 60); o.rotation.set(0, 0, Math.atan2(-vy, vx)); o.scale.set(L * 1.1, 5, 5); o.updateMatrix(); spk.setMatrixAt(i, o.matrix);
    spk.setColorAt(i, col.setRGB(1.35 * b, .42 * b, .06 * b)); }
  spk.count = ns; spk.instanceMatrix.needsUpdate = true; if (ns) spk.instanceColor.needsUpdate = true;
  fl.position.set(X(F.fx), Y(F.fy), 150); fl.intensity = F.flash * (F.phase == 2 ? 2.4e6 : 7e5);
  fs.position.set(X(F.fx), Y(F.fy), 140); const fsz = F.phase == 2 ? 1600 * Math.min(1, F.flash) : 320 * F.flash; fs.scale.set(fsz, fsz, 1); fs.material.opacity = Math.min(.85, F.flash * .8); fs.visible = F.flash > .02;
  // the windmill: sails turn, jolt and glow on hits; the blast knocks the sails off the hub
  const bt2 = F.btilt, th = F.th;
  mill.position.set(cx + F.jx * .5, cy - F.jy * .5, 0);
  sails.position.set(F.jx * .8 + 380 * bt2, -F.jy * .8 - .5 * g * .6 * bt2 * bt2, 18 + 900 * bt2); sails.rotation.set(-1.1 * bt2, .8 * bt2, -th);
  sailGlow.emissiveIntensity = Math.min(1.1, F.glow * .75 + (F.phase == 0 ? .3 * Math.min(1, F.count / 200) : 0));
  const tx = CX + Math.cos(th) * HL * .8, ty = CY + Math.sin(th) * HL * .8, ux = F.flash > .05 ? F.fx : tx, uy = F.flash > .05 ? F.fy : ty;
  spot.target.position.set(X(ux) * .6 + cx * .4, Y(uy) * .6 + cy * .4, 0); spot.position.set(X(ux) * .4, 900, 1800);
  // snow
  const st0 = stir[f], br = tb > 0;
  for (let i = 0; i < NF; i++) { const P = FP[i], a = P.a + P.w * st0 * .6, rr = P.rr; let x = Math.cos(a) * rr, y = Math.sin(a) * rr * .95 + 10 * Math.sin(P.bob + st0), z = P.z;
    if (br) { const d = Math.hypot(x, y) + 40; x += x / d * 900 * tb; y += y / d * 900 * tb - .5 * g * tb * tb; z += 1500 * tb; }
    o.position.set(cx + x, cy + y, z); o.rotation.set(0, 0, 0); o.scale.setScalar(P.sz); o.updateMatrix(); flk.setMatrixAt(i, o.matrix); }
  flk.instanceMatrix.needsUpdate = true;
  // glass: bulges, cracks, bursts
  const bul = 1 + .028 * F.bulge, broken = tb > 0;
  glass.visible = shine.visible = !broken; globe.scale.setScalar(bul); globe.position.x = cx + (F.phase == 1 ? F.kx * .15 : 0);
  shine.material.opacity = .5 + .15 * F.bulge; glassM.opacity = .07 + .05 * F.bulge;
  setCracks(F.crack, bul, !broken); cmat.opacity = .62; crkG.material.opacity = .07 + .05 * Math.max(0, F.crack - .5);
  for (const sh of shards) { sh.mA.visible = sh.mB.visible = sh.eg.visible = broken;
    if (!broken) continue; const t = tb;
    sh.mA.position.set(cx + sh.c[0] + sh.v[0] * t, cy + sh.c[1] + sh.v[1] * t - .5 * g * t * t, sh.z0 * bul + sh.vz * t); sh.mA.rotation.set(sh.w[0] * t, sh.w[1] * t, sh.w[2] * t);
    sh.mB.position.copy(sh.mA.position); sh.mB.rotation.copy(sh.mA.rotation); sh.eg.position.copy(sh.mA.position); sh.eg.rotation.copy(sh.mA.rotation);
    const gl = Math.pow(Math.max(0, Math.sin(sh.ph + t * (5 + Math.abs(sh.w[0])))), 10);
    sh.glint.opacity = Math.min(1, .06 + 1.2 * gl + .3 * Math.max(0, F.flash - .3)); }
  // camera: slow push-in, kicks on hits, snap back at the burst
  cam.position.set(F.kx, -F.ky - 30 * (F.push - 1), D / F.push); cam.lookAt(F.kx * .6, -F.ky * .6 - 30 * (F.push - 1), 0);
  r.render(s, cam);
};
window.grab = f => { window.draw(f); return r.domElement.toDataURL('image/jpeg', .94); };
