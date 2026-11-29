"""Look tests for 'Son vs Father': (1) Tholu Bommalata shadow-puppet style, (2) dark comic / halftone style.
Scene: Queen Nila escapes the underworld through the storm, holding her baby.
Usage: python styles.py
"""
import math
import os
import random

import cairo
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ======================================================================== 1. TOLU BOMMALATA
def leather(ctx, path_fn, col, a=0.88, dots=True, seed=0, outline=6):
    """A translucent leather puppet piece: coloured fill, thick dark outline, punched light-holes."""
    path_fn()
    ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.12, 0.05, 0.02)
    ctx.set_line_width(outline)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    if dots:
        ctx.save()
        path_fn()
        ctx.clip()
        x0, y0, x1, y1 = ctx.clip_extents()
        r = random.Random(seed)
        ctx.set_source_rgba(1, 0.95, 0.7, 0.9)
        step = 26
        for yy in np.arange(y0, y1, step):
            for xx in np.arange(x0 + (step / 2 if int(yy / step) % 2 else 0), x1, step):
                if r.random() < 0.55:
                    ctx.arc(xx, yy, r.uniform(2.5, 4.5), 0, TAU)
                    ctx.fill()
        ctx.restore()


def rivet(ctx, x, y):
    ctx.set_source_rgb(0.85, 0.65, 0.2)
    ctx.arc(x, y, 9, 0, TAU)
    ctx.fill()
    ctx.set_source_rgb(0.3, 0.15, 0.05)
    ctx.arc(x, y, 4, 0, TAU)
    ctx.fill()


def tholu(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    # glowing cloth screen lit from behind by an oil lamp
    g = cairo.RadialGradient(W / 2, 950, 80, W / 2, 950, 1200)
    g.add_color_stop_rgb(0, *hexc("#fff1c2"))
    g.add_color_stop_rgb(0.45, *hexc("#f5b45a"))
    g.add_color_stop_rgb(1, *hexc("#6a2a0a"))
    ctx.set_source(g)
    ctx.paint()
    # storm: puppet lightning + rain slashes + swirling clouds
    def cloud():
        ctx.move_to(-50, 520)
        for k in range(9):
            x = -50 + k * 150
            ctx.curve_to(x + 30, 380, x + 120, 380, x + 150, 520)
        ctx.line_to(W + 100, -50)
        ctx.line_to(-50, -50)
        ctx.close_path()
    leather(ctx, cloud, hexc("#2a3a6a"), 0.85, True, 1)

    def bolt():
        pts = [(760, 420), (700, 620), (770, 630), (680, 860), (800, 600), (730, 590), (800, 420)]
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
    leather(ctx, bolt, hexc("#ffe14a"), 0.95, False, 2, 5)
    ctx.set_source_rgba(0.15, 0.08, 0.04, 0.55)
    ctx.set_line_width(4)
    r = random.Random(3)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(500, 1500)
        ctx.move_to(x, y)
        ctx.line_to(x - 30, y + 90)
        ctx.stroke()
    # a demon chasing from behind (dark leather, red holes)
    def demon_body():
        ctx.move_to(60, 1650)
        ctx.curve_to(40, 1300, 120, 1050, 230, 1000)
        ctx.line_to(260, 900)
        ctx.line_to(300, 990)
        ctx.curve_to(380, 1000, 420, 1100, 400, 1250)
        ctx.curve_to(390, 1450, 360, 1600, 330, 1650)
        ctx.close_path()
    leather(ctx, demon_body, hexc("#3a0a14"), 0.92, True, 4)
    for hx, side in ((235, -1), (330, 1)):
        def horn(hx=hx, side=side):
            ctx.move_to(hx, 1000)
            ctx.curve_to(hx + side * 30, 920, hx + side * 60, 880, hx + side * 40, 830)
            ctx.curve_to(hx + side * 20, 900, hx - side * 10, 940, hx - side * 20, 990)
            ctx.close_path()
        leather(ctx, horn, hexc("#e8d8b0"), 0.95, False, 5, 4)
    for ex in (265, 315):
        ctx.set_source_rgb(1, 0.15, 0.1)
        ctx.arc(ex, 1060, 12, 0, TAU)
        ctx.fill()
    # QUEEN NILA in profile (classical puppet proportions: big almond eye, crown, flared saree)
    def skirt():
        ctx.move_to(560, 1120)
        ctx.curve_to(520, 1300, 470, 1500, 420, 1680)
        ctx.line_to(860, 1680)
        ctx.curve_to(800, 1500, 740, 1300, 720, 1120)
        ctx.close_path()
    leather(ctx, skirt, hexc("#2e8b57"), 0.9, True, 6)

    def border():
        ctx.rectangle(420, 1620, 440, 60)
    leather(ctx, border, hexc("#d4a017"), 0.95, True, 7, 4)

    def torso():
        ctx.move_to(570, 900)
        ctx.curve_to(540, 980, 550, 1080, 560, 1130)
        ctx.line_to(725, 1130)
        ctx.curve_to(735, 1040, 720, 950, 690, 900)
        ctx.close_path()
    leather(ctx, torso, hexc("#c0392b"), 0.9, True, 8)

    def pallu():
        ctx.move_to(570, 905)
        ctx.curve_to(470, 980, 430, 1150, 360, 1290)
        ctx.line_to(420, 1310)
        ctx.curve_to(480, 1180, 530, 1060, 600, 960)
        ctx.close_path()
    leather(ctx, pallu, hexc("#e67e22"), 0.85, True, 9)

    def head():
        ctx.move_to(610, 900)                 # neck
        ctx.line_to(600, 840)
        ctx.curve_to(560, 820, 545, 760, 560, 710)    # back of head
        ctx.curve_to(580, 640, 660, 620, 700, 660)    # crown line
        ctx.curve_to(715, 690, 720, 715, 735, 740)    # forehead
        ctx.line_to(758, 772)                          # nose
        ctx.line_to(735, 782)
        ctx.curve_to(742, 795, 740, 805, 730, 810)    # lips
        ctx.curve_to(728, 830, 712, 845, 690, 845)    # chin
        ctx.line_to(680, 900)
        ctx.close_path()
    leather(ctx, head, hexc("#f2b27a"), 0.95, False, 10)
    ctx.set_source_rgb(0.12, 0.05, 0.02)                 # big almond eye + brow
    ctx.save()
    ctx.translate(700, 735)
    ctx.scale(26, 11)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgb(1, 0.97, 0.88)
    ctx.save()
    ctx.translate(704, 735)
    ctx.scale(10, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgb(0.12, 0.05, 0.02)
    ctx.set_line_width(5)
    ctx.move_to(675, 715)
    ctx.curve_to(690, 705, 715, 708, 728, 718)
    ctx.stroke()

    def hair():
        ctx.move_to(600, 840)
        ctx.curve_to(520, 860, 470, 960, 480, 1080)
        ctx.curve_to(520, 980, 560, 900, 610, 870)
        ctx.close_path()
    leather(ctx, hair, hexc("#1a1210"), 0.95, True, 11)

    def crown():
        ctx.move_to(570, 690)
        for k in range(6):
            x = 575 + k * 24
            ctx.line_to(x + 12, 580 - (20 if k % 2 == 0 else 0))
            ctx.line_to(x + 24, 660 - k * 4)
        ctx.line_to(705, 665)
        ctx.close_path()
    leather(ctx, crown, hexc("#f1c40f"), 0.95, True, 12, 5)
    # arms cradling the baby + the baby bundle
    def arm():
        ctx.move_to(690, 930)
        ctx.curve_to(780, 980, 800, 1050, 770, 1080)
        ctx.line_to(740, 1060)
        ctx.curve_to(760, 1030, 740, 990, 680, 970)
        ctx.close_path()
    leather(ctx, arm, hexc("#f2b27a"), 0.95, False, 13)

    def baby():
        ctx.save()
        ctx.translate(770, 1010)
        ctx.rotate(-0.4)
        ctx.scale(95, 60)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
    leather(ctx, baby, hexc("#f7e7c6"), 0.95, True, 14)
    ctx.set_source_rgb(0.95, 0.75, 0.55)
    ctx.arc(830, 975, 28, 0, TAU)
    ctx.fill()
    ctx.set_source_rgb(0.12, 0.05, 0.02)
    ctx.set_line_width(4)
    ctx.arc(830, 975, 28, 0, TAU)
    ctx.stroke()
    ctx.set_source_rgb(1, 0.3, 0.3)               # the baby's tiny red glow - his demon half
    ctx.arc(842, 970, 5, 0, TAU)
    ctx.fill()
    for x, y in ((690, 930), (600, 905), (760, 1070)):
        rivet(ctx, x, y)
    # bamboo control sticks
    ctx.set_source_rgba(0.35, 0.2, 0.08, 0.9)
    ctx.set_line_width(8)
    for x0, y0 in ((640, 1300), (770, 1075), (240, 1300)):
        ctx.move_to(x0, y0)
        ctx.line_to(x0 + 40, H + 40)
        ctx.stroke()
    # stage frame + caption
    ctx.set_source_rgb(0.25, 0.1, 0.03)
    ctx.rectangle(0, 1700, W, H)
    ctx.fill()
    for k in range(18):
        ctx.set_source_rgb(*hexc("#d4a017"))
        ctx.move_to(k * 60, 1700)
        ctx.line_to(k * 60 + 30, 1740)
        ctx.line_to(k * 60 + 60, 1700)
        ctx.fill()
    v = cairo.RadialGradient(W / 2, 950, 500, W / 2, 950, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    ctx.set_source(v)
    ctx.paint()
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    for txt, y, size, col in (("She ran through the storm...", 1820, 54, (1, 0.92, 0.75)),):
        ctx.set_font_size(size)
        ctx.set_source_rgb(*col)
        ctx.move_to(W / 2 - ctx.text_extents(txt).x_advance / 2, y)
        ctx.show_text(txt)
    surf.write_to_png(path)
    img = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    tex = ndimage.gaussian_filter(np.random.default_rng(1).standard_normal((H, W)), 1.2)
    weave = 0.03 * (np.sin(np.arange(W) * 0.9)[None, :] + np.sin(np.arange(H) * 0.9)[:, None])
    img *= (1 + 0.05 * tex + weave)[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)


# ======================================================================== 2. DARK COMIC
def halftone(gray, cell=10, angle=0.4):
    """Classic comic halftone dots from a grayscale image (0..1, 1 = white)."""
    h, w = gray.shape
    out = np.ones_like(gray)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = math.cos(angle), math.sin(angle)
    u = (xx * c + yy * s) / cell
    v = (-xx * s + yy * c) / cell
    fu, fv = u - np.floor(u) - 0.5, v - np.floor(v) - 0.5
    d = np.sqrt(fu * fu + fv * fv)
    radius = np.sqrt(np.clip(1 - gray, 0, 1)) * 0.6
    out[d < radius] = 0.0
    return out


def comic(path):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    # shading layer (grayscale) for the halftone: light from the lightning, top-right
    g = cairo.LinearGradient(W, 0, 0, H)
    g.add_color_stop_rgb(0, 0.95, 0.95, 0.95)
    g.add_color_stop_rgb(1, 0.25, 0.25, 0.25)
    ctx.set_source(g)
    ctx.paint()
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., 0].astype(np.float32) / 255
    ht = halftone(a, 12, 0.6)
    base = np.stack([ht, ht, ht], -1)
    # ink drawing on top
    ink = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(ink)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # panel borders (3 panels)
    def panel(x, y, w, h):
        c.set_source_rgb(0, 0, 0)
        c.set_line_width(14)
        c.rectangle(x, y, w, h)
        c.stroke()
    # big lightning
    c.set_source_rgb(1, 1, 1)
    pts = [(820, 40), (740, 300), (820, 310), (700, 600), (860, 280), (780, 270), (880, 40)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill_preserve()
    c.set_source_rgb(0, 0, 0)
    c.set_line_width(8)
    c.stroke()
    # speed / rain lines
    r = random.Random(5)
    for _ in range(70):
        x, y = r.uniform(0, W), r.uniform(0, 1250)
        c.set_line_width(r.uniform(2, 5))
        c.move_to(x, y)
        c.line_to(x - 60, y + 160)
        c.stroke()
    # panel 1 (top): Nila running, black silhouette with white rim, baby in arms
    c.set_source_rgb(0, 0, 0)
    c.move_to(320, 1180)
    c.curve_to(300, 1000, 340, 820, 430, 740)        # back
    c.curve_to(470, 700, 520, 700, 540, 720)
    c.curve_to(570, 640, 640, 620, 660, 680)          # head
    c.curve_to(690, 700, 690, 760, 650, 790)
    c.curve_to(700, 820, 760, 860, 760, 930)          # arm with baby
    c.curve_to(700, 960, 640, 930, 600, 900)
    c.curve_to(600, 1000, 620, 1100, 700, 1180)       # flowing saree forward
    c.close_path()
    c.fill()
    c.move_to(430, 760)                                # hair whipping in the wind
    c.curve_to(330, 760, 250, 720, 150, 760)
    c.curve_to(260, 700, 360, 700, 440, 730)
    c.fill()
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(5)
    c.move_to(660, 680)
    c.curve_to(690, 700, 690, 760, 650, 790)
    c.stroke()
    c.set_source_rgb(1, 1, 1)                          # baby bundle
    c.save()
    c.translate(720, 880)
    c.rotate(-0.5)
    c.scale(70, 45)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    c.fill_preserve()
    c.set_source_rgb(0, 0, 0)
    c.set_line_width(6)
    c.stroke()
    panel(30, 30, W - 60, 1220)
    # panel 2 (bottom-left): extreme close-up of a red demon eye
    c.set_source_rgb(0, 0, 0)
    c.rectangle(30, 1280, 500, 380)
    c.fill()
    c.set_source_rgb(0.9, 0.05, 0.1)
    c.move_to(80, 1470)
    c.curve_to(200, 1360, 360, 1360, 480, 1470)
    c.curve_to(360, 1560, 200, 1560, 80, 1470)
    c.fill()
    c.set_source_rgb(0, 0, 0)
    c.save()
    c.translate(280, 1470)
    c.scale(18, 60)
    c.arc(0, 0, 1, 0, TAU)
    c.restore()
    c.fill()
    panel(30, 1280, 500, 380)
    # panel 3 (bottom-right): the baby's tiny hand, a red vein glowing
    c.set_source_rgb(1, 1, 1)
    c.rectangle(550, 1280, 500, 380)
    c.fill()
    c.set_source_rgb(0, 0, 0)
    c.set_line_width(7)
    c.arc(800, 1500, 110, math.pi * 0.9, math.pi * 2.1)
    c.stroke()
    for k in range(4):
        c.arc(720 + k * 50, 1420, 28, math.pi, TAU)
        c.stroke()
    c.set_source_rgb(0.9, 0.05, 0.1)
    c.set_line_width(5)
    c.move_to(760, 1560)
    c.line_to(790, 1500)
    c.line_to(770, 1460)
    c.line_to(810, 1420)
    c.stroke()
    panel(550, 1280, 500, 380)
    # caption boxes
    def caption(x, y, txt, size=40):
        c.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        tw = c.text_extents(txt).x_advance
        c.set_source_rgb(1, 0.95, 0.6)
        c.rectangle(x, y - size, tw + 30, size + 22)
        c.fill_preserve()
        c.set_source_rgb(0, 0, 0)
        c.set_line_width(5)
        c.stroke()
        c.move_to(x + 15, y)
        c.show_text(txt)
    caption(60, 110, "THE UNDERWORLD. 18 YEARS AGO.", 40)
    caption(60, 1220, "She stole the one thing he wanted most...", 34)
    caption(80, 1640, "HIS SON.", 46)
    c.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(110)
    c.set_source_rgb(0.9, 0.05, 0.1)
    c.move_to(80, 1860)
    c.show_text("KRAKOOM!")
    c.set_source_rgb(0, 0, 0)
    c.set_line_width(6)
    c.move_to(80, 1860)
    c.text_path("KRAKOOM!")
    c.stroke()
    ink.flush()
    arr = np.ndarray((H, W, 4), np.uint8, ink.get_data()).astype(np.float32) / 255
    alpha = arr[..., 3:4]
    rgb = arr[..., [2, 1, 0]] / np.maximum(alpha, 1e-4)
    img = base * (1 - alpha) + rgb * alpha
    paper = 1 + 0.03 * ndimage.gaussian_filter(np.random.default_rng(2).standard_normal((H, W)), 2)[..., None]
    img = img * np.array([1.0, 0.97, 0.9]) * paper
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(path)


if __name__ == "__main__":
    tholu(os.path.join(HERE, "look1_tholu_bommalata.png"))
    comic(os.path.join(HERE, "look2_dark_comic.png"))
    print("done")
