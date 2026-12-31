const p=require('/tmp/tops/node_modules/puppeteer-core'),fs=require('fs');(async()=>{const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));await g.setViewport({width:2000,height:2000});
const s=fs.readFileSync('art.js','utf8').split('if(typeof module')[0];await g.setContent('<body style="margin:0"><svg id=a width=2000 height=2000></svg></body>');
await g.addScriptTag({content:s+`;document.getElementById('a').innerHTML=draw([FR(0,0,2000,2000,C.slate),FR(0,1300,2000,700,C.night),
at(man({mouth:2}),200,320,.85),at(flail(.4),620,360,.85),at(manS({sock:1,lh:'point'}),980,320,.85),at([coat(),at(H.thin({mouth:1,shut:1}),0,-20)],1300,320,.8),at([coat(C.slate,1.15),at(H.wide({}),0,-20)],1700,320,.8),at(H.thinS({mouth:1}),1300,1200,.8),
at(H.nick.front({mouth:4,big:1}),1560,1240,.8),at(H.nick.front({mouth:5,lid:.4,hurt:1}),1800,1240,.8),
bomber(560,1500,.7,0,.3,{fire:1}),at(turret(0,at([torso(),at(H.nick.front({}),0,-14)],0,60,1.2)),1500,1650,.6),at(guns(1,1),1500,1650,.6),pack(150,1800,.8),pack(400,1800,.8,0,1),chute(650,1800,.7),pine(850,1950,1),flames(950,1990,200,200,.3)])`});
await g.screenshot({path:'/home/claude/ref/sheet.png'});await b.close()})()
