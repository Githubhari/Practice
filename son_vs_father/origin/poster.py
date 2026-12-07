"""Origin Part 1 announcement poster: Nani's Gemini art + title text in the dark band at the bottom.
Usage: python poster.py -> poster_part1.png (1080x1920)
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
im = Image.open(os.path.join(HERE, "poster_art.webp")).convert("RGB").resize((1080, 1920), Image.LANCZOS)
a = np.asarray(im).astype(np.float32)
band = 1636                                   # where the art ends and the black band begins
y = np.arange(1920)[:, None, None]
fade = np.clip(1 - (y - (band - 150)) / 150, 0, 1) * 0.9 + 0.1
a[:band] *= fade[:band]                       # soft fade of the art into the band (the band itself, with Gemini's mark, is kept)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(im)


def line(txt, y, size, col, maxw=930, stroke=5):
    while size > 20 and d.textlength(txt, font=ImageFont.truetype(FONT, size)) > maxw:
        size -= 2
    f = ImageFont.truetype(FONT, size)
    d.text(((1080 - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))


line("BEFORE HE WAS RAKTAASUR...", 1560, 64, (255, 201, 74), stroke=6)
line("PART 1: THE COMMANDER AND THE PRINCESS", 1668, 80, (255, 255, 255))
line("HIS NAME... NEXT WEDNESDAY", 1760, 74, (255, 50, 50))
im.save(os.path.join(HERE, "poster_part1.png"))
print("ok")
