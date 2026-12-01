"""Episode 1 thumbnails: 'WHY HER?' - Raktaasur's red eyes + scared Nila.
Outputs thumb_ep01_vertical.png (1080x1920, Shorts cover) and thumb_ep01_wide.png (1280x720, YouTube thumbnail).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")


def grab(src, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", os.path.join(HERE, src), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def boost_eyes(img):
    """Find the glowing red irises and add a strong red glow + streak."""
    a = np.asarray(img).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((r > 170) & (g < 120) & (b < 110) & (r > g * 1.7)).astype(np.float32)
    m[: int(a.shape[0] * 0.2)] = 0                                  # ignore the gem on the circlet
    m[int(a.shape[0] * 0.55):] = 0
    glow = ndimage.gaussian_filter(m, 18) * 6 + ndimage.gaussian_filter(m, 60) * 14
    streak = ndimage.gaussian_filter(m, (3, 90)) * 40
    add = np.clip(glow + streak, 0, 1.2)[..., None] * np.array([255, 30, 25])
    a = np.clip(a * 0.92 + add, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def vignette(img, k=0.6):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - k * np.clip(np.hypot((xx - w / 2) / w, (yy - h / 2) / h) * 1.6 - 0.25, 0, 1)
    return Image.fromarray((np.asarray(img).astype(np.float32) * v[..., None]).astype(np.uint8))


def main():
    king = boost_eyes(grab("clips/c.mp4", 7.0))
    king = ImageEnhance.Contrast(king).enhance(1.15)
    nila = grab("clips/b.mp4", 18.0)
    nila = ImageEnhance.Contrast(nila).enhance(1.1)

    # ---------------- vertical 1080x1920
    V = king.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    V = vignette(V, 0.55)
    # scared Nila in a torn-edge inset, bottom left
    ins = nila.crop((60, 180, 660, 900)).resize((470, 564), Image.LANCZOS)
    mask = Image.new("L", ins.size, 0)
    md = ImageDraw.Draw(mask)
    pts = [(0, 30), (60, 0), (150, 22), (260, 0), (380, 18), (470, 0), (470, 564), (0, 564)]
    md.polygon(pts, fill=255)
    V.paste(Image.new("RGB", (490, 584), (200, 20, 30)), (20, 1146), mask.resize((490, 584)))
    V.paste(ins, (30, 1156), mask)
    d = ImageDraw.Draw(V)
    # dark band for the headline
    band = Image.new("RGBA", V.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for i in range(260):
        bd.line([(0, 1560 + i), (1080, 1560 + i)], fill=(0, 0, 0, min(230, int(i * 1.6))))
    V = Image.alpha_composite(V.convert("RGBA"), band).convert("RGB")
    d = ImageDraw.Draw(V)
    text(d, (760, 1360), "WHY", 230, (255, 255, 255), 14)
    text(d, (760, 1560), "HER?", 260, (255, 40, 50), 16)
    text(d, (540, 1790), "THE HIDDEN PRINCE  ·  EP 1", 70, (255, 201, 74), 8)
    text(d, (540, 120), "HE CAME FOR THE QUEEN...", 74, (255, 255, 255), 9)
    V.save(os.path.join(HERE, "thumb_ep01_vertical.png"))

    # ---------------- wide 1280x720
    W = Image.new("RGB", (1280, 720), (8, 2, 4))
    face = king.crop((0, 200, 720, 1005)).resize((644, 720), Image.LANCZOS)
    W.paste(face, (636, 0))
    fade = Image.new("L", (300, 720))
    for x in range(300):
        ImageDraw.Draw(fade).line([(x, 0), (x, 720)], fill=int(255 * (1 - x / 300)))
    W.paste(Image.new("RGB", (300, 720), (8, 2, 4)), (636, 0), fade)
    nf = nila.crop((120, 230, 600, 820)).resize((380, 467), Image.LANCZOS)
    W.paste(Image.new("RGB", (392, 479), (200, 20, 30)), (34, 104))
    W.paste(nf, (40, 110))
    d = ImageDraw.Draw(W)
    text(d, (640, 200), "WHY", 170, (255, 255, 255), 11)
    text(d, (660, 400), "HER?", 210, (255, 40, 50), 13)
    text(d, (420, 660), "THE HIDDEN PRINCE · EP 1", 54, (255, 201, 74), 6)
    W = vignette(W, 0.35)
    W.save(os.path.join(HERE, "thumb_ep01_wide.png"))
    print("done")


if __name__ == "__main__":
    main()
