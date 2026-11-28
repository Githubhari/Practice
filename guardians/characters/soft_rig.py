"""Soft modern flat character rig (3/4 view): voluminous clumped hair with highlight strands,
small glossy eyes, rosy cheeks, gentle shading, no outlines. Original cast of Guardians.

draw_head(ctx, x, y, size, who, expr="happy", t=0.0)
Usage (cast sheet): python soft_rig.py
"""
import math
import os
import random

import cairo

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


CAST = {
    "prakash": dict(skin="#f7c6a6", hair="#3b2a24", hl="#6a4e42", style="curly", collar="#b8402a", trim="#e8b04a"),
    "amma": dict(skin="#f4c09f", hair="#33241f", hl="#5e463b", style="bun", collar="#2e7d6b", trim="#e8b04a",
                 bindi=True, earring="#f2c14e", lashes=True),
    "agni": dict(skin="#f6c3a2", hair="#3a2420", hl="#ff7a1a", style="spiky", collar="#ff7a1a", trim="#ffd23f"),
    "vajra": dict(skin="#f8c9aa", hair="#2c2a33", hl="#7fd4ff", style="swept", collar="#2a4a8a", trim="#7fd4ff"),
    "varuna": dict(skin="#f6c4a4", hair="#2e2422", hl="#2ee6c8", style="long", collar="#127a7a", trim="#bafff2",
                   earring="#bafff2", lashes=True),
    "bhumi": dict(skin="#f1ba97", hair="#33241d", hl="#8bd450", style="curly_beard", collar="#4a5a1a", trim="#e8c170"),
    "andhakaar": dict(skin="#dcc1b8", hair="#0e0a10", hl="#ff3347", style="wild_beard", collar="#2a0a14",
                      trim="#ff3347", scar=True, red_eyes=True),
}

EXPRS = {  # brow tilt, brow lift, eye kind, mouth kind, blush, tears
    "happy": (0.0, 0.0, "dot", "smile", 1.0, False),
    "laugh": (0.05, 0.02, "arc", "open", 1.0, False),
    "loving": (0.15, 0.0, "soft", "small", 1.2, False),
    "sad": (0.35, 0.02, "sad", "frown", 0.4, False),
    "crying": (0.45, 0.03, "sad", "cry", 0.7, True),
    "shocked": (0.0, 0.05, "big", "o", 0.2, False),
    "angry": (-0.45, -0.02, "narrow", "grit", 0.0, False),
    "determined": (-0.25, 0.0, "narrow", "flat", 0.2, False),
    "evil": (-0.4, -0.02, "narrow", "smirk", 0.0, False),
}


def ell(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def face_path(ctx):
    ctx.move_to(-0.36, -0.28)
    ctx.curve_to(-0.42, -0.05, -0.43, 0.2, -0.3, 0.4)
    ctx.curve_to(-0.18, 0.56, 0.02, 0.62, 0.16, 0.58)
    ctx.curve_to(0.32, 0.53, 0.43, 0.34, 0.44, 0.12)
    ctx.curve_to(0.45, -0.08, 0.42, -0.25, 0.36, -0.36)
    ctx.curve_to(0.15, -0.5, -0.2, -0.48, -0.36, -0.28)
    ctx.close_path()


def clump_ring(ctx, cx, cy, rx, ry, a0, a1, n, r0, r1, seed, col):
    rng = random.Random(seed)
    ctx.set_source_rgb(*col)
    for k in range(n):
        a = a0 + (a1 - a0) * k / (n - 1)
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        r = rng.uniform(r0, r1)
        ell(ctx, x, y, r, r * rng.uniform(0.75, 1.0), a)
        ctx.fill()


def strands(ctx, pts_list, col, w=0.022, a=0.9):
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for p in pts_list:
        ctx.move_to(*p[0])
        ctx.curve_to(*p[1], *p[2], *p[3])
        ctx.stroke()


def back_hair(ctx, spec, t):
    hair = hexc(spec["hair"])
    dark = mix(hair, (0, 0, 0), 0.3)
    st = spec["style"]
    if st == "long":
        ctx.set_source_rgb(*dark)
        ctx.move_to(-0.5, -0.2)
        ctx.curve_to(-0.62, 0.2, -0.58, 0.6, -0.62, 1.05)
        for k in range(8):
            x = -0.62 + k * 0.17
            ctx.curve_to(x + 0.04, 1.12 + 0.03 * math.sin(t + k), x + 0.12, 1.12, x + 0.17, 1.04)
        ctx.curve_to(0.6, 0.6, 0.55, 0.2, 0.46, -0.2)
        ctx.close_path()
        ctx.fill()
    elif st == "bun":
        clump_ring(ctx, -0.12, -0.62, 0.12, 0.1, 0, TAU, 7, 0.1, 0.13, 3, hair)
        ell(ctx, -0.12, -0.62, 0.16, 0.13)
        ctx.set_source_rgb(*hair)
        ctx.fill()
    elif st == "wild_beard":
        ctx.set_source_rgb(*dark)
        for k in range(11):
            a = math.pi * 0.9 + k * math.pi * 1.2 / 10
            ctx.move_to(0.0, -0.1)
            ctx.line_to(math.cos(a - 0.12) * 0.62, -0.05 + math.sin(a - 0.12) * 0.7)
            ctx.line_to(math.cos(a) * 0.82 + 0.05 * math.sin(t + k), -0.05 + math.sin(a) * 0.9)
            ctx.line_to(math.cos(a + 0.12) * 0.62, -0.05 + math.sin(a + 0.12) * 0.7)
            ctx.close_path()
            ctx.fill()
        ctx.move_to(-0.5, -0.1)
        ctx.curve_to(-0.6, 0.3, -0.55, 0.7, -0.5, 0.95)
        ctx.line_to(0.5, 0.95)
        ctx.curve_to(0.55, 0.6, 0.55, 0.2, 0.46, -0.1)
        ctx.close_path()
        ctx.fill()
    else:
        ell(ctx, -0.12, -0.12, 0.55, 0.5)
        ctx.set_source_rgb(*dark)
        ctx.fill()


def front_hair(ctx, spec, t):
    hair, hl = hexc(spec["hair"]), hexc(spec["hl"])
    st = spec["style"]
    if st in ("curly", "curly_beard", "spiky", "swept"):
        # mass over the skull
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.46, -0.05)
        ctx.curve_to(-0.55, -0.55, -0.1, -0.78, 0.18, -0.7)
        ctx.curve_to(0.45, -0.62, 0.55, -0.35, 0.44, -0.12)
        ctx.curve_to(0.36, -0.3, 0.2, -0.32, 0.05, -0.28)
        ctx.curve_to(-0.15, -0.24, -0.3, -0.18, -0.46, -0.05)
        ctx.close_path()
        ctx.fill()
        if st == "spiky":
            for k in range(9):
                a = math.pi * 1.05 + k * math.pi * 0.95 / 8
                bx, by = math.cos(a) * 0.42, -0.25 + math.sin(a) * 0.42
                tip = 0.25 + 0.05 * math.sin(t * 3 + k)
                ctx.move_to(bx - 0.09, by)
                ctx.line_to(bx + math.cos(a) * tip, by + math.sin(a) * tip - 0.05)
                ctx.line_to(bx + 0.09, by)
                ctx.close_path()
                ctx.fill()
        else:
            clump_ring(ctx, -0.04, -0.3, 0.46, 0.38, math.pi * 0.98, math.pi * 2.05, 11, 0.13, 0.18, 7, hair)
        # curls / fringe over the forehead
        fringe = [(-0.22, -0.3, 0.13), (-0.03, -0.33, 0.14), (0.17, -0.31, 0.13), (0.34, -0.25, 0.11)]
        if st == "swept":
            fringe = [(-0.2, -0.36, 0.13), (0.02, -0.38, 0.14), (0.24, -0.34, 0.14), (0.42, -0.22, 0.12)]
        for k, (fx, fy, fr) in enumerate(fringe):
            ell(ctx, fx, fy, fr, fr * 0.85, 0.6 + k * 0.3)
            ctx.fill()
        if st == "swept":                                  # a lock falling over one eye
            ctx.move_to(0.18, -0.36)
            ctx.curve_to(0.32, -0.25, 0.3, -0.08, 0.24, 0.0)
            ctx.curve_to(0.22, -0.1, 0.18, -0.2, 0.08, -0.28)
            ctx.close_path()
            ctx.fill()
        # highlight strands
        strands(ctx, [((-0.36, -0.42), (-0.25, -0.6), (-0.05, -0.65), (0.1, -0.6)),
                      ((-0.1, -0.5), (0.0, -0.58), (0.15, -0.6), (0.28, -0.52)),
                      ((-0.3, -0.2), (-0.28, -0.32), (-0.2, -0.38), (-0.1, -0.4)),
                      ((0.12, -0.38), (0.2, -0.45), (0.3, -0.45), (0.38, -0.36))], hl, 0.022,
                0.9 if st in ("spiky", "swept") else 0.55)
    elif st == "bun":
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.42, 0.05)
        ctx.curve_to(-0.52, -0.45, -0.2, -0.62, 0.1, -0.58)
        ctx.curve_to(0.4, -0.55, 0.5, -0.3, 0.42, -0.05)
        ctx.curve_to(0.36, -0.28, 0.2, -0.36, 0.08, -0.34)    # side parting sweep
        ctx.curve_to(-0.12, -0.3, -0.3, -0.2, -0.42, 0.05)
        ctx.close_path()
        ctx.fill()
        strands(ctx, [((-0.4, 0.0), (-0.48, 0.15), (-0.4, 0.3), (-0.46, 0.45 + 0.02 * math.sin(t))),
                      ((0.42, -0.08), (0.5, 0.05), (0.44, 0.2), (0.5, 0.32))], hair, 0.02, 1.0)
        strands(ctx, [((-0.3, -0.42), (-0.15, -0.55), (0.05, -0.56), (0.2, -0.5)),
                      ((-0.2, -0.62), (-0.1, -0.7), (0.0, -0.7), (0.04, -0.66))], hexc(spec["hl"]), 0.02, 0.6)
    elif st == "long":
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.48, 0.3)
        ctx.curve_to(-0.56, -0.4, -0.2, -0.66, 0.12, -0.6)
        ctx.curve_to(0.42, -0.55, 0.52, -0.3, 0.46, 0.05)
        ctx.curve_to(0.38, -0.25, 0.25, -0.38, 0.1, -0.38)
        ctx.curve_to(-0.1, -0.36, -0.28, -0.2, -0.36, 0.1)
        ctx.curve_to(-0.38, 0.3, -0.42, 0.5, -0.48, 0.3)
        ctx.close_path()
        ctx.fill()
        for k in range(3):                                   # wavy side locks
            x0 = -0.44 + 0.04 * k
            ctx.move_to(x0, 0.0)
            ctx.curve_to(x0 - 0.12, 0.3, x0 + 0.06, 0.5, x0 - 0.08, 0.85 + 0.02 * math.sin(t + k))
            ctx.set_line_width(0.07)
            ctx.set_source_rgb(*hair)
            ctx.stroke()
        strands(ctx, [((-0.32, -0.38), (-0.15, -0.55), (0.1, -0.56), (0.28, -0.46)),
                      ((-0.44, -0.05), (-0.52, 0.2), (-0.42, 0.45), (-0.5, 0.7))], hexc(spec["hl"]), 0.022, 0.7)
    elif st == "wild_beard":
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.46, 0.0)
        ctx.curve_to(-0.55, -0.55, -0.1, -0.75, 0.2, -0.68)
        ctx.curve_to(0.5, -0.58, 0.56, -0.3, 0.45, -0.02)
        ctx.curve_to(0.38, -0.22, 0.25, -0.3, 0.12, -0.26)
        ctx.curve_to(-0.1, -0.2, -0.32, -0.1, -0.46, 0.0)
        ctx.close_path()
        ctx.fill()
        strands(ctx, [((-0.3, -0.45), (-0.15, -0.6), (0.1, -0.62), (0.3, -0.5))], hexc(spec["hl"]), 0.02, 0.7)


def beard(ctx, spec):
    hair = hexc(spec["hair"])
    ctx.set_source_rgb(*hair)
    ctx.move_to(-0.38, 0.05)
    ctx.curve_to(-0.4, 0.4, -0.2, 0.72, 0.12, 0.72)
    ctx.curve_to(0.35, 0.7, 0.46, 0.4, 0.44, 0.08)
    ctx.curve_to(0.4, 0.25, 0.32, 0.36, 0.25, 0.4)
    ctx.curve_to(0.18, 0.3, 0.05, 0.3, 0.0, 0.4)           # around the mouth
    ctx.curve_to(-0.1, 0.35, -0.25, 0.3, -0.38, 0.05)
    ctx.close_path()
    ctx.fill()
    clump_ring(ctx, 0.05, 0.38, 0.38, 0.3, 0.2, math.pi - 0.2, 7, 0.07, 0.1, 11, hair)
    ell(ctx, 0.13, 0.31, 0.12, 0.03)                         # moustache
    ctx.fill()


def draw_head(ctx, x, y, size, who="prakash", expr="happy", t=0.0, look=(0.0, 0.0)):
    spec = CAST[who]
    skin = hexc(spec["skin"])
    shade = mix(skin, (0.85, 0.45, 0.4), 0.35)
    brow_t, brow_l, eye, mouth, blush, tears = EXPRS[expr]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(size, size)
    back_hair(ctx, spec, t)
    # neck + collar
    ctx.set_source_rgb(*shade)
    ctx.move_to(-0.14, 0.4)
    ctx.line_to(0.18, 0.4)
    ctx.line_to(0.2, 0.82)
    ctx.line_to(-0.16, 0.82)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexc(spec["collar"]))
    ctx.move_to(-0.6, 1.05)
    ctx.curve_to(-0.45, 0.78, -0.2, 0.74, 0.02, 0.8)
    ctx.curve_to(0.25, 0.74, 0.5, 0.78, 0.62, 1.05)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexc(spec["trim"]))
    ctx.set_line_width(0.03)
    ctx.move_to(-0.2, 0.78)
    ctx.curve_to(-0.05, 0.9, 0.12, 0.9, 0.24, 0.78)
    ctx.stroke()
    # ear (near side, left)
    ell(ctx, -0.38, 0.08, 0.08, 0.12, -0.15)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ell(ctx, -0.37, 0.09, 0.04, 0.07, -0.15)
    ctx.set_source_rgb(*shade)
    ctx.fill()
    if spec.get("earring"):
        ctx.set_source_rgb(*hexc(spec["earring"]))
        ctx.arc(-0.38, 0.22, 0.03, 0, TAU)
        ctx.fill()
    # face
    face_path(ctx)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    face_path(ctx)
    ctx.clip()
    g = cairo.LinearGradient(0, -0.4, 0, -0.1)                # soft shadow under the hairline
    g.add_color_stop_rgba(0, *shade, 0.9)
    g.add_color_stop_rgba(1, *shade, 0.0)
    ctx.set_source(g)
    ctx.paint()
    ell(ctx, -0.45, 0.2, 0.16, 0.45)                          # far-side cheek shade
    ctx.set_source_rgba(*shade, 0.35)
    ctx.fill()
    ctx.restore()
    if spec.get("scar"):
        ctx.set_source_rgba(0.55, 0.3, 0.3, 0.9)
        ctx.set_line_width(0.025)
        ctx.move_to(0.25, -0.12)
        ctx.line_to(0.36, 0.22)
        ctx.stroke()
    if spec["style"] in ("curly_beard", "wild_beard"):
        beard(ctx, spec)
    front_hair(ctx, spec, t)
    # brows
    ctx.set_source_rgb(*mix(hexc(spec["hair"]), skin, 0.1))
    for ex, sc in ((0.0, 1.0), (0.26, 0.85)):
        side = -1 if ex == 0.0 else 1
        ctx.save()
        ctx.translate(ex, -0.07 - brow_l)
        ctx.rotate(-side * brow_t)
        ell(ctx, 0, 0, 0.065 * sc, 0.018)
        ctx.restore()
        ctx.fill()
    # eyes
    lx, ly = look
    red = spec.get("red_eyes") or expr == "evil"
    for ex, sc in ((0.0, 1.0), (0.26, 0.88)):
        ey = 0.07
        if eye == "arc":
            ctx.set_source_rgb(0.15, 0.08, 0.06)
            ctx.set_line_width(0.022)
            ctx.arc(ex, ey + 0.02, 0.04 * sc, math.pi + 0.3, TAU - 0.3)
            ctx.stroke()
            continue
        rx, ry = 0.042 * sc, {"big": 0.07, "narrow": 0.035, "soft": 0.045, "sad": 0.05}.get(eye, 0.058) * sc
        if red:
            glow = cairo.RadialGradient(ex, ey, 0, ex, ey, 0.12)
            glow.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.7)
            glow.add_color_stop_rgba(1, 1, 0.1, 0.15, 0)
            ctx.set_source(glow)
            ctx.arc(ex, ey, 0.12, 0, TAU)
            ctx.fill()
        ell(ctx, ex + lx * 0.01, ey + ly * 0.01, rx, ry)
        ctx.set_source_rgb(*((0.85, 0.05, 0.1) if red else (0.14, 0.08, 0.06)))
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ex + 0.014 * sc + lx * 0.01, ey - 0.02 * sc + ly * 0.01, 0.014 * sc, 0, TAU)
        ctx.fill()
        if eye in ("sad", "narrow", "soft"):                 # lids shape the feeling
            ctx.set_source_rgb(*skin)
            ctx.move_to(ex - 0.07, ey - 0.08)
            ctx.line_to(ex + 0.07, ey - 0.08)
            if eye == "sad":
                ctx.line_to(ex + 0.07, ey - 0.05)
                ctx.line_to(ex - 0.07, ey - 0.01)
            elif eye == "narrow":
                ctx.line_to(ex + 0.07, ey - 0.0)
                ctx.line_to(ex - 0.07, ey - 0.05)
            else:
                ctx.line_to(ex + 0.07, ey - 0.02)
                ctx.line_to(ex - 0.07, ey - 0.02)
            ctx.close_path()
            ctx.fill()
        if spec.get("lashes"):
            ctx.set_source_rgb(0.12, 0.07, 0.05)
            ctx.set_line_width(0.012)
            ctx.move_to(ex + 0.03 * sc, ey - 0.045 * sc)
            ctx.line_to(ex + 0.06 * sc, ey - 0.065 * sc)
            ctx.stroke()
    # nose
    ctx.set_source_rgba(*shade, 0.9)
    ctx.set_line_width(0.018)
    ctx.move_to(0.17, 0.14)
    ctx.curve_to(0.2, 0.2, 0.18, 0.23, 0.14, 0.23)
    ctx.stroke()
    if spec.get("bindi"):
        ctx.set_source_rgb(*hexc("#c0392b"))
        ctx.arc(0.13, -0.12, 0.025, 0, TAU)
        ctx.fill()
    # blush
    for bx, by in ((-0.07, 0.22), (0.33, 0.2)):
        g = cairo.RadialGradient(bx, by, 0, bx, by, 0.09)
        g.add_color_stop_rgba(0, 1.0, 0.55, 0.55, 0.55 * blush)
        g.add_color_stop_rgba(1, 0.98, 0.5, 0.5, 0)
        ctx.set_source(g)
        ctx.arc(bx, by, 0.09, 0, TAU)
        ctx.fill()
    # mouth
    mx, my = 0.15, 0.36
    lip = (0.55, 0.22, 0.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.02)
    ctx.set_source_rgb(*lip)
    if mouth == "smile":
        ctx.arc(mx, my - 0.05, 0.06, 0.5, math.pi - 0.5)
        ctx.stroke()
    elif mouth == "small":
        ctx.arc(mx, my - 0.03, 0.04, 0.6, math.pi - 0.6)
        ctx.stroke()
    elif mouth == "open":
        ctx.move_to(mx - 0.07, my - 0.02)
        ctx.curve_to(mx - 0.05, my + 0.08, mx + 0.05, my + 0.08, mx + 0.07, my - 0.02)
        ctx.close_path()
        ctx.set_source_rgb(0.4, 0.12, 0.1)
        ctx.fill()
        ctx.rectangle(mx - 0.055, my - 0.02, 0.11, 0.022)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
    elif mouth == "frown":
        ctx.arc(mx, my + 0.05, 0.05, math.pi + 0.6, TAU - 0.6)
        ctx.stroke()
    elif mouth == "cry":
        ell(ctx, mx, my + 0.01, 0.055, 0.035)
        ctx.set_source_rgb(0.4, 0.12, 0.1)
        ctx.fill()
    elif mouth == "o":
        ell(ctx, mx, my, 0.03, 0.04)
        ctx.set_source_rgb(0.4, 0.12, 0.1)
        ctx.fill()
    elif mouth == "grit":
        ctx.rectangle(mx - 0.06, my - 0.02, 0.12, 0.04)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*lip)
        ctx.set_line_width(0.01)
        ctx.stroke()
    elif mouth == "smirk":
        ctx.move_to(mx - 0.05, my + 0.01)
        ctx.curve_to(mx, my + 0.02, mx + 0.04, my, mx + 0.07, my - 0.04)
        ctx.stroke()
    else:
        ctx.move_to(mx - 0.045, my)
        ctx.line_to(mx + 0.045, my)
        ctx.stroke()
    if tears:
        ctx.set_source_rgba(0.6, 0.85, 1, 0.9)
        for ex in (0.0, 0.26):
            ctx.move_to(ex - 0.01, 0.12)
            ctx.curve_to(ex - 0.02, 0.22, ex + 0.01, 0.3, ex - 0.005, 0.36 + 0.02 * math.sin(t * 3))
            ctx.curve_to(ex + 0.025, 0.3, ex + 0.03, 0.2, ex + 0.015, 0.12)
            ctx.close_path()
            ctx.fill()
    ctx.restore()


def cast_sheet(path):
    W, H = 1080, 1920
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(s)
    ctx.set_source_rgb(*hexc("#fbf6ef"))
    ctx.paint()
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)

    def label(txt, x, y, size=28, col="#4a2a1a"):
        ctx.set_font_size(size)
        ctx.set_source_rgb(*hexc(col))
        ctx.move_to(x - ctx.text_extents(txt).x_advance / 2, y)
        ctx.show_text(txt)
    label("GUARDIANS OF THE LAST LIGHT", W / 2, 80, 44)
    label("THE CAST", W / 2, 130, 30, "#b8402a")
    rows = [([("prakash", "PRAKASH"), ("amma", "AMMA"), ("andhakaar", "ANDHAKAAR")], 360),
            ([("agni", "AGNI"), ("vajra", "VAJRA")], 860),
            ([("varuna", "VARUNA"), ("bhumi", "BHUMI")], 1340)]
    size = 225
    for items, y in rows:
        n = len(items)
        for k, (who, name) in enumerate(items):
            x = W / 2 + (k - (n - 1) / 2) * (345 if n == 3 else 400)
            draw_head(ctx, x, y, size, who, "evil" if who == "andhakaar" else "happy", t=1.0)
            label(name, x, y + 1.05 * size + 40, 32, CAST[who]["collar"] if who != "andhakaar" else "#c0102a")
    label("PRAKASH - EXPRESSIONS", W / 2, 1700, 30)
    for k, ex in enumerate(("laugh", "loving", "crying", "shocked", "angry")):
        x = 125 + k * 207
        draw_head(ctx, x, 1790, 105, "prakash", ex, t=1.0)
        label(ex.upper(), x, 1905, 20)
    s.write_to_png(path)


if __name__ == "__main__":
    cast_sheet(os.path.join(HERE, "cast_sheet_soft.png"))
    print("done")
