"""Draw the whatiffun text layer over a rendered board still.  python3 overlay.py <in.png> <pins> <out.png>"""
import sys, os, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-05-asmr-samples"))
import kit
from kit import W, H, CREAM, AMBER, font, text
TF_BOLD = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
TF_SB = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
TF_EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")

def draw(c, pins, pulse=0.0, unit="pins"):
    sh = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, .55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
    fq = font(TF_BOLD, 84)
    for s, y, col in (("WHAT ANIMAL IS IT?", 262, CREAM), (f"GUESS BEFORE 4,096 {unit.upper()}", 356, AMBER)):
        while fq.measureText(s) > 900: fq = font(TF_BOLD, fq.getSize() - 2)
    for s, y, col in (("WHAT ANIMAL IS IT?", 262, CREAM), (f"GUESS BEFORE 4,096 {unit.upper()}", 356, AMBER)):
        text(c, s, W / 2, y, fq, col)
    c.save(); c.translate(W / 2, 495); c.scale(1 + .08 * pulse, 1 + .08 * pulse); c.translate(-W / 2, -495)
    text(c, f"{pins:,}", W / 2, 540, font(TF_BOLD, 150), CREAM, .96)
    c.restore()
    text(c, unit if pins != 1 else unit[:-1], W / 2, 592, font(TF_SB, 38), CREAM, .55)
    f = font(TF_SB, 52); s = "Comment the animal"
    text(c, s, W / 2 - 26, 1562, f, CREAM)
    text(c, "👇", W / 2 + f.measureText(s) / 2 + 2, 1562, font(TF_EMOJI, 42), CREAM, align="left")
    text(c, "Like it if you got it early", W / 2, 1614, font(kit.TF_SERIF_I, 42), CREAM, .62)
    text(c, "@whatiffun", W / 2, 1662, font(kit.TF_SERIF_I, 34), CREAM, .45)

if __name__ == "__main__":
    img = skia.Image.open(sys.argv[1]).resize(W, H)
    s = skia.Surface.MakeRaster(kit.INFO)
    with s as c:
        c.drawImage(img, 0, 0); draw(c, int(sys.argv[2]))
    s.makeImageSnapshot().save(sys.argv[3])
