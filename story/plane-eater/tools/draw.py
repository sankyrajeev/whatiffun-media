"""Free code-drawn props: bitten brass plaque, broken drinking glass. Writes art/raw/*.png (then run prep)."""
from PIL import Image, ImageDraw
S = 4
def save(im, name): im.resize((im.width // S, im.height // S), Image.LANCZOS).save(f"art/raw/{name}.png")
# plaque
W, H = 900 * S, 620 * S
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([40*S, 60*S, 860*S, 560*S], 40*S, fill=(70, 45, 20, 255))
d.rounded_rectangle([60*S, 80*S, 840*S, 540*S], 30*S, fill=(201, 160, 72, 255), outline=(30, 20, 10, 255), width=10*S)
d.rounded_rectangle([110*S, 130*S, 790*S, 490*S], 20*S, outline=(150, 110, 40, 255), width=8*S)
for y in (210, 290, 370):
    d.rounded_rectangle([190*S, y*S, (710 if y != 370 else 560)*S, (y + 26)*S], 13*S, fill=(150, 110, 40, 255))
d.ellipse([90*S, 100*S, 120*S, 130*S], fill=(110, 80, 30, 255)); d.ellipse([780*S, 470*S, 810*S, 500*S], fill=(110, 80, 30, 255))
d.polygon([(250*S, 85*S), (330*S, 85*S), (330*S, 120*S), (300*S, 150*S), (260*S, 140*S)], fill=(240, 220, 150, 255))
# bite: scalloped cut out of the top-right corner
for cx, cy, r in [(840, 90, 110), (730, 40, 85), (880, 220, 90), (790, 170, 70)]:
    d.ellipse([(cx - r)*S, (cy - r)*S, (cx + r)*S, (cy + r)*S], fill=(0, 0, 0, 0))
save(im, "plaque-bitten")
# broken glass: stem glass bottom + shards
W, H = 800 * S, 800 * S
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
glass, line = (200, 225, 230, 200), (25, 30, 35, 255)
d.polygon([(250*S, 380*S), (550*S, 380*S), (510*S, 620*S), (290*S, 620*S)], fill=glass, outline=line, width=10*S)
d.line([(250*S, 380*S), (300*S, 330*S), (350*S, 390*S), (410*S, 300*S), (460*S, 370*S), (520*S, 320*S), (550*S, 380*S)], fill=line, width=10*S, joint="curve")
d.polygon([(250*S, 380*S), (300*S, 330*S), (350*S, 390*S), (410*S, 300*S), (460*S, 370*S), (520*S, 320*S), (550*S, 380*S)], fill=glass)
d.rounded_rectangle([280*S, 610*S, 520*S, 650*S], 15*S, fill=glass, outline=line, width=10*S)
for pts in [[(110,250),(190,200),(170,300)], [(600,180),(700,230),(640,290)], [(140,560),(220,600),(130,640)], [(620,560),(720,520),(690,640)], [(380,120),(440,90),(430,180)]]:
    d.polygon([(x*S, y*S) for x, y in pts], fill=glass, outline=line, width=8*S)
d.line([(330*S, 420*S), (360*S, 560*S)], fill=(255, 255, 255, 220), width=12*S)
save(im, "glass-broken")
