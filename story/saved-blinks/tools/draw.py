# free art drawn in code: open eye + closed eye (for grids), TV watcher cropped from library
from PIL import Image, ImageDraw
import math, sys
S=600
def eye(closed):
    im=Image.new("RGBA",(S,S*2//3),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx,cy=S//2,S//3; w,h=250,140
    top=[(cx+w*math.cos(t), cy-h*math.sin(t)) for t in [i*math.pi/60 for i in range(61)]]
    bot=[(cx+w*math.cos(t), cy+h*math.sin(t)*(0.25 if closed else 1)) for t in [math.pi - i*math.pi/60 for i in range(61)]]
    if closed:
        lid=[(cx+w*math.cos(t), cy+ h*0.55*math.sin(t)) for t in [math.pi - i*math.pi/60 for i in range(61)]]
        d.line(lid,fill=(25,20,18,255),width=26,joint="curve")
        for k in range(-3,4):
            t=math.pi/2+k*0.32; x=cx+w*math.cos(t); y=cy+h*0.55*math.sin(t)
            d.line([(x,y),(x+math.cos(t)*70,y+math.sin(t)*70)],fill=(25,20,18,255),width=20)
    else:
        d.polygon(top+bot,fill=(245,236,215,255),outline=(25,20,18,255),width=24)
        d.ellipse([cx-95,cy-95,cx+95,cy+95],fill=(110,80,45,255),outline=(25,20,18,255),width=14)
        d.ellipse([cx-45,cy-45,cx+45,cy+45],fill=(25,20,18,255))
        d.ellipse([cx+10,cy-55,cx+45,cy-20],fill=(255,255,255,255))
    return im
eye(False).save("art/raw/eye-open.png"); eye(True).save("art/raw/eye-closed.png")
tv=Image.open("../library/kettle-world-mountain-tv.png").convert("RGBA")
W,H=tv.size; print(W,H)
