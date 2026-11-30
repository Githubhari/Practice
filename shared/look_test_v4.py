"""Look test v4 - the two NEW looks from Nani's references:
  A = manga SKETCH (pencil lines, grey tones, hand lettering)      B = angular Indian TV cartoon
Usage: python look_test_v4.py -> look_test_v4/{A,B}_cast.png, {A,B}_page.png
"""
import math
import os
import sys

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import angular_rig as gr  # noqa: E402
import sketch_rig as sr  # noqa: E402
from bubbles import bubble  # noqa: E402

OUT = os.path.join(HERE, "look_test_v4")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
COMIC, SHOUT = "Comic Neue", "Bangers"
NAMES = {"raktaasur": ("RAKTAASUR", "THE HIDDEN PRINCE"), "nila": ("QUEEN NILA", "THE HIDDEN PRINCE"),
         "arjun": ("ARJUN", "THE HIDDEN PRINCE"), "agni": ("AGNI", "GUARDIANS OF THE LAST LIGHT"),
         "shankar": ("SHANKAR", "THE HIDDEN PRINCE")}


def text(ctx, s, x, y, size, col, font=COMIC):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ctx.move_to(x - ctx.text_extents(s).x_advance / 2, y)
    ctx.set_source_rgb(*col)
    ctx.show_text(s)


def frame(ctx, x, y, w, h, fn, lw=6, col=(0.08, 0.06, 0.08)):
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    fn()
    ctx.restore()
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgb(*col)
    ctx.set_line_width(lw)
    ctx.stroke()


# ====================================================================== A: manga sketch
def a_cast():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*sr.PAPER)
    ctx.paint()
    text(ctx, "STYLE A - MANGA SKETCH", W / 2, 90, 60, (0.1, 0.1, 0.12), SHOUT)
    text(ctx, "pencil lines  ·  grey tones  ·  hand lettering", W / 2, 135, 28, (0.35, 0.35, 0.38))
    for k, (who, e) in enumerate((("raktaasur", "smirk"), ("nila", "neutral"), ("arjun", "grin"), ("agni", "shout"))):
        x, y = 30 + (k % 2) * 520, 170 + (k // 2) * 640
        frame(ctx, x, y, 500, 610, lambda who=who, e=e, x=x, y=y: (
            ctx.set_source_rgb(1, 1, 1), ctx.paint(), sr.sketch_char(ctx, x + 250, y + 270, 300, who, e)), 5)
        nm, ser = NAMES[who]
        ctx.rectangle(x, y + 530, 500, 80)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        text(ctx, nm, x + 250, y + 572, 40, (0.1, 0.1, 0.12), SHOUT)
        text(ctx, ser, x + 250, y + 600, 20, (0.4, 0.4, 0.42))
    text(ctx, "EXPRESSIONS", W / 2, 1500, 40, (0.1, 0.1, 0.12), SHOUT)
    for k, (who, e) in enumerate((("nila", "cry"), ("nila", "shock"), ("arjun", "angry"), ("raktaasur", "calm"))):
        x = 30 + k * 258
        frame(ctx, x, 1525, 245, 330, lambda who=who, e=e, x=x: (ctx.set_source_rgb(1, 1, 1), ctx.paint(),
                                                                 sr.sketch_char(ctx, x + 122, 1680, 175, who, e)), 4)
        text(ctx, e.upper(), x + 122, 1895, 30, (0.1, 0.1, 0.12), SHOUT)
    surf.write_to_png(os.path.join(OUT, "A_cast.png"))


def a_page():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    white = lambda: (ctx.set_source_rgb(*sr.PAPER), ctx.paint())  # noqa: E731
    frame(ctx, 24, 24, 640, 560, lambda: (white(), sr.sketch_char(ctx, 420, 300, 330, "raktaasur", "calm")))
    frame(ctx, 680, 24, 376, 560, lambda: (white(), sr.sketch_char(ctx, 870, 300, 260, "nila", "shock")))
    frame(ctx, 24, 600, 1032, 520, lambda: (white(), sr.sketch_char(ctx, 760, 870, 340, "raktaasur", "smirk", turn=-1)))
    def p4():
        white()
        r = __import__("random").Random(5)
        for _ in range(90):                                          # speed lines toward the hand
            a = r.uniform(0, math.tau)
            ctx.move_to(300 + math.cos(a) * 260, 1500 + math.sin(a) * 260)
            ctx.line_to(300 + math.cos(a) * 1200, 1500 + math.sin(a) * 1200)
            ctx.set_source_rgba(0.1, 0.1, 0.12, r.uniform(0.25, 0.7))
            ctx.set_line_width(r.uniform(1.5, 4))
            ctx.stroke()
        sr.sketch_char(ctx, 800, 1430, 330, "arjun", "shout", turn=-1)
        pen = sr.Pen(ctx, 1, 9)
        ctx.save()
        ctx.translate(330, 1560)
        ctx.scale(420, 420)
        pen.s = 420
        sr.hand_reach(pen, 0, 0, 1.0)
        ctx.restore()
    frame(ctx, 24, 1136, 1032, 760, p4)
    bubble(ctx, 150, 140, ["SO...", "YOU ARE", "THE QUEEN."], "talk", tail=(300, 260), size=38, font=COMIC)
    bubble(ctx, 860, 560, ["WHO... WHO", "ARE YOU?!"], "talk", tail=(860, 470), size=32, font=COMIC)
    bubble(ctx, 270, 780, ["SOMEONE WHO", "HAS WAITED A", "VERY LONG TIME."], "talk", tail=(560, 860), size=38, font=COMIC)
    bubble(ctx, 830, 1230, ["LET HER", "GO!!"], "shout", tail=(780, 1330), size=72, shout_font=SHOUT)
    surf.write_to_png(os.path.join(OUT, "A_page.png"))


# ====================================================================== B: angular Indian cartoon
def b_cast():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.3, 0.2, 0.48)
    ctx.paint()
    text(ctx, "STYLE B - ANGULAR CARTOON", W / 2, 90, 60, (1.0, 0.84, 0.3), SHOUT)
    text(ctx, "sharp shapes  ·  bold colours  ·  every face different", W / 2, 135, 28, (0.9, 0.85, 1.0))
    cells = [("raktaasur", "smirk", 30, 170, 500, 600), ("nila", "neutral", 550, 170, 500, 600),
             ("arjun", "smile", 30, 790, 330, 560), ("agni", "neutral", 375, 790, 330, 560), ("shankar", "neutral", 720, 790, 330, 560)]
    bgs = [(0.55, 0.2, 0.35), (0.25, 0.45, 0.75), (0.95, 0.65, 0.2), (0.9, 0.35, 0.15), (0.35, 0.6, 0.45)]
    for (who, e, x, y, w, h), bg in zip(cells, bgs):
        sc = 230 if w > 400 else 170
        frame(ctx, x, y, w, h, lambda who=who, e=e, x=x, y=y, w=w, bg=bg, sc=sc: (
            ctx.set_source_rgb(*bg), ctx.paint(), gr.angular(ctx, x + w / 2, y + 250 if w > 400 else y + 230, sc, who, e)), 6)
        nm, ser = NAMES[who]
        ctx.rectangle(x, y + h - 80, w, 80)
        ctx.set_source_rgb(0.1, 0.05, 0.1)
        ctx.fill()
        text(ctx, nm, x + w / 2, y + h - 38, 38 if w > 400 else 32, (1.0, 0.84, 0.3), SHOUT)
        text(ctx, ser, x + w / 2, y + h - 12, 17, (0.9, 0.85, 1.0))
    text(ctx, "EXPRESSIONS", W / 2, 1420, 40, (1.0, 0.84, 0.3), SHOUT)
    for k, (who, e) in enumerate((("nila", "cry"), ("nila", "shock"), ("arjun", "angry"), ("raktaasur", "shout"))):
        x = 30 + k * 258
        frame(ctx, x, 1445, 245, 410, lambda who=who, e=e, x=x: (ctx.set_source_rgb(0.95, 0.9, 0.8), ctx.paint(),
                                                                 gr.angular(ctx, x + 122, 1610, 140, who, e)), 5)
        text(ctx, e.upper(), x + 122, 1898, 30, (1.0, 0.84, 0.3), SHOUT)
    surf.write_to_png(os.path.join(OUT, "B_cast.png"))


def b_page():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.1, 0.05, 0.1)
    ctx.paint()

    def p1():
        g = cairo.LinearGradient(0, 24, 0, 700)
        g.add_color_stop_rgb(0, 0.35, 0.12, 0.45)
        g.add_color_stop_rgb(1, 0.12, 0.04, 0.18)
        ctx.set_source(g)
        ctx.paint()
        for k in range(6):                                           # palace pillars
            ctx.rectangle(40 + k * 190, 24, 40, 700)
            ctx.set_source_rgba(0.5, 0.25, 0.6, 0.35)
            ctx.fill()
        gr.angular(ctx, 560, 300, 280, "raktaasur", "smirk")

    def p2():
        ctx.set_source_rgb(0.22, 0.4, 0.75)
        ctx.paint()
        gr.angular(ctx, 300, 980, 250, "nila", "shock")

    def p3():
        for k in range(20):
            a0, a1 = k / 20 * math.tau, (k + 0.5) / 20 * math.tau
            ctx.move_to(540, 1620)
            ctx.line_to(540 + math.cos(a0) * 1500, 1620 + math.sin(a0) * 1500)
            ctx.line_to(540 + math.cos(a1) * 1500, 1620 + math.sin(a1) * 1500)
            ctx.close_path()
            ctx.set_source_rgb(*((1.0, 0.82, 0.2) if k % 2 else (1.0, 0.55, 0.12)))
            ctx.fill()
        gr.angular(ctx, 540, 1600, 260, "arjun", "shout")

    frame(ctx, 24, 24, 1032, 680, p1, 8)
    frame(ctx, 24, 720, 1032, 500, p2, 8)
    frame(ctx, 24, 1236, 1032, 660, p3, 8)
    bubble(ctx, 220, 110, ["YOU WILL COME", "WITH ME, QUEEN."], "talk", tail=(420, 280), size=36, font=COMIC)
    bubble(ctx, 780, 880, ["WHO... WHO", "ARE YOU?!"], "talk", tail=(520, 960), size=40, font=COMIC)
    bubble(ctx, 830, 1350, ["LET HER", "GO!!"], "shout", tail=(700, 1460), size=72, shout_font=SHOUT)
    surf.write_to_png(os.path.join(OUT, "B_page.png"))


if __name__ == "__main__":
    a_cast()
    a_page()
    b_cast()
    b_page()
    print("done")
