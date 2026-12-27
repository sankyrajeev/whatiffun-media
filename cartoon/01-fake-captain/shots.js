// 22 shots, cut to the voice. Every draw(t) returns a 1080x1920 display list; t = 0..1 drives the one moving thing.
const HP=(x,y,a,b,u=125,l=115)=>[x+Math.sin(rad(a))*u+Math.sin(rad(b))*l,y+Math.cos(rad(a))*u+Math.cos(rad(b))*l];
const wleg=(f,r,hip=-380,x=0)=>T(T([boot(0,1),leg(0,f,-400,36)],{y:-hip}),{y:hip,x,r});
const coat=q=>{const b=B.captain.front(q||{});return[b[3].slice(1),b[4].slice(1),...b.slice(5,-1)]};
const unarmed=q=>{const b=B.soldier.front(q);return[...b.filter((_,i)=>i!=5&&i!=6),b[6]]};
const march=(k,p)=>k=='captain'?[wleg(C.ink,-p),wleg(C.ink,p),...B.captain.side({a:70*p+4,b:70*p+34}).slice(2)]:[wleg(C.stone,-p,-360),wleg(C.stone,p,-360),...B.soldier.side({}).slice(5)];
const bg=(f)=>FR(-200,-200,1500,2400,f);
const wall=(w,f,y)=>[bg(w),P([[-60,y],[1140,y],[1140,2100],[-60,2100]],f,9)];
const fly=(x,y,s,r)=>T([L('0,0 -6,60 4,120',7,1),P('-4,60 -34,44 -30,74',C.stone,4),P('-30,-10 -34,-44 -8,-60 24,-52 34,-20 16,10 -14,12',C.red,6),L('-14,-30 6,-42 18,-22 0,-10',5,1)],{x,y,s,r});
const mug=()=>[P('70,-150 150,-140 156,-10 74,10 72,-26 122,-34 118,-108 72,-116',C.stone,8),P('-80,-190 80,-190 72,60 -72,60',C.yellow,9),K('44,-190 80,-190 72,60 40,60'),L('-44,-120 -40,20',9),L('0,-120 2,20',9),S('-96,-190 -100,-236 -60,-262 -20,-248 16,-276 62,-256 100,-232 92,-184 40,-170 10,-150 -30,-172 -66,-160',C.paper,8)];
const coin=(x,y,w=46)=>[P([[x-w,y],[x+w,y],[x+w,y+20],[x-w,y+20]],C.yellow,6)];
const crown=(x,y,n)=>Array.from({length:n},(_,i)=>coin(x+(i%2)*4,y-i*21));
const post=(x,y)=>[P([[x-14,y],[x+14,y],[x+10,y-980],[x-10,y-980]],C.ink,4),P([[x-70,y+8],[x+70,y+8],[x+50,y-24],[x-50,y-24]],C.ink,4),P([[x-110,y-900],[x+110,y-900],[x+112,y-880],[x-112,y-880]],C.brown,6)];
const bars=(f,xs,w=34)=>xs.map(x=>[P([[x-w/2,-60],[x+w/2,-60],[x+w/2,2000],[x-w/2,2000]],f,7),line([[x-w*.16,-40],[x-w*.16,1960]],6,C.stone)]);
const clock=(x,y,r,h,m,rim=C.brown)=>[O(x,y,r*1.18,r*1.18,rim,9),{...F(ell(x,y,r,r,36),C.paper)},...Array.from({length:12},(_,i)=>L([[x+r*.8*Math.sin(i*.5236),y-r*.8*Math.cos(i*.5236)],[x+r*.94*Math.sin(i*.5236),y-r*.94*Math.cos(i*.5236)]],r*.06)),K([[x-6,y],[x+6,y],[x+Math.sin(h)*r*.5,y-Math.cos(h)*r*.5]]),K([[x-5,y],[x+5,y+4],[x+Math.sin(m)*r*.78,y-Math.cos(m)*r*.78]]),O(x,y,r*.07,r*.07,C.red,3)];
const E=(x,k,o={})=>({...o,d:x,k});
const SHOTS=[
{a:0,line:'A shoemaker is arresting the mayor.',f:'Close-up',cam:'Slow push-in',mv:'The captain leans in, nose to nose',d:'Captain against mayor, noses almost touching. You know at once who is in charge.',
 draw:t=>[bg(C.red),K('-20,1000 1100,420 1100,1940 -20,1940'),T(B.mayor.side({look:.8,lid:0,br:-14}),{x:940,y:2930,s:2.9,sx:-1}),T(B.captain.side({look:.8,lid:.38,br:9}),{x:40+40*t,y:3020,s:2.9})]},
{a:2.44,still:0.12,line:"His name is Wilhelm Voigt. He's fifty-seven,",f:'Medium',cam:'Static',mv:'The hammer comes down',d:'The real man: an old shoemaker, mending a boot by a small window.',
 draw:t=>{const a=52-14*t,b=150-72*t,h=HP(-14,-590,a,b);const v=[...B.voigt.side({a,b,look:.7}),];return[bg(C.stone),R(640,250,300,380,C.yellow,9),R(780,250,20,380,C.paper,6),R(640,430,300,20,C.paper,6),R(615,630,350,28,C.paper,7),
  R(60,330,420,26,C.brown,7),T([boot(0,1)],{x:140,y:330,s:1.1}),T([boot(0,1)],{x:270,y:330,s:1.1}),K('60,356 480,356 520,400 100,400'),
  T([v,T([P('-9,-70 9,-70 9,96 -9,96',C.brown,6),P('-62,-118 42,-118 42,-66 -44,-66',C.stone,6)],{x:h[0]+6,y:h[1]-10,r:1.2*t-.15})],{x:380,y:1980,s:1.55}),
  P('-40,1390 1120,1390 1120,1450 -40,1450',C.brown,10),FR(-40,1455,1200,600,C.ink),T([P('-34,0 34,0 26,-120 -26,-120',C.stone,7),T([boot(0,1)],{y:-104,x:-10,s:1.35,r:0})],{x:790,y:1392,s:1.2}),P('120,1392 250,1392 240,1352 130,1352',C.yellow,7)]}},
{a:5.48,still:0,line:'broke, and just out of prison.',f:'Wide',cam:'Pan right',mv:'He trudges out of the gate',d:'A giant black prison. One tiny man walks out with nothing.',
 draw:t=>{const p=.3-.6*t,v=[wleg(C.stone,-p),wleg(C.stone,p),...B.voigt.side({a:-10,b:6,b2:0}).slice(5)];return[bg(C.yellow),{...F(ell(890,560,130,130,44),C.paper)},P('-40,180 640,240 640,1330 -40,1400',C.ink,8),
  ...[0,1,2,3].flatMap(i=>[0,1,2].map(j=>{const x=50+i*140,y=370+j*200;return[FR(x,y,64,92,C.stone),FR(x+18,y,8,92,C.ink),FR(x+40,y,8,92,C.ink)]})),P('330,1376 330,1060 400,990 480,990 550,1060 550,1352',C.stone,9),K('352,1374 352,1074 408,1012 472,1012 528,1070 528,1354'),P('528,1354 528,1070 610,1110 610,1400',C.brown,7),
  P('-40,1395 640,1325 1120,1325 1120,2000 -40,2000',C.stone,9),T(shadow(v,1.3,-.16),{x:760,y:1500,s:.62}),T(v,{x:760,y:1500,s:.62})]}},
{a:7.68,still:0.6,line:'Police keep throwing him out of town.',f:'Wide',cam:'Static',mv:'He tumbles through the air',d:'A huge policeman’s arm shoves him past the edge of town.',
 draw:t=>{return[bg(C.paper),P('-40,1300 300,1180 700,1240 1120,1150 1120,2000 -40,2000',C.stone,9),P('-40,1250 -40,1020 60,960 160,1020 160,1230',C.brown,7),P('160,1230 160,1060 240,1000 320,1070 320,1200',C.ink,7),
  T([P('-14,0 14,0 14,-420 -14,-420',C.brown,7),P('-150,-400 90,-420 150,-360 90,-300 -150,-300',C.yellow,8),L('-110,-376 70,-388',9),L('-110,-340 40,-348',9)],{x:900,y:1720}),
  K('300,1480 720,1410 770,1455 370,1540'),T([boot(-26,1),T([leg(0,C.stone)],{r:0}),...B.voigt.side({a:118,b:150,h:'open',lid:.05}).slice(3)],{x:290+70*t,y:1190-50*t,s:.78,r:.95+.5*t}),
  T(arm(0,0,84,82,{f:C.blue,cuff:C.yellow,glove:C.paper,u:300,l:200,w:88,hand:'open',cw:11,hs:3}).flat().map(i=>i),{x:-170+40*t,y:900}),
  L('330,760 450,700',9),L('350,860 470,850',9),L('330,980 440,1020',9)]}},
{a:10.0,line:"So he buys a captain's uniform. Second-hand.",f:'Medium',cam:'Slow push-in',mv:'The price tag swings',d:'In a dark junk shop, one bright uniform. He can’t stop looking.',
 draw:t=>[...wall(C.ink,C.brown,1500),F('420,-20 860,-20 1060,1500 250,1500',C.yellow),T(shadow(coat(),.7,-.1),{x:660,y:1620,s:1.25}),L('655,-20 655,330',10),L('520,470 655,330 800,470',12),
  T([coat({la:-8,lb:0,ra:8,rb:0})],{x:660,y:1330,s:1.28}),T(cap.front(),{x:660,y:440,s:1.1}),
  T([L('0,0 4,80',6),P('-52,80 40,70 60,110 50,200 -46,204',C.paper,7),O(6,100,8,8,C.ink,2),L('-26,136 34,130',7),L('-26,166 20,162',7)],{x:770,y:900,s:1.15,r:.35-.7*t}),
  T(B.voigt.side({lid:.05,br:-9,look:.7,a:30,b:50}),{x:130,y:2420,s:1.85})]},
{a:13.14,line:'Berlin, 1906.',f:'Wide',cam:'Slow push-in',mv:'His long shadow creeps towards us',d:'Empty street at low sun. The new captain appears.',
 draw:t=>{const v=B.captain.front({});return[BG.street(),T(shadow(v,.12,-.42-.25*t),{x:560,y:1500,s:.62}),T(v,{x:560,y:1500,s:.62})]}},
{a:15.2,line:'He walks up to real soldiers. "Follow me."',f:'Medium',cam:'Pan right',mv:'His arm snaps out to point',d:'He gives an order as if he has done it all his life.',
 draw:t=>[...wall(C.yellow,C.stone,1330),P('-40,1330 -40,300 260,380 260,1330',C.brown,9),P('700,1330 700,120 1120,60 1120,1330',C.brown,9),K('860,1330 860,96 1120,60 1120,1330'),R(740,300,90,190,C.ink,6),R(740,640,90,190,C.ink,6),
  T(B.soldier.front({look:-.9}),{x:930,y:1690,s:.98}),T(B.soldier.front({look:-.9}),{x:690,y:1760,s:1.05}),
  T(B.captain.side({a:20+62*t,b:30+58*t,h:'point',hs:1.55,br:9}),{x:250,y:2000,s:1.3})]},
{a:18.24,line:'They do. Nobody asks who he is.',f:'Extreme close-up',cam:'Pan left',mv:'Their eyes slide sideways',d:'Three blank faces. Nobody dares to ask.',
 draw:t=>[bg(C.paper),...[[1060,2.7],[20,2.7],[540,3.15]].map(([x,s],i)=>T(B.soldier.front({look:.95-1.9*t,lid:i==2?.0:.12}),{x,y:830+780*s+(i==2?0:-50),s}))]},
{a:20.9,still:0,line:'He takes ten men to the town of Köpenick.',f:'Wide',cam:'Pan right',mv:'Legs march in step',d:'One fake captain, ten real soldiers, one low sun.',
 draw:t=>{const p=.42*Math.cos(t*3.1416);const o=[bg(C.yellow),{...F(ell(540,860,430,430,60),C.paper)},P('-40,1180 200,1110 520,1160 860,1090 1120,1150 1120,1300 -40,1300',C.brown,7),P('-40,1290 1120,1250 1120,2000 -40,2000',C.stone,9)];
  const men=[];for(let i=0;i<10;i++)men.push([i%2?1262:1330,62+i*80,i%2?.40:.45,'soldier']);men.sort((a,b)=>a[0]-b[0]);men.push([1345,970,.52,'captain']);
  men.forEach(([y,x,s,k])=>{const m=march(k,p);o.push(T(shadow(m,-.35,-.42),{x,y,s}),T(m,{x,y,s}))});return o}},
{a:23.2,line:'On the way, he buys them beer.',f:'Close-up',cam:'Static',mv:'Mugs crash together, foam flies',d:'A quick stop. The captain is paying.',
 draw:t=>[bg(C.brown),P('-40,-20 1120,-20 1120,420 -40,520',C.ink,8),{...F(ell(540,740,330,330,50),C.yellow)},
  P('-60,1520 170,1090 300,1190 120,1700 -60,1800',C.blue,11),K('250,1160 300,1190 120,1700 60,1720'),P('150,1100 250,1000 350,1090 280,1210',C.red,10),P('1140,1520 910,1090 780,1190 960,1700 1140,1800',C.blue,11),K('830,1160 780,1190 960,1700 1020,1720'),P('930,1100 830,1000 730,1090 800,1210',C.red,10),
  T(mug(),{x:360+30*t,y:1010,s:1.45,r:.2,sx:-1}),T(mug(),{x:720-30*t,y:1010,s:1.45,r:-.2}),
  ...[[412,1210,-1,C.skin],[668,1210,1,C.paper]].map(([x,y,m,g])=>T([P('-90,-66 70,-80 92,-40 86,86 -70,92 -100,20',g,9),L('-84,-26 70,-36',6),L('-90,14 80,6',6),L('-80,52 80,46',6)],{x:x-(m>0?-30:30),y:y-130,sx:m,s:1.05})),
  ...[[540,440,30],[470,360,20],[620,350,24],[400,470,18],[690,460,18],[545,270,16]].map(([x,y,r],i)=>O(x+(x-540)*.5*t,y-60*t,r,r*1.15,C.paper,7)),L('540,560 540,490',9),L('470,580 430,520',9),L('612,580 654,520',9)]},
{a:25.1,line:'They seize the town hall.',f:'Wide',cam:'Slow push-in',mv:'The big doors swing open',d:'Guards on both sides, a black shape in the doorway.',
 draw:t=>{const v=B.captain.front({});return[T([BG.hall(),F('326,1420 326,1242 348,1200 390,1180 432,1200 454,1242 454,1420',C.yellow),T(v.flat(9).map(i=>i.c?{...i,f:C.ink}:i),{x:390,y:1420,s:.215}),P([[322,1420],[322,1236],[322-46*t,1212],[322-46*t,1440]],C.brown,5),P([[458,1420],[458,1236],[458+46*t,1212],[458+46*t,1440]],C.brown,5)],{s:1.75,x:-142,y:-1130}),
  ...[150,930].map(x=>[T(shadow(B.soldier.front({}),.5,.12),{x,y:1610,s:.82}),T(B.soldier.front({}),{x,y:1610,s:.82})])]}},
{a:27.0,line:'"Mayor, you are under arrest."',f:'Close-up',cam:'Slow push-in',mv:'His monocle pops off',d:'The mayor’s jaw drops as a white glove points at him.',
 draw:t=>[bg(C.stone),K('-20,-20 330,-20 90,1940 -20,1940'),T(B.mayor.front({look:-.7,lid:-.0,b:-16,mono:[60*t+14,-50-60*t]}),{x:600,y:2660,s:2.6}),
  T(arm(0,0,80,84,{f:C.blue,cuff:C.red,glove:C.paper,u:200,l:190,w:66,hand:'point',cw:10,hs:2.5}),{x:-240,y:1080,s:1})]},
{a:29.2,line:'He orders the post office: no calls to Berlin.',f:'Medium',cam:'Static',mv:'The clerk yanks out a cable',d:'A nervous clerk pulls the plug. The captain’s shadow is on the wall.',
 draw:t=>{const a=70,b=120-20*t,q=HP(72,-640,a,b,140,130),S0=1.3,X=400,Y=2010;const h=[X+q[0]*S0,Y+q[1]*S0];return[bg(C.stone),T(B.captain.side({}).flat(9).filter(i=>i.c).map(i=>({...i,w:0,f:C.ink})),{x:120,y:1900,s:1.75}),R(640,300,400,820,C.brown,10),K('1000,310 1040,300 1040,1120 1000,1110'),...[0,1,2,3,4].flatMap(j=>[0,1,2].map(i=>O(710+i*110,390+j*110,22,22,(i+j)%4?C.ink:C.yellow,6))),
  L([[820,610],[900,860],[760,1060],[690,1240]],13,1),L([[930,500],[985,800],[880,1010],[850,1240]],13,1),P('600,1200 1100,1200 1100,1260 600,1260',C.brown,9),FR(600,1264,520,800,C.ink),
  L([[h[0],h[1]],[h[0]+70,h[1]+190],[h[0]+10,h[1]+320],[700,1210]],13,1),T(B.clerk.front({ra:a,rb:b,look:-.9,lid:0,mouth:1}),{x:X,y:Y,s:S0}),T([P('-16,-70 16,-70 16,10 -16,10',C.red,7),P('-7,-110 7,-110 7,-70 -7,-70',C.yellow,5)],{x:h[0]+16,y:h[1]-46,r:.5,s:1.3}),L([[h[0]+80,h[1]-160],[h[0]+110,h[1]-200]],9),L([[h[0]+120,h[1]-100],[h[0]+165,h[1]-110]],9)]}},
{a:32.56,line:"Then he takes the town's money. Four thousand marks.",f:'Close-up',cam:'Slow push-in',mv:'The white glove closes on the coins',d:'Inside the town safe: gold coins, notes and one greedy hand.',
 draw:t=>[bg(C.stone),P('60,180 1020,180 1020,1420 60,1420',C.ink,10),{...P('110,230 970,230 970,1370 110,1370',null,12),lc:C.stone},P('-40,120 90,170 90,1430 -40,1500',C.stone,10),FR(170,800,740,26,C.brown),FR(170,1290,740,26,C.brown),
  P('200,800 200,700 430,700 430,800',C.paper,7),P('206,700 206,640 424,640 424,700',C.paper,7),R(290,636,50,166,C.red,6),crown(560,776,7),crown(670,776,11),crown(800,776,5),crown(250,1266,8),crown(370,1266,14),crown(490,1266,10),crown(610,1266,13),crown(730,1266,6),
  T([P('0,-60 260,-110 700,-60 700,200 260,150 0,90',C.blue,11),K('260,100 700,110 700,200 260,150'),P('-90,-76 20,-84 20,104 -90,96',C.red,10),P('-90,-66 -200,-96 -300,-60 -330,0 -300,20 -238,-14 -300,40 -290,72 -222,40 -270,92 -240,110 -170,70 -90,86',C.paper,10),L('-238,-14 -180,-26',7),L('-222,40 -170,26',7)],{x:880-60*t,y:1050})]},
{a:36.16,still:0.82,line:"He even signs a receipt. With his old prison boss's name.",f:'Extreme close-up',cam:'Pan right',mv:'The signature writes itself',d:'Pen on paper. A stolen name, signed with a flourish.',
 draw:t=>{const sig=[[[150,960],[180,1040],[215,955]],[[245,1040],[250,1042]],[[300,1050],[330,900],[375,1010],[430,890],[445,1050]],[[520,990],[480,985],[470,1035],[505,1045],[525,990],[530,1045],[560,1020],[600,890],[585,880],[570,1040],[600,1040],[625,985],[675,985],[625,1045],[680,1040],[735,990],[700,985],[690,1035],[720,1045],[742,990],[748,1045],[775,1010],[810,890],[795,880],[782,1050],[805,995],[828,1045],[850,1000],[852,1050],[872,995],[895,1000],[892,1050],[940,1020]]];
  const all=sig.flat(),N=Math.max(2,Math.round(all.length*t));let c=0,o=[],end=all[0];sig.forEach(s=>{const k=s.slice(0,Math.max(0,N-c));c+=s.length;if(k.length>1)o.push(L(k,13,k.length>3));if(k.length)end=k[k.length-1]});
  return[bg(C.brown),K('80,1500 1000,1420 1120,1560 1120,1700 200,1700'),P('40,240 1000,160 1060,1440 100,1520',C.paper,10),L('180,420 700,380',14),L('180,500 860,450',9),L('180,570 820,520',9),L('190,640 560,612',9),O(860,640,92,92,C.red,9),O(860,640,58,58,C.paper,6),K('860,596 880,640 860,690 840,640'),L('150,1110 960,1070',7),...o,
   T([P('0,0 26,-60 60,-46 34,16',C.yellow,6),P('26,-60 60,-46 250,-430 210,-450',C.ink,7),P('70,-190 190,-270 330,-220 420,-60 360,60 210,60 110,-20',C.paper,10),L('110,-150 200,-120 250,-40',7),L('90,-90 180,-60 210,10',7),P('330,-230 480,-190 470,60 350,80',C.red,10),P('470,-200 800,-160 800,260 450,70',C.blue,11)],{x:end[0],y:end[1],s:1.05})]}},
{a:39.98,still:1,line:'"Stay here," he tells the soldiers.',f:'Medium',cam:'Slow push-in',mv:'His flat palm goes up',d:'One raised glove is enough to freeze them all.',
 draw:t=>[...wall(C.stone,C.brown,1400),R(80,140,240,520,C.yellow,9),R(190,140,20,520,C.paper,5),R(760,140,240,520,C.yellow,9),R(870,140,20,520,C.paper,5),T(B.soldier.front({look:.7}),{x:300,y:1600,s:.92}),T(B.soldier.front({look:.7}),{x:80,y:1670,s:1.02}),
  T(B.captain.front({ra:100+40*t,rb:176,rh:'open',hs:1.6,b:8}),{x:590,y:2130,s:1.5})]},
{a:42.2,line:'"Half an hour." They don\'t move.',f:'Wide',cam:'Static',mv:'A spider drops down on its thread',d:'Nobody moves. A spider starts building a home.',
 draw:t=>{const o=[...wall(C.paper,C.brown,1420),P('-40,1240 1120,1240 1120,1420 -40,1420',C.stone,8),clock(540,330,120,.02+4*.5236,3.1416)];[130,403,677,950].forEach((x,i)=>{const v=B.soldier.front({lid:i==1?.3:.0});o.push(T(shadow(v,.8,.14),{x,y:1580,s:.86}),T(v,{x,y:1580,s:.86}))});
  const y=850+190*t;o.push(L([[475,700],[540,775],[610,715]],4,1),L([[455,740],[540,840],[625,750]],4,1),L([[540,775],[540,840]],4),L([[540,840],[540,y]],5),T([...[-1,1].flatMap(m=>[-24,-6,12,28].map(q=>L([[0,q*.4],[m*34,q-14],[m*50,q+16]],5))),O(0,0,20,24,C.ink,3),O(0,-24,12,12,C.red,4)],{x:540,y:y+20,s:1.3}));return o}},
{a:44.28,still:0.6,line:'He walks to the station, changes his clothes, and vanishes.',f:'Wide',cam:'Pan left',mv:'Steam rolls out as the train leaves',d:'The uniform is left on a hook. His face is in the train window.',
 draw:t=>{const sm=(x,y,s)=>T([S('-120,40 -150,-20 -90,-80 -20,-70 30,-120 110,-90 130,-20 170,20 110,70 0,60',C.paper,9)],{x,y,s});return[bg(C.yellow),P('-40,60 1120,60 1120,190 -40,240',C.ink,8),P('-40,640 1120,560 1120,1330 -40,1330',C.brown,10),FR(-40,1180,1200,40,C.yellow),P('-40,600 1120,520 1120,600 -40,680',C.ink,7),
  P('520,760 860,745 860,1080 520,1080',C.paper,9),P('545,785 835,772 835,1055 545,1055',C.ink,6),T([K('-140,0 0,0')].slice(1),{}),{t:1,p:[],w:0},T(at(H.voigt.side({look:.5,lid:.3}),0,0),{x:680,y:1050,s:1.02}),P('520,1055 860,1055 860,1085 520,1085',C.paper,7),P('940,745 1120,735 1120,1080 940,1080',C.ink,8),
  P('-40,1330 1120,1330 1120,2000 -40,2000',C.stone,9),FR(-40,1350,1200,26,C.paper),sm(820-90*t,420,1.5),sm(560-120*t,380,1.1),sm(1000-60*t,1250,1.05),
  T(shadow(coat(),.9,-.12),{x:270,y:1640,s:.9}),T(post(0,0),{x:270,y:1640,s:1.12}),T(coat({la:-4,lb:0,ra:4,rb:0}),{x:270,y:1600,s:1.12}),T(cap.front(),{x:270,y:800,s:.98,r:-.2})]}},
{a:48.1,line:'Ten days later, an old cellmate turns him in.',f:'Close-up',cam:'Slow push-in',mv:'His eyes dart to the side',d:'An old prison friend can’t keep his mouth shut.',
 draw:t=>[bg(C.yellow),K('0,-20 130,-20 330,1940 200,1940'),K('300,-20 430,-20 630,1940 500,1940'),K('600,-20 730,-20 930,1940 800,1940'),K('900,-20 1030,-20 1230,1940 1100,1940'),
  T(B.mate.front({look:.95-1.8*t,lid:.3}),{x:510,y:2520,s:2.35}),T([P('60,330 330,250 420,700 150,760',C.stone,11),K('290,262 330,250 420,700 370,712'),P('-20,20 10,-190 60,-200 70,-40 90,-220 140,-216 136,-40 172,-200 218,-186 200,-20 240,-130 280,-110 260,80 300,270 90,330',C.skin,10),L('60,60 170,90 210,190',7,1)],{x:700,y:1370,s:.95,r:-.42})]},
{a:51.3,line:'Four years in prison. But the public loves him.',f:'Medium',cam:'Static',mv:'Roses fly in from the crowd',d:'He is behind bars, but the crowd outside is cheering.',
 draw:t=>[bg(C.stone),R(180,170,720,980,C.ink,12),{raw:0,p:[],w:0},T(B.voigt.front({lid:.2,b:-6}),{x:540,y:2060,s:1.62}).filter(i=>i.p.length&&Math.min(...i.p.map(a=>a[1]))<1140),bars(C.ink,[270,405,675,810],36).flat(9).map(i=>({...i,p:i.p.map(([x,y])=>[x,Math.max(180,Math.min(1140,y))])})),
  P('140,1130 940,1130 960,1200 120,1200',C.paper,9),FR(-40,1206,1200,900,C.stone),L('60,300 150,304',7),L('930,520 1030,524',7),L('50,760 140,764',7),L('940,960 1020,964',7),
  ...[[60,1930,160,176,C.brown,'open'],[300,1960,176,186,C.blue,'open'],[560,1950,184,172,C.red,'fist'],[800,1960,188,176,C.ink,'open'],[1010,1930,196,184,C.brown,'open']].map(([x,y,a,b,f,h])=>T(arm(0,0,a,b,{f,cuff:C.paper,u:300,l:230,w:62,hand:h,cw:10,hs:2.1}),{x,y})),
  fly(200+60*t,1010-120*t,1.25,.5),fly(850-60*t,980-150*t,1.35,-.6),fly(560,1230-90*t,1.15,.15),fly(700,1120,1.1,1.45)]},
{a:54.12,line:'The Kaiser sets him free early.',f:'Close-up',cam:'Slow push-in',mv:'His moustache tips twitch up',d:'The Kaiser holds up a pardon with a red seal.',
 draw:t=>[bg(C.blue),K('820,-20 1100,-20 1100,1940 980,1940'),T(B.kaiser.front({look:.4,b:-6*t,lid:.1}),{x:440,y:2640,s:2.35}),
  T([P('-190,-250 180,-280 210,220 -170,250',C.paper,10),L('-130,-180 120,-200',11),L('-130,-110 130,-128',7),L('-130,-60 120,-78',7),L('-126,-10 60,-24',7),P('70,110 50,230 90,200 120,240 130,110',C.red,7),O(96,90,54,54,C.red,8),P('-196,140 -120,120 -96,170 -110,210 -196,230',C.paper,8),L('-190,180 -120,172',6)],{x:810,y:1330,r:.06,s:1.15}),
 ]},
{a:56.05,still:1,line:'They never obeyed the man. They obeyed the coat.',f:'Medium',cam:'Slow push-in',mv:'The soldiers’ hands snap up to salute',d:'Nobody inside the uniform. They salute it anyway.',
 draw:t=>{const s={la:-150*t-6*(1-t),lb:146*t+4*(1-t),lh:'open',hs:1.05};return[bg(C.yellow),{...F(ell(540,700,400,400,60),C.paper)},P('-40,1330 1120,1330 1120,2000 -40,2000',C.stone,9),T(shadow(coat(),.2,-.3),{x:540,y:1560,s:1.1}),
  ...[-1,1].map(m=>{const v=unarmed({...s,look:m>0?-.9:.9});return[T(shadow(v,.3,-.25),{x:540+m*345,y:1590,s:.9}),T(v,{x:540+m*345,y:1590,s:.9})]}),
  T(post(0,0),{x:540,y:1590,s:1.2}),T(coat({la:-4,lb:0,ra:4,rb:0}),{x:540,y:1500,s:1.16}),T(cap.front(),{x:540,y:700,s:1.16})]}}
];
const END=59.43;SHOTS.forEach((s,i)=>s.dur=(SHOTS[i+1]?SHOTS[i+1].a:END)-s.a);
if(typeof module!='undefined')module.exports.SHOTS=SHOTS;
