"""STYLE B - Indian TV-cartoon rig: flat bright colours, thick even black outlines, exaggerated caricature shapes.

toon(ctx, x, y, s, who, expr="neutral")
"""
import math

import cairo

from human_rig import hexc, mix

TAU = 2 * math.pi
INK = (0.05, 0.03, 0.05)
LW = 0.03

CAST = {
    "raktaasur": dict(name="RAKTAASUR", skin="#e9b28c", hair="#151320", head="long", nose="hook", brows="villain",
                      stache=True, iris="#e0a21c", hair_style="slick", outfit="armor", c1="#1c1824", c2="#e2b232",
                      c3="#8a0c1e", crown=True),
    "nila": dict(name="QUEEN NILA", skin="#f4c7a6", hair="#1c1224", head="oval", nose="small", brows="thin", lips=True,
                 iris="#6a3a22", hair_style="long", outfit="royal", c1="#3a2fa8", c2="#f2c552", c3="#d0203a", tikka=True,
                 bindi=True),
    "arjun": dict(name="ARJUN", skin="#e8ad86", hair="#2a1c18", head="round", nose="button", brows="thick",
                  iris="#5a3218", hair_style="tufts", outfit="kurta", c1="#c0392b", c2="#f1c40f", c3="#e0102a", thread=True,
                  ears=True),
    "agni": dict(name="AGNI", skin="#dca07a", hair="#2a1410", head="round", nose="button", brows="thick", iris="#c0501a",
                 hair_style="fire", outfit="jacket", c1="#ff6a10", c2="#ffd23f", c3="#3a1408", ears=True),
}

EXPR = {
    "neutral": {}, "smirk": dict(mouth="smirk", lid=0.35), "shout": dict(mouth="shout", brow=-1),
    "shock": dict(mouth="o", eye=1.3, brow=1), "cry": dict(mouth="sad", brow=1, tears=True), "smile": dict(mouth="grin"),
    "angry": dict(mouth="grit", brow=-1),
}


def outline(c, fill, lw=LW):
    c.set_source_rgb(*fill)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(lw)
    c.stroke()


def ell(c, x, y, rx, ry, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, TAU)
    c.restore()


def toon(ctx, x, y, s, who, expr="neutral", body=True):
    cs = CAST[who]
    e = dict(EXPR[expr]) if isinstance(expr, str) else dict(expr)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    skin, hair = hexc(cs["skin"]), hexc(cs["hair"])
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    head = cs["head"]
    # ---------------- back hair
    if cs["hair_style"] == "long":
        ctx.move_to(-0.5, -0.3)
        ctx.curve_to(-0.75, 0.2, -0.7, 0.9, -0.8, 1.4)
        ctx.line_to(0.8, 1.4)
        ctx.curve_to(0.7, 0.9, 0.75, 0.2, 0.5, -0.3)
        ctx.close_path()
        outline(ctx, hair)
    if cs["hair_style"] == "slick":
        ctx.move_to(-0.42, -0.4)
        ctx.curve_to(-0.6, 0.0, -0.55, 0.5, -0.6, 0.8)
        ctx.line_to(-0.35, 0.7)
        ctx.line_to(0.35, 0.7)
        ctx.line_to(0.6, 0.8)
        ctx.curve_to(0.55, 0.5, 0.6, 0.0, 0.42, -0.4)
        ctx.close_path()
        outline(ctx, hair)
    # ---------------- body
    if body:
        sw = 0.85 if who == "nila" else 1.0
        ctx.move_to(-sw, 1.7)
        ctx.curve_to(-sw, 1.1, -0.7, 0.85, -0.2, 0.78)
        ctx.line_to(0.2, 0.78)
        ctx.curve_to(0.7, 0.85, sw, 1.1, sw, 1.7)
        ctx.close_path()
        outline(ctx, c1)
        out = cs["outfit"]
        if out == "armor":
            for sd in (-1, 1):
                ctx.move_to(sd * 0.35, 0.82)
                ctx.curve_to(sd * 0.8, 0.7, sd * 1.15, 0.9, sd * 1.1, 1.2)
                ctx.line_to(sd * 0.55, 1.1)
                ctx.close_path()
                outline(ctx, c2)
            ctx.move_to(-0.25, 0.8)
            ctx.line_to(0.0, 1.15)
            ctx.line_to(0.25, 0.8)
            ctx.close_path()
            outline(ctx, c3)
        elif out == "royal":
            ctx.move_to(0.5, 0.82)
            ctx.curve_to(0.2, 1.0, -0.3, 1.3, -0.6, 1.7)
            ctx.line_to(-0.2, 1.7)
            ctx.curve_to(0.1, 1.35, 0.45, 1.1, 0.75, 0.95)
            ctx.close_path()
            outline(ctx, c3)
            ctx.arc(0.0, 0.83, 0.12, 0.2, math.pi - 0.2)
            ctx.set_source_rgb(*c2)
            ctx.set_line_width(0.035)
            ctx.stroke()
        elif out == "kurta":
            ctx.move_to(0.0, 0.8)
            ctx.line_to(0.0, 1.7)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(LW * 0.8)
            ctx.stroke()
            for k in range(3):
                ctx.arc(0.0, 0.95 + k * 0.15, 0.03, 0, TAU)
                outline(ctx, c2, LW * 0.6)
        elif out == "jacket":
            for sd in (-1, 1):
                ctx.move_to(sd * 0.15, 0.78)
                ctx.line_to(sd * 0.3, 1.7)
                ctx.line_to(sd * 0.6, 1.7)
                ctx.line_to(sd * 0.45, 0.85)
                ctx.close_path()
                outline(ctx, mix(c1, (0, 0, 0), 0.25))
            ctx.move_to(-0.14, 0.8)
            ctx.line_to(0.14, 0.8)
            ctx.line_to(0.27, 1.7)
            ctx.line_to(-0.27, 1.7)
            ctx.close_path()
            outline(ctx, c2)
    # ---------------- neck
    nw = 0.11 if who == "nila" else 0.14
    ctx.rectangle(-nw, 0.3, nw * 2, 0.52)
    outline(ctx, skin)
    if cs.get("thread"):
        ctx.arc(0.0, 0.5, 0.15, 0.4, math.pi - 0.4)
        ctx.set_source_rgb(*c3)
        ctx.set_line_width(0.022)
        ctx.stroke()
    # ---------------- ears
    if cs.get("ears") or head != "oval":
        for sd in (-1, 1):
            ell(ctx, sd * (0.5 if head == "round" else 0.4), 0.05, 0.1 if cs.get("ears") else 0.07, 0.13)
            outline(ctx, skin)
    # ---------------- head shape (caricature)
    if head == "long":                                   # long, lean villain head with a big pointed chin
        ctx.move_to(0.0, -0.62)
        ctx.curve_to(0.38, -0.62, 0.44, -0.2, 0.4, 0.15)
        ctx.curve_to(0.36, 0.45, 0.15, 0.62, 0.02, 0.72)
        ctx.curve_to(-0.12, 0.62, -0.36, 0.45, -0.4, 0.15)
        ctx.curve_to(-0.44, -0.2, -0.38, -0.62, 0.0, -0.62)
    elif head == "oval":
        ell(ctx, 0.0, 0.0, 0.4, 0.55)
    else:                                                # big round head
        ell(ctx, 0.0, 0.0, 0.5, 0.52)
    outline(ctx, skin)
    # ---------------- eyes (white ovals, dot pupils)
    big = 1.0 if head != "long" else 0.75
    op = e.get("eye", 1.0)
    gap = 0.15 if head == "round" else 0.14
    for sd in (-1, 1):
        ex, ey = sd * gap, -0.02
        rx, ry = 0.12 * big, 0.15 * big * op
        ell(ctx, ex, ey, rx, ry)
        outline(ctx, (1, 1, 1), LW * 0.8)
        px = ex + 0.025 * sd * 0 + 0.02
        if head == "long":
            ctx.set_source_rgb(*hexc(cs["iris"]))
            ell(ctx, px, ey + 0.02, 0.05, 0.06)
            ctx.fill()
        ctx.set_source_rgb(*INK)
        ell(ctx, px, ey + 0.02, 0.035 if op < 1.2 else 0.022, 0.045 if op < 1.2 else 0.028)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(px + 0.012, ey + 0.0, 0.012, 0, TAU)
        ctx.fill()
        lid = e.get("lid", 0.35 if head == "long" else 0.0)
        if lid:
            ctx.save()
            ell(ctx, ex, ey, rx, ry)
            ctx.clip()
            ctx.rectangle(ex - rx, ey - ry, rx * 2, ry * 2 * lid)
            ctx.set_source_rgb(*mix(skin, (0, 0, 0), 0.1))
            ctx.fill()
            ctx.move_to(ex - rx, ey - ry + ry * 2 * lid)
            ctx.line_to(ex + rx, ey - ry + ry * 2 * lid)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(LW * 0.8)
            ctx.stroke()
            ctx.restore()
        if who == "nila":                                # lashes
            for k in range(3):
                a = -math.pi / 2 + sd * (0.5 + k * 0.3)
                ctx.move_to(ex + math.cos(a) * rx, ey + math.sin(a) * ry)
                ctx.line_to(ex + math.cos(a) * (rx + 0.05), ey + math.sin(a) * (ry + 0.05))
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(LW * 0.6)
            ctx.stroke()
    # ---------------- brows
    b = e.get("brow", -0.6 if cs["brows"] == "villain" else 0)
    for sd in (-1, 1):
        ix, ox = sd * 0.04, sd * 0.27
        iy = -0.2 + 0.06 * max(0, -b) - 0.04 * max(0, b) - (0.0 if head != "long" else 0.02)
        oy = -0.24 + 0.03 * max(0, b)
        th = {"villain": 0.035, "thin": 0.018, "thick": 0.05}[cs["brows"]]
        ctx.move_to(ix, iy)
        ctx.curve_to(ix + sd * 0.08, iy - 0.05, ox - sd * 0.06, oy - 0.04, ox, oy)
        ctx.set_source_rgb(*hair)
        ctx.set_line_width(th)
        ctx.stroke()
    # ---------------- nose (exaggerated)
    nose = cs["nose"]
    if nose == "hook":
        ctx.move_to(0.02, -0.05)
        ctx.curve_to(0.08, 0.1, 0.16, 0.2, 0.08, 0.25)
        ctx.curve_to(0.04, 0.27, 0.0, 0.24, -0.02, 0.22)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(LW * 0.8)
        ctx.stroke()
    elif nose == "button":
        ell(ctx, 0.03, 0.17, 0.09, 0.07)
        outline(ctx, mix(skin, (0.9, 0.4, 0.4), 0.15), LW * 0.8)
    else:
        ctx.move_to(0.03, 0.08)
        ctx.curve_to(0.06, 0.16, 0.05, 0.2, 0.0, 0.2)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(LW * 0.7)
        ctx.stroke()
    if cs.get("stache"):                                 # thin curled villain moustache
        for sd in (-1, 1):
            ctx.move_to(0.02, 0.3)
            ctx.curve_to(sd * 0.1, 0.27, sd * 0.2, 0.3, sd * 0.24, 0.24)
            ctx.curve_to(sd * 0.26, 0.2, sd * 0.22, 0.18, sd * 0.2, 0.21)
            ctx.set_source_rgb(*hair)
            ctx.set_line_width(0.03)
            ctx.stroke()
    # ---------------- mouth
    m = e.get("mouth", "neutral")
    my = 0.36 if head != "long" else 0.42
    if m == "neutral":
        ctx.move_to(-0.1, my)
        ctx.curve_to(-0.03, my + 0.03, 0.05, my + 0.03, 0.12, my - 0.01)
        if cs.get("lips"):
            ctx.set_source_rgb(*hexc("#c0404a"))
            ctx.set_line_width(0.04)
            ctx.stroke_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(LW * 0.8)
        ctx.stroke()
    elif m == "smirk":
        ctx.move_to(-0.1, my + 0.02)
        ctx.curve_to(0.0, my + 0.04, 0.1, my, 0.16, my - 0.06)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(LW * 0.8)
        ctx.stroke()
    else:
        if m == "shout":
            ctx.move_to(-0.2, my - 0.05)
            ctx.curve_to(-0.1, my - 0.08, 0.1, my - 0.08, 0.2, my - 0.05)
            ctx.curve_to(0.18, my + 0.25, -0.18, my + 0.25, -0.2, my - 0.05)
        elif m == "grin":
            ctx.move_to(-0.18, my - 0.03)
            ctx.curve_to(-0.1, my - 0.01, 0.1, my - 0.01, 0.18, my - 0.03)
            ctx.curve_to(0.14, my + 0.14, -0.14, my + 0.14, -0.18, my - 0.03)
        elif m == "o":
            ell(ctx, 0.0, my + 0.04, 0.06, 0.08)
        elif m == "sad":
            ctx.move_to(-0.12, my + 0.06)
            ctx.curve_to(-0.06, my - 0.04, 0.06, my - 0.04, 0.12, my + 0.06)
            ctx.close_path()
        else:
            ctx.rectangle(-0.15, my - 0.02, 0.3, 0.08)
        ctx.close_path()
        outline(ctx, (0.45, 0.06, 0.1), LW * 0.8)
        if m in ("shout", "grin", "grit"):
            ctx.save()
            ctx.rectangle(-0.25, my - 0.1, 0.5, 0.08 if m != "grit" else 0.2)
            ctx.clip()
            if m == "shout":
                ctx.move_to(-0.2, my - 0.05)
                ctx.curve_to(-0.1, my - 0.08, 0.1, my - 0.08, 0.2, my - 0.05)
                ctx.curve_to(0.18, my + 0.25, -0.18, my + 0.25, -0.2, my - 0.05)
            elif m == "grin":
                ctx.move_to(-0.18, my - 0.03)
                ctx.curve_to(-0.1, my - 0.01, 0.1, my - 0.01, 0.18, my - 0.03)
                ctx.curve_to(0.14, my + 0.14, -0.14, my + 0.14, -0.18, my - 0.03)
            else:
                ctx.rectangle(-0.15, my - 0.02, 0.3, 0.08)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            ctx.restore()
    if e.get("tears"):
        for sd in (-1, 1):
            ctx.move_to(sd * 0.15, 0.12)
            ctx.line_to(sd * 0.17, 0.5)
            ctx.set_source_rgb(0.4, 0.75, 1.0)
            ctx.set_line_width(0.05)
            ctx.stroke()
    if cs.get("bindi"):
        ctx.arc(0.0, -0.2, 0.025, 0, TAU)
        ctx.set_source_rgb(0.8, 0.05, 0.15)
        ctx.fill()
    # ---------------- front hair (chunky flat shapes)
    st = cs["hair_style"]
    if st == "slick":
        ctx.move_to(-0.42, -0.1)
        ctx.curve_to(-0.48, -0.6, -0.1, -0.8, 0.15, -0.72)
        ctx.curve_to(0.45, -0.65, 0.5, -0.3, 0.42, -0.1)
        ctx.curve_to(0.38, -0.35, 0.2, -0.5, 0.0, -0.45)
        ctx.curve_to(-0.15, -0.42, -0.3, -0.35, -0.42, -0.1)
        outline(ctx, hair)
        ctx.move_to(0.05, -0.45)
        ctx.curve_to(-0.05, -0.35, -0.08, -0.25, -0.02, -0.18)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(LW)
        ctx.stroke()
    elif st == "long":
        ctx.move_to(-0.45, 0.2)
        ctx.curve_to(-0.5, -0.5, -0.2, -0.72, 0.0, -0.66)
        ctx.curve_to(0.2, -0.72, 0.5, -0.5, 0.45, 0.2)
        ctx.curve_to(0.38, -0.2, 0.25, -0.42, 0.0, -0.45)
        ctx.curve_to(-0.25, -0.42, -0.38, -0.2, -0.45, 0.2)
        outline(ctx, hair)
    elif st == "tufts":
        ctx.move_to(-0.52, 0.0)
        pts = [(-0.55, -0.4), (-0.4, -0.45), (-0.38, -0.7), (-0.2, -0.58), (-0.1, -0.82), (0.05, -0.6), (0.2, -0.8), (0.28, -0.56),
               (0.45, -0.68), (0.45, -0.42), (0.58, -0.35), (0.52, 0.0), (0.4, -0.25), (0.25, -0.35), (0.15, -0.25), (0.0, -0.36),
               (-0.15, -0.26), (-0.3, -0.36), (-0.42, -0.22)]
        for p in pts:
            ctx.line_to(*p)
        ctx.close_path()
        outline(ctx, hair)
    elif st == "fire":
        ctx.move_to(-0.52, 0.0)
        pts = [(-0.6, -0.5), (-0.45, -0.45), (-0.5, -0.95), (-0.28, -0.6), (-0.2, -1.15), (0.0, -0.65), (0.15, -1.2), (0.25, -0.62),
               (0.5, -1.0), (0.45, -0.5), (0.62, -0.5), (0.52, 0.0), (0.38, -0.25), (0.2, -0.36), (0.0, -0.3), (-0.2, -0.36),
               (-0.38, -0.25)]
        for p in pts:
            ctx.line_to(*p)
        ctx.close_path()
        outline(ctx, hair)
        ctx.move_to(-0.2, -0.75)
        for p in [(-0.18, -1.05), (-0.05, -0.75), (0.13, -1.1), (0.22, -0.78), (0.42, -0.9), (0.36, -0.62), (-0.3, -0.62)]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgb(*hexc("#ff7a1a"))
        ctx.fill()
    if cs.get("crown"):
        ctx.move_to(-0.38, -0.5)
        for p in [(-0.35, -0.8), (-0.2, -0.62), (-0.1, -0.88), (0.02, -0.64), (0.14, -0.95), (0.24, -0.64), (0.38, -0.82),
                  (0.42, -0.52)]:
            ctx.line_to(*p)
        ctx.curve_to(0.2, -0.6, -0.15, -0.6, -0.38, -0.5)
        outline(ctx, c2)
        ell(ctx, 0.03, -0.62, 0.035, 0.045)
        outline(ctx, c3, LW * 0.6)
    if cs.get("tikka"):
        ctx.move_to(0.0, -0.66)
        ctx.line_to(0.0, -0.45)
        ctx.set_source_rgb(*c2)
        ctx.set_line_width(0.015)
        ctx.stroke()
        ctx.arc(0.0, -0.42, 0.04, 0, TAU)
        outline(ctx, c3, LW * 0.6)
    ctx.restore()
