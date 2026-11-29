"""Look test for the game series (Son vs Father): pixel-art option A (two frames) and soft-style option B.
Usage: python look_test.py
"""
import math
import os
import random
import sys

import cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CW, CH, UP = 180, 320, 6          # pixel canvas, upscaled x6 -> 1080x1920

PAL = {
    "K": "#1a1020", "H": "#2b1d1a", "S": "#e8a77c", "s": "#c7825a", "E": "#1a1020", "W": "#ffffff",
    "R": "#c0392b", "r": "#8e2a20", "G": "#f1c40f", "P": "#e9e2d0", "p": "#b9b19c", "B": "#6b3f22",
    "T": "#ff3355", "g": "#2e8b6b", "j": "#1f6650", "o": "#e67e22", "Y": "#ffd34d", "y": "#e0a800",
    "D": "#7a1020", "d": "#4a0810", "C": "#2a2a2a", "X": "#ff2a2a", "A": "#3a0a1a", "M": "#9a8a8a",
}

ARJUN = [
    ".....KKKKKK.....",
    "....KHHHHHHK....",
    "...KHHHHHHHHK...",
    "...KHHSSSSHHK...",
    "...KHSSSSSSHK...",
    "...KSSESSESSK...",
    "...KSSSSSSSSK...",
    "....KSSsSSSK....",
    ".....KSSSSK.....",
    "....KRRSSRRK....",
    "...KRRRGRRRRK...",
    "..KRRRRRGRRRRK..",
    "..KSKRRRRGRKSK..",
    "..KSKRRRRRGKSK..",
    "..KTKRRRRRRKSK..",
    "...KKrrrrrrKK...",
    "....KPPPPPPK....",
    "....KPPKKPPK....",
    "....KPPK.KPPK...",
    "....KPPK.KPPK...",
    "....KppK.KppK...",
    "....KBBK.KBBK...",
    "...KBBBK.KBBBK..",
    "...KKKK..KKKK...",
]
LAKSHMI = [
    "......KKK.......",
    ".....KHHHK......",
    "....KKHHHKK.....",
    "...KHHHHHHHK....",
    "...KHSSSSSHK....",
    "...KSSESESSK....",
    "...KSSSTSSSK....",
    "....KSSSSSK.....",
    ".....KSSSK......",
    "....KggRRggK....",
    "...KgggRRgggK...",
    "..KSKggRRggKSK..",
    "..KSKgggRggKSK..",
    "..KSKggggRgKSK..",
    "...KKggggRgKK...",
    "...KggggggRgK...",
    "...KgggggggRK...",
    "..KggggggggggK..",
    "..KjjjjjjjjjjK..",
    "..KggggggggggK..",
    "..KGGGGGGGGGGK..",
    "...KKKKKKKKKK...",
]
CHINNI = [
    "..KK.KKKK.KK..",
    ".KHHKHHHHKHHK.",
    ".KHHHHHHHHHHK.",
    "..KHSSSSSSHK..",
    "..KSSESSESSK..",
    "..KSSSSSSSSK..",
    "...KSSooSSK...",
    "....KSSSSK....",
    "...KYYYYYYK...",
    "..KYYYYYYYYK..",
    ".KSKYYYYYYKSK.",
    ".KSKyyyyyyKSK.",
    "...KYYYYYYK...",
    "..KYYYYYYYYK..",
    "...KKSKKSKK...",
    "....KSK.KSK...",
    "....KBK.KBK...",
]
DEMON = [
    "KK..............KK",
    "KdK............KdK",
    ".KdK..KKKKKK..KdK.",
    "..KdKKDDDDDDKKdK..",
    "...KDDDDDDDDDDK...",
    "..KDDDDDDDDDDDDK..",
    "..KDDXXDDDDXXDDK..",
    "..KDDXXDDDDXXDDK..",
    "..KDDDDDDDDDDDDK..",
    "...KDDKWKWKWKDDK..",
    "....KDDDDDDDDK....",
    "..KKAAAAAAAAAAKK..",
    ".KAAAAAAGGAAAAAAK.",
    "KAAKAAAAGGAAAAKAAK",
    "KDDKAAAAAAAAAAKDDK",
    "KDDKAAAAAAAAAAKDDK",
    "KDDKAAAAAAAAAAKDDK",
    ".KKKAAAAAAAAAAKKK.",
    "...KAAAAKKAAAAK...",
    "...KDDDK..KDDDK...",
    "...KDDDK..KDDDK...",
    "..KKKKKK..KKKKKK..",
]


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def sprite(ctx, rows, x, y, scale=2, flip=False):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            ii = (len(row) - 1 - i) if flip else i
            ctx.set_source_rgb(*hexc(PAL[ch]))
            ctx.rectangle(x + ii * scale, y + j * scale, scale, scale)
            ctx.fill()


def px_text(ctx, s, x, y, size, col, bold=True, anchor="l", shadow=True):
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    w = ctx.text_extents(s).x_advance
    x0 = x - w / 2 if anchor == "c" else (x - w if anchor == "r" else x)
    if shadow:
        ctx.set_source_rgb(*hexc("#1a1020"))
        ctx.move_to(round(x0) + 1, round(y) + 1)
        ctx.show_text(s)
    ctx.set_source_rgb(*col)
    ctx.move_to(round(x0), round(y))
    ctx.show_text(s)


def box(ctx, x, y, w, h, fill="#1e1430", border="#f1c40f"):
    ctx.set_source_rgb(*hexc("#1a1020"))
    ctx.rectangle(x - 1, y - 1, w + 2, h + 2)
    ctx.fill()
    ctx.set_source_rgb(*hexc(border))
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    ctx.set_source_rgb(*hexc(fill))
    ctx.rectangle(x + 1, y + 1, w - 2, h - 2)
    ctx.fill()


def bar(ctx, x, y, w, h, frac, col, back="#3a2a3a"):
    ctx.set_source_rgb(*hexc("#1a1020"))
    ctx.rectangle(x - 1, y - 1, w + 2, h + 2)
    ctx.fill()
    ctx.set_source_rgb(*hexc(back))
    ctx.rectangle(x, y, w, h)
    ctx.fill()
    ctx.set_source_rgb(*hexc(col))
    ctx.rectangle(x, y, int(w * frac), h)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.rectangle(x, y, int(w * frac), 1)
    ctx.fill()


def dither_sky(ctx, top, bottom, y0, y1):
    """Banded sky with a checker dither between bands (classic pixel-art gradient)."""
    bands = 8
    for k in range(bands):
        c = tuple(a + (b - a) * k / (bands - 1) for a, b in zip(hexc(top), hexc(bottom)))
        ya, yb = y0 + (y1 - y0) * k / bands, y0 + (y1 - y0) * (k + 1) / bands
        ctx.set_source_rgb(*c)
        ctx.rectangle(0, int(ya), CW, int(yb) - int(ya) + 1)
        ctx.fill()
        if k < bands - 1:
            c2 = tuple(a + (b - a) * (k + 1) / (bands - 1) for a, b in zip(hexc(top), hexc(bottom)))
            ctx.set_source_rgb(*c2)
            for xx in range(0, CW, 2):
                ctx.rectangle(xx + (int(yb) % 2), int(yb) - 1, 1, 1)
            ctx.fill()


def canvas():
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, CW, CH)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_NONE)
    fo = cairo.FontOptions()
    fo.set_antialias(cairo.ANTIALIAS_NONE)
    ctx.set_font_options(fo)
    return surf, ctx


def save(surf, name):
    path = os.path.join(HERE, name)
    surf.write_to_png(path)
    Image.open(path).resize((CW * UP, CH * UP), Image.NEAREST).save(path)
    return path


def frame_a1():
    """Pixel art: the birthday in the village, with the game HUD and an RPG dialog box."""
    surf, ctx = canvas()
    dither_sky(ctx, "#3a2a6a", "#ff9a6a", 0, 200)
    ctx.set_source_rgb(*hexc("#ffe0a0"))
    ctx.arc(130, 150, 14, 0, 2 * math.pi)
    ctx.fill()
    for base, col, amp in ((185, "#7a4a7a", 10), (200, "#5a3a5a", 7)):      # hills
        ctx.set_source_rgb(*hexc(col))
        for x in range(CW):
            h = int(base - amp * math.sin(x * 0.05 + base) - amp * 0.5 * math.sin(x * 0.13))
            ctx.rectangle(x, h, 1, CH - h)
        ctx.fill()
    for hx in (25, 150):                                                       # huts
        ctx.set_source_rgb(*hexc("#c98a5a"))
        ctx.rectangle(hx - 14, 196, 28, 18)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#e0a84a"))
        for k in range(10):
            ctx.rectangle(hx - 17 + k * 1.5, 196 - k, 34 - k * 3, 1)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#ffd34d"))
        ctx.rectangle(hx - 3, 203, 6, 11)
        ctx.fill()
    ctx.set_source_rgb(*hexc("#6b8a3a"))
    ctx.rectangle(0, 214, CW, 4)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#8a5a3a"))
    ctx.rectangle(0, 218, CW, CH)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#7a4a2a"))
    rr = random.Random(2)
    for _ in range(60):
        ctx.rectangle(rr.randint(0, CW), rr.randint(220, CH), 2, 1)
    ctx.fill()
    for k, dx in enumerate((40, 60, 120, 140)):                                # diyas
        ctx.set_source_rgb(*hexc("#8a4a24"))
        ctx.rectangle(dx, 214, 5, 2)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#ffd34d"))
        ctx.rectangle(dx + 2, 211, 1, 3)
        ctx.fill()
    sprite(ctx, LAKSHMI, 34, 170, 2)
    sprite(ctx, ARJUN, 74, 166, 2)
    sprite(ctx, CHINNI, 112, 182, 2)
    # birthday cake + sparkles
    ctx.set_source_rgb(*hexc("#f5e6d0"))
    ctx.rectangle(104, 206, 10, 6)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#ff7aa8"))
    ctx.rectangle(104, 206, 10, 2)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#ffd34d"))
    ctx.rectangle(108, 202, 1, 4)
    ctx.fill()
    for sx, sy in ((90, 150), (70, 158), (100, 140)):
        ctx.rectangle(sx, sy, 1, 3)
        ctx.rectangle(sx - 1, sy + 1, 3, 1)
    ctx.fill()
    # HUD: portrait, name, level, HP / XP / dark bars
    box(ctx, 4, 4, 92, 34)
    sprite(ctx, [r[2:14] for r in ARJUN[:10]], 7, 8, 2)
    px_text(ctx, "ARJUN", 34, 13, 8, hexc("#ffffff"))
    px_text(ctx, "LV 1", 72, 13, 7, hexc("#f1c40f"))
    bar(ctx, 34, 17, 58, 4, 0.92, "#3ad65a")
    bar(ctx, 34, 24, 58, 3, 0.15, "#3aa8ff")
    bar(ctx, 34, 30, 58, 3, 0.0, "#ff2a2a")
    px_text(ctx, "HP", 26, 21, 5, hexc("#3ad65a"), shadow=False)
    px_text(ctx, "XP", 26, 27, 5, hexc("#3aa8ff"), shadow=False)
    px_text(ctx, "??", 26, 33, 5, hexc("#ff2a2a"), shadow=False)
    box(ctx, 100, 4, 76, 22, "#1e1430", "#3aa8ff")
    px_text(ctx, "QUEST", 104, 13, 7, hexc("#3aa8ff"))
    px_text(ctx, "Turn 18!", 104, 23, 8, hexc("#ffffff"))
    # RPG dialog box
    box(ctx, 6, 244, 168, 56)
    sprite(ctx, [r[1:15] for r in LAKSHMI[:9]], 12, 252, 2)
    px_text(ctx, "AMMA", 44, 256, 8, hexc("#f1c40f"))
    px_text(ctx, "Happy 18th birthday,", 44, 268, 7, hexc("#ffffff"), bold=False)
    px_text(ctx, "my Arjun!", 44, 278, 7, hexc("#ffffff"), bold=False)
    px_text(ctx, "v", 166, 296, 7, hexc("#f1c40f"))
    px_text(ctx, "LEVEL 1 - THE BIRTHDAY", CW / 2, 60, 8, hexc("#ffd34d"), anchor="c")
    return save(surf, "lookA1_pixel_birthday.png")


def frame_a2():
    """Pixel art: boss intro card for Raktaasur."""
    surf, ctx = canvas()
    dither_sky(ctx, "#0a0010", "#5a0a1a", 0, CH)
    rr = random.Random(7)
    ctx.set_source_rgb(*hexc("#ff6a3a"))
    for _ in range(40):
        ctx.rectangle(rr.randint(0, CW), rr.randint(0, CH), 1, 1)
    ctx.fill()
    for k in range(12):                                   # speed lines
        y = 40 + k * 22
        ctx.set_source_rgb(*hexc("#3a0814"))
        ctx.rectangle(0, y, CW, 2)
        ctx.fill()
    ctx.set_source_rgb(*hexc("#ff2a2a"))
    ctx.rectangle(0, 92, CW, 3)
    ctx.rectangle(0, 205, CW, 3)
    ctx.fill()
    sprite(ctx, DEMON, CW // 2 - 27, 98, 3)
    for ex in (CW // 2 - 27 + 5 * 3 + 3, CW // 2 - 27 + 11 * 3 + 3):     # eye glow
        ctx.set_source_rgba(1, 0.2, 0.2, 0.25)
        ctx.rectangle(ex - 4, 98 + 6 * 3 - 3, 12, 12)
        ctx.fill()
    px_text(ctx, "!! BOSS !!", CW / 2, 40, 10, hexc("#ff2a2a"), anchor="c")
    px_text(ctx, "RAKTAASUR", CW / 2, 232, 16, hexc("#ffffff"), anchor="c")
    px_text(ctx, "KING OF THE UNDERWORLD", CW / 2, 246, 7, hexc("#ff6a6a"), anchor="c")
    box(ctx, 20, 258, 140, 30, "#1a0010", "#ff2a2a")
    px_text(ctx, "HP", 26, 270, 7, hexc("#ff2a2a"))
    bar(ctx, 42, 264, 112, 7, 1.0, "#ff2a2a")
    px_text(ctx, "LV ???   ATK 9999", 26, 283, 7, hexc("#ffffff"), bold=False)
    px_text(ctx, "\"Come home, my son...\"", CW / 2, 308, 7, hexc("#ffd34d"), anchor="c")
    return save(surf, "lookA2_pixel_boss.png")


def frame_b():
    """Soft v2 characters with a clean, modern game HUD."""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "guardians", "characters"))
    import body_rig  # noqa: E402
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, H, 0, 0)
    for k, c in enumerate(("#ffd9a8", "#ffb08a", "#f29a9a", "#b98ac2")):
        g.add_color_stop_rgb(k / 3, *hexc(c))
    ctx.set_source(g)
    ctx.paint()
    ctx.set_source_rgb(*hexc("#d9a070"))
    ctx.rectangle(0, 1520, W, 400)
    ctx.fill()
    body_rig.draw_person(ctx, 300, 1640, 190, "amma", "stand", "loving", 1.0, (0.6, 0))
    body_rig.draw_person(ctx, 700, 1640, 205, "prakash", "stand", "happy", 1.0, (-0.4, 0))

    def rbox(x, y, w, h, r, fill, a=0.85, border=None):
        ctx.new_sub_path()
        ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        ctx.close_path()
        ctx.set_source_rgba(*hexc(fill), a)
        ctx.fill_preserve()
        if border:
            ctx.set_source_rgb(*hexc(border))
            ctx.set_line_width(4)
            ctx.stroke()
        ctx.new_path()

    def label(s, x, y, size, col, font="Inter Display Black"):
        ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(size)
        ctx.set_source_rgb(*hexc(col))
        ctx.move_to(x, y)
        ctx.show_text(s)
    rbox(30, 40, 560, 200, 28, "#1e1430", 0.8, "#f1c40f")
    label("ARJUN", 60, 105, 52, "#ffffff")
    label("LV 1", 450, 105, 44, "#f1c40f")
    for k, (name, frac, col) in enumerate((("HP", 0.92, "#3ad65a"), ("XP", 0.15, "#3aa8ff"), ("??", 0.0, "#ff2a2a"))):
        y = 130 + k * 34
        label(name, 60, y + 22, 24, col)
        rbox(120, y, 430, 24, 12, "#3a2a3a", 1.0)
        if frac > 0:
            rbox(120, y, 430 * frac, 24, 12, col, 1.0)
    rbox(620, 40, 430, 130, 28, "#1e1430", 0.8, "#3aa8ff")
    label("QUEST", 650, 95, 34, "#3aa8ff")
    label("Turn 18 today!", 650, 140, 34, "#ffffff", "Inter Display")
    rbox(40, 1700, 1000, 180, 30, "#1e1430", 0.85, "#f1c40f")
    label("AMMA", 80, 1760, 40, "#f1c40f")
    label("Happy 18th birthday, my Arjun!", 80, 1825, 44, "#ffffff", "Inter Display")
    path = os.path.join(HERE, "lookB_soft_hud.png")
    surf.write_to_png(path)
    return path


if __name__ == "__main__":
    for f in (frame_a1, frame_a2, frame_b):
        print(f())
