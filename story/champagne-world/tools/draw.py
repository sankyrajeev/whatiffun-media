# free art drawn in code: champagne cork (for grids / the cork line), car tyre, sonic-boom rings
from PIL import Image, ImageDraw
import math
INK=(25,20,18,255)
def cork():
    im=Image.new("RGBA",(400,560),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([60,40,340,250],radius=110,fill=(196,146,88,255),outline=INK,width=16)   # mushroom cap
    d.rounded_rectangle([120,220,280,520],radius=30,fill=(214,170,110,255),outline=INK,width=16) # stem
    for (x,y) in [(150,120),(230,90),(260,170),(180,190),(200,320),(170,420),(240,380),(220,470)]:
        d.ellipse([x-9,y-9,x+9,y+9],fill=(140,96,50,255))
    return im
def tyre():
    im=Image.new("RGBA",(600,600),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse([30,30,570,570],fill=(48,44,42,255),outline=INK,width=18)
    for k in range(24):
        a=k*math.pi/12; r1,r2=250,275
        d.line([(300+r1*math.cos(a),300+r1*math.sin(a)),(300+r2*math.cos(a),300+r2*math.sin(a))],fill=(90,84,80,255),width=14)
    d.ellipse([150,150,450,450],fill=(200,196,188,255),outline=INK,width=16)
    d.ellipse([255,255,345,345],fill=(120,116,110,255),outline=INK,width=12)
    for k in range(5):
        a=k*2*math.pi/5; x,y=300+95*math.cos(a),300+95*math.sin(a); d.ellipse([x-16,y-16,x+16,y+16],fill=INK)
    return im
cork().save("art/raw/cork.png"); tyre().save("art/raw/tyre.png")
# gas puff = library rain cloud without its rain (rows below 500 cut)
c=Image.open("../library/rain-cloud-plain.png").convert("RGBA"); c.crop((0,0,c.width,500)).save("art/raw/gas-cloud.png")
