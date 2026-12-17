"""Cover for the Short THE FIRST MEETING, 1080x1920.
Top: the lonely boy with his family's glowing souls (sad, cold). Bottom: Tara holding out the mango (warm).
Middle: 'HE LOST EVERYONE...' / 'THEN SHE CAME.'"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ep03_raktaasur"))
import thumb_shorts as T  # noqa: E402

W, H = T.W, T.H
GOLD = (255, 205, 90)


def main():
    sad = T.punch(T.panel(os.path.join(HERE, "raw", "in1.mp4"), 4.5, 0), 1.1, 0.95)
    sad = Image.blend(sad, Image.new("RGB", sad.size, (40, 80, 160)), 0.12)               # cold blue
    warm = T.punch(T.panel(os.path.join(HERE, "raw", "in6.mp4"), 6.2, 230), 1.12, 1.2)
    warm = Image.blend(warm, Image.new("RGB", warm.size, (255, 170, 60)), 0.08)            # warm gold
    im = Image.new("RGB", (W, H))
    im.paste(sad, (0, 0))
    im.paste(warm, (0, H // 2))
    # a soft golden seam of light between the two halves
    seam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(seam).line([(0, H // 2), (W, H // 2)], fill=(255, 210, 120, 255), width=16)
    im = Image.alpha_composite(im.convert("RGBA"), seam.filter(ImageFilter.GaussianBlur(24))).convert("RGB")
    im = T.vignette(im, 0.35)
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    for y in range(H):
        bd.line([(0, y), (W, y)], fill=int(170 * max(0, 1 - abs(y - H / 2) / 260)))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, band)
    d = ImageDraw.Draw(im)
    T.text(d, (W / 2, H / 2 - 100), "HE LOST EVERYONE...", 128, (255, 255, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    T.text(ImageDraw.Draw(g), (W / 2, H / 2 + 90), "THEN SHE CAME.", 160, (255, 170, 0, 255), stroke=26)
    im = Image.alpha_composite(im.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(24)))
    T.text(ImageDraw.Draw(im), (W / 2, H / 2 + 90), "THEN SHE CAME.", 160, GOLD)
    im.convert("RGB").save(os.path.join(HERE, "thumb_first_meeting.png"))
    print("wrote thumb_first_meeting.png")


if __name__ == "__main__":
    main()
