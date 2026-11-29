"""Manhwa-style portrait rig (semi-realistic, cel-shaded) for 'Son vs Father'.

draw_portrait(ctx, x, y, s, who, mode="human", t=0)
  who : "raktaasur" | "arjun"
  mode: "human" | "demon"   (demon = horns, red slit eyes, veins, pale skin)
Usage (character sheet): python manhwa_rig.py
"""
import math
import os

import cairo

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


SPECS = {
    "raktaasur": dict(skin="#e9b896", shade="#c98b6c", hair="#0d0a12", hair_hi="#4a4a7a", iris="#d9a21b",
                      jaw=1.0, age=1.0, hair_style="long_back", collar="#141018", trim="#c9a227", gem="#c0102a",
                      brow_tilt=-0.18),
    "arjun": dict(skin="#e8b48f", shade="#c98a68", hair="#1e1410", hair_hi="#6a4a3a", iris="#6b3a1e",
                  jaw=0.85, age=0.0, hair_style="messy", collar="#a8342a", trim="#e0b04a", gem=None, brow_tilt=-0.05),
}


def P(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        if len(p) == 6:
            ctx.curve_to(*p)
        else:
            ctx.line_to(*p)
    if close:
        ctx.close_path()


def face_path(ctx, jaw):
    j = jaw
    P(ctx, [(-0.36, -0.38),
            (-0.43, -0.18, -0.43, 0.02, -0.39, 0.16),
            (-0.35, 0.3, -0.3 * j, 0.42, -0.2 * j, 0.5),
            (-0.1, 0.58, 0.0, 0.62, 0.06, 0.61),
            (0.16, 0.6, 0.26 * j, 0.52, 0.33, 0.38),
            (0.39, 0.25, 0.42, 0.08, 0.41, -0.08),
            (0.41, -0.2, 0.4, -0.32, 0.36, -0.42),
            (0.2, -0.56, -0.2, -0.56, -0.36, -0.38)])


def draw_portrait(ctx, x, y, s, who="raktaasur", mode="human", t=0.0):
    sp = SPECS[who]
    demon = mode == "demon"
    skin = hexc(sp["skin"])
    shade = hexc(sp["shade"])
    if demon:
        skin = mix(skin, (0.82, 0.78, 0.82), 0.45)
        shade = mix(shade, (0.45, 0.35, 0.45), 0.45)
    hair, hair_hi = hexc(sp["hair"]), hexc(sp["hair_hi"])
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    # ---------------- back hair
    ctx.set_source_rgb(*hair)
    if sp["hair_style"] == "long_back":
        P(ctx, [(-0.42, -0.4), (-0.6, -0.1, -0.62, 0.5, -0.66, 1.05), (-0.4, 1.1), (-0.3, 0.6, -0.3, 0.2, -0.25, 0.0),
                (0.3, 0.0), (0.38, 0.4, 0.5, 0.8, 0.62, 1.08), (0.7, 1.05), (0.62, 0.5, 0.58, -0.1, 0.42, -0.4)])
        ctx.fill()
    else:
        P(ctx, [(-0.44, -0.3), (-0.55, -0.05, -0.5, 0.2, -0.42, 0.3), (0.42, 0.3), (0.52, 0.1, 0.52, -0.1, 0.44, -0.3)])
        ctx.fill()

    # ---------------- neck + collar / armour
    ctx.set_source_rgb(*shade)
    P(ctx, [(-0.17, 0.45), (0.17, 0.45), (0.2, 0.95), (-0.2, 0.95)])
    ctx.fill()
    ctx.set_source_rgb(*mix(shade, (0, 0, 0), 0.25))                 # shadow under the jaw
    P(ctx, [(-0.17, 0.48), (0.17, 0.5), (0.16, 0.6, 0.0, 0.66, -0.16, 0.6)])
    ctx.fill()
    col, trim = hexc(sp["collar"]), hexc(sp["trim"])
    ctx.set_source_rgb(*col)
    if who == "raktaasur":                                             # high armoured collar + cape
        P(ctx, [(-1.0, 1.6), (-0.95, 1.0, -0.7, 0.85, -0.42, 0.82), (-0.3, 0.6), (-0.18, 0.86), (0.18, 0.86), (0.3, 0.6),
                (0.42, 0.82), (0.7, 0.85, 0.95, 1.0, 1.0, 1.6)])
        ctx.fill()
        ctx.set_source_rgb(*trim)
        ctx.set_line_width(0.025)
        P(ctx, [(-0.3, 0.6), (-0.18, 0.86), (0.18, 0.86), (0.3, 0.6)], close=False)
        ctx.stroke()
        for side in (-1, 1):                                           # spiked pauldrons
            ctx.set_source_rgb(*mix(col, (1, 1, 1), 0.08))
            P(ctx, [(side * 0.55, 0.9), (side * 0.95, 0.92, side * 1.05, 1.1, side * 1.05, 1.3), (side * 0.6, 1.25)])
            ctx.fill()
            ctx.set_source_rgb(*trim)
            P(ctx, [(side * 0.7, 0.92), (side * 0.85, 0.7), (side * 0.8, 0.95)])
            ctx.fill()
        ctx.set_source_rgb(*hexc("#5a0a14"))                           # crimson inner lining
        P(ctx, [(-0.18, 0.86), (0.0, 1.2), (0.18, 0.86)])
        ctx.fill()
    else:                                                              # simple kurta + shawl
        P(ctx, [(-1.0, 1.6), (-0.95, 1.05, -0.65, 0.9, -0.2, 0.86), (0.0, 1.05), (0.2, 0.86),
                (0.65, 0.9, 0.95, 1.05, 1.0, 1.6)])
        ctx.fill()
        ctx.set_source_rgb(*trim)
        P(ctx, [(0.2, 0.86), (0.6, 0.92), (-0.2, 1.6), (-0.5, 1.6)])
        ctx.fill()
        ctx.set_source_rgb(*hexc("#c0102a"))                           # sacred thread on the neck
        ctx.set_line_width(0.012)
        ctx.move_to(-0.16, 0.7)
        ctx.curve_to(-0.1, 0.82, 0.1, 0.82, 0.16, 0.7)
        ctx.stroke()

    # ---------------- ear
    ctx.set_source_rgb(*skin)
    P(ctx, [(-0.38, -0.08), (-0.5, -0.12, -0.52, 0.1, -0.42, 0.2), (-0.38, 0.12)])
    ctx.fill()
    ctx.set_source_rgb(*shade)
    P(ctx, [(-0.4, -0.04), (-0.47, -0.05, -0.47, 0.08, -0.42, 0.13), (-0.4, 0.08)])
    ctx.fill()

    # ---------------- face (two-tone cel shading, light from the left)
    face_path(ctx, sp["jaw"])
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    face_path(ctx, sp["jaw"])
    ctx.clip()
    ctx.set_source_rgb(*shade)
    P(ctx, [(0.22, -0.6), (0.3, -0.2, 0.32, 0.1, 0.26, 0.3), (0.2, 0.45, 0.1, 0.55, 0.05, 0.7), (0.6, 0.7), (0.6, -0.6)])
    ctx.fill()
    P(ctx, [(-0.36, 0.2), (-0.25, 0.3, -0.18, 0.42, -0.12, 0.62), (-0.5, 0.62)])        # jaw shadow
    ctx.set_source_rgba(*shade, 0.6)
    ctx.fill()
    ctx.set_source_rgba(*mix(shade, (0, 0, 0), 0.3), 0.55)                              # hairline shadow
    P(ctx, [(-0.45, -0.3), (-0.1, -0.22, 0.2, -0.25, 0.45, -0.2), (0.45, -0.6), (-0.45, -0.6)])
    ctx.fill()
    if demon:                                                                           # dark veins
        ctx.set_source_rgba(0.35, 0.02, 0.15, 0.8)
        ctx.set_line_width(0.009)
        for pts in (((-0.35, 0.45), (-0.3, 0.3), (-0.33, 0.18), (-0.28, 0.05)),
                    ((0.34, 0.3), (0.28, 0.2), (0.3, 0.1)), ((-0.1, 0.6), (-0.06, 0.5), (-0.1, 0.42))):
            P(ctx, pts, close=False)
            ctx.stroke()
    ctx.restore()

    # ---------------- nose + mouth
    dark_line = mix(shade, (0.2, 0.05, 0.05), 0.55)
    ctx.set_source_rgb(*dark_line)
    ctx.set_line_width(0.012)
    P(ctx, [(0.05, -0.02), (0.06, 0.08, 0.1, 0.18, 0.13, 0.24), (0.11, 0.27, 0.07, 0.27, 0.04, 0.25)], close=False)
    ctx.stroke()
    ctx.set_source_rgba(*shade, 1)
    P(ctx, [(0.13, 0.24), (0.16, 0.18, 0.14, 0.08, 0.09, 0.0), (0.12, 0.1, 0.15, 0.2, 0.13, 0.24)])
    ctx.fill()
    lip = mix(skin, (0.6, 0.25, 0.25), 0.45)
    ctx.set_source_rgb(*dark_line)
    ctx.set_line_width(0.012)
    smirk = 0.012 if who == "raktaasur" else 0.0
    P(ctx, [(-0.06, 0.375), (0.0, 0.365, 0.08, 0.37, 0.16, 0.36 - smirk)], close=False)
    ctx.stroke()
    ctx.set_source_rgba(*lip, 0.9)
    P(ctx, [(-0.02, 0.39), (0.03, 0.42, 0.1, 0.42, 0.13, 0.39)], close=False)
    ctx.set_line_width(0.014)
    ctx.stroke()

    # ---------------- eyes (almond, coloured iris, heavy upper lash)
    iris = hexc("#d81020") if demon else hexc(sp["iris"])
    for ex, w, far in ((-0.14, 0.17, False), (0.24, 0.13, True)):
        ey = 0.0
        hgt = 0.055 if who == "raktaasur" else 0.062
        ctx.save()
        P(ctx, [(ex - w / 2, ey + 0.005), (ex - w / 4, ey - hgt, ex + w / 4, ey - hgt * 1.05, ex + w / 2, ey - 0.01),
                (ex + w / 4, ey + hgt * 0.75, ex - w / 4, ey + hgt * 0.8, ex - w / 2, ey + 0.005)])
        ctx.set_source_rgb(0.97, 0.95, 0.93)
        ctx.fill_preserve()
        ctx.clip()
        ir = 0.034 if not far else 0.028
        ix = ex + (0.01 if not far else 0.0)
        if demon:
            g = cairo.RadialGradient(ix, ey, 0, ix, ey, 0.09)
            g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.9)
            g.add_color_stop_rgba(1, 1, 0.1, 0.15, 0.0)
            ctx.set_source(g)
            ctx.paint()
        g = cairo.RadialGradient(ix, ey - 0.01, 0.003, ix, ey, ir)
        g.add_color_stop_rgb(0, *mix(iris, (1, 1, 1), 0.35))
        g.add_color_stop_rgb(1, *mix(iris, (0, 0, 0), 0.35))
        ctx.set_source(g)
        ctx.arc(ix, ey, ir, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(0.04, 0.02, 0.03)
        if demon:                                                       # slit pupil
            ctx.save()
            ctx.translate(ix, ey)
            ctx.scale(0.006, ir * 0.9)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()
        else:
            ctx.arc(ix, ey, ir * 0.42, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ix + ir * 0.35, ey - ir * 0.4, ir * 0.22, 0, TAU)
        ctx.fill()
        ctx.restore()
        # heavy upper lash line, tapered, with a flick
        ctx.set_source_rgb(0.06, 0.03, 0.05)
        P(ctx, [(ex - w / 2 - 0.01, ey + 0.01), (ex - w / 4, ey - hgt * 1.25, ex + w / 4, ey - hgt * 1.3, ex + w / 2 + 0.02, ey - 0.02),
                (ex + w / 4, ey - hgt * 0.9, ex - w / 4, ey - hgt * 0.9, ex - w / 2 + 0.01, ey + 0.005)])
        ctx.fill()
        ctx.set_source_rgba(*dark_line, 0.6)
        ctx.set_line_width(0.006)
        P(ctx, [(ex - w / 3, ey + hgt * 0.75), (ex, ey + hgt * 0.95, ex + w / 3, ey + hgt * 0.75, ex + w / 2, ey + 0.01)],
          close=False)
        ctx.stroke()
    # brows: thick, tapered, angled
    ctx.set_source_rgb(*mix(hair, skin, 0.08))
    for ex, w, side in ((-0.14, 0.2, -1), (0.24, 0.15, 1)):
        by = -0.1
        tilt = sp["brow_tilt"] - (0.12 if demon else 0)
        ctx.save()
        ctx.translate(ex, by)
        ctx.rotate(-side * tilt * 0.5)
        P(ctx, [(-w / 2, 0.01), (-w / 4, -0.03, w / 4, -0.04, w / 2, -0.005), (w / 4, -0.012, -w / 4, -0.005, -w / 2, 0.02)])
        ctx.fill()
        ctx.restore()

    # ---------------- front hair
    ctx.set_source_rgb(*hair)
    if sp["hair_style"] == "long_back":
        # swept back with a few sharp strands falling across the forehead
        P(ctx, [(-0.44, 0.0), (-0.5, -0.45, -0.25, -0.68, 0.08, -0.66), (0.35, -0.64, 0.5, -0.45, 0.46, -0.15),
                (0.4, -0.3, 0.3, -0.38, 0.15, -0.4), (0.0, -0.42, -0.25, -0.35, -0.36, -0.2)])
        ctx.fill()
        for (a, b, c) in (((0.0, -0.45), (0.06, -0.25), (0.02, -0.08)), ((0.08, -0.44), (0.18, -0.25), (0.16, -0.1)),
                          ((-0.1, -0.42), (-0.12, -0.25), (-0.18, -0.12))):
            P(ctx, [(a[0] - 0.03, a[1]), (b[0] - 0.01, b[1], c[0], c[1] - 0.05, c[0], c[1]), (b[0] + 0.03, b[1], a[0] + 0.04, a[1] - 0.02, a[0] + 0.03, a[1])])
            ctx.fill()
    else:
        # messy, wavy locks falling over the forehead
        P(ctx, [(-0.45, 0.05), (-0.55, -0.45, -0.25, -0.72, 0.1, -0.7), (0.4, -0.68, 0.56, -0.45, 0.47, -0.1),
                (0.42, -0.25, 0.36, -0.3, 0.3, -0.25), (0.26, -0.18), (0.2, -0.3), (0.1, -0.15), (0.04, -0.3),
                (-0.08, -0.12), (-0.12, -0.3), (-0.25, -0.15), (-0.3, -0.28), (-0.4, -0.1)])
        ctx.fill()
    # sheen
    ctx.set_source_rgba(*hair_hi, 0.75)
    ctx.set_line_width(0.018)
    for pts in (((-0.3, -0.5), (-0.15, -0.62), (0.05, -0.64), (0.22, -0.58)),
                ((-0.36, -0.36), (-0.3, -0.48), (-0.18, -0.55), (-0.05, -0.56))):
        P(ctx, [pts[0], (*pts[1], *pts[2], *pts[3])], close=False)
        ctx.stroke()

    # ---------------- crown / horns
    if who == "raktaasur":
        gold, gem = hexc(sp["trim"]), hexc(sp["gem"])
        ctx.set_source_rgb(*mix(gold, (0, 0, 0), 0.35))
        P(ctx, [(-0.42, -0.4), (-0.1, -0.5, 0.2, -0.5, 0.46, -0.38), (0.46, -0.32), (0.2, -0.42, -0.1, -0.42, -0.42, -0.34)])
        ctx.fill()
        ctx.set_source_rgb(*gold)
        for k in range(5):
            cx = -0.3 + k * 0.17
            P(ctx, [(cx - 0.04, -0.45), (cx, -0.6 - (0.05 if k == 2 else 0)), (cx + 0.04, -0.45)])
            ctx.fill()
        g = cairo.RadialGradient(0.06, -0.44, 0, 0.06, -0.44, 0.06)
        g.add_color_stop_rgb(0, *mix(gem, (1, 1, 1), 0.5))
        g.add_color_stop_rgb(1, *gem)
        ctx.set_source(g)
        P(ctx, [(0.06, -0.5), (0.1, -0.44), (0.06, -0.38), (0.02, -0.44)])
        ctx.fill()
        if demon:
            for side in (-1, 1):
                bx = side * 0.28 + 0.05
                ctx.set_source_rgb(0.08, 0.04, 0.06)
                P(ctx, [(bx - 0.05, -0.5), (bx + side * 0.05, -0.8, bx + side * 0.25, -0.95, bx + side * 0.2, -1.15),
                        (bx + side * 0.12, -0.95, bx + side * 0.0, -0.8, bx + 0.05, -0.5)])
                ctx.fill()
                ctx.set_source_rgba(1, 0.15, 0.2, 0.85)
                ctx.set_line_width(0.008)
                P(ctx, [(bx, -0.55), (bx + side * 0.05, -0.75), (bx + side * 0.12, -0.9)], close=False)
                ctx.stroke()
    ctx.restore()


def sheet(path):
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#1a1422"))
    g.add_color_stop_rgb(0.5, *hexc("#2a1626"))
    g.add_color_stop_rgb(1, *hexc("#120e18"))
    ctx.set_source(g)
    ctx.paint()
    glow = cairo.RadialGradient(W / 2, 560, 40, W / 2, 560, 520)
    glow.add_color_stop_rgba(0, 0.95, 0.75, 0.35, 0.35)
    glow.add_color_stop_rgba(1, 0.95, 0.75, 0.35, 0)
    ctx.set_source(glow)
    ctx.paint()
    draw_portrait(ctx, W / 2, 560, 560, "raktaasur", "human")
    for cx, who, mode, col in ((270, "raktaasur", "demon", (0.75, 0.05, 0.1)), (810, "arjun", "human", (0.95, 0.6, 0.3))):
        gg = cairo.RadialGradient(cx, 1430, 20, cx, 1430, 360)
        gg.add_color_stop_rgba(0, *col, 0.4)
        gg.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(gg)
        ctx.paint()
        ctx.save()
        ctx.rectangle(cx - 270, 1100, 540, 640)
        ctx.clip()
        draw_portrait(ctx, cx, 1420, 380, who, mode)
        ctx.restore()
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)

    def label(txt, x, y, size, col):
        ctx.set_font_size(size)
        ctx.set_source_rgb(*col)
        ctx.move_to(x - ctx.text_extents(txt).x_advance / 2, y)
        ctx.show_text(txt)
    label("RAKTAASUR", W / 2, 110, 64, hexc("#e8c46a"))
    label("THE KING  -  HUMAN FORM", W / 2, 160, 26, hexc("#c9b8c8"))
    label("DEMON AWAKENING", 270, 1800, 34, hexc("#ff4a5a"))
    label("ARJUN  -  HIS SON", 810, 1800, 34, hexc("#ffc27a"))
    label("Same eyes. Same blood.", W / 2, 1870, 30, hexc("#c9b8c8"))
    surf.write_to_png(path)


if __name__ == "__main__":
    sheet(os.path.join(HERE, "manhwa_sheet.png"))
    print("done")
