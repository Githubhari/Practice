"""Side-by-side look tests: STYLE A (anime ink) vs STYLE B (Indian TV cartoon), both series, plus comic panels.
Usage: python look_test_styles.py -> look_test_styles/{A,B}_cast.png, {A,B}_panels.png
"""
import math
import os
import sys

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anime_rig as ar  # noqa: E402
import toon_rig as tr  # noqa: E402
from bubbles import bubble  # noqa: E402

OUT = os.path.join(HERE, "look_test_styles")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
SERIES = {"raktaasur": "THE HIDDEN PRINCE", "nila": "THE HIDDEN PRINCE", "arjun": "THE HIDDEN PRINCE",
          "agni": "GUARDIANS OF THE LAST LIGHT"}


def text(ctx, s, x, y, size, col, font="Inter Display Black"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.move_to(x - ctx.text_extents(s).x_advance / 2, y)
    ctx.set_source_rgb(*col)
    ctx.show_text(s)


def draw(style, ctx, x, y, s, who, expr):
    if style == "A":
        ar.anime(ctx, x, y, s, who, expr, 0.35)
    else:
        tr.toon(ctx, x, y, s * 0.82, who, expr)


def cast(style):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    bg, fg = ((0.95, 0.92, 0.87), (0.08, 0.05, 0.08)) if style == "A" else ((0.45, 0.72, 0.95), (0.05, 0.03, 0.08))
    ctx.set_source_rgb(*bg)
    ctx.paint()
    text(ctx, "STYLE A  ·  ANIME INK" if style == "A" else "STYLE B  ·  TV CARTOON", W / 2, 85, 54, fg)
    text(ctx, "both series  ·  our own characters", W / 2, 135, 28, (0.75, 0.1, 0.15), "Inter Display")
    cells = [("raktaasur", "smirk"), ("nila", "neutral"), ("arjun", "determined" if style == "A" else "smile"), ("agni", "shout")]
    for k, (who, e) in enumerate(cells):
        cx, cy = 275 + (k % 2) * 530, 200 + (k // 2) * 640
        ctx.save()
        ctx.rectangle(cx - 255, cy, 510, 610)
        ctx.clip()
        g = cairo.LinearGradient(0, cy, 0, cy + 610)
        top = (1.0, 1.0, 1.0) if style == "A" else (1.0, 0.95, 0.7)
        g.add_color_stop_rgb(0, *top)
        g.add_color_stop_rgb(1, *[v * 0.85 for v in top])
        ctx.set_source(g)
        ctx.paint()
        draw(style, ctx, cx, cy + 270, 300, who, e)
        ctx.rectangle(cx - 255, cy + 520, 510, 90)
        ctx.set_source_rgba(0.05, 0.03, 0.06, 0.88)
        ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(*fg)
        ctx.set_line_width(6)
        ctx.rectangle(cx - 255, cy, 510, 610)
        ctx.stroke()
        text(ctx, ar.CAST[who]["name"], cx, cy + 568, 38, (1.0, 0.82, 0.45))
        text(ctx, SERIES[who], cx, cy + 598, 20, (0.85, 0.82, 0.88), "Inter Display")
    text(ctx, "EXPRESSIONS", W / 2, 1530, 34, fg)
    for k, (who, e) in enumerate((("nila", "cry"), ("nila", "shock"), ("arjun", "angry"), ("raktaasur", "shout"))):
        x = 140 + k * 266
        ctx.save()
        ctx.rectangle(x - 125, 1555, 250, 300)
        ctx.clip()
        ctx.set_source_rgb(1, 1, 1)
        ctx.paint()
        draw(style, ctx, x, 1700, 175, who, e)
        ctx.restore()
        ctx.set_source_rgb(*fg)
        ctx.set_line_width(5)
        ctx.rectangle(x - 125, 1555, 250, 300)
        ctx.stroke()
        text(ctx, e.upper(), x, 1895, 28, fg)
    surf.write_to_png(os.path.join(OUT, f"{style}_cast.png"))


def panel(ctx, pts, fill_fn):
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    fill_fn()
    ctx.restore()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(0.05, 0.03, 0.05)
    ctx.set_line_width(8)
    ctx.stroke()


def panels(style):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    P1 = [(30, 30), (1050, 30), (1050, 640), (30, 720)]
    P2 = [(30, 750), (1050, 670), (1050, 1170), (30, 1250)]
    P3 = [(30, 1280), (1050, 1200), (1050, 1890), (30, 1890)]

    def p1():
        g = cairo.LinearGradient(0, 0, 0, 720)
        g.add_color_stop_rgb(0, 0.45, 0.05, 0.1) if style == "A" else g.add_color_stop_rgb(0, 0.6, 0.15, 0.5)
        g.add_color_stop_rgb(1, 0.12, 0.02, 0.05) if style == "A" else g.add_color_stop_rgb(1, 0.35, 0.08, 0.3)
        ctx.set_source(g)
        ctx.paint()
        draw(style, ctx, 680, 380, 420, "raktaasur", "smirk")

    def p2():
        ctx.set_source_rgb(*((0.12, 0.12, 0.3) if style == "A" else (0.3, 0.55, 0.9)))
        ctx.paint()
        if style == "A":
            for k, (sx, sy, r) in enumerate(((820, 820, 40), (900, 1000, 26), (760, 1080, 18), (980, 880, 14))):
                ar.sparkle(ctx, sx, sy, r, (1, 1, 1), 0.85)
        draw(style, ctx, 330, 1000, 380, "nila", "shock")

    def p3():
        ctx.set_source_rgb(1, 1, 1)
        ctx.paint()
        if style == "A":
            ar.focus_lines(ctx, 540, 1600, W, H, 150, 330, 3)
        else:
            for k in range(16):                                   # cartoon burst rays
                a0, a1 = k / 16 * math.tau, (k + 0.5) / 16 * math.tau
                ctx.move_to(540, 1600)
                ctx.line_to(540 + math.cos(a0) * 1400, 1600 + math.sin(a0) * 1400)
                ctx.line_to(540 + math.cos(a1) * 1400, 1600 + math.sin(a1) * 1400)
                ctx.close_path()
                ctx.set_source_rgb(1.0, 0.85, 0.2) if k % 2 else ctx.set_source_rgb(1.0, 0.6, 0.15)
                ctx.fill()
        draw(style, ctx, 540, 1600, 400, "arjun", "shout" if style == "A" else "shout")

    panel(ctx, P1, p1)
    panel(ctx, P2, p2)
    panel(ctx, P3, p3)
    bubble(ctx, 270, 170, ["You will come", "with me, Queen."], "talk", tail=(470, 330), size=46)
    bubble(ctx, 790, 1090, ["Who... who", "are you?!"], "talk", tail=(560, 980), size=46)
    bubble(ctx, 780, 1340, ["LET HER", "GO!!"], "shout", tail=(640, 1470), size=66)
    surf.write_to_png(os.path.join(OUT, f"{style}_panels.png"))


if __name__ == "__main__":
    for st in ("A", "B"):
        cast(st)
        panels(st)
    print("done")
