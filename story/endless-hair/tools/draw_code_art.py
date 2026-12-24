"""Free props drawn in code: one wavy hair strand and a three-storey house (cartoon ink style)."""
import math, sys
from PIL import Image, ImageDraw
out = sys.argv[1]
S = 4  # supersample

def strand():
    W, H = 220*S, 900*S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(W/2 + 55*S*math.sin(t/900*S*0 + t/(140*S)*math.pi) * (0.4 + 0.6*t/H), 30*S + t*(H-60*S)/H) for t in range(0, H, 4)]
    d.line(pts, fill=(30, 18, 10, 255), width=26*S, joint="curve")
    d.line(pts, fill=(150, 92, 50, 255), width=14*S, joint="curve")
    d.line([(x-3*S, y) for x, y in pts], fill=(214, 160, 110, 255), width=4*S, joint="curve")
    # root bulb
    x0, y0 = pts[0]; d.ellipse([x0-20*S, y0-20*S, x0+20*S, y0+20*S], fill=(240, 225, 200, 255), outline=(30, 18, 10, 255), width=6*S)
    im.resize((W//S, H//S), Image.LANCZOS).save(f"{out}/hair-strand.png")

def house():
    W, H = 600*S, 900*S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (30, 18, 10, 255); wall = (226, 204, 168, 255); roof = (150, 70, 45, 255); win = (250, 214, 120, 255)
    L, R, top, bot = 70*S, 530*S, 260*S, 880*S
    d.polygon([(40*S, top), (W/2, 40*S), (W-40*S, top)], fill=roof, outline=ink, width=12*S)
    d.rectangle([L, top, R, bot], fill=wall, outline=ink, width=12*S)
    fl = (bot-top)/3
    for k in range(3):
        y = top + k*fl
        if k: d.line([(L, y), (R, y)], fill=(170, 140, 105, 255), width=5*S)
        for cx in (L+95*S, R-95*S) if k < 2 else (L+95*S,):
            d.rectangle([cx-55*S, y+45*S, cx+55*S, y+150*S], fill=win, outline=ink, width=9*S)
            d.line([(cx, y+45*S), (cx, y+150*S)], fill=ink, width=6*S)
    d.rectangle([R-150*S, bot-170*S, R-60*S, bot], fill=(110, 60, 35, 255), outline=ink, width=9*S)
    im.resize((W//S, H//S), Image.LANCZOS).save(f"{out}/house-3-storey.png")

strand(); house()
