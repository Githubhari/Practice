"""Episode 2 thumbnails: 'SHE GAVE HER LIFE FOR HIM' - Nila with her newborn under Raktaasur's burning red eyes.
Outputs thumb_ep02_vertical.png (1080x1920) and thumb_ep02_wide.png (1280x720).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")


def grab(clip, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(HERE, "clips", clip + ".mp4"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def fade_mask(w, h, top=True, length=220):
    m = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(m)
    for i in range(length):
        y = i if top else h - 1 - i
        d.line([(0, y), (w, y)], fill=int(255 * i / length))
    return m


def main():
    king = ImageEnhance.Contrast(grab("u11", 9.3)).enhance(1.15)
    mom = ImageEnhance.Color(ImageEnhance.Contrast(grab("u10", 0.5)).enhance(1.1)).enhance(1.1)

    # ---------------- vertical: king on top, mother + baby below, words across the seam
    V = Image.new("RGB", (1080, 1920), (6, 2, 4))
    top = king.crop((0, 60, 720, 807)).resize((1080, 1120), Image.LANCZOS)
    V.paste(top, (0, 0))
    bot = mom.crop((0, 330, 560, 880)).resize((1080, 1061), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    V.paste(bot, (0, 900), fade_mask(1080, 1061, top=True, length=220))
    shade = Image.new("RGBA", V.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(240):
        sd.line([(0, 790 + i), (1080, 790 + i)], fill=(0, 0, 0, int(170 * (1 - abs(i - 120) / 120))))
    V = Image.alpha_composite(V.convert("RGBA"), shade).convert("RGB")
    d = ImageDraw.Draw(V)
    text(d, (540, 860), "SHE GAVE HER LIFE", 128, (255, 255, 255), 12)
    text(d, (540, 990), "FOR HIM", 150, (255, 45, 55), 13)
    text(d, (540, 1845), "THE HIDDEN PRINCE  ·  EP 2", 66, (255, 201, 74), 8)
    V.save(os.path.join(HERE, "thumb_ep02_vertical.png"))

    # ---------------- wide: mother + baby left, king right, words in the middle
    W = Image.new("RGB", (1280, 720), (6, 2, 4))
    W.paste(king.crop((60, 130, 660, 860)).resize((592, 720), Image.LANCZOS), (688, 0))
    fm = Image.new("L", (260, 720))
    for x in range(260):
        ImageDraw.Draw(fm).line([(x, 0), (x, 720)], fill=int(255 * (1 - x / 260)))
    W.paste(Image.new("RGB", (260, 720), (6, 2, 4)), (688, 0), fm)
    mb = mom.crop((0, 420, 520, 1060)).resize((585, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    mk = Image.new("L", (585, 720), 255)
    for x in range(200):
        ImageDraw.Draw(mk).line([(584 - x, 0), (584 - x, 720)], fill=int(255 * x / 200))
    W.paste(mb, (0, 0), mk)
    d = ImageDraw.Draw(W)
    text(d, (640, 250), "SHE GAVE", 120, (255, 255, 255), 10)
    text(d, (640, 380), "HER LIFE", 120, (255, 255, 255), 10)
    text(d, (640, 520), "FOR HIM", 140, (255, 45, 55), 12)
    text(d, (640, 670), "THE HIDDEN PRINCE · EP 2", 46, (255, 201, 74), 6)
    W.save(os.path.join(HERE, "thumb_ep02_wide.png"))
    print("done")


if __name__ == "__main__":
    main()
