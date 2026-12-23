"""YouTube thumbnail for Origin Part 1B, 1280x720.
Left: Tara with her water Shakti glowing (blue). Right: King Dhurjaya, scheming (red).
Split by a crack of light. Text: 'THE NEW KING FEARS' / 'HER POWER...'."""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
W, H = 1280, 720
RED, WHITE, GOLD, BLUE = (255, 40, 50), (255, 255, 255), (255, 205, 90), (150, 210, 255)


def grab(path, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))


def half(path, t, y0, cx=360, zoom=1.0):
    im = grab(path, t)
    w, h = int(720 / zoom), int(810 / zoom)
    x0 = max(0, min(720 - w, cx - w // 2))
    im = im.crop((x0, y0, x0 + w, y0 + h)).resize((W // 2 + 60, H), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.2)).enhance(1.2)


def text(d, xy, s, size, fill, stroke=10, maxw=W - 60):
    f = ImageFont.truetype(FONT, size)
    while d.textlength(s, font=f) > maxw:
        size -= 4
        f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))


def glow_text(base, xy, s, size, fill, glow):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text(ImageDraw.Draw(g), xy, s, size, glow + (255,), stroke=24)
    base = Image.alpha_composite(base.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(20)))
    text(ImageDraw.Draw(base), xy, s, size, fill)
    return base


def main():
    left = half(os.path.join(HERE, "part1b_raw", "up15.mp4"), 7.0, 110, cx=360)
    right = half(os.path.join(HERE, "part1b_raw", "up27.mp4"), 6.5, 60, cx=360)
    left = Image.blend(left, Image.new("RGB", left.size, (40, 120, 255)), 0.08)
    right = Image.blend(right, Image.new("RGB", right.size, (255, 20, 20)), 0.14)
    im = Image.new("RGB", (W, H))
    im.paste(left.crop((30, 0, 30 + W // 2, H)), (0, 0))
    im.paste(right.crop((30, 0, 30 + W // 2, H)), (W // 2, 0))

    rng = np.random.default_rng(5)
    ys = np.linspace(-20, H + 20, 22)
    xs = W / 2 + rng.normal(0, 12, len(ys))
    line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(line).line(list(zip(xs, ys)), fill=(120, 140, 255, 255), width=14)
    im = Image.alpha_composite(im.convert("RGBA"), line.filter(ImageFilter.GaussianBlur(18)))
    im = Image.alpha_composite(im, line.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).line(list(zip(xs, ys)), fill=(235, 240, 255, 255), width=4)

    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        a = max(0, 1 - y / 190) * 190 + max(0, (y - 500) / 220) * 235
        sd.line([(0, y), (W, y)], fill=int(min(235, a)))
    im = Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, shade)

    d = ImageDraw.Draw(im)
    text(d, (W / 2, 80), "THE NEW KING FEARS", 104, WHITE)
    im = glow_text(im, (W / 2, 640), "HER POWER...", 150, BLUE, (40, 120, 255))
    d = ImageDraw.Draw(im)
    text(d, (W * 0.25, 560), "THE PRINCESS", 46, BLUE, stroke=6, maxw=560)
    text(d, (W * 0.75, 560), "KING DHURJAYA", 46, RED, stroke=6, maxw=560)
    im.convert("RGB").save(os.path.join(HERE, "thumb_part1b.png"))
    print("wrote thumb_part1b.png")


if __name__ == "__main__":
    main()
