"""Code-drawn cut-outs (no credits): gold ducat coin, emperor's crown. Output: art/raw/"""
from PIL import Image, ImageDraw
import math
S = 4; ink = (30, 22, 14, 255)
def coin():
    W = H = 600 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c, r = 300 * S, 270 * S
    d.ellipse([c - r, c - r, c + r, c + r], fill=(214, 150, 38, 255), outline=ink, width=14 * S)
    r2 = 220 * S
    d.ellipse([c - r2, c - r2, c + r2, c + r2], fill=(244, 194, 66, 255), outline=(150, 98, 24, 255), width=8 * S)
    for k in range(48):  # milled rim dots
        a = k / 48 * 2 * math.pi; x, y = c + 245 * S * math.cos(a), c + 245 * S * math.sin(a)
        d.ellipse([x - 6 * S, y - 6 * S, x + 6 * S, y + 6 * S], fill=(150, 98, 24, 255))
    # embossed crown
    base = [(190, 380), (410, 380), (410, 340), (190, 340)]
    pts = [(190, 340), (180, 220), (245, 290), (300, 190), (355, 290), (420, 220), (410, 340)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=(255, 226, 130, 255), outline=(150, 98, 24, 255), width=8 * S)
    d.polygon([(x * S, y * S) for x, y in base], fill=(255, 214, 110, 255), outline=(150, 98, 24, 255), width=8 * S)
    for x, y in [(180, 210), (300, 178), (420, 210)]:
        d.ellipse([(x - 16) * S, (y - 16) * S, (x + 16) * S, (y + 16) * S], fill=(255, 240, 190, 255), outline=(150, 98, 24, 255), width=6 * S)
    im.resize((W // S, H // S), Image.LANCZOS).save("art/raw/ducat-coin.png")
coin()

def pool():
    """Green bathing pool fed by pipes, three tiny stick-figure bathers (the manuscript's 'balneological' pages)."""
    W, H = 1000 * S, 700 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    pipe, pipe_d = (196, 160, 110, 255), (150, 112, 70, 255)
    # pipes: one from the top-left down into the pool, one out to the right
    d.line(P([(90, 40), (90, 300), (200, 300)]), fill=ink, width=58 * S, joint="curve")
    d.line(P([(90, 40), (90, 300), (200, 300)]), fill=pipe, width=40 * S, joint="curve")
    d.line(P([(800, 330), (930, 330), (930, 60)]), fill=ink, width=58 * S, joint="curve")
    d.line(P([(800, 330), (930, 330), (930, 60)]), fill=pipe, width=40 * S, joint="curve")
    for x, y in [(90, 120), (90, 220), (930, 140), (930, 250)]:
        d.rectangle(P([(x - 30, y - 9), (x + 30, y + 9)]), fill=pipe_d, outline=ink, width=5 * S)
    # pouring water
    d.polygon(P([(200, 285), (230, 285), (250, 380), (215, 380)]), fill=(120, 190, 120, 255))
    # tub
    d.rounded_rectangle(P([(150, 330), (850, 640)]), radius=70 * S, fill=(196, 160, 110, 255), outline=ink, width=14 * S)
    # bathers behind the water line
    for cx, mood in [(330, 0), (500, 1), (670, 0)]:
        r = 52
        d.line(P([(cx - 30, 420), (cx - 85, 370)]), fill=ink, width=10 * S)
        d.line(P([(cx + 30, 420), (cx + 85, 370)]), fill=ink, width=10 * S)
        d.line(P([(cx, 400), (cx, 470)]), fill=ink, width=10 * S)
        d.ellipse(P([(cx - r, 300), (cx + r, 300 + 2 * r)]), fill=(250, 246, 236, 255), outline=ink, width=8 * S)
        d.ellipse(P([(cx - 20, 340), (cx - 8, 356)]), fill=ink); d.ellipse(P([(cx + 8, 340), (cx + 20, 356)]), fill=ink)
        if mood: d.ellipse(P([(cx - 12, 370), (cx + 12, 390)]), fill=ink)
        else: d.arc(P([(cx - 20, 358), (cx + 20, 386)]), 20, 160, fill=ink, width=6 * S)
    # green water (in front of the bathers)
    d.rounded_rectangle(P([(170, 440), (830, 620)]), radius=55 * S, fill=(92, 168, 96, 255))
    d.polygon(P([(170, 455), (830, 455), (830, 480), (170, 480)]), fill=(140, 204, 130, 255))
    for x in (260, 420, 600, 760):
        d.arc(P([(x - 40, 500), (x + 40, 540)]), 200, 340, fill=(200, 236, 190, 255), width=5 * S)
    d.rounded_rectangle(P([(150, 330), (850, 640)]), radius=70 * S, outline=ink, width=14 * S)
    for x, y in [(380, 470), (560, 465), (720, 475)]:
        d.ellipse(P([(x - 10, y - 10), (x + 10, y + 10)]), outline=(220, 245, 210, 255), width=4 * S)
    im.resize((W // S, H // S), Image.LANCZOS).save("art/raw/green-pool.png")
pool()
