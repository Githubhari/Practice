"""'Growing Up' thumbnails: THEN (newborn in Amma's arms, rain) -> NOW (age 14 at the forge, sparks).
Outputs thumb_growing_vertical.png (1080x1920) and thumb_growing_wide.png (1280x720).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")


def grab(t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(HERE, "clips", "grow.mp4"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def text(d, xy, s, size, fill, stroke=10):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))


def tag(d, x, y, s, bg, size=58):
    f = ImageFont.truetype(FONT, size)
    w = d.textlength(s, font=f)
    d.rounded_rectangle((x - w / 2 - 26, y - size * 0.7, x + w / 2 + 26, y + size * 0.7), 18, fill=bg, outline=(0, 0, 0), width=5)
    d.text((x, y), s, font=f, fill=(255, 255, 255), anchor="mm")


def arrow(d, cx, cy, s, down=True):
    if down:
        pts = [(cx - s, cy - s * 0.4), (cx + s, cy - s * 0.4), (cx, cy + s * 0.7)]
    else:
        pts = [(cx - s * 0.4, cy - s), (cx - s * 0.4, cy + s), (cx + s * 0.7, cy)]
    d.polygon(pts, fill=(255, 201, 74), outline=(0, 0, 0), width=6)


def main():
    baby = ImageEnhance.Color(ImageEnhance.Contrast(grab(1.0)).enhance(1.08)).enhance(1.1)
    teen = ImageEnhance.Color(ImageEnhance.Contrast(grab(32.35)).enhance(1.12)).enhance(1.15)
    sharp = ImageFilter.UnsharpMask(2, 80, 2)

    # ---------------- vertical: THEN on top, NOW below
    V = Image.new("RGB", (1080, 1920), (8, 5, 4))
    V.paste(baby.crop((0, 380, 330, 1000)).resize((1080, 2030 // 2), Image.LANCZOS).filter(sharp).crop((0, 0, 1080, 940)), (0, 0))
    V.paste(teen.crop((150, 200, 610, 1000)).resize((1080, 1878), Image.LANCZOS).filter(sharp).crop((0, 300, 1080, 1280)), (0, 940))
    d = ImageDraw.Draw(V)
    d.rectangle((0, 928, 1080, 952), fill=(255, 201, 74))
    arrow(d, 540, 940, 70)
    tag(d, 170, 100, "THEN", (60, 110, 160), 88)
    tag(d, 170, 1050, "NOW", (200, 60, 30), 88)
    text(d, (560, 760), "THE BABY", 150, (255, 255, 255), 12)
    text(d, (560, 870), "SHE DIED FOR...", 110, (255, 255, 255), 10)
    text(d, (540, 1810), "...GREW UP", 170, (255, 201, 74), 13)
    text(d, (800, 1050), "THE HIDDEN PRINCE", 52, (255, 255, 255), 6)
    V.save(os.path.join(HERE, "thumb_growing_vertical.png"))

    # ---------------- wide: THEN left, NOW right
    W = Image.new("RGB", (1280, 720), (8, 5, 4))
    W.paste(baby.crop((0, 430, 330, 1000)).resize((417, 720), Image.LANCZOS).filter(sharp), (0, 0))
    W.paste(teen.crop((150, 230, 640, 1000)).resize((458, 720), Image.LANCZOS).filter(sharp), (822, 0))
    d = ImageDraw.Draw(W)
    d.rectangle((417, 0, 822, 720), fill=(14, 8, 6))
    d.rectangle((412, 0, 422, 720), fill=(255, 201, 74))
    d.rectangle((817, 0, 827, 720), fill=(255, 201, 74))
    tag(d, 110, 60, "THEN", (60, 110, 160))
    tag(d, 1170, 60, "NOW", (200, 60, 30))
    text(d, (620, 190), "THE BABY", 92, (255, 255, 255), 8)
    text(d, (620, 290), "SHE DIED FOR", 72, (255, 255, 255), 7)
    arrow(d, 620, 400, 46, down=False)
    text(d, (620, 520), "GREW UP", 112, (255, 201, 74), 9)
    text(d, (620, 660), "THE HIDDEN PRINCE", 40, (255, 255, 255), 5)
    W.save(os.path.join(HERE, "thumb_growing_wide.png"))
    print("done")


if __name__ == "__main__":
    main()
