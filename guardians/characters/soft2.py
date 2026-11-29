"""Soft modern flat character rig v2 - closer to the reference style:
round soft faces with low features, flowing wavy hair built from tapered locks,
big glossy eyes, thin brows, tiny nose, rosy cheeks, no outlines. Original cast.

draw_head(ctx, x, y, size, who, expr="happy", t=0.0)
Usage (cast sheet): python soft2.py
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
    "prakash": dict(skin="#f9cdb0", hair="#3d2c27", style="wavy", collar="#b8402a", trim="#e8b04a"),
    "amma": dict(skin="#f7c9ab", hair="#3a2924", style="bun", collar="#2e7d6b", trim="#e8b04a", bindi=True,
                 earring="#ffffff", lashes=True),
    "agni": dict(skin="#f8caad", hair="#3a2622", style="spiky", collar="#ff7a1a", trim="#ffd23f", tint="#ff7a1a"),
    "vajra": dict(skin="#fad0b4", hair="#33303a", style="messy", collar="#2a4a8a", trim="#7fd4ff", tint="#7fd4ff"),
    "varuna": dict(skin="#f8cbae", hair="#3a2a26", style="long", collar="#127a7a", trim="#bafff2",
                   earring="#ffffff", lashes=True, tint="#2ee6c8"),
    "bhumi": dict(skin="#f4c3a4", hair="#36261f", style="beard", collar="#4a5a1a", trim="#e8c170", tint="#8bd450"),
    "andhakaar": dict(skin="#dcc3bb", hair="#141016", style="wild", collar="#2a0a14", trim="#ff3347",
                      scar=True, red_eyes=True, tint="#ff3347"),
}

EXPRS = {  # brow tilt, brow lift, eye kind, mouth kind, blush, tears
    "happy": (0.0, 0.0, "dot", "smile", 1.0, False),
    "grin": (0.05, 0.01, "dot", "grin", 1.0, False),
    "laugh": (0.05, 0.02, "arc", "open", 1.1, False),
    "loving": (0.15, 0.0, "soft", "small", 1.3, False),
    "sad": (0.35, 0.02, "sad", "frown", 0.5, False),
    "crying": (0.45, 0.03, "sad", "cry", 0.8, True),
    "shocked": (0.0, 0.05, "big", "o", 0.3, False),
    "angry": (-0.45, -0.02, "narrow", "grit", 0.0, False),
    "evil": (-0.4, -0.02, "narrow", "smirk", 0.0, False),
    "worried": (0.3, 0.04, "dot", "frown", 0.2, False),
    "determined": (-0.22, 0.0, "narrow", "small", 0.3, False),
}


def ell(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def face_path(ctx):
    ctx.move_to(-0.37, -0.22)
    ctx.curve_to(-0.45, 0.0, -0.44, 0.28, -0.3, 0.44)
    ctx.curve_to(-0.18, 0.57, 0.0, 0.62, 0.15, 0.6)
    ctx.curve_to(0.33, 0.57, 0.46, 0.42, 0.47, 0.2)
    ctx.curve_to(0.48, -0.02, 0.44, -0.24, 0.36, -0.36)
    ctx.curve_to(0.12, -0.52, -0.24, -0.46, -0.37, -0.22)
    ctx.close_path()


SOFT = {"on": True}


def lock(ctx, x, y, ang, length, width, curl):
    """A lock of hair from root (x, y) toward `ang`. Soft mode: a rounded, tapering wavy tuft
    (two round-capped strokes); sharp mode (villain / fire): a pointed spike."""
    pts = [(x, y)]
    a = ang
    px, py = x, y
    for k in range(4):
        a += curl / 4
        px += math.cos(a) * length / 4
        py += math.sin(a) * length / 4
        pts.append((px, py))
    if SOFT["on"]:
        src = ctx.get_source()
        ctx.new_path()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        for frac, wf in ((0.62, 1.0), (1.0, 0.62)):
            n = 1 + int(round(frac * 4))
            ctx.move_to(*pts[0])
            sub = pts[:n]
            for p in sub[1:]:
                ctx.line_to(*p)
            ctx.set_line_width(width * wf)
            ctx.set_source(src)
            ctx.stroke()
        ctx.new_path()
        return
    nx, ny = -math.sin(ang), math.cos(ang)
    w = width / 2
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = pts[1:]
    ctx.move_to(x + nx * w, y + ny * w)
    ctx.curve_to(x1 + nx * w * 0.8, y1 + ny * w * 0.8, x3 + nx * w * 0.3, y3 + ny * w * 0.3, x4, y4)
    ctx.curve_to(x3 - nx * w * 0.3, y3 - ny * w * 0.3, x1 - nx * w * 0.8, y1 - ny * w * 0.8, x - nx * w, y - ny * w)
    ctx.close_path()


def locks_on_arc(ctx, cx, cy, rx, ry, a0, a1, n, length, width, curl, col, seed, jitter=0.25, out=0.0):
    rng = random.Random(seed)
    ctx.set_source_rgb(*col)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n + rng.uniform(-0.05, 0.05)
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        lock(ctx, x, y, a + out + rng.uniform(-jitter, jitter), length * rng.uniform(0.8, 1.2),
             width * rng.uniform(0.85, 1.15), curl * rng.uniform(0.7, 1.3))
        ctx.fill()


def strand(ctx, pts, col, w=0.014, a=0.6):
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*pts[0])
    ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.stroke()


def hair_back(ctx, sp, t):
    hair = hexc(sp["hair"])
    dark = mix(hair, (0, 0, 0), 0.25)
    st = sp["style"]
    if st == "long":
        ctx.set_source_rgb(*dark)
        ctx.move_to(-0.48, -0.25)
        ctx.curve_to(-0.66, 0.15, -0.5, 0.45, -0.66, 0.78)
        ctx.curve_to(-0.62, 0.95, -0.45, 1.0, -0.4, 0.95)
        ctx.line_to(0.5, 0.95)
        ctx.curve_to(0.62, 0.85, 0.58, 0.55, 0.62, 0.3)
        ctx.curve_to(0.64, 0.0, 0.56, -0.2, 0.46, -0.3)
        ctx.close_path()
        ctx.fill()
        locks_on_arc(ctx, -0.05, 0.55, 0.6, 0.35, math.pi * 0.85, math.pi * 1.0, 3, 0.4, 0.16, 0.9, dark, 21, 0.1,
                     math.pi / 2)
        locks_on_arc(ctx, 0.05, 0.55, 0.58, 0.35, math.pi * 0.0, math.pi * 0.12, 3, 0.4, 0.16, -0.9, dark, 22, 0.1,
                     math.pi / 2)
    elif st == "bun":
        ctx.set_source_rgb(*hair)
        ell(ctx, -0.1, -0.66, 0.2, 0.16)
        ctx.fill()
        locks_on_arc(ctx, -0.1, -0.66, 0.14, 0.11, 0, TAU, 9, 0.14, 0.1, 1.6, hair, 5, 0.3, 0.6)
    elif st == "wild":
        ctx.set_source_rgb(*dark)
        locks_on_arc(ctx, 0.0, -0.05, 0.42, 0.45, math.pi * 0.75, math.pi * 2.25, 16, 0.42, 0.16, 0.5, dark, 9,
                     0.2)
        ctx.move_to(-0.5, -0.1)
        ctx.curve_to(-0.62, 0.3, -0.58, 0.7, -0.52, 0.98)
        ctx.line_to(0.52, 0.98)
        ctx.curve_to(0.58, 0.7, 0.6, 0.3, 0.5, -0.1)
        ctx.close_path()
        ctx.fill()
    else:
        ell(ctx, -0.08, -0.15, 0.53, 0.48)
        ctx.set_source_rgb(*dark)
        ctx.fill()


def hair_front(ctx, sp, t):
    hair = hexc(sp["hair"])
    light = mix(hair, (1, 1, 1), 0.28)
    dark = mix(hair, (0, 0, 0), 0.25)
    tint = hexc(sp["tint"]) if sp.get("tint") else light
    st = sp["style"]
    if st in ("wavy", "messy", "beard"):
        bump = 0.13 if st != "messy" else 0.2
        n = 7 if st != "messy" else 8
        cx, cy, rx, ry = 0.03, -0.24, 0.46, 0.44
        a_start, a_end = math.pi * 0.93, math.pi * 2.06
        ctx.set_source_rgb(*hair)
        ctx.move_to(cx + math.cos(a_start) * rx, cy + math.sin(a_start) * ry)
        for k in range(n):
            a_a = a_start + (a_end - a_start) * k / n
            a_b = a_start + (a_end - a_start) * (k + 1) / n
            am = (a_a + a_b) / 2
            bb = bump * (1.0 + 0.35 * math.sin(k * 2.3))
            c1 = (cx + math.cos(a_a + 0.08) * rx * (1 + bb), cy + math.sin(a_a + 0.08) * ry * (1 + bb))
            c2 = (cx + math.cos(a_b - 0.08) * rx * (1 + bb), cy + math.sin(a_b - 0.08) * ry * (1 + bb))
            ctx.curve_to(*c1, *c2, cx + math.cos(a_b) * rx, cy + math.sin(a_b) * ry)
        # the hairline: two big soft waves of fringe sweeping across the forehead
        ctx.curve_to(0.44, -0.12, 0.4, -0.2, 0.34, -0.2)
        ctx.curve_to(0.28, -0.32, 0.16, -0.3, 0.12, -0.2)
        ctx.curve_to(0.06, -0.3, -0.08, -0.32, -0.16, -0.22)
        ctx.curve_to(-0.24, -0.26, -0.34, -0.2, -0.38, -0.06)
        ctx.close_path()
        ctx.fill()
        # darker swirls and light strands give the waves their shape
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for (sx, sy, r, a0_, a1_) in ((-0.18, -0.42, 0.14, 3.6, 5.4), (0.12, -0.5, 0.15, 3.8, 5.6),
                                      (0.32, -0.34, 0.12, 4.4, 6.1), (-0.3, -0.2, 0.1, 2.6, 4.2)):
            ctx.set_source_rgb(*dark)
            ctx.set_line_width(0.035)
            ctx.arc(sx, sy, r, a0_, a1_)
            ctx.stroke()
        for p in (((-0.3, -0.48), (-0.18, -0.62), (0.0, -0.66), (0.16, -0.62)),
                  ((0.05, -0.42), (0.16, -0.46), (0.26, -0.42), (0.32, -0.32)),
                  ((-0.32, -0.32), (-0.26, -0.4), (-0.18, -0.44), (-0.08, -0.44))):
            strand(ctx, p, tint if sp.get("tint") else light, 0.016, 0.7 if sp.get("tint") else 0.55)
    elif st in ("spiky", "wild"):
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.42, 0.02)
        ctx.curve_to(-0.56, -0.4, -0.2, -0.74, 0.18, -0.7)
        ctx.curve_to(0.5, -0.66, 0.6, -0.4, 0.46, -0.1)
        ctx.curve_to(0.38, -0.26, 0.24, -0.33, 0.1, -0.33)
        ctx.curve_to(-0.1, -0.32, -0.28, -0.22, -0.36, -0.08)
        ctx.close_path()
        ctx.fill()
        for k in range(8):
            a = math.pi * 1.1 + k * math.pi * 0.85 / 7
            ctx.set_source_rgb(*hair)
            lock(ctx, math.cos(a) * 0.38 + 0.04, -0.3 + math.sin(a) * 0.36, a, 0.3, 0.16, 0.25)
            ctx.fill()
        ctx.set_source_rgb(*hair)
        for fx, fy, a, ln, w, c in ((-0.05, -0.5, 0.55, 0.36, 0.17, 1.1), (0.12, -0.52, 0.45, 0.36, 0.16, 1.0),
                                    (0.28, -0.48, 0.7, 0.28, 0.14, 0.8)):
            lock(ctx, fx, fy, a, ln, w, c)
            ctx.fill()
        for p in (((-0.3, -0.5), (-0.15, -0.64), (0.05, -0.66), (0.2, -0.6)),
                  ((0.05, -0.47), (0.15, -0.44), (0.22, -0.38), (0.27, -0.3))):
            strand(ctx, p, tint, 0.016, 0.8)
    elif st == "bun":
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.4, 0.05)
        ctx.curve_to(-0.52, -0.45, -0.2, -0.64, 0.12, -0.6)
        ctx.curve_to(0.42, -0.56, 0.52, -0.32, 0.44, -0.08)
        ctx.curve_to(0.36, -0.28, 0.22, -0.38, 0.08, -0.37)
        ctx.curve_to(-0.12, -0.33, -0.3, -0.2, -0.4, 0.05)
        ctx.close_path()
        ctx.fill()
        for p in (((-0.3, -0.42), (-0.12, -0.56), (0.08, -0.56), (0.25, -0.48)),
                  ((0.02, -0.5), (0.18, -0.48), (0.3, -0.4), (0.38, -0.28))):
            strand(ctx, p, light, 0.014, 0.6)
        for side, x0 in ((-1, -0.4), (1, 0.44)):        # loose wavy strands framing the face
            ctx.set_source_rgb(*hair)
            ctx.set_line_width(0.022)
            ctx.move_to(x0, -0.05)
            ctx.curve_to(x0 + 0.06 * side, 0.12, x0 - 0.05 * side, 0.25, x0 + 0.03 * side, 0.4 + 0.01 * math.sin(t))
            ctx.stroke()
    elif st == "long":
        ctx.set_source_rgb(*hair)
        ctx.move_to(-0.46, 0.6)
        ctx.curve_to(-0.58, -0.45, -0.2, -0.66, 0.12, -0.62)
        ctx.curve_to(0.44, -0.58, 0.56, -0.3, 0.5, 0.0)
        ctx.curve_to(0.42, -0.26, 0.26, -0.4, 0.1, -0.4)
        ctx.curve_to(-0.12, -0.36, -0.3, -0.18, -0.36, 0.1)
        ctx.curve_to(-0.38, 0.3, -0.36, 0.45, -0.46, 0.6)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(*hair)                        # wavy lock falling in front of the shoulder
        lock(ctx, -0.42, 0.0, 1.5, 0.75, 0.2, 0.6)
        ctx.fill()
        for p in (((-0.32, -0.4), (-0.12, -0.56), (0.1, -0.58), (0.3, -0.48)),
                  ((-0.44, 0.05), (-0.5, 0.25), (-0.4, 0.45), (-0.48, 0.65))):
            strand(ctx, p, tint, 0.016, 0.7)


def beard(ctx, sp):
    hair = hexc(sp["hair"])
    ctx.set_source_rgb(*hair)
    ctx.move_to(-0.38, 0.05)
    ctx.curve_to(-0.42, 0.42, -0.2, 0.72, 0.12, 0.72)
    ctx.curve_to(0.36, 0.72, 0.5, 0.42, 0.47, 0.1)
    ctx.curve_to(0.42, 0.28, 0.32, 0.38, 0.26, 0.42)
    ctx.curve_to(0.2, 0.34, 0.06, 0.34, 0.02, 0.42)
    ctx.curve_to(-0.1, 0.36, -0.26, 0.3, -0.38, 0.05)
    ctx.close_path()
    ctx.fill()
    for k in range(6):
        a = 0.35 + k * (math.pi - 0.7) / 5
        ell(ctx, 0.06 + math.cos(a) * 0.34, 0.42 + math.sin(a) * 0.28, 0.09, 0.07, a)
        ctx.fill()
    ell(ctx, 0.12, 0.345, 0.13, 0.035)
    ctx.fill()


def draw_head(ctx, x, y, size, who="prakash", expr="happy", t=0.0, look=(0.0, 0.0)):
    sp = CAST[who]
    SOFT["on"] = sp["style"] not in ("wild", "spiky")
    skin = hexc(sp["skin"])
    shade = mix(skin, (0.9, 0.5, 0.45), 0.3)
    brow_t, brow_l, eye, mouth, blush, tears = EXPRS[expr]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(size, size)
    hair_back(ctx, sp, t)
    ctx.set_source_rgb(*shade)                           # neck
    ctx.move_to(-0.12, 0.42)
    ctx.line_to(0.2, 0.42)
    ctx.line_to(0.22, 0.85)
    ctx.line_to(-0.14, 0.85)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexc(sp["collar"]))              # shoulders
    ctx.move_to(-0.62, 1.08)
    ctx.curve_to(-0.48, 0.8, -0.2, 0.76, 0.04, 0.82)
    ctx.curve_to(0.28, 0.76, 0.54, 0.8, 0.66, 1.08)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexc(sp["trim"]))
    ctx.set_line_width(0.028)
    ctx.move_to(-0.18, 0.8)
    ctx.curve_to(-0.04, 0.92, 0.14, 0.92, 0.26, 0.8)
    ctx.stroke()
    ell(ctx, -0.38, 0.1, 0.08, 0.115, -0.1)               # ear
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ell(ctx, -0.375, 0.11, 0.042, 0.068, -0.1)
    ctx.set_source_rgb(*shade)
    ctx.fill()
    if sp.get("earring"):
        ctx.set_source_rgb(*hexc(sp["earring"]))
        ctx.arc(-0.38, 0.235, 0.025, 0, TAU)
        ctx.fill()
    face_path(ctx)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    face_path(ctx)
    ctx.clip()
    g = cairo.LinearGradient(0, -0.38, 0, -0.12)
    g.add_color_stop_rgba(0, *shade, 0.8)
    g.add_color_stop_rgba(1, *shade, 0.0)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    if sp.get("scar"):
        ctx.set_source_rgba(0.6, 0.3, 0.3, 0.9)
        ctx.set_line_width(0.022)
        ctx.move_to(0.24, -0.06)
        ctx.line_to(0.36, 0.26)
        ctx.stroke()
    if sp["style"] in ("beard", "wild"):
        beard(ctx, sp)
    hair_front(ctx, sp, t)
    # brows (thin arcs)
    ctx.set_source_rgb(*mix(hexc(sp["hair"]), skin, 0.15))
    ctx.set_line_width(0.026)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ex, sc, side in ((0.02, 1.0, -1), (0.29, 0.85, 1)):
        by = 0.0 - brow_l
        ctx.save()
        ctx.translate(ex, by)
        ctx.rotate(-side * brow_t)
        ctx.move_to(-0.055 * sc, 0.008)
        ctx.curve_to(-0.02 * sc, -0.015, 0.02 * sc, -0.015, 0.055 * sc, 0.004)
        ctx.restore()
        ctx.stroke()
    # eyes: big glossy dark ovals
    lx, ly = look
    red = sp.get("red_eyes") or expr == "evil"
    for ex, sc in ((0.02, 1.0), (0.29, 0.88)):
        ey = 0.14
        if eye == "arc":
            ctx.set_source_rgb(0.18, 0.1, 0.08)
            ctx.set_line_width(0.024)
            ctx.arc(ex, ey + 0.02, 0.045 * sc, math.pi + 0.3, TAU - 0.3)
            ctx.stroke()
            continue
        rx = 0.05 * sc
        ry = {"big": 0.08, "narrow": 0.04, "soft": 0.05, "sad": 0.055}.get(eye, 0.066) * sc
        if red:
            g = cairo.RadialGradient(ex, ey, 0, ex, ey, 0.13)
            g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.7)
            g.add_color_stop_rgba(1, 1, 0.1, 0.15, 0)
            ctx.set_source(g)
            ctx.arc(ex, ey, 0.13, 0, TAU)
            ctx.fill()
        ell(ctx, ex + lx * 0.01, ey + ly * 0.01, rx, ry)
        ctx.set_source_rgb(*((0.85, 0.05, 0.1) if red else (0.17, 0.1, 0.08)))
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ex + 0.018 * sc, ey - 0.024 * sc, 0.016 * sc, 0, TAU)
        ctx.fill()
        ctx.arc(ex - 0.014 * sc, ey + 0.026 * sc, 0.007 * sc, 0, TAU)
        ctx.fill()
        if eye in ("sad", "narrow", "soft"):
            ctx.set_source_rgb(*skin)
            ctx.move_to(ex - 0.08, ey - 0.09)
            ctx.line_to(ex + 0.08, ey - 0.09)
            if eye == "sad":
                ctx.line_to(ex + 0.08, ey - 0.05)
                ctx.line_to(ex - 0.08, ey - 0.01)
            elif eye == "narrow":
                ctx.line_to(ex + 0.08, ey)
                ctx.line_to(ex - 0.08, ey - 0.05)
            else:
                ctx.line_to(ex + 0.08, ey - 0.025)
                ctx.line_to(ex - 0.08, ey - 0.025)
            ctx.close_path()
            ctx.fill()
        if sp.get("lashes"):
            ctx.set_source_rgb(0.15, 0.08, 0.06)
            ctx.set_line_width(0.014)
            ctx.move_to(ex + 0.035 * sc, ey - 0.05 * sc)
            ctx.line_to(ex + 0.068 * sc, ey - 0.075 * sc)
            ctx.stroke()
    # nose: a tiny soft bump
    ctx.set_source_rgba(*shade, 1.0)
    ell(ctx, 0.2, 0.27, 0.028, 0.018)
    ctx.fill()
    if sp.get("bindi"):
        ctx.set_source_rgb(*hexc("#d0352b"))
        ctx.arc(0.155, -0.06, 0.022, 0, TAU)
        ctx.fill()
    for bx, by in ((-0.07, 0.29), (0.36, 0.27)):
        g = cairo.RadialGradient(bx, by, 0, bx, by, 0.085)
        g.add_color_stop_rgba(0, 1.0, 0.55, 0.55, 0.55 * blush)
        g.add_color_stop_rgba(1, 1.0, 0.55, 0.55, 0)
        ctx.set_source(g)
        ctx.arc(bx, by, 0.085, 0, TAU)
        ctx.fill()
    mx, my = 0.16, 0.39
    lip = (0.82, 0.45, 0.4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.02)
    ctx.set_source_rgb(*lip)
    if mouth == "smile":
        ctx.arc(mx, my - 0.045, 0.05, 0.55, math.pi - 0.55)
        ctx.stroke()
    elif mouth == "small":
        ctx.arc(mx, my - 0.03, 0.035, 0.6, math.pi - 0.6)
        ctx.stroke()
    elif mouth == "grin":
        ctx.move_to(mx - 0.065, my - 0.02)
        ctx.curve_to(mx - 0.04, my + 0.05, mx + 0.05, my + 0.05, mx + 0.075, my - 0.03)
        ctx.close_path()
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*lip)
        ctx.set_line_width(0.012)
        ctx.stroke()
    elif mouth == "open":
        ctx.move_to(mx - 0.06, my - 0.02)
        ctx.curve_to(mx - 0.045, my + 0.07, mx + 0.045, my + 0.07, mx + 0.06, my - 0.02)
        ctx.close_path()
        ctx.set_source_rgb(0.45, 0.15, 0.12)
        ctx.fill()
    elif mouth == "frown":
        ctx.arc(mx, my + 0.04, 0.045, math.pi + 0.6, TAU - 0.6)
        ctx.stroke()
    elif mouth == "cry":
        ell(ctx, mx, my + 0.01, 0.045, 0.03)
        ctx.set_source_rgb(0.45, 0.15, 0.12)
        ctx.fill()
    elif mouth == "o":
        ell(ctx, mx, my, 0.025, 0.035)
        ctx.set_source_rgb(0.45, 0.15, 0.12)
        ctx.fill()
    elif mouth == "grit":
        ctx.rectangle(mx - 0.05, my - 0.018, 0.1, 0.036)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*lip)
        ctx.set_line_width(0.01)
        ctx.stroke()
    elif mouth == "smirk":
        ctx.move_to(mx - 0.045, my + 0.01)
        ctx.curve_to(mx, my + 0.02, mx + 0.035, my, mx + 0.06, my - 0.035)
        ctx.stroke()
    if tears:
        ctx.set_source_rgba(0.6, 0.85, 1, 0.9)
        for ex in (0.02, 0.29):
            ctx.move_to(ex - 0.01, 0.2)
            ctx.curve_to(ex - 0.02, 0.28, ex + 0.01, 0.36, ex - 0.005, 0.42 + 0.02 * math.sin(t * 3))
            ctx.curve_to(ex + 0.025, 0.36, ex + 0.03, 0.28, ex + 0.015, 0.2)
            ctx.close_path()
            ctx.fill()
    ctx.restore()


def cast_sheet(path):
    W, H = 1080, 1920
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(s)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)

    def label(txt, x, y, size=28, col="#4a2a1a"):
        ctx.set_font_size(size)
        ctx.set_source_rgb(*hexc(col))
        ctx.move_to(x - ctx.text_extents(txt).x_advance / 2, y)
        ctx.show_text(txt)
    label("GUARDIANS OF THE LAST LIGHT", W / 2, 80, 44)
    label("THE CAST", W / 2, 130, 30, "#b8402a")
    rows = [([("prakash", "PRAKASH", "happy"), ("amma", "AMMA", "loving"), ("andhakaar", "ANDHAKAAR", "evil")], 380),
            ([("agni", "AGNI", "grin"), ("vajra", "VAJRA", "happy")], 870),
            ([("varuna", "VARUNA", "happy"), ("bhumi", "BHUMI", "happy")], 1350)]
    size = 230
    for items, y in rows:
        n = len(items)
        for k, (who, name, ex) in enumerate(items):
            x = W / 2 + (k - (n - 1) / 2) * (345 if n == 3 else 400)
            draw_head(ctx, x, y, size, who, ex, t=1.0)
            label(name, x, y + 1.08 * size + 38, 32, CAST[who]["collar"] if who != "andhakaar" else "#c0102a")
    label("PRAKASH - EXPRESSIONS", W / 2, 1715, 30)
    for k, ex in enumerate(("laugh", "loving", "crying", "shocked", "angry")):
        x = 125 + k * 207
        draw_head(ctx, x, 1795, 100, "prakash", ex, t=1.0)
        label(ex.upper(), x, 1908, 20)
    s.write_to_png(path)


if __name__ == "__main__":
    cast_sheet(os.path.join(HERE, "cast_sheet_v2.png"))
    print("done")
