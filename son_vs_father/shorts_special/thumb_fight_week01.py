"""Cover for the fight Short DEVANSH vs THE MOUNTAIN MONSTERS, 1080x1920.
Top: the mountain beast roaring (purple). Bottom: Devansh's lightning fist (electric blue).
Middle: 'HE PUNCHED' / 'A MOUNTAIN.'"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ep03_raktaasur"))
import thumb_shorts as T  # noqa: E402

W, H = T.W, T.H
BLUE = (150, 220, 255)
RAW = os.path.join(HERE, "raw_fw1")


def main():
    beast = T.punch(T.panel(os.path.join(RAW, "d.mp4"), 8.0, 0), 1.15, 1.0)
    beast = Image.blend(beast, Image.new("RGB", beast.size, (110, 40, 170)), 0.12)          # purple
    fist = T.punch(T.panel(os.path.join(RAW, "b.mp4"), 9.2, 150), 1.15, 1.1)
    fist = Image.blend(fist, Image.new("RGB", fist.size, (40, 120, 255)), 0.08)              # electric blue
    im = Image.new("RGB", (W, H))
    im.paste(beast, (0, 0))
    im.paste(fist, (0, H // 2))
    seam = Image.new("RGBA", (W, H), (0, 0, 0, 0))                                         # a crack of lightning
    pts = [(0, H // 2 + 10), (200, H // 2 - 25), (380, H // 2 + 20), (560, H // 2 - 30), (760, H // 2 + 15),
           (900, H // 2 - 20), (W, H // 2 + 5)]
    ImageDraw.Draw(seam).line(pts, fill=(170, 230, 255, 255), width=14)
    im = Image.alpha_composite(im.convert("RGBA"), seam.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).line(pts, fill=(255, 255, 255, 255), width=4)
    im = T.vignette(im.convert("RGB"), 0.35)
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    for y in range(H):
        bd.line([(0, y), (W, y)], fill=int(165 * max(0, 1 - abs(y - H / 2) / 270)))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, band)
    T.text(ImageDraw.Draw(im), (W / 2, H / 2 - 105), "HE PUNCHED", 150, (255, 255, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    T.text(ImageDraw.Draw(g), (W / 2, H / 2 + 95), "A MOUNTAIN.", 170, (60, 170, 255, 255), stroke=28)
    im = Image.alpha_composite(im.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(26)))
    T.text(ImageDraw.Draw(im), (W / 2, H / 2 + 95), "A MOUNTAIN.", 170, BLUE)
    im.convert("RGB").save(os.path.join(HERE, "thumb_fight_week01.png"))
    print("wrote thumb_fight_week01.png")


if __name__ == "__main__":
    main()
