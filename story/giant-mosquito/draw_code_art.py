# Blood drop drawn in code (free). Output art/raw/blood-drop.png
from PIL import Image, ImageDraw
import math
S=4; W,H=300*S,420*S
im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
cx, cy, r = W/2, H*0.64, W*0.36
pts=[]
for i in range(361):
    a=math.radians(i)
    # teardrop: circle bottom, point at top
    t=a; x=cx+r*math.sin(t)*(1 if True else 1)
    y=cy - r*math.cos(t)
    pts.append((x,y))
# build teardrop polygon: top point + circle arc
top=(cx, H*0.06)
arc=[(cx+r*math.cos(math.radians(a)), cy+r*math.sin(math.radians(a))) for a in range(-35, 216)]
poly=[top]+arc
d.polygon(poly, fill=(40,18,14,255))
inner=[(cx+(x-cx)*0.9, cy+(y-cy)*0.9+0) for x,y in poly]
d.polygon(inner, fill=(178,34,38,255))
d.ellipse([cx-r*0.55, cy-r*0.25, cx-r*0.2, cy+r*0.35], fill=(235,120,110,200))
im=im.resize((W//S,H//S), Image.LANCZOS); im.save("art/raw/blood-drop.png")
