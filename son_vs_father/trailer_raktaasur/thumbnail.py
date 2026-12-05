"""RAKTAASUR trailer thumbnails: the king on his throne under the crimson moon, 'WAIT FOR 3 DAYS', glowing eyes.
Outputs thumb_trailer_vertical.png (1080x1920) and thumb_trailer_wide.png (1280x720).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")


def grab(t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(HERE, "clips", "t.mp4"), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def text(d, xy, s, size, fill, stroke=10):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))


def eye_glow(img, eyes, r):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    g = np.zeros((h, w), np.float32)
    for ex, ey in eyes:
        d2 = (xx - ex) ** 2 + (yy - ey) ** 2
        g += np.exp(-d2 / (2 * r * r)) * 1.3 + np.exp(-d2 / (2 * (r * 4) ** 2)) * 0.35
        g += np.exp(-((yy - ey) ** 2) / (2 * (r * 0.35) ** 2)) * np.exp(-((xx - ex) ** 2) / (2 * (r * 7) ** 2)) * 0.6
    a = np.clip(a + g[..., None] * np.array([255, 40, 30]), 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def vignette(img, k):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - k * np.clip(np.hypot((xx - w / 2) / w, (yy - h / 2) / h) * 1.7 - 0.3, 0, 1)
    return Image.fromarray((a * v[..., None]).astype(np.uint8))


def main():
    king = ImageEnhance.Contrast(grab(39.5)).enhance(1.15)
    king = ImageEnhance.Color(king).enhance(1.15)
    # ---------------- vertical
    V = king.crop((40, 40, 700, 1213)).resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    sx, sy = 1080 / 660, 1920 / 1173
    V = eye_glow(V, [((348 - 40) * sx, (384 - 40) * sy), ((412 - 40) * sx, (379 - 40) * sy)], 10)
    V = vignette(V, 0.55)
    band = Image.new("RGBA", V.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for i in range(420):
        bd.line([(0, 1500 + i), (1080, 1500 + i)], fill=(0, 0, 0, min(220, int(i * 0.9))))
    for i in range(260):
        bd.line([(0, 259 - i), (1080, 259 - i)], fill=(0, 0, 0, min(200, int(i * 1.1))))
    V = Image.alpha_composite(V.convert("RGBA"), band).convert("RGB")
    d = ImageDraw.Draw(V)
    text(d, (540, 140), "WAIT FOR 3 DAYS", 128, (255, 255, 255), 11)
    text(d, (540, 1660), "RAKTAASUR", 210, (255, 45, 45), 14)
    text(d, (540, 1810), "THE DEMON KING", 80, (255, 201, 74), 8)
    V.save(os.path.join(HERE, "thumb_trailer_vertical.png"))

    # ---------------- wide
    W = Image.new("RGB", (1280, 720), (8, 2, 4))
    face = king.crop((180, 150, 580, 860)).resize((406, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    fx, fy = 406 / 400, 720 / 710
    face = eye_glow(face, [((348 - 180) * fx, (384 - 150) * fy), ((412 - 180) * fx, (379 - 150) * fy)], 6)
    big = king.crop((0, 0, 720, 1280)).resize((405, 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(18))
    W.paste(ImageEnhance.Brightness(big.resize((1280, 2276))).enhance(0.45).crop((0, 600, 1280, 1320)), (0, 0))
    W.paste(face, (874, 0))
    fade = Image.new("L", (220, 720))
    for x in range(220):
        ImageDraw.Draw(fade).line([(x, 0), (x, 720)], fill=int(255 * (1 - x / 220)))
    W.paste(Image.new("RGB", (220, 720), (8, 2, 4)), (872, 0), fade)
    d = ImageDraw.Draw(W)
    text(d, (440, 190), "WAIT FOR", 120, (255, 255, 255), 9)
    text(d, (440, 330), "3 DAYS", 170, (255, 255, 255), 11)
    text(d, (440, 520), "RAKTAASUR", 130, (255, 45, 45), 11)
    text(d, (440, 640), "THE DEMON KING", 54, (255, 201, 74), 6)
    W = vignette(W, 0.3)
    W.save(os.path.join(HERE, "thumb_trailer_wide.png"))
    print("done")


if __name__ == "__main__":
    main()
