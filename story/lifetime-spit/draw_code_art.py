# Code-drawn art: Olympic pool cross-sections (full of water / with a 1% layer of spit) and a wine bottle.
from PIL import Image, ImageDraw
INK = (34, 28, 24, 255)
def pool(fill_frac, colour, name, lanes=True, TILE=(196, 222, 230, 255), GROUT=(160, 196, 206, 255)):
    W, H = 1500, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 60, 140, W - 60, H - 60
    # deck
    d.rounded_rectangle((20, 100, W - 20, 160), 18, fill=(214, 196, 166, 255), outline=INK, width=10)
    # tank walls: tiles
    d.rectangle((x0, y0, x1, y1), fill=TILE, outline=INK, width=12)
    for gx in range(x0, x1, 60): d.line((gx, y0, gx, y1), fill=GROUT, width=3)
    for gy in range(y0, y1, 60): d.line((x0, gy, x1, gy), fill=GROUT, width=3)
    top = y1 - (y1 - y0) * fill_frac
    d.rectangle((x0 + 6, top, x1 - 6, y1 - 6), fill=colour)
    d.line((x0 + 6, top, x1 - 6, top), fill=INK, width=6)
    if lanes and fill_frac > 0.5:
        for k in range(1, 8):
            lx = x0 + (x1 - x0) * k / 8
            for yy in range(int(top) + 20, y1 - 20, 34): d.ellipse((lx - 9, yy, lx + 9, yy + 18), fill=(236, 120, 70, 255), outline=INK, width=3)
    if fill_frac < 0.1:  # foam bubbles on the thin layer
        for k in range(40):
            bx = x0 + 20 + (k * 137) % (x1 - x0 - 40); r = 6 + (k * 7) % 8
            d.ellipse((bx - r, top - r, bx + r, top + r), fill=(250, 246, 236, 255), outline=INK, width=2)
    d.rectangle((x0, y0, x1, y1), outline=INK, width=12)
    # ladder
    d.line((x1 - 140, 60, x1 - 140, y0 + 150), fill=(150, 150, 150, 255), width=14)
    d.line((x1 - 90, 60, x1 - 90, y0 + 150), fill=(150, 150, 150, 255), width=14)
    d.arc((x1 - 140, 30, x1 - 40, 130), 180, 270, fill=(150, 150, 150, 255), width=14)
    im.save(f"art/raw/{name}.png")
pool(0.92, (70, 150, 200, 255), "pool-full")
pool(0.035, (238, 232, 214, 255), "pool-one-percent", TILE=(92, 84, 76, 255), GROUT=(70, 64, 58, 255))
