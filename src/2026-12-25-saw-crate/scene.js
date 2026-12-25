import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const M = window.META, W = 1080, H = 1920, C = M.C, LIM = C.LIM;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.appendChild(r.domElement);
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
const s = new THREE.Scene(); s.background = new THREE.Color(0x060403);
s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .02).texture; s.environmentIntensity = .42;
const D = 960 / Math.tan(10 * Math.PI / 180), cam = new THREE.PerspectiveCamera(20, W / H, 100, 14000); cam.position.set(0, 0, D);
const X = x => x - 540, Y = y => 960 - y;
let sd = 7; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
// lights: warm key with soft shadows, cool rim, and a spot that follows the saw
const key = new THREE.DirectionalLight(0xffe2bd, 2.3); key.position.set(-700, 1300, 1600); key.castShadow = true;
Object.assign(key.shadow.camera, { left: -800, right: 800, top: 900, bottom: -900, near: 100, far: 4500 }); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.normalBias = 1; s.add(key);
const rim = new THREE.DirectionalLight(0x8eaaff, 1.0); rim.position.set(1100, -300, 600); s.add(rim);
const spot = new THREE.SpotLight(0xffd7a0, 2.2e6, 4200, .34, .65, 2); spot.position.set(0, 900, 1800); s.add(spot, spot.target);
// room wall: dim warm falloff
const cv = document.createElement('canvas'); cv.width = 270; cv.height = 480; { const g = cv.getContext('2d'), q = g.createRadialGradient(135, 250, 20, 135, 250, 260); q.addColorStop(0, '#2c1e17'); q.addColorStop(.55, '#130c0a'); q.addColorStop(1, '#040302'); g.fillStyle = q; g.fillRect(0, 0, 270, 480); }
const bt = new THREE.CanvasTexture(cv); bt.colorSpace = THREE.SRGBColorSpace;
const room = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.5, H * 1.5), new THREE.MeshLambertMaterial({ map: bt })); room.position.z = -260; room.receiveShadow = true; s.add(room);
// wood textures
function woodTex(base, dark, w, h, seed) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.fillStyle = base; g.fillRect(0, 0, w, h); let z = seed;
  const rr = () => { z = (z * 16807) % 2147483647; return z / 2147483647; };
  for (let k = 0; k < 70; k++) { const y0 = rr() * h, a = .05 + .18 * rr(), f = 1 + 3 * rr(), ph = rr() * 6; g.strokeStyle = dark; g.globalAlpha = a; g.lineWidth = 1 + 2.5 * rr(); g.beginPath();
    for (let x = 0; x <= w; x += 8) g.lineTo(x, y0 + 6 * Math.sin(x / w * f * 6.28 + ph) + 3 * Math.sin(x / 37 + ph)); g.stroke(); }
  for (let k = 0; k < 5; k++) { const x0 = rr() * w, y0 = rr() * h; const q = g.createRadialGradient(x0, y0, 1, x0, y0, 10 + 10 * rr()); q.addColorStop(0, dark); q.addColorStop(1, 'rgba(0,0,0,0)'); g.globalAlpha = .5; g.fillStyle = q; g.fillRect(x0 - 30, y0 - 30, 60, 60); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const oak = new THREE.MeshPhysicalMaterial({ map: woodTex('#c98d4f', '#6b3e1c', 512, 64, 3), roughness: .45, clearcoat: .7, clearcoatRoughness: .2 });
const back = new THREE.MeshPhysicalMaterial({ map: woodTex('#4a2c1a', '#1d0f07', 512, 64, 9), roughness: .6, clearcoat: .3, clearcoatRoughness: .4 });
const brass = new THREE.MeshStandardMaterial({ color: 0xd8963a, metalness: 1, roughness: .25 }), steel = new THREE.MeshStandardMaterial({ color: 0xe8edf3, metalness: 1, roughness: .14 });
const dark = new THREE.MeshStandardMaterial({ color: 0x0b0706, roughness: .9 });
const crackCore = new THREE.MeshBasicMaterial({ color: 0x120603 }), leak = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.7, .62, .1), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
// crate boards: frame boards (16) and back planks (8). Each knows its crack stage and how it flies.
const { CX, CY, HW, HH } = C, TH = 58, ZD = 128, boards = [];
function crackGeo(len, w, lateral, alongX) { // jagged crack running along the board, as box segments in order
  const P = [], N = 10; for (let k = 0; k <= N; k++) P.push([(-.42 + .84 * k / N) * len, (rnd() - .5) * lateral * (k == 0 || k == N ? .3 : 1)]);
  const core = [], glow = [];
  for (let k = 0; k < N; k++) { const a = P[k], b = P[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]) + 2, an = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const mk = (ww, z) => { const g = new THREE.BoxGeometry(L, ww, 2); g.rotateZ(an); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z); if (!alongX) g.rotateZ(Math.PI / 2); return g; };
    core.push(mk(w, 1.5)); glow.push(mk(w * 4.2, .8)); }
  return [mergeGeometries(core), mergeGeometries(glow)];
}
function board(x0, y0, x1, y1, z0, z1, mat, stage, out, isBack) {
  const w = x1 - x0, h = y1 - y0, g = new THREE.Group(), m = new THREE.Mesh(new THREE.BoxGeometry(w, h, z1 - z0), mat);
  m.castShadow = true; m.receiveShadow = true; g.add(m);
  const alongX = w >= h, len = alongX ? w : h, wid = alongX ? h : w;
  const [cg, gg] = crackGeo(len, isBack ? 6 : 5, wid * .35, alongX);
  const cm = new THREE.Mesh(cg, crackCore), gm = new THREE.Mesh(gg, leak); cm.position.z = gm.position.z = (z1 - z0) / 2 + .5; g.add(gm, cm);
  const c = [(x0 + x1) / 2, (y0 + y1) / 2], z = (z0 + z1) / 2; g.position.set(X(c[0]), Y(c[1]), z); s.add(g);
  boards.push({ g, cm, gm, c, z, stage, out, isBack, segs: 10, v: isBack ? 150 + 350 * rnd() : 500 + 700 * rnd(), vz: isBack ? 300 + 1500 * rnd() : 300 + 2200 * rnd(), w: [(rnd() - .5) * 7, (rnd() - .5) * 7, (rnd() - .5) * 9], bul: 0 });
}
const L0 = CX - HW, R0 = CX + HW, T0 = CY - HH, B0 = CY + HH, S4 = [0, 1, 2, 3];
const st = [.25, .5, .75, 1.01];
S4.forEach(k => { const y0 = T0 - TH + k * (2 * HH + 2 * TH) / 4, y1 = y0 + (2 * HH + 2 * TH) / 4 - 3;
  board(L0 - TH, y0, L0, y1, -ZD / 2, ZD / 2, oak, [.5, .75, .5, 1.01][k], [-1, 0], false); board(R0, y0, R0 + TH, y1, -ZD / 2, ZD / 2, oak, [.75, .25, .5, .75][k], [1, 0], false); });
S4.forEach(k => { const x0 = L0 + k * 2 * HW / 4, x1 = x0 + 2 * HW / 4 - 3;
  board(x0, T0 - TH, x1, T0, -ZD / 2, ZD / 2, oak, [.75, .5, 1.01, .5][k], [0, -1], false); board(x0, B0, x1, B0 + TH, -ZD / 2, ZD / 2, oak, [.5, .75, .25, 1.01][k], [0, 1], false); });
for (let k = 0; k < 8; k++) { const y0 = T0 + k * 2 * HH / 8, y1 = y0 + 2 * HH / 8 - 4; board(L0, y0, R0, y1, -ZD / 2 - 14, -ZD / 2 + 6, back, [1.01, .5, .75, .25, 1.01, .5, .75, 1.01][k], [0, k < 4 ? -.4 : .4], true); }
// brass corner brackets
const brk = [];
for (const [x, y] of [[L0, T0], [R0, T0], [L0, B0], [R0, B0]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(TH + 26, TH + 26, 10), brass); m.position.set(X(x + (x < CX ? -TH / 2 : TH / 2)), Y(y + (y < CY ? -TH / 2 : TH / 2)), ZD / 2 + 4); m.castShadow = true; s.add(m);
  brk.push({ m, c: [x, y], v: [(x < CX ? -1 : 1) * (600 + 400 * rnd()), (y < CY ? -1 : 1) * 500], vz: 1200 + 1000 * rnd() }); }
// the slot the saw rides in, cut through the back planks
const slot = new THREE.Mesh(new THREE.BoxGeometry(2 * C.AMP + 90, 54, 4), dark); slot.position.set(0, Y(CY), -ZD / 2 + 8); s.add(slot);
const lipA = new THREE.Mesh(new THREE.BoxGeometry(2 * C.AMP + 100, 9, 9), brass), lipB = lipA.clone(); lipA.position.set(0, Y(CY) + 31, -ZD / 2 + 11); lipB.position.set(0, Y(CY) - 31, -ZD / 2 + 11); s.add(lipA, lipB);
// splinters that burst out with the boards
const NSP = 160, spl = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), oak, NSP); spl.castShadow = true; spl.frustumCulled = false; s.add(spl);
const sp = []; for (let i = 0; i < NSP; i++) { const side = i % 4, u = rnd(); const c = side == 0 ? [L0, T0 + u * 2 * HH] : side == 1 ? [R0, T0 + u * 2 * HH] : side == 2 ? [L0 + u * 2 * HW, T0] : [L0 + u * 2 * HW, B0];
  const n = side == 0 ? [-1, 0] : side == 1 ? [1, 0] : side == 2 ? [0, -1] : [0, 1]; sp.push({ c, n, v: 600 + 1400 * rnd(), vt: (rnd() - .5) * 700, vz: 200 + 3200 * rnd(), w: [rnd() * 14 - 7, rnd() * 14 - 7, rnd() * 14 - 7], l: 14 + 46 * rnd(), t: 3 + 6 * rnd() }); }
// the saw: toothed steel disc, brass hub, big nut, axle into the slot
const R = C.R, saw = new THREE.Group(); s.add(saw);
{ const sh = new THREE.Shape(), NT = 40; for (let i = 0; i < NT; i++) { const a0 = i / NT * 2 * Math.PI, a1 = (i + .62) / NT * 2 * Math.PI, a2 = (i + 1) / NT * 2 * Math.PI;
    const p = (a, rr) => [rr * Math.cos(a), rr * Math.sin(a)]; const A = p(a0, R - 14), B = p(a1, R + 9), Cc = p(a1 + .012, R - 16), Dd = p(a2, R - 14);
    if (i == 0) sh.moveTo(...A); else sh.lineTo(...A); sh.lineTo(...B); sh.lineTo(...Cc); sh.lineTo(...Dd); }
  for (let k = 0; k < 5; k++) { const a = k / 5 * 2 * Math.PI, h = new THREE.Path(); h.absarc(R * .55 * Math.cos(a), R * .55 * Math.sin(a), 15, 0, Math.PI * 2, true); sh.holes.push(h); }
  const disc = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 6, bevelEnabled: true, bevelThickness: 2, bevelSize: 2, bevelSegments: 2, curveSegments: 4 }), steel); disc.position.z = -3; disc.castShadow = true;
  // brushed circular sheen ring + hot rim that glows on cuts
  const sheen = new THREE.Mesh(new THREE.RingGeometry(R * .7, R * .78, 64), new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: .05 })); sheen.position.z = 6;
  window.rimMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, .38, .05), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const rimG = new THREE.Mesh(new THREE.RingGeometry(R - 16, R + 6, 80), window.rimMat); rimG.position.z = 7.5;
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(R * .3, R * .3, 22, 48), brass); hub.rotation.x = Math.PI / 2; hub.position.z = 12;
  const nut = new THREE.Mesh(new THREE.CylinderGeometry(R * .14, R * .14, 22, 6), steel); nut.rotation.x = Math.PI / 2; nut.position.z = 28;
  const axle = new THREE.Mesh(new THREE.CylinderGeometry(22, 22, ZD / 2 + 10, 24), steel); axle.rotation.x = Math.PI / 2; axle.position.z = -(ZD / 2) / 2;
  window.blade = new THREE.Group(); window.blade.add(disc, sheen, rimG, hub, nut); saw.add(window.blade, axle); window.axle = axle; hub.castShadow = nut.castShadow = true; }
// cubes, their trails, sparks, flash
const MAXC = 760, cubeG = new RoundedBoxGeometry(1.56, 1.56, 1.56, 3, .2);
const cm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .3, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: .55 }), cubes = new THREE.InstancedMesh(cubeG, cm, MAXC);
cubes.castShadow = true; cubes.receiveShadow = true; cubes.frustumCulled = false; s.add(cubes);
const tm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .22, depthWrite: false }), trail = new THREE.InstancedMesh(cubeG, tm, MAXC * 2); trail.frustumCulled = false; s.add(trail);
const spk = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }), 300); spk.frustumCulled = false; s.add(spk);
const fl = new THREE.PointLight(0xffb070, 0, 620, 2); s.add(fl);
const gc = document.createElement('canvas'); gc.width = gc.height = 128; { const g = gc.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,240,210,1)'); q.addColorStop(.25, 'rgba(255,170,80,.55)'); q.addColorStop(1, 'rgba(255,120,40,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }
const fs = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); s.add(fs);
const PAL = [[.98, .2, .32], [1, .55, .05], [1, .84, .1], [.25, .85, .3], [.05, .75, .95], [.3, .4, 1], [.7, .3, 1], [1, .3, .75], [1, .42, .2], [.15, .95, .7]];
const col = new THREE.Color(), o = new THREE.Object3D(), m4 = new THREE.Matrix4(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), mS = new THREE.Matrix4(), mR = new THREE.Matrix4(), e = new THREE.Euler(), qq = new THREE.Quaternion();
let data = null, sdata = null;
window.load = Promise.all([fetch('/frames.bin').then(x => x.arrayBuffer()), fetch('/sparks.bin').then(x => x.arrayBuffer())]).then(([a, b]) => { data = new Float32Array(a); sdata = new Float32Array(b); window.ready = true; });
const zero = new THREE.Matrix4().makeScale(0, 0, 0);
window.draw = f => {
  const F = M.frames[f], n = F.n, tb = F.tb, g = 1700; let p = F.off;
  // cubes
  let nt = 0;
  for (let i = 0; i < n; i++, p += 12) {
    const x = data[p], y = data[p + 1], z = data[p + 2], rr = data[p + 3], gen = data[p + 4], id = data[p + 5], rot = data[p + 6], age = data[p + 7], ax = data[p + 8], vx = data[p + 9], vy = data[p + 10];
    // a fresh half is squashed along the cut, then springs back to a cube
    const sp = age < .6 ? 1 - Math.exp(-age * 13) * Math.cos(age * 30) : 1, st = .42 + .58 * sp, sn = 1 + .28 * (1 - sp);
    e.set(.55 + id * .7, .45 + id * 1.3, rot); qq.setFromEuler(e); mR.makeRotationFromQuaternion(qq);
    mA.makeRotationZ(-ax); mB.makeRotationZ(ax); mS.makeScale(st, sn, 1);
    m4.makeScale(rr, rr, rr).premultiply(mR).premultiply(mB).premultiply(mS).premultiply(mA); m4.setPosition(X(x), Y(y), z); cubes.setMatrixAt(i, m4);
    if (id == 0) col.setRGB(1, .97, .92, THREE.SRGBColorSpace); else { const c = PAL[(gen - 1) % PAL.length]; col.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); }
    cubes.setColorAt(i, col);
    const spd = Math.hypot(vx, vy);
    if (spd > 13 && nt < MAXC * 2 - 2) for (const k of [.55, 1.1]) { m4.makeScale(rr * .92, rr * .92, rr * .92).premultiply(mR); m4.setPosition(X(x - vx * k), Y(y - vy * k), z - 2); trail.setMatrixAt(nt, m4); trail.setColorAt(nt, col); nt++; }
  }
  cubes.count = n; trail.count = nt; cubes.instanceMatrix.needsUpdate = true; cubes.instanceColor.needsUpdate = true;
  if (nt) { trail.instanceMatrix.needsUpdate = true; trail.instanceColor.needsUpdate = true; }
  // sparks: hot streaks along their velocity
  let q = F.soff; const ns = Math.min(300, F.ns);
  for (let i = 0; i < ns; i++, q += 6) { const vx = sdata[q + 3], vy = sdata[q + 4], b = sdata[q + 5], v = Math.hypot(vx, vy), L = Math.max(8, v / 30 * 1.6);
    o.position.set(X(sdata[q]), Y(sdata[q + 1]), sdata[q + 2]); o.rotation.set(0, 0, Math.atan2(-vy, vx)); o.scale.set(L * 1.3, 6, 6); o.updateMatrix(); spk.setMatrixAt(i, o.matrix);
    spk.setColorAt(i, col.setRGB(1.5 * b, .42 * b, .04 * b)); }
  spk.count = ns; spk.instanceMatrix.needsUpdate = true; if (ns) spk.instanceColor.needsUpdate = true;
  // flash of light at the cut
  fl.position.set(X(F.fx), Y(F.fy), 120); fl.intensity = F.flash * (F.phase == 2 ? 2.2e6 : 6e5);
  fs.position.set(X(F.fx), Y(F.fy), 90); const fsz = F.phase == 2 ? 1500 * Math.min(1, F.flash) : 300 * F.flash; fs.scale.set(fsz, fsz, 1); fs.material.opacity = Math.min(.85, F.flash * .8); fs.visible = F.flash > .02;
  // the saw: slides, spins, jolts on cuts, glows hot; the blast knocks it off and it comes back on the rewind
  const bt2 = F.btilt; saw.position.set(X(F.bx + F.jx) + 420 * bt2, Y(CY + F.jy) - .5 * g * .7 * bt2 * bt2, 10 + 900 * bt2);
  saw.rotation.set(-1.0 * bt2, .7 * bt2, 0); window.axle.visible = bt2 <= 0; window.blade.rotation.z = F.spin; window.rimMat.opacity = Math.min(.55, F.glow * .45);
  spot.target.position.set(X(F.bx) * .8, Y(CY) - 60, 0); spot.position.set(X(F.bx) * .4, 900, 1800);
  // crate: cracks spread at 25 / 50 / 75 %, boards bulge and creak, then everything bursts
  for (const b of boards) {
    const u = Math.max(0, Math.min(1, (F.crack - b.stage) / .14)), k = Math.round(u * b.segs);
    b.cm.geometry.setDrawRange(0, k * 36); b.gm.geometry.setDrawRange(0, k * 36); b.cm.visible = b.gm.visible = k > 0;
    const mid = b.isBack ? 0 : 1 - Math.abs((b.out[0] ? (b.c[1] - CY) / (HH + TH) : (b.c[0] - CX) / (HW + TH))) * .8;
    const bul = (b.isBack ? 0 : 30 * F.bulge * (.4 + mid)) + (k > 0 && !b.isBack ? 5 : 0);
    const t = tb; b.g.position.set(X(b.c[0] + b.out[0] * (bul + b.v * t)), Y(b.c[1] + b.out[1] * (bul + b.v * t) + .5 * g * t * t), b.z + b.vz * t);
    b.g.rotation.set(b.w[0] * t, b.w[1] * t, b.w[2] * t + (b.isBack ? 0 : .03 * F.bulge * (b.out[0] - b.out[1]) * (b.c[0] + b.c[1] > 1580 ? 1 : -1)));
  }
  leak.opacity = Math.min(1, .25 + .6 * Math.max(0, F.crack - .25)) * (tb > 0 ? Math.max(0, 1 - tb * 6) : 1);
  for (const b of brk) { const t = tb; b.m.position.set(X(b.c[0] + (b.c[0] < CX ? -TH / 2 : TH / 2) + b.v[0] * t), Y(b.c[1] + (b.c[1] < CY ? -TH / 2 : TH / 2) + b.v[1] * t + .5 * g * t * t), ZD / 2 + 4 + b.vz * t); b.m.rotation.set(3 * t, 4 * t, 5 * t); }
  for (const [mm, y0] of [[slot, Y(CY)], [lipA, Y(CY) + 31], [lipB, Y(CY) - 31]]) { mm.position.y = y0 - .5 * g * tb * tb - 150 * tb; mm.position.z = (mm === slot ? -ZD / 2 + 8 : -ZD / 2 + 11) + 700 * tb; mm.rotation.set(.8 * tb, 0, .5 * tb); }
  for (let i = 0; i < NSP; i++) { const a = sp[i], t = tb;
    if (t <= 0) { spl.setMatrixAt(i, zero); continue; }
    o.position.set(X(a.c[0] + a.n[0] * a.v * t - a.n[1] * a.vt * t), Y(a.c[1] + a.n[1] * a.v * t + a.n[0] * a.vt * t + .5 * g * t * t), a.vz * t); o.rotation.set(a.w[0] * t, a.w[1] * t, a.w[2] * t); o.scale.set(a.l, a.t, a.t * .8); o.updateMatrix(); spl.setMatrixAt(i, o.matrix); }
  spl.instanceMatrix.needsUpdate = true;
  // camera: slow push-in as the count climbs, kicks on hits, snap back at the burst
  cam.position.set(F.kx + (F.bx - 540) * .03, -F.ky - 40 * (F.push - 1), D / F.push); cam.lookAt(F.kx * .6 + (F.bx - 540) * .03, -F.ky * .6 - 40 * (F.push - 1), 0);
  r.render(s, cam);
};
window.grab = f => { window.draw(f); return r.domElement.toDataURL('image/jpeg', .94); };
