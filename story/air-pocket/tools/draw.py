"""Free code drawings for air-pocket: air bubble, diploma, and a hand cropped from the diver."""
import os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(__file__), "..", "art", "raw")
INK = (28, 22, 18, 255)
# 1) air bubble dome: a glassy pocket of air (wide ellipse top half) with highlight
W, H = 1200, 700
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((40, 40, W - 40, 2 * H - 120), fill=(150, 205, 228, 60), outline=INK, width=14)
im = im.crop((0, 0, W, H - 40))
wd = ImageDraw.Draw(im)
import math
pts = [(x, H - 150 + 14 * math.sin(x / 55)) for x in range(40, W - 39, 10)]
wd.polygon(pts + [(W - 40, H - 40), (40, H - 40)], fill=(64, 128, 160, 235), outline=INK)
hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); h = ImageDraw.Draw(hl)
h.arc((150, 110, W - 150, 2 * H - 300), 200, 250, fill=(250, 246, 235, 230), width=26)
for (x, y, r) in [(300, 520, 26), (420, 600, 16), (860, 540, 22), (760, 610, 12), (980, 600, 14)]:
    h.ellipse((x - r, y - r, x + r, y + r), fill=(235, 245, 248, 160), outline=INK, width=5)
im = Image.alpha_composite(im, hl)
im.save(os.path.join(D, "air-bubble.png"))
# 2) diploma: cream scroll with ink lines and a gold seal
W, H = 900, 640
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((30, 30, W - 30, H - 30), 28, fill=(244, 234, 210, 255), outline=INK, width=14)
d.rounded_rectangle((80, 80, W - 80, H - 80), 16, outline=(190, 150, 80, 255), width=6)
for i, y in enumerate([170, 250, 310, 370]):
    w = 520 if i == 0 else 600 - 60 * i
    d.line(((W - w) // 2, y, (W + w) // 2, y), fill=INK, width=16 if i == 0 else 9)
d.ellipse((560, 400, 720, 560), fill=(222, 164, 60, 255), outline=INK, width=10)
d.polygon([(600, 540), (580, 620), (620, 595), (640, 625), (650, 545)], fill=(190, 60, 45, 255), outline=INK)
d.ellipse((600, 440, 680, 520), outline=(250, 220, 140, 255), width=8)
im.save(os.path.join(D, "diploma.png"))
# 3) the hand: the diver's raised glove, cropped (no extra credit)
src = Image.open(os.path.join(D, "diver-helmet-lamp.png")).convert("RGBA")
src.crop((1100, 380, 1440, 690)).save(os.path.join(D, "hand-glove.png"))
print("ok")
