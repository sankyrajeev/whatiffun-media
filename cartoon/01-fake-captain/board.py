art=''.join(open(f).read().split("if(typeof module")[0] for f in('art.js','shots.js'))
s=open('sheet.py').read();noise=s[s.index('.g{position'):s.index('.hero{')]
html='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Fake captain storyboard</title>
<meta name="claude:search" content="Storyboard for a one-minute vintage ink cartoon set in 1906 Germany. A numbered grid of 22 still frames, each with its time, script line, framing, camera move and the one thing that moves. Also known as a shot list or animatic board.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Archivo:wght@450;700&display=swap">
<style>:root{color-scheme:light;--ink:#17130F;--paper:#EFE2C4;--yellow:#F4C543;--red:#D8352A}*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--paper);color:var(--ink);font:450 15px/1.4 Archivo,system-ui,sans-serif;overflow-x:clip}h1,.n{font-family:"Alfa Slab One",Rockwell,Georgia,serif;font-weight:400}
h1{font-size:clamp(32px,6.4vw,52px);line-height:1.05;margin:0;text-wrap:balance}p{margin:8px 0 0;max-width:60ch;font-size:16px}
header{background:var(--yellow);padding:30px max(16px,calc(50vw - 620px)) 26px;border-bottom:4px solid var(--ink)}
main{padding:22px max(12px,calc(50vw - 620px)) 48px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(calc(50% - 6px),215px),1fr));gap:26px 12px}
svg{display:block;width:100%;height:auto}figure{margin:0}'''+noise+'''.g{border:3px solid var(--ink);overflow:hidden}
.n{position:absolute;z-index:1;left:0;top:0;background:var(--ink);color:var(--yellow);font-size:20px;line-height:1;padding:8px 10px}
figcaption b{display:block;margin:9px 0 5px;font-size:16px;line-height:1.25}figcaption span{display:block;font-size:14px;margin-top:3px}.m{font-weight:700}
</style></head><body><header><h1>He Robbed a Town With a Costume</h1><p>Storyboard: 22 shots, 59 seconds, cut to the recorded voice. Each shot has one camera move and one moving thing.</p></header><main id="b"></main>
<script>{'''+art+'''
document.getElementById('b').innerHTML=SHOTS.map((s,i)=>`<figure><div class="g"><span class="n">${i+1}</span><svg viewBox="0 0 1080 1920" role="img" aria-label="${s.d}">${draw(s.draw(s.still??.7))}</svg></div><figcaption><b>${s.line}</b><span class="m">${s.dur.toFixed(1)} seconds, from ${s.a.toFixed(1)}</span><span>${s.f}. ${s.cam}.</span><span>Moves: ${s.mv[0].toLowerCase()+s.mv.slice(1)}.</span><span>${s.d}</span></figcaption></figure>`).join('');
}</script></body></html>'''
open('storyboard.html','w').write(html)
