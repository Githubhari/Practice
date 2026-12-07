"""Episode 3 thumbnails: '60 DAYS LEFT' - Arjun smiling, unaware, while Raktaasur's eyes burn red in the bath.
Outputs thumb_ep03_wide.png (1280x720) and thumb_ep03_vertical.png (1080x1920).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
EYES = [(267, 515), (442, 495)]             # Raktaasur's irises in in17 @ 8.5 s (720x1280)


def grab(clip, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(HERE, "clips", clip + ".mp4"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def burning_eyes(im):
    """Turn the golden irises blood red and let them glow."""
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:1280, 0:720]
    glow = np.zeros((1280, 720), np.float32)
    for x, y in EYES:
        r = np.hypot((xx - x) / 1.25, yy - y)
        iris = np.clip(1 - (r - 14) / 6, 0, 1)
        lum = a.mean(axis=2)
        mask = iris * (lum > 60)
        a[..., 0] = a[..., 0] * (1 - mask) + np.minimum(255, lum * 1.6 + 60) * mask
        a[..., 1] = a[..., 1] * (1 - mask) + lum * 0.25 * mask
        a[..., 2] = a[..., 2] * (1 - mask) + lum * 0.15 * mask
        glow += np.exp(-(r / 34) ** 2)
    a[..., 0] += glow * 150
    a[..., 1] += glow * 25
    a[..., 2] += glow * 10
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    d.text(xy, s, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def hfade(w, h, length, left_solid=True):
    m = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(m)
    for i in range(length):
        x = w - 1 - i if left_solid else i
        d.line([(x, 0), (x, h)], fill=int(255 * i / length))
    return m


def vfade(w, h, length):
    m = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(m)
    for i in range(length):
        d.line([(0, i), (w, i)], fill=int(255 * i / length))
    return m


def main():
    king = ImageEnhance.Contrast(burning_eyes(grab("in17", 8.5))).enhance(1.12)
    king = ImageEnhance.Brightness(king).enhance(0.92)
    son = ImageEnhance.Color(ImageEnhance.Contrast(grab("in22", 5.0)).enhance(1.08)).enhance(1.1)

    # ---------------- wide: Arjun left (sunlight), Raktaasur right (dark), the countdown between them
    W = Image.new("RGB", (1280, 720), (6, 2, 4))
    k = king.crop((0, 270, 607, 990))                    # both burning eyes clear of the words
    W.paste(k, (673, 0), hfade(607, 720, 200, left_solid=False))
    s = son.crop((40, 60, 680, 780)).resize((640, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    W.paste(s, (0, 0), hfade(640, 720, 220, left_solid=True))
    shade = Image.new("RGBA", W.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(1280):
        sd.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(150 * max(0, 1 - abs(x - 600) / 300))))
    W = Image.alpha_composite(W.convert("RGBA"), shade).convert("RGB")
    d = ImageDraw.Draw(W)
    text(d, (590, 235), "60 DAYS", 190, (255, 40, 50), 13)
    text(d, (590, 405), "LEFT", 170, (255, 255, 255), 12)
    text(d, (590, 535), "HE DOESN'T KNOW...", 60, (255, 201, 74), 7)
    text(d, (590, 675), "THE HIDDEN PRINCE · EP 3", 46, (255, 201, 74), 6)
    W.save(os.path.join(HERE, "thumb_ep03_wide.png"))

    # ---------------- vertical: Raktaasur on top, Arjun below, the countdown across the seam
    V = Image.new("RGB", (1080, 1920), (6, 2, 4))
    V.paste(king.crop((0, 180, 720, 947)).resize((1080, 1150), Image.LANCZOS), (0, 0))
    b = son.crop((0, 120, 720, 827)).resize((1080, 1060), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    V.paste(b, (0, 860), vfade(1080, 1060, 240))
    shade = Image.new("RGBA", V.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(300):
        sd.line([(0, 820 + i), (1080, 820 + i)], fill=(0, 0, 0, int(185 * (1 - abs(i - 150) / 150))))
    V = Image.alpha_composite(V.convert("RGBA"), shade).convert("RGB")
    d = ImageDraw.Draw(V)
    text(d, (540, 900), "60 DAYS LEFT", 165, (255, 40, 50), 13)
    text(d, (540, 1030), "HE DOESN'T KNOW...", 84, (255, 255, 255), 9)
    text(d, (540, 1845), "THE HIDDEN PRINCE  ·  EP 3", 66, (255, 201, 74), 8)
    V.save(os.path.join(HERE, "thumb_ep03_vertical.png"))
    print("done")


if __name__ == "__main__":
    main()
