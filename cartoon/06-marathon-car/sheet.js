const p=require('/tmp/tops/node_modules/puppeteer-core'),fs=require('fs');(async()=>{const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));await g.setViewport({width:2000,height:2000});
const s=fs.readFileSync('art.js','utf8').split('if(typeof module')[0];await g.setContent('<body style="margin:0"><svg id=a width=2000 height=2000></svg></body>');
await g.addScriptTag({content:s+`;document.getElementById('a').innerHTML=draw([FR(0,0,2000,2000,C.sky),FR(0,1400,2000,700,C.dust),
at(front(H.fred,V.fred,{m:2}),140,330,.85),at(runner(H.fred,V.fred,0.4,{m:2}),420,330,.85),at(front(H.hicks,V.hicks,{}),700,330,.85),at(runner(H.hicks,V.hicks,2,{}),960,330,.85),at(front(H.felix,V.felix,{sleeve:1}),1240,330,.85),
at([trouser(),suit(C.leaf,1.15),at(H.bert({}),0,-20)],1500,330,.75),at([trouser(),suit(C.blue),at(H.ned({}),0,-20)],1740,330,.75),at([suit(C.dust),at(H.shout({}),0,-20)],1900,330,.6),
at(car(0.3,{back:lounge(),driver:driver()}),520,1480,1),at(dangling(),520,1480,1),
at([P('-60,0 60,0 150,420 -150,420',C.blue,9),at(H.alice({}),0,-20)],1200,1180,.9),[0,1,2,3,4].map(i=>at(bystander(i,i%3),1380+i*135,1180,.6)),
at(H.driver({soot:1}),1120,1850,.8),bottle(1300,1800,1),at(rat({up:1}),1480,1930,.8),apple(1650,1800,1,{rot:1,worm:1}),medal(1760,1800,1),wreath(1900,1800,.9),tree(140,1980,.45),ferris(480,1740,160,.2),stadium(860,1900,.35)])`});
await g.screenshot({path:'/tmp/w/sheet.png'});await b.close()})()
