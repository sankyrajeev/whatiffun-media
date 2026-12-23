"""Code-drawn cut-outs (no credits): red shoes, mountain shrine, banned fiddle. Output: art/raw/"""
from PIL import Image, ImageDraw
import math
S = 4; ink = (30, 22, 14, 255)
def P(pts): return [(x * S, y * S) for x, y in pts]

def shoes():
    W, H = 900 * S, 520 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for ox, oy in [(40, 150), (450, 190)]:
        sole = [(ox + 10, oy + 250), (ox + 400, oy + 250), (ox + 420, oy + 215), (ox + 380, oy + 180), (ox + 300, oy + 160), (ox + 160, oy + 140), (ox + 40, oy + 150), (ox, oy + 200)]
        d.polygon(P(sole), fill=(190, 38, 34, 255), outline=ink, width=12 * S)
        d.polygon(P([(ox + 20, oy + 245), (ox + 400, oy + 245), (ox + 410, oy + 225), (ox + 10, oy + 225)]), fill=(110, 60, 30, 255))
        # opening
        d.ellipse(P([(ox + 60, oy + 140), (ox + 230, oy + 190)]), fill=(70, 20, 18, 255), outline=ink, width=8 * S)
        # shine
        d.arc(P([(ox + 250, oy + 170), (ox + 390, oy + 230)]), 200, 290, fill=(250, 150, 130, 255), width=8 * S)
        # strap + cross
        d.line(P([(ox + 200, oy + 160), (ox + 250, oy + 230)]), fill=(120, 24, 22, 255), width=14 * S)
        cx, cy = ox + 320, oy + 205
        d.line(P([(cx, cy - 22), (cx, cy + 22)]), fill=(250, 226, 150, 255), width=9 * S)
        d.line(P([(cx - 16, cy - 6), (cx + 16, cy - 6)]), fill=(250, 226, 150, 255), width=9 * S)
    for x, y, r in [(150, 70, 22), (470, 60, 28), (800, 110, 20), (650, 30, 14)]:   # holy-water sparkles
        d.polygon(P([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3), (x - r, y), (x - r * .3, y - r * .3)]), fill=(190, 225, 250, 255), outline=ink, width=3 * S)
    im.resize((W // S, H // S), Image.LANCZOS).save("art/raw/red-shoes.png")

def shrine():
    W, H = 900 * S, 800 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(P([(20, 780), (300, 330), (420, 420), (470, 280), (880, 780)]), fill=(120, 112, 100, 255), outline=ink, width=12 * S)
    d.polygon(P([(300, 330), (250, 410), (330, 390), (360, 370)]), fill=(240, 236, 226, 255))
    d.polygon(P([(80, 780), (330, 560), (520, 640), (700, 560), (860, 780)]), fill=(92, 128, 70, 255), outline=ink, width=10 * S)
    # chapel on the peak
    bx, by = 470, 280
    d.rectangle(P([(bx - 60, by - 90), (bx + 60, by)]), fill=(236, 222, 190, 255), outline=ink, width=9 * S)
    d.polygon(P([(bx - 78, by - 88), (bx, by - 160), (bx + 78, by - 88)]), fill=(160, 60, 40, 255), outline=ink, width=9 * S)
    d.line(P([(bx, by - 160), (bx, by - 215)]), fill=ink, width=9 * S); d.line(P([(bx - 20, by - 195), (bx + 20, by - 195)]), fill=ink, width=9 * S)
    d.rounded_rectangle(P([(bx - 18, by - 50), (bx + 18, by)]), radius=14 * S, fill=(90, 60, 36, 255), outline=ink, width=5 * S)
    d.ellipse(P([(bx - 14, by - 80), (bx + 14, by - 58)]), fill=(250, 210, 110, 255), outline=ink, width=4 * S)
    # winding path
    d.line(P([(450, 780), (380, 700), (520, 620), (430, 520), (480, 420), (470, 290)]), fill=(214, 190, 140, 255), width=14 * S, joint="curve")
    im.resize((W // S, H // S), Image.LANCZOS).save("art/raw/mountain-shrine.png")

def banned():
    W = H = 700 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # fiddle body, tilted
    def rot(pts, a=-0.6, c=(350, 350)):
        ca, sa = math.cos(a), math.sin(a)
        return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]
    body = [(350 + 95 * math.cos(t / 40 * 2 * math.pi) * (1 - 0.25 * math.cos(2 * t / 40 * 2 * math.pi)), 420 + 140 * math.sin(t / 40 * 2 * math.pi)) for t in range(40)]
    d.polygon(P(rot(body)), fill=(176, 98, 40, 255), outline=ink, width=10 * S)
    d.line(P(rot([(350, 290), (350, 120)])), fill=(60, 36, 20, 255), width=26 * S)
    d.line(P(rot([(350, 300), (350, 540)])), fill=(40, 26, 16, 255), width=14 * S)
    for k in (-14, 14): d.arc(P(rot([(330 + k, 420), (350 + k, 460)])[0:1] + rot([(370 + k, 460)])), 0, 360, fill=ink, width=4 * S)
    d.line(P([(120, 600), (600, 160)]), fill=(120, 80, 50, 255), width=8 * S)   # bow
    # red ban sign
    d.ellipse(P([(50, 50), (650, 650)]), outline=(200, 40, 34, 255), width=46 * S)
    d.line(P([(140, 140), (560, 560)]), fill=(200, 40, 34, 255), width=46 * S)
    im.resize((W // S, H // S), Image.LANCZOS).save("art/raw/music-banned.png")

shoes(); shrine(); banned()
