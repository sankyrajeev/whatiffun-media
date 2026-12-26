// node render.mjs still t1,t2 | node render.mjs all START STEP    (three + puppeteer-core in $NM)
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const NM=process.env.NM||'/tmp/tops/node_modules', OUT=process.env.OUT||'/tmp/clock'; fs.mkdirSync(OUT,{recursive:true});
const pp=createRequire(NM+'/x.js')('puppeteer-core'); const here=path.dirname(new URL(import.meta.url).pathname);
const P=JSON.parse(fs.readFileSync(OUT+'/meta.json'));
const srv=http.createServer((q,a)=>{const u=q.url; if(u=='/'){a.setHeader('content-type','text/html');return a.end(`<body style="margin:0"><script>window.META=${JSON.stringify(P)}</script><script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js","three/addons/":"/nm/three/examples/jsm/"}}</script><script type="module" src="/scene.js"></script>`);}
 if(u=='/frames.bin'||u=='/sparks.bin')return a.end(fs.readFileSync(OUT+u)); const f=u.startsWith('/nm/')?NM+u.slice(3):here+u; if(!fs.existsSync(f)){a.statusCode=404;return a.end();} a.setHeader('content-type','text/javascript');a.end(fs.readFileSync(f));}).listen(0);
const b=await pp.launch({executablePath:'/usr/bin/google-chrome',headless:'new',protocolTimeout:600000,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); pg.on('console',m=>/error/i.test(m.type())&&console.log(m.text())); pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto('http://localhost:'+srv.address().port); await pg.waitForFunction('window.ready',{timeout:120000});
const save=async(t,f)=>{const d=await pg.evaluate(t=>window.grab(t),t);fs.writeFileSync(f+'.tmp',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(f+'.tmp',f);};
const [,,mode,a1,a2]=process.argv, N=P.frames.length;
if(mode=='still') for(const t of a1.split(',').map(Number)){const T=Date.now();await save(t,`${OUT}/S_${t}.jpg`);console.log(t,Date.now()-T,'ms');}
else for(let f=+a1;f<N;f+=+a2){const fn=`${OUT}/f_${String(f).padStart(4,'0')}.jpg`;if(f>=+(process.env.FROM??1e9)||!fs.existsSync(fn))await save(f,fn);}
await b.close();srv.close();
