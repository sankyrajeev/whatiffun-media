import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const M = window.META, W = 1080, H = 1920, C = M.C, LIM = C.LIM;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.appendChild(r.domElement);
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const s = new THREE.Scene(); s.background = new THREE.Color(0x060403);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .02).texture; s.environmentIntensity = .5;
const D = 960 / Math.tan(10 * Math.PI / 180), cam = new THREE.PerspectiveCamera(20, W / H, 100, 14000); cam.position.set(0, 0, D);
const X = x => x - 540, Y = y => 960 - y;
let sd = 7; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const { CX, CY, RC, HL, HWD } = C, cx = X(CX), cy = Y(CY), ZG = 74;      // ZG = the glass, in front of the coins
// lights: warm key with soft shadows, cool rim, and a spot that follows the tip of the hand
const key = new THREE.DirectionalLight(0xffe2bd, 2.2); key.position.set(-700, 1300, 1600); key.castShadow = true;
Object.assign(key.shadow.camera, { left: -700, right: 700, top: 700, bottom: -700, near: 100, far: 4500 }); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.normalBias = 1;
key.target.position.set(cx, cy, 0); s.add(key, key.target);
const rim = new THREE.DirectionalLight(0x8eaaff, .9); rim.position.set(1100, -300, 600); s.add(rim);
const spot = new THREE.SpotLight(0xffd7a0, 1.6e6, 4200, .3, .7, 2); spot.position.set(0, 900, 1800); s.add(spot, spot.target);
// room wall: dim warm falloff
const cv = document.createElement('canvas'); cv.width = 270; cv.height = 480; { const g = cv.getContext('2d'), q = g.createRadialGradient(135, 250, 20, 135, 250, 260); q.addColorStop(0, '#2c1e17'); q.addColorStop(.55, '#130c0a'); q.addColorStop(1, '#040302'); g.fillStyle = q; g.fillRect(0, 0, 270, 480); }
const bt = new THREE.CanvasTexture(cv); bt.colorSpace = THREE.SRGBColorSpace;
const room = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.6, H * 1.6), new THREE.MeshLambertMaterial({ map: bt })); room.position.z = -300; room.receiveShadow = true; s.add(room);
// the dial: midnight lacquer, gold minute track and Roman numerals
const brass = new THREE.MeshStandardMaterial({ color: 0xd99a3c, metalness: 1, roughness: .22 }), steel = new THREE.MeshStandardMaterial({ color: 0xe8edf3, metalness: 1, roughness: .14 });
const walnut = new THREE.MeshPhysicalMaterial({ color: 0x3a2214, roughness: .45, clearcoat: .8, clearcoatRoughness: .2 });
{ const N = 1024, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), k = N / 2 / (RC + 12);
  const q = g.createRadialGradient(N / 2, N / 2, 10, N / 2, N / 2, N / 2); q.addColorStop(0, '#1d2b52'); q.addColorStop(.7, '#101a36'); q.addColorStop(1, '#070b18'); g.fillStyle = q; g.fillRect(0, 0, N, N);
  g.translate(N / 2, N / 2); g.strokeStyle = '#d9a64e'; g.fillStyle = '#e2b25a';
  g.lineWidth = 2; g.beginPath(); g.arc(0, 0, (RC - 8) * k, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, (RC - 30) * k, 0, 7); g.stroke();
  for (let i = 0; i < 60; i++) { const a = i / 60 * 2 * Math.PI, big = i % 5 == 0; g.lineWidth = big ? 7 : 2.5; g.beginPath(); g.moveTo(Math.cos(a) * (RC - 9) * k, Math.sin(a) * (RC - 9) * k); g.lineTo(Math.cos(a) * (RC - (big ? 40 : 29)) * k, Math.sin(a) * (RC - (big ? 40 : 29)) * k); g.stroke(); }
  const RN = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']; g.font = `600 ${Math.round(46 * k)}px serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * Math.PI - Math.PI / 2, rr = (RC - 80) * k; g.save(); g.translate(Math.cos(a) * rr, Math.sin(a) * rr); g.fillText(RN[i], 0, 0); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const dial = new THREE.Mesh(new THREE.CircleGeometry(RC + 12, 128), new THREE.MeshPhysicalMaterial({ map: t, roughness: .35, clearcoat: 1, clearcoatRoughness: .08 }));
  dial.position.set(cx, cy, -46); dial.receiveShadow = true; s.add(dial); }
// the case: walnut drum behind, a fat polished brass bezel in front
const caseM = new THREE.Mesh(new THREE.CylinderGeometry(RC + 62, RC + 70, 120, 128, 1), walnut); caseM.rotation.x = Math.PI / 2; caseM.position.set(cx, cy, -110); caseM.receiveShadow = true; s.add(caseM);
const bezel = new THREE.Mesh(new THREE.TorusGeometry(RC + 30, 30, 32, 160), brass); bezel.position.set(cx, cy, ZG - 6); bezel.castShadow = true; s.add(bezel);
const bezIn = new THREE.Mesh(new THREE.CylinderGeometry(RC + 6, RC + 6, ZG + 50, 128, 1, true), new THREE.MeshStandardMaterial({ color: 0x9a6a2a, metalness: 1, roughness: .35, side: THREE.BackSide })); bezIn.rotation.x = Math.PI / 2; bezIn.position.set(cx, cy, (ZG - 50) / 2 - 2); s.add(bezIn);
// the glass: nearly invisible, a catch-light arc says it is there; it bulges, cracks, then bursts into shards
const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .1, roughness: .02, metalness: 0, clearcoat: 1, envMapIntensity: 2.4, depthWrite: false });
const glass = new THREE.Mesh(new THREE.CircleGeometry(RC + 4, 96), glassM); glass.position.set(cx, cy, ZG); s.add(glass);
{ const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.translate(256, 256);
  const q = g.createLinearGradient(-200, -200, 120, 120); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(.5, 'rgba(255,255,255,.12)'); q.addColorStop(1, 'rgba(255,255,255,0)');
  g.strokeStyle = q; g.lineCap = 'round'; g.lineWidth = 26; g.beginPath(); g.arc(0, 0, 222, Math.PI * .98, Math.PI * 1.42); g.stroke(); g.lineWidth = 9; g.beginPath(); g.arc(0, 0, 196, Math.PI * 1.02, Math.PI * 1.32); g.stroke();
  window.shine = new THREE.Mesh(new THREE.PlaneGeometry(2 * (RC + 4) * 512 / 460, 2 * (RC + 4) * 512 / 460), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: .32, blending: THREE.AdditiveBlending, depthWrite: false }));
  shine.position.set(cx, cy, ZG + 1); s.add(shine); }
// cracks: segments that appear as the count passes their threshold (first at 25 %, spreading at 50 % and 75 %, everywhere in the hold)
const segs = [];
function grow(x, y, a, len, t0, t1, depth) {
  const n = Math.max(2, Math.round(len / 24)); let px = x, py = y;
  for (let k = 0; k < n; k++) { a += (rnd() - .5) * .5; const L = 18 + 12 * rnd(), nx = px + Math.cos(a) * L, ny = py + Math.sin(a) * L;
    if (Math.hypot(nx - CX, ny - CY) > RC) break; segs.push([px, py, nx, ny, t0 + (t1 - t0) * k / n, depth]); px = nx; py = ny;
    if (depth < 2 && rnd() < .22) grow(px, py, a + (rnd() < .5 ? -1 : 1) * (.5 + .5 * rnd()), len * .45, t0 + (t1 - t0) * k / n, t1 + .03, depth + 1); }
  return [px, py, a];
}
function web(ix, iy, R0, t0, t1, rays) {   // a spider-web around an impact point: rays out, then rings joining them
  const ends = [];
  for (let i = 0; i < rays; i++) { const a = Math.atan2(CY - iy, CX - ix) + (i / rays - .5) * 2.6 + (rnd() - .5) * .3; ends.push(grow(ix, iy, a, R0 * (.6 + .6 * rnd()), t0, t1, 0)); }
  for (const f of [.35, .7]) for (let i = 0; i + 1 < rays; i++) { const a = ends[i], b = ends[i + 1], ax = ix + (a[0] - ix) * f, ay = iy + (a[1] - iy) * f, bx = ix + (b[0] - ix) * f, by = iy + (b[1] - iy) * f;
    const mx = (ax + bx) / 2 + (rnd() - .5) * 14, my = (ay + by) / 2 + (rnd() - .5) * 14, tt = t0 + (t1 - t0) * (.5 + f * .5); segs.push([ax, ay, mx, my, tt, 1], [mx, my, bx, by, tt, 1]); }
  return ends;
}
const imp = (a, k = .93) => [CX + Math.cos(a) * RC * k, CY + Math.sin(a) * RC * k];
{ const A = imp(-.75), B = imp(2.45), Cc = imp(-2.3);
  const ea = web(...A, 210, .25, .33, 5); for (const e of ea) { const g = grow(e[0], e[1], e[2], 150, .5, .58, 1); grow(g[0], g[1], g[2], 150, .75, .83, 1); }
  const eb = web(...B, 230, .5, .58, 5); for (const e of eb) grow(e[0], e[1], e[2], 170, .75, .83, 1);
  web(...Cc, 240, .75, .83, 5);
  for (let i = 0; i < 4; i++) { const a = rnd() * 6.28, p = imp(a, .2 + .7 * rnd()); grow(p[0], p[1], rnd() * 6.28, 220, 1.0, 1.22, 0); } }
const NSG = segs.length;
const cmat = new THREE.MeshBasicMaterial({ color: 0xc9d8ea, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
const crk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), cmat, NSG), crkG = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), cmat.clone(), NSG);
crk.frustumCulled = crkG.frustumCulled = false; crkG.material.opacity = .22; s.add(crkG, crk);
const o = new THREE.Object3D(), zero = new THREE.Matrix4().makeScale(0, 0, 0);
function setCracks(c, z, vis) { for (let i = 0; i < NSG; i++) { const [x0, y0, x1, y1, t, d] = segs[i]; if (!vis || c < t) { crk.setMatrixAt(i, zero); crkG.setMatrixAt(i, zero); continue; }
    const L = Math.hypot(x1 - x0, y1 - y0) + 1.5, w = d == 0 ? 3.4 : 2.2; o.position.set(X((x0 + x1) / 2), Y((y0 + y1) / 2), z + 1); o.rotation.set(0, 0, -Math.atan2(y1 - y0, x1 - x0));
    o.scale.set(L, w, 1); o.updateMatrix(); crk.setMatrixAt(i, o.matrix); o.scale.set(L, w * 3.5, 1); o.updateMatrix(); crkG.setMatrixAt(i, o.matrix); }
  crk.instanceMatrix.needsUpdate = crkG.instanceMatrix.needsUpdate = true; }
// shards: the glass cut into wedges and rings, each piece a little slab with a bright glint as it turns
const shards = [], shardM = new THREE.MeshPhysicalMaterial({ color: 0xcfe0ff, transparent: true, opacity: .16, roughness: .03, metalness: .1, clearcoat: 1, envMapIntensity: 2.2, side: THREE.DoubleSide, depthWrite: false });
{ const NA = 22, rings = [0, .22, .42, .6, .76, .9, 1.0];
  const P = rings.map((f, j) => Array.from({ length: NA }, (_, i) => { const a = (i + (j % 2) * .5) / NA * 2 * Math.PI + (j && j < rings.length - 1 ? (rnd() - .5) * .18 : 0), rr = f * (RC + 4) * (j && j < rings.length - 1 ? .94 + .1 * rnd() : 1); return [Math.cos(a) * rr, Math.sin(a) * rr]; }));
  const tri = (a, b, c) => { const g = new THREE.BufferGeometry(), m = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3];
    const sh = new THREE.Shape([a, b, c].map(p => new THREE.Vector2(p[0] - m[0], p[1] - m[1]))); const ge = new THREE.ExtrudeGeometry(sh, { depth: 4, bevelEnabled: false }); ge.translate(0, 0, -2);
    const glint = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    const mA = new THREE.Mesh(ge, shardM), mB = new THREE.Mesh(ge, glint); mA.visible = mB.visible = false; s.add(mA, mB);
    const d = Math.hypot(m[0], m[1]) + 30;
    shards.push({ mA, mB, glint, c: m, v: [m[0] / d * (250 + 900 * rnd()), m[1] / d * (250 + 900 * rnd())], vz: 700 + 2800 * rnd(), w: [(rnd() - .5) * 16, (rnd() - .5) * 16, (rnd() - .5) * 10], ph: rnd() * 6.28 }); };
  for (let j = 0; j + 1 < rings.length; j++) for (let i = 0; i < NA; i++) { const a = P[j][i], b = P[j][(i + 1) % NA], c = P[j + 1][i], d = P[j + 1][(i + 1) % NA]; if (j > 0) tri(a, b, d); tri(a, d, c); } }
// the hand: a polished brass spade on a fat hub; it jolts, rings and glows on hits; the blast knocks it off
const hand = new THREE.Group(); hand.position.set(cx, cy, 0); s.add(hand);
window.handGlow = new THREE.MeshStandardMaterial({ color: 0xe8a84a, metalness: 1, roughness: .18, emissive: new THREE.Color(1, .45, .1), emissiveIntensity: 0 });
{ const sh = new THREE.Shape(), w = HWD, L = HL + HWD * .6; sh.moveTo(-34, -w * .75); sh.lineTo(L * .72, -w); sh.quadraticCurveTo(L * .9, -w * 1.9, L, 0); sh.quadraticCurveTo(L * .9, w * 1.9, L * .72, w); sh.lineTo(-34, w * .75); sh.closePath();
  const hole = new THREE.Path(); hole.absellipse(L * .84, 0, 13, 6, 0, Math.PI * 2, true); sh.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 10, bevelEnabled: true, bevelThickness: 3, bevelSize: 2.5, bevelSegments: 3, curveSegments: 12 }); g.translate(0, 0, -5);
  const m = new THREE.Mesh(g, handGlow); m.castShadow = true; window.handArm = new THREE.Group(); handArm.add(m); hand.add(handArm);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(44, 46, 34, 48), brass); hub.rotation.x = Math.PI / 2; hub.position.z = 2; hub.castShadow = true;
  const cap = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), steel); cap.scale.z = .6; cap.position.z = 20; window.hubG = new THREE.Group(); hubG.add(hub, cap); hand.add(hubG); }
// coins: anodised discs with a raised rim and a boss, squashed as they split, trails when fast
const MAXC = 700, prof = [[0, -.11], [.32, -.11], [.34, -.07], [.82, -.07], [.88, -.13], [1, -.12], [1, .12], [.88, .13], [.82, .07], [.34, .07], [.32, .11], [0, .11]].map(p => new THREE.Vector2(p[0], p[1]));
const coinG = new THREE.LatheGeometry(prof, 40); coinG.rotateX(Math.PI / 2);
const cmM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: .85, roughness: .2, clearcoat: 1, clearcoatRoughness: .06, envMapIntensity: 1.1 }), coins = new THREE.InstancedMesh(coinG, cmM, MAXC);
coins.castShadow = true; coins.receiveShadow = true; coins.frustumCulled = false; s.add(coins);
const tm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .2, depthWrite: false }), trail = new THREE.InstancedMesh(coinG, tm, MAXC * 2); trail.frustumCulled = false; s.add(trail);
const spk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), 300); spk.frustumCulled = false; s.add(spk);
const fl = new THREE.PointLight(0xffc080, 0, 700, 2); s.add(fl);
const gc = document.createElement('canvas'); gc.width = gc.height = 128; { const g = gc.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,245,225,1)'); q.addColorStop(.25, 'rgba(255,190,110,.55)'); q.addColorStop(1, 'rgba(255,130,50,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }
const fs = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); s.add(fs);
const PAL = [[.95, .12, .25], [1, .5, .04], [1, .82, .08], [.15, .8, .25], [.04, .65, .95], [.25, .32, 1], [.65, .22, 1], [1, .25, .7], [1, .38, .14], [.1, .9, .65]];
const col = new THREE.Color(), m4 = new THREE.Matrix4(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), mS = new THREE.Matrix4(), mR = new THREE.Matrix4(), e = new THREE.Euler(), qq = new THREE.Quaternion();
const nrm = new THREE.Vector3(), hv = new THREE.Vector3(-700, 1300, 1600).normalize().add(new THREE.Vector3(0, 0, 1)).normalize();
let data = null, sdata = null;
window.load = Promise.all([fetch('/frames.bin').then(x => x.arrayBuffer()), fetch('/sparks.bin').then(x => x.arrayBuffer())]).then(([a, b]) => { data = new Float32Array(a); sdata = new Float32Array(b); window.ready = true; });
window.draw = f => {
  const F = M.frames[f], n = F.n, tb = F.tb, g = 1700; let p = F.off;
  let nt = 0;
  for (let i = 0; i < n; i++, p += 12) {
    const x = data[p], y = data[p + 1], z = data[p + 2], rr = data[p + 3], gen = data[p + 4], id = data[p + 5], rot = data[p + 6], age = data[p + 7], ax = data[p + 8], vx = data[p + 9], vy = data[p + 10];
    const sp = age < .6 ? 1 - Math.exp(-age * 13) * Math.cos(age * 30) : 1, st = .45 + .55 * sp, sn = 1 + .25 * (1 - sp);
    e.set(.55 * Math.sin(rot * .8 + id), .55 * Math.cos(rot * .6 + id * 1.7), rot); qq.setFromEuler(e); mR.makeRotationFromQuaternion(qq);
    mA.makeRotationZ(-ax); mB.makeRotationZ(ax); mS.makeScale(sn, st, 1);      // squashed across the cut (the cut runs along the hand)
    m4.makeScale(rr, rr, rr).premultiply(mR).premultiply(mB).premultiply(mS).premultiply(mA); m4.setPosition(X(x), Y(y), z); coins.setMatrixAt(i, m4);
    if (id == 0) col.setRGB(.98, .97, .95, THREE.SRGBColorSpace); else { const c = PAL[(gen - 1) % PAL.length]; col.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); }
    coins.setColorAt(i, col);
    const spd = Math.hypot(vx, vy);
    if (spd > 12 && nt < MAXC * 2 - 2) for (const k of [.55, 1.1]) { m4.makeScale(rr * .9, rr * .9, rr * .9).premultiply(mR); m4.setPosition(X(x - vx * k), Y(y - vy * k), z - 2); trail.setMatrixAt(nt, m4); trail.setColorAt(nt, col); nt++; }
  }
  coins.count = n; trail.count = nt; coins.instanceMatrix.needsUpdate = true; coins.instanceColor.needsUpdate = true;
  if (nt) { trail.instanceMatrix.needsUpdate = true; trail.instanceColor.needsUpdate = true; }
  let q = F.soff; const ns = Math.min(300, F.ns);
  for (let i = 0; i < ns; i++, q += 6) { const vx = sdata[q + 3], vy = sdata[q + 4], b = sdata[q + 5], v = Math.hypot(vx, vy), L = Math.max(8, v / 30 * 1.6);
    o.position.set(X(sdata[q]), Y(sdata[q + 1]), 40); o.rotation.set(0, 0, Math.atan2(-vy, vx)); o.scale.set(L * 1.1, 5, 5); o.updateMatrix(); spk.setMatrixAt(i, o.matrix);
    spk.setColorAt(i, col.setRGB(1.35 * b, .38 * b, .04 * b)); }
  spk.count = ns; spk.instanceMatrix.needsUpdate = true; if (ns) spk.instanceColor.needsUpdate = true;
  fl.position.set(X(F.fx), Y(F.fy), 130); fl.intensity = F.flash * (F.phase == 2 ? 2.4e6 : 7e5);
  fs.position.set(X(F.fx), Y(F.fy), 100); const fsz = F.phase == 2 ? 1600 * Math.min(1, F.flash) : 320 * F.flash; fs.scale.set(fsz, fsz, 1); fs.material.opacity = Math.min(.85, F.flash * .8); fs.visible = F.flash > .02;
  // hand
  const bt2 = F.btilt, th = F.th;
  hand.position.set(cx + F.jx + 380 * bt2, cy - F.jy - .5 * g * .6 * bt2 * bt2, 900 * bt2); hand.rotation.set(-1.1 * bt2, .8 * bt2, 0);
  handArm.rotation.z = -th; handGlow.emissiveIntensity = Math.min(1.1, F.glow * .75 + (F.phase == 0 ? .35 * Math.min(1, F.count / 250) : 0));
  const tx = CX + Math.cos(th) * HL * .8, ty = CY + Math.sin(th) * HL * .8;
  spot.target.position.set(X(tx) * .7 + cx * .3, Y(ty) * .7 + cy * .3, 0); spot.position.set(X(tx) * .4, 900, 1800);
  // glass: bulges, cracks, bursts
  const zg = ZG + 22 * F.bulge, broken = tb > 0;
  glass.visible = shine.visible = !broken; glass.position.z = zg; shine.position.z = zg + 1; glass.scale.set(1, 1, 1);
  shine.material.opacity = .32 + .12 * F.bulge; glassM.opacity = .1 + .05 * F.bulge;
  setCracks(F.crack, zg, !broken); cmat.opacity = .95; crkG.material.opacity = .12 + .1 * Math.max(0, F.crack - .5);
  for (const sh of shards) { sh.mA.visible = sh.mB.visible = broken;
    if (!broken) continue; const t = tb;
    sh.mA.position.set(cx + sh.c[0] + sh.v[0] * t, cy + sh.c[1] + sh.v[1] * t - .5 * g * t * t, zg + sh.vz * t); sh.mA.rotation.set(sh.w[0] * t, sh.w[1] * t, sh.w[2] * t);
    sh.mB.position.copy(sh.mA.position); sh.mB.rotation.copy(sh.mA.rotation);
    const gl = Math.pow(Math.max(0, Math.sin(sh.ph + t * (5 + Math.abs(sh.w[0])))), 14);
    sh.glint.opacity = Math.min(1, .03 + 1.1 * gl + .2 * Math.max(0, F.flash - .3)); }
  bezel.position.x = cx + (F.phase == 1 ? F.kx * .15 : 0);
  // camera: slow push-in, kicks on hits, snap back at the burst
  cam.position.set(F.kx, -F.ky - 30 * (F.push - 1), D / F.push); cam.lookAt(F.kx * .6, -F.ky * .6 - 30 * (F.push - 1), 0);
  r.render(s, cam);
};
window.grab = f => { window.draw(f); return r.domElement.toDataURL('image/jpeg', .94); };
