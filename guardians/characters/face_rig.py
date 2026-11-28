"""Flat-vector face rig with expressions (original characters, our own drawing).

draw_face(ctx, x, y, size, char, expr, look=(0,0), blink=1.0)
  char: "prakash" | "amma" | "andhakaar_unmasked"
  expr: happy, laugh, loving, sad, crying, shocked, angry, determined, evil, worried, neutral
Usage (expression sheet): python face_rig.py
"""
import math
import os

import cairo

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


CHARS = {
    "prakash": dict(skin=hexc("#c98a5e"), shade=hexc("#a86b44"), hair=hexc("#26170f"), cloth=hexc("#b8402a"),
                    cloth2=hexc("#e8b04a"), hair_style="wavy"),
    "amma": dict(skin=hexc("#b97a52"), shade=hexc("#97603e"), hair=hexc("#1e120c"), cloth=hexc("#2e7d6b"),
                 cloth2=hexc("#e8b04a"), hair_style="bun"),
    "andhakaar_unmasked": dict(skin=hexc("#8a6a5e"), shade=hexc("#5e4440"), hair=hexc("#0e0a10"), cloth=hexc("#2a0a14"),
                               cloth2=hexc("#ff3347"), hair_style="wild"),
}

# expression -> (brow_tilt, brow_raise, eye, mouth, blush, tears)
EXPR = {
    "neutral":    (0.0, 0.0, "open", "line", 0.0, 0),
    "happy":      (0.05, 0.03, "open", "smile", 0.6, 0),
    "laugh":      (0.08, 0.05, "closed_happy", "laugh", 0.8, 0),
    "loving":     (0.12, 0.02, "soft", "soft_smile", 1.0, 0),
    "sad":        (0.35, 0.02, "sad", "frown", 0.0, 0),
    "crying":     (0.45, 0.04, "crying", "cry", 0.5, 2),
    "shocked":    (0.0, 0.09, "wide", "o", 0.0, 0),
    "angry":      (-0.45, -0.03, "angry", "teeth", 0.0, 0),
    "determined": (-0.25, -0.01, "focused", "firm", 0.0, 0),
    "evil":       (-0.4, -0.02, "evil", "smirk", 0.0, 0),
    "worried":    (0.3, 0.05, "open", "wobble", 0.0, 0),
}


def _face_path(ctx):
    ctx.move_to(-0.44, -0.32)
    ctx.curve_to(-0.47, 0.06, -0.44, 0.34, -0.25, 0.52)
    ctx.curve_to(-0.12, 0.63, 0.12, 0.63, 0.25, 0.52)
    ctx.curve_to(0.44, 0.34, 0.47, 0.06, 0.44, -0.32)
    ctx.curve_to(0.40, -0.64, -0.40, -0.64, -0.44, -0.32)
    ctx.close_path()


def _ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def draw_face(ctx, x, y, size, char="prakash", expr="happy", look=(0.0, 0.0), blink=1.0, t=0.0, corrupt=0.0):
    c = CHARS[char]
    tilt, raise_, eye, mouth, blush, tears = EXPR[expr]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(size, size)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    # ---- shoulders / clothing
    ctx.move_to(-0.95, 1.5)
    ctx.curve_to(-0.9, 1.0, -0.6, 0.86, -0.18, 0.8)
    ctx.line_to(0.18, 0.8)
    ctx.curve_to(0.6, 0.86, 0.9, 1.0, 0.95, 1.5)
    ctx.close_path()
    ctx.set_source_rgb(*c["cloth"])
    ctx.fill()
    if char == "prakash":                      # shawl draped over one shoulder
        ctx.move_to(0.25, 0.82)
        ctx.curve_to(0.55, 0.9, 0.7, 1.1, 0.75, 1.5)
        ctx.line_to(0.45, 1.5)
        ctx.curve_to(0.35, 1.2, 0.2, 1.0, -0.1, 0.85)
        ctx.close_path()
        ctx.set_source_rgb(*c["cloth2"])
        ctx.fill()
    elif char == "amma":                       # saree pallu with a gold border
        ctx.move_to(-0.6, 0.9)
        ctx.curve_to(-0.2, 0.85, 0.3, 1.1, 0.55, 1.5)
        ctx.line_to(0.25, 1.5)
        ctx.curve_to(0.0, 1.2, -0.4, 1.0, -0.75, 1.0)
        ctx.close_path()
        ctx.set_source_rgb(*hexc("#c0392b"))
        ctx.fill()
        ctx.set_source_rgb(*c["cloth2"])
        ctx.set_line_width(0.035)
        ctx.move_to(-0.6, 0.9)
        ctx.curve_to(-0.2, 0.85, 0.3, 1.1, 0.55, 1.5)
        ctx.stroke()
    # neck
    ctx.rectangle(-0.14, 0.4, 0.28, 0.45)
    ctx.set_source_rgb(*c["shade"])
    ctx.fill()

    # ---- back hair
    ctx.set_source_rgb(*c["hair"])
    if c["hair_style"] == "wavy":
        ctx.move_to(-0.5, -0.2)
        ctx.curve_to(-0.56, -0.05, -0.54, 0.05, -0.47, 0.1)
        ctx.line_to(0.47, 0.1)
        ctx.curve_to(0.54, 0.05, 0.56, -0.05, 0.5, -0.2)
        ctx.close_path()
        ctx.fill()
    elif c["hair_style"] == "bun":
        _ellipse(ctx, 0.0, -0.62, 0.2, 0.15)
        ctx.fill()
        ctx.move_to(-0.48, -0.25)
        ctx.curve_to(-0.52, 0.1, -0.48, 0.2, -0.42, 0.25)
        ctx.line_to(0.42, 0.25)
        ctx.curve_to(0.48, 0.2, 0.52, 0.1, 0.48, -0.25)
        ctx.close_path()
        ctx.fill()
    else:  # wild
        for k in range(9):
            a = math.pi + k * math.pi / 8
            ctx.move_to(0, -0.1)
            ctx.line_to(math.cos(a - 0.15) * 0.6, -0.1 + math.sin(a - 0.15) * 0.75)
            ctx.line_to(math.cos(a) * 0.78, -0.1 + math.sin(a) * 0.9)
            ctx.line_to(math.cos(a + 0.15) * 0.6, -0.1 + math.sin(a + 0.15) * 0.75)
            ctx.close_path()
        ctx.fill()

    # ---- ears
    for side in (-1, 1):
        _ellipse(ctx, side * 0.46, 0.04, 0.08, 0.13)
        ctx.set_source_rgb(*c["shade"])
        ctx.fill()
        if char == "amma":                     # gold earrings
            ctx.set_source_rgb(*c["cloth2"])
            ctx.arc(side * 0.47, 0.2, 0.035, 0, TAU)
            ctx.fill()

    # ---- face with cel shading on one side
    _face_path(ctx)
    ctx.set_source_rgb(*c["skin"])
    ctx.fill()
    ctx.save()
    _face_path(ctx)
    ctx.clip()
    ctx.move_to(0.18, -0.7)
    ctx.curve_to(0.32, -0.2, 0.34, 0.25, 0.1, 0.7)
    ctx.line_to(0.6, 0.7)
    ctx.line_to(0.6, -0.7)
    ctx.close_path()
    ctx.set_source_rgba(*c["shade"], 0.55)
    ctx.fill()
    ctx.restore()

    # ---- corruption cracks (for the fall)
    if corrupt > 0:
        ctx.save()
        _face_path(ctx)
        ctx.clip()
        ctx.set_source_rgba(1, 0.15, 0.2, corrupt)
        ctx.set_line_width(0.018)
        for pts in (((-0.42, -0.1), (-0.3, -0.05), (-0.32, 0.08), (-0.2, 0.15)),
                    ((0.42, -0.25), (0.3, -0.2), (0.28, -0.08)),
                    ((-0.1, 0.5), (-0.05, 0.38), (-0.12, 0.3))):
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.stroke()
        ctx.restore()

    # ---- front hair
    ctx.set_source_rgb(*c["hair"])
    if c["hair_style"] == "wavy":
        ctx.move_to(-0.5, -0.12)
        ctx.curve_to(-0.56, -0.5, -0.3, -0.78, 0.05, -0.74)
        ctx.curve_to(0.42, -0.72, 0.6, -0.48, 0.5, -0.12)
        ctx.curve_to(0.46, -0.28, 0.38, -0.36, 0.3, -0.38)
        ctx.curve_to(0.26, -0.3, 0.16, -0.26, 0.06, -0.3)       # swoop over the forehead
        ctx.curve_to(0.0, -0.38, -0.12, -0.42, -0.22, -0.36)
        ctx.curve_to(-0.3, -0.32, -0.4, -0.28, -0.5, -0.12)
        ctx.close_path()
        ctx.fill()
    elif c["hair_style"] == "bun":
        ctx.move_to(-0.48, -0.15)
        ctx.curve_to(-0.5, -0.55, -0.15, -0.68, 0.0, -0.64)
        ctx.curve_to(0.15, -0.68, 0.5, -0.55, 0.48, -0.15)
        ctx.curve_to(0.4, -0.4, 0.15, -0.46, 0.0, -0.42)         # centre parting
        ctx.curve_to(-0.15, -0.46, -0.4, -0.4, -0.48, -0.15)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(*hexc("#c0392b"))                     # sindoor in the parting
        ctx.set_line_width(0.02)
        ctx.move_to(0.0, -0.63)
        ctx.line_to(0.0, -0.45)
        ctx.stroke()
        ctx.arc(0.0, -0.27, 0.035, 0, TAU)                       # bindi
        ctx.fill()

    # ---- eyebrows
    ctx.set_source_rgb(*c["hair"])
    for side in (-1, 1):
        ctx.save()
        ctx.translate(side * 0.17, -0.16 - raise_)
        ctx.rotate(side * tilt)
        _ellipse(ctx, 0, 0, 0.1, 0.034 if char == "prakash" else 0.026)
        ctx.restore()
        ctx.fill()

    # ---- eyes
    lx, ly = look
    iris_col = (1, 0.12, 0.18) if (eye == "evil" or corrupt > 0.6) else hexc("#2a160c")
    for side in (-1, 1):
        ex, ey = side * 0.17, 0.0
        if eye == "closed_happy" or blink < 0.15:
            ctx.set_source_rgb(*c["hair"])
            ctx.set_line_width(0.03)
            if eye == "closed_happy":
                ctx.arc(ex, ey + 0.03, 0.06, math.pi + 0.3, TAU - 0.3)
            else:
                ctx.move_to(ex - 0.07, ey)
                ctx.line_to(ex + 0.07, ey)
            ctx.stroke()
            continue
        ry = {"wide": 0.085, "soft": 0.05, "focused": 0.05, "evil": 0.045}.get(eye, 0.065) * blink
        _ellipse(ctx, ex, ey, 0.095, ry)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        ctx.save()
        _ellipse(ctx, ex, ey, 0.095, ry)
        ctx.clip()
        ir = 0.035 if eye == "wide" else 0.05
        if eye == "evil" or corrupt > 0.6:
            ctx.set_source_rgba(1, 0.1, 0.15, 0.6)
            ctx.arc(ex + lx * 0.03, ey + ly * 0.02, ir * 2.2, 0, TAU)
            ctx.fill()
        ctx.set_source_rgb(*iris_col)
        ctx.arc(ex + lx * 0.03, ey + ly * 0.02, ir, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ex + lx * 0.03 + 0.017, ey + ly * 0.02 - 0.018, 0.013, 0, TAU)
        ctx.fill()
        # eyelids shape the emotion
        ctx.set_source_rgb(*c["skin"])
        if eye in ("sad", "crying", "soft"):
            ctx.move_to(ex - 0.12, ey - 0.1)
            ctx.line_to(ex + 0.12, ey - 0.1)
            ctx.line_to(ex + side * -0.12, ey - (0.0 if eye != "soft" else 0.03))
            ctx.close_path()
            ctx.fill()
        if eye in ("angry", "evil", "focused"):
            ctx.move_to(ex - 0.12, ey - 0.1)
            ctx.line_to(ex + 0.12, ey - 0.1)
            ctx.line_to(ex + side * 0.12, ey - (0.0 if eye != "focused" else 0.03))
            ctx.close_path()
            ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(*c["hair"])
        ctx.set_line_width(0.014)
        ctx.arc(ex, ey + 0.01, 0.097, math.pi + 0.25, TAU - 0.25)
        ctx.stroke()

    # ---- nose
    ctx.set_source_rgb(*c["shade"])
    ctx.set_line_width(0.02)
    ctx.move_to(0.02, 0.06)
    ctx.curve_to(0.05, 0.14, 0.05, 0.18, 0.0, 0.2)
    ctx.stroke()

    # ---- blush
    if blush > 0:
        ctx.set_source_rgba(0.95, 0.4, 0.4, 0.35 * blush)
        for side in (-1, 1):
            _ellipse(ctx, side * 0.27, 0.16, 0.08, 0.04)
            ctx.fill()

    # ---- beard shadow + moustache (Prakash)
    if char == "prakash":
        ctx.save()
        _face_path(ctx)
        ctx.clip()
        ctx.move_to(-0.44, 0.18)
        ctx.curve_to(-0.3, 0.3, -0.25, 0.22, -0.15, 0.24)
        ctx.curve_to(-0.05, 0.27, 0.05, 0.27, 0.15, 0.24)
        ctx.curve_to(0.25, 0.22, 0.3, 0.3, 0.44, 0.18)
        ctx.line_to(0.5, 0.7)
        ctx.line_to(-0.5, 0.7)
        ctx.close_path()
        ctx.set_source_rgba(*c["hair"], 0.16)
        ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(*c["hair"])
        ctx.move_to(-0.13, 0.29)
        ctx.curve_to(-0.08, 0.235, -0.02, 0.245, 0.0, 0.26)
        ctx.curve_to(0.02, 0.245, 0.08, 0.235, 0.13, 0.29)
        ctx.curve_to(0.08, 0.275, 0.03, 0.28, 0.0, 0.285)
        ctx.curve_to(-0.03, 0.28, -0.08, 0.275, -0.13, 0.29)
        ctx.close_path()
        ctx.fill()

    # ---- mouth
    mx, my = 0.0, 0.35
    lip = hexc("#6e2a22")
    ctx.set_line_width(0.025)
    if mouth == "smile":
        ctx.set_source_rgb(*lip)
        ctx.arc(mx, my - 0.07, 0.1, 0.45, math.pi - 0.45)
        ctx.stroke()
    elif mouth == "soft_smile":
        ctx.set_source_rgb(*lip)
        ctx.arc(mx, my - 0.05, 0.07, 0.6, math.pi - 0.6)
        ctx.stroke()
    elif mouth in ("laugh",):
        ctx.move_to(mx - 0.13, my - 0.03)
        ctx.curve_to(mx - 0.1, my + 0.14, mx + 0.1, my + 0.14, mx + 0.13, my - 0.03)
        ctx.close_path()
        ctx.set_source_rgb(*hexc("#4a1410"))
        ctx.fill()
        ctx.rectangle(mx - 0.1, my - 0.03, 0.2, 0.035)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        _ellipse(ctx, mx, my + 0.07, 0.06, 0.03)
        ctx.set_source_rgb(*hexc("#e06070"))
        ctx.fill()
    elif mouth == "frown":
        ctx.set_source_rgb(*lip)
        ctx.arc(mx, my + 0.08, 0.09, math.pi + 0.55, TAU - 0.55)
        ctx.stroke()
    elif mouth == "cry":
        ctx.move_to(mx - 0.11, my + 0.06)
        ctx.curve_to(mx - 0.06, my - 0.04, mx + 0.06, my - 0.04, mx + 0.11, my + 0.06)
        ctx.curve_to(mx + 0.05, my + 0.03, mx - 0.05, my + 0.03, mx - 0.11, my + 0.06)
        ctx.close_path()
        ctx.set_source_rgb(*hexc("#4a1410"))
        ctx.fill()
    elif mouth == "o":
        _ellipse(ctx, mx, my, 0.05, 0.07)
        ctx.set_source_rgb(*hexc("#4a1410"))
        ctx.fill()
    elif mouth == "teeth":
        ctx.rectangle(mx - 0.11, my - 0.03, 0.22, 0.07)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*lip)
        ctx.set_line_width(0.015)
        ctx.stroke()
        for k in range(1, 5):
            ctx.move_to(mx - 0.11 + k * 0.044, my - 0.03)
            ctx.line_to(mx - 0.11 + k * 0.044, my + 0.04)
        ctx.move_to(mx - 0.11, my + 0.005)
        ctx.line_to(mx + 0.11, my + 0.005)
        ctx.stroke()
    elif mouth == "firm":
        ctx.set_source_rgb(*lip)
        ctx.move_to(mx - 0.08, my)
        ctx.line_to(mx + 0.08, my - 0.005)
        ctx.stroke()
    elif mouth == "smirk":
        ctx.set_source_rgb(*lip)
        ctx.move_to(mx - 0.09, my + 0.01)
        ctx.curve_to(mx - 0.02, my + 0.02, mx + 0.06, my, mx + 0.11, my - 0.06)
        ctx.stroke()
    elif mouth == "wobble":
        ctx.set_source_rgb(*lip)
        ctx.move_to(mx - 0.09, my + 0.02)
        for k in range(1, 7):
            ctx.line_to(mx - 0.09 + k * 0.03, my + 0.02 + (0.015 if k % 2 else -0.01))
        ctx.stroke()
    else:
        ctx.set_source_rgb(*lip)
        ctx.move_to(mx - 0.07, my)
        ctx.line_to(mx + 0.07, my)
        ctx.stroke()

    # ---- tears
    if tears:
        for side in (-1, 1):
            ctx.set_source_rgba(0.55, 0.8, 1, 0.85)
            ctx.move_to(side * 0.13, 0.06)
            ctx.curve_to(side * 0.16, 0.2, side * 0.12, 0.3, side * 0.14, 0.42 + 0.03 * math.sin(t * 3))
            ctx.curve_to(side * 0.18, 0.3, side * 0.2, 0.2, side * 0.17, 0.06)
            ctx.close_path()
            ctx.fill()
            _ellipse(ctx, side * 0.155, 0.45 + 0.03 * math.sin(t * 3), 0.025, 0.035)
            ctx.fill()
    ctx.restore()


def expression_sheet(path):
    W, H = 1080, 1920
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#fff3dd"))
    g.add_color_stop_rgb(1, *hexc("#f5d9b0"))
    ctx.set_source(g)
    ctx.paint()
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(54)
    ctx.set_source_rgb(*hexc("#5a2a12"))
    title = "CHARACTER EXPRESSIONS"
    ctx.move_to(W / 2 - ctx.text_extents(title).x_advance / 2, 95)
    ctx.show_text(title)
    grid = [("prakash", "happy"), ("prakash", "laugh"), ("prakash", "loving"),
            ("prakash", "sad"), ("prakash", "crying"), ("prakash", "shocked"),
            ("prakash", "angry"), ("prakash", "determined"), ("prakash", "evil"),
            ("amma", "happy"), ("amma", "loving"), ("amma", "worried")]
    for k, (ch, ex) in enumerate(grid):
        col, row = k % 3, k // 3
        cx, cy = 180 + col * 360, 340 + row * 420
        x0, y0, cw, chh = cx - 170, cy - 190, 340, 400
        ctx.save()
        ctx.rectangle(x0, y0, cw, chh)
        ctx.clip()
        ctx.set_source_rgba(1, 1, 1, 0.5)
        ctx.paint()
        draw_face(ctx, cx, cy, 220, ch, ex, corrupt=0.9 if ex == "evil" else 0.0, t=1.0)
        ctx.restore()
        label = ("AMMA - " if ch == "amma" else "") + ex.upper()
        ctx.set_font_size(28)
        tw = ctx.text_extents(label).x_advance
        ctx.set_source_rgba(*hexc("#5a2a12"), 0.9)
        ctx.rectangle(cx - tw / 2 - 16, y0 + chh - 52, tw + 32, 44)
        ctx.fill()
        ctx.set_source_rgb(1, 0.95, 0.85)
        ctx.move_to(cx - tw / 2, y0 + chh - 20)
        ctx.show_text(label)
    s.write_to_png(path)


if __name__ == "__main__":
    expression_sheet(os.path.join(HERE, "expression_sheet.png"))
    print("done")
