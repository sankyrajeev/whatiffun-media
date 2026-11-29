"""Carve CROATOAN into the fort's blank post and CRO into the tree (free, no credits).
Writes art/raw/fort-carved.png, post-croatoan.png (close-up crop), tree-cro.png (close-up crop)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d = sys.argv[1] if len(sys.argv) > 1 else 'story/roanoke'
im = Image.open(f'{d}/art/raw/fort-empty.png').convert('RGBA')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

def carve(im, text, cx, y0, y1, size):
    """stacked letters, dark groove with a light lower-right lip"""
    f = ImageFont.truetype(FONT, size)
    step = (y1 - y0) / len(text)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for i, ch in enumerate(text):
        y = y0 + step * (i + 0.5)
        g.text((cx + 3, y + 3), ch, font=f, fill=(255, 236, 200, 200), anchor='mm')
    for i, ch in enumerate(text):
        y = y0 + step * (i + 0.5)
        g.text((cx, y), ch, font=f, fill=(58, 30, 14, 255), anchor='mm')
    lay = lay.filter(ImageFilter.GaussianBlur(0.8))
    return Image.alpha_composite(im, lay)

im = carve(im, 'CROATOAN', 491, 650, 1150, 66)
im = carve(im, 'CRO', 1368, 790, 1030, 62)
im.save(f'{d}/art/raw/fort-carved.png')
im.crop((418, 420, 572, 1380)).save(f'{d}/art/raw/post-croatoan.png')
im.crop((1180, 600, 1560, 1240)).save(f'{d}/art/raw/tree-cro.png')
