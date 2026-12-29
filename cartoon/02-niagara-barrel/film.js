const p=require('/tmp/tops/node_modules/puppeteer-core'),fs=require('fs');const[,,a,b,step,dir,scale]=process.argv;(async()=>{const br=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--autoplay-policy=no-user-gesture-required'],protocolTimeout:600000});const g=await br.newPage();g.on('pageerror',e=>console.log('ERR',e.message));
await g.setViewport({width:1080,height:1920,deviceScaleFactor:+scale||1});await g.goto('file:///home/claude/whatiffun-media/cartoon/02-niagara-barrel/cartoon.html');await g.evaluate(()=>document.fonts.ready);await g.evaluate(()=>document.getElementById('play').hidden=true);fs.mkdirSync(dir,{recursive:true});
if(dir.endsWith('wav')){const w=await g.evaluate(()=>film.wav());fs.writeFileSync(dir+'/a.raw',Buffer.from(Int16Array.from(w).buffer))}
else for(let f=+a;f<+b;f+=+step){await g.evaluate(f=>film.show(f),f);await g.screenshot({path:`${dir}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}
await br.close()})()
