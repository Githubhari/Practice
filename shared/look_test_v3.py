"""Look test v3 deliverables: cast sheet (both series) + a speech-bubble scene frame.
Usage: python look_test_v3.py -> look_test_v3/cast_v3.png, look_test_v3/bubble_scene.png
"""
import os
import sys

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_rig as hr  # noqa: E402
from bubbles import bubble  # noqa: E402

OUT = os.path.join(HERE, "look_test_v3")
os.makedirs(OUT, exist_ok=True)


def text(ctx, s, x, y, size, col, font="Inter Display Black"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.move_to(x - ctx.text_extents(s).x_advance / 2, y)
    ctx.set_source_rgb(*col)
    ctx.show_text(s)


def cell(ctx, x, y, w, h, who, expr, label, sub, col):
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, 0.17, 0.14, 0.2)
    g.add_color_stop_rgb(1, 0.07, 0.06, 0.09)
    ctx.set_source(g)
    ctx.paint()
    hr.portrait(ctx, x + w / 2, y + h * 0.42, h * 0.36, who, expr, 0.45)
    ctx.rectangle(x, y + h - 110, w, 110)
    ctx.set_source_rgba(0, 0, 0, 0.6)
    ctx.fill()
    ctx.restore()
    text(ctx, label, x + w / 2, y + h - 60, 40, col)
    text(ctx, sub, x + w / 2, y + h - 22, 24, (0.8, 0.76, 0.82), "Inter Display")


def cast_sheet():
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.05, 0.04, 0.06)
    ctx.paint()
    text(ctx, "LOOK TEST v3  ·  MORE HUMAN", W / 2, 80, 46, (0.95, 0.9, 0.8))
    text(ctx, "THE HIDDEN PRINCE", W / 2, 140, 32, (1.0, 0.35, 0.4))
    cw, ch = 350, 520
    for k, (who, e, sub) in enumerate((("raktaasur", "smirk", "The Demon King"), ("nila", "neutral", "The Queen"),
                                       ("arjun", "neutral", "The Hidden Prince"))):
        cell(ctx, 15 + k * 355, 165, cw, ch, who, e, hr.CAST[who]["name"], sub, (1.0, 0.8, 0.5))
    text(ctx, "GUARDIANS OF THE LAST LIGHT", W / 2, 760, 32, (1.0, 0.6, 0.2))
    for k, (who, e, sub) in enumerate((("agni", "neutral", "Lord of Fire"), ("varuna", "smile", "Master of Storms"))):
        cell(ctx, 192 + k * 355, 785, cw, ch, who, e, hr.CAST[who]["name"], sub, (1.0, 0.8, 0.5))
    text(ctx, "EXPRESSIONS", W / 2, 1385, 32, (0.7, 0.85, 1.0))
    for k, (who, e) in enumerate((("nila", "fear"), ("nila", "sad"), ("agni", "angry"), ("arjun", "smile"))):
        x = 15 + k * 265
        ctx.save()
        ctx.rectangle(x, 1410, 255, 420)
        ctx.clip()
        ctx.set_source_rgb(0.12, 0.1, 0.14)
        ctx.paint()
        hr.portrait(ctx, x + 127, 1560, 150, who, e, 0.4)
        ctx.restore()
        text(ctx, e.upper(), x + 127, 1880, 30, (0.95, 0.9, 0.8))
    surf.write_to_png(os.path.join(OUT, "cast_v3.png"))


def bubble_scene():
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.2, 0.02, 0.05)
    g.add_color_stop_rgb(1, 0.03, 0.01, 0.03)
    ctx.set_source(g)
    ctx.paint()
    # top panel: Raktaasur
    ctx.save()
    ctx.rectangle(0, 0, W, 980)
    ctx.clip()
    hr.portrait(ctx, 640, 520, 520, "raktaasur", "cold", 0.5)
    ctx.restore()
    ctx.set_source_rgb(0, 0, 0)
    ctx.rectangle(0, 975, W, 14)
    ctx.fill()
    # bottom panel: Nila, afraid
    ctx.save()
    ctx.rectangle(0, 989, W, H - 989)
    ctx.clip()
    ctx.set_source_rgb(0.06, 0.05, 0.12)
    ctx.paint()
    hr.portrait(ctx, 400, 1430, 480, "nila", "fear", 0.35, gaze=(0.4, -0.6))
    ctx.restore()
    bubble(ctx, 300, 190, ["You will come", "with me, Queen."], "talk", tail=(520, 380), size=50)
    bubble(ctx, 820, 1180, ["Who...", "who are you?"], "whisper", tail=(610, 1330), size=46)
    bubble(ctx, 300, 820, ["SILENCE!"], "shout", tail=(500, 680), size=64)
    bubble(ctx, 830, 1700, ["Someone... please..."], "thought", tail=(620, 1560), size=40)
    surf.write_to_png(os.path.join(OUT, "bubble_scene.png"))


if __name__ == "__main__":
    cast_sheet()
    bubble_scene()
    print("done")
