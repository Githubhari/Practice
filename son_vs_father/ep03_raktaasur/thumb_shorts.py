"""Thumbnails (covers) for the two Episode 3 Shorts, 1080x1920.
  thumb_short1.png  'HE GAVE HIM 18 YEARS... / 60 DAYS LEFT' - Raktaasur's red-eyed close-up
  thumb_short2.png  'THE DEMON KING... / WAS ONCE IN LOVE'   - Tara's smile above, Raktaasur under the red moon below,
                                                              split by a burning crack
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
W, H = 1080, 1920
RED, WHITE, GOLD = (255, 40, 50), (255, 255, 255), (255, 205, 90)


def grab(path, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))
    return im.resize((W, H), Image.LANCZOS)


def text(d, xy, s, size, fill, stroke=12):
    f = ImageFont.truetype(FONT, size)
    while d.textlength(s, font=f) > W - 80:
        size -= 4
        f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))


def punch(im, c=1.15, s=1.15):
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(c)).enhance(s)


def vignette(im, k=0.55):
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - k * np.clip(((xx - W / 2) / (W * 0.65)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1)
    return Image.fromarray((np.asarray(im).astype(np.float32) * v[..., None]).astype(np.uint8))


def red_glow_text(base, lines):
    """Text with a red glow behind it."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for xy, s, size, fill in lines:
        text(gd, xy, s, size, (255, 0, 0, 255), stroke=26)
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    base = Image.alpha_composite(base.convert("RGBA"), glow)
    d = ImageDraw.Draw(base)
    for xy, s, size, fill in lines:
        text(d, xy, s, size, fill)
    return base.convert("RGB")


def short1():
    im = punch(grab(os.path.join(HERE, "clips", "in11.mp4"), 3.0), 1.2, 1.2)
    im = vignette(im, 0.6)
    top = Image.new("L", (W, H), 0)
    td = ImageDraw.Draw(top)
    for y in range(520):                                  # darken the top for the hook
        td.line([(0, y), (W, y)], fill=int(200 * (1 - y / 520)))
    for y in range(1150, H):                              # and the bottom for the countdown
        td.line([(0, y), (W, y)], fill=int(230 * min(1, (y - 1150) / 420)))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, top)
    d = ImageDraw.Draw(im)
    text(d, (W / 2, 190), "HE GAVE HIM", 120, WHITE)
    text(d, (W / 2, 330), "18 YEARS...", 150, GOLD)
    im = red_glow_text(im, [((W / 2, 1420), "60 DAYS", 270, RED), ((W / 2, 1650), "LEFT", 240, RED)])
    im.save(os.path.join(HERE, "thumb_short1.png"))


def panel(path, t, y0):
    """A 1080x960 panel from a 720x1280 frame: source rows y0..y0+640."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3))
    return im.crop((0, y0, 720, y0 + 640)).resize((W, H // 2), Image.LANCZOS)


def short2():
    love = punch(panel(os.path.join(ROOT_ORIGIN, "gA.mp4"), 3.4, 40), 1.08, 1.1)
    demon = punch(panel(os.path.join(ROOT_ORIGIN, "gB.mp4"), 8.0, 60), 1.2, 1.25)
    im = Image.new("RGB", (W, H))
    im.paste(love, (0, 0))
    im.paste(demon, (0, H // 2))
    # the seam: a jagged burning crack between love and the demon
    rng = np.random.default_rng(3)
    xs = np.linspace(-20, W + 20, 30)
    ys = H / 2 + rng.normal(0, 16, len(xs))
    line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line)
    ld.line(list(zip(xs, ys)), fill=(255, 50, 10, 255), width=18)
    glow = line.filter(ImageFilter.GaussianBlur(26))
    im = Image.alpha_composite(Image.alpha_composite(im.convert("RGBA"), glow), glow)
    ImageDraw.Draw(im).line(list(zip(xs, ys)), fill=(255, 235, 190, 255), width=5)
    im = vignette(im.convert("RGB"), 0.4)
    band = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(band)
    for y in range(H):
        bd.line([(0, y), (W, y)], fill=int(150 * max(0, 1 - abs(y - H / 2) / 230)))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, band)
    d = ImageDraw.Draw(im)
    text(d, (W / 2, H / 2 - 95), "THE DEMON KING...", 130, WHITE)
    im = red_glow_text(im, [((W / 2, H / 2 + 85), "WAS ONCE IN LOVE", 150, RED)])
    im.save(os.path.join(HERE, "thumb_short2.png"))


ROOT_ORIGIN = os.path.join(HERE, "..", "origin", "clips")

if __name__ == "__main__":
    short1()
    short2()
    print("wrote thumb_short1.png, thumb_short2.png")
