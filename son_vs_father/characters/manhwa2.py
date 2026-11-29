"""Manhwa-style character rig v2 with three views (front, three-quarter, profile) and the full cast.

draw_head(ctx, x, y, s, who, view="front"|"3q"|"side", mode="human"|"demon")
Usage: python manhwa2.py   -> sheets/<name>.png (1920x1080 turnaround) + cast_lineup.png
"""
import math
import os

import cairo

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sheets")


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


CAST = {
    "raktaasur": dict(name="RAKTAASUR", role="The Demon King", side="DARK", skin="#e9b896", hair="#0d0a12",
                      sheen="#4a4a7a", iris="#d9a21b", jaw=1.0, fem=False, child=False, age=1,
                      hair_style="long_back", outfit="armor", c1="#141018", c2="#c9a227", c3="#5a0a14",
                      crown=True, smirk=True),
    "arjun": dict(name="ARJUN", role="The Son", side="LIGHT (with dark blood)", skin="#e8b48f", hair="#1e1410",
                  sheen="#6a4a3a", iris="#6b3a1e", jaw=0.88, fem=False, child=False, age=0,
                  hair_style="messy", outfit="kurta", c1="#a8342a", c2="#e0b04a", c3="#c0102a", thread=True),
    "nila": dict(name="QUEEN NILA", role="His Real Mother", side="LIGHT", skin="#f0c4a2", hair="#120a10",
                 sheen="#5a4a8a", iris="#3a2a5a", jaw=0.78, fem=True, child=False, age=0,
                 hair_style="royal_long", outfit="royal", c1="#3a2a8a", c2="#e8c46a", c3="#c0392b",
                 tikka=True, nath=True, earring="#e8c46a"),
    "lakshmi": dict(name="LAKSHMI", role="The Mother Who Raised Him", side="FAMILY", skin="#e2a882", hair="#1e1410",
                    sheen="#5a4a3a", iris="#4a2a1a", jaw=0.8, fem=True, child=False, age=1,
                    hair_style="bun", outfit="saree", c1="#2e7d6b", c2="#e8b04a", c3="#c0392b",
                    bindi=True, earring="#e8c46a"),
    "shankar": dict(name="SHANKAR", role="The Blacksmith Father", side="FAMILY", skin="#c98d68", hair="#1a1210",
                    sheen="#5a4a3a", iris="#3a2418", jaw=1.05, fem=False, child=False, age=2,
                    hair_style="short", outfit="vest", c1="#6b4a2a", c2="#b08a5a", c3="#3a2a1a",
                    beard="stubble_mustache"),
    "chinni": dict(name="CHINNI", role="His Little Sister", side="FAMILY", skin="#f0c09c", hair="#1e1410",
                   sheen="#6a4a3a", iris="#4a2a1a", jaw=0.7, fem=True, child=True, age=0,
                   hair_style="pigtails", outfit="frock", c1="#f1c40f", c2="#e67e22", c3="#ff7aa8",
                   bindi=True),
    "guru": dict(name="GURU VISHWA", role="His Teacher", side="LIGHT", skin="#d9a07a", hair="#e8e4dc",
                 sheen="#ffffff", iris="#3a2a1a", jaw=0.95, fem=False, child=False, age=3,
                 hair_style="guru", outfit="saffron", c1="#e0761a", c2="#f0c070", c3="#8a3a10",
                 beard="long_white", tilak=True),
}


def P(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.curve_to(*p) if len(p) == 6 else ctx.line_to(*p)
    if close:
        ctx.close_path()


def ell(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


class View:
    """Maps front-view coordinates into front or three-quarter view (turn u)."""

    def __init__(self, u):
        self.u = u

    def x(self, x, y=0.0):
        u = self.u
        x2 = x + u * 0.11 * math.cos(max(-1.0, min(1.0, x / 0.46)) * math.pi / 2)
        if x2 > 0:
            x2 *= 1 - 0.12 * u
        return x2

    def p(self, x, y):
        return (self.x(x, y), y)


# ====================================================================== front / three-quarter
def face_outline(cs, V):
    j, ch = cs["jaw"], cs["child"]
    w = 0.42 if not ch else 0.44
    pts = [(-w, -0.3), (-w - 0.01, 0.0), (-w + 0.04, 0.22), (-0.28 * j, 0.44 if not ch else 0.4),
           (-0.12 * j, 0.57 if not ch else 0.5), (0.0, 0.6 if not ch else 0.52), (0.12 * j, 0.57 if not ch else 0.5),
           (0.28 * j, 0.44 if not ch else 0.4), (w - 0.04, 0.22), (w + 0.01, 0.0), (w, -0.3), (0.3, -0.5), (0.0, -0.56),
           (-0.3, -0.5)]
    return [V.p(x, y) for x, y in pts]


def smooth_path(ctx, pts):
    n = len(pts)
    ctx.move_to(*[(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2])
    for i in range(1, n + 1):
        p0, p1 = pts[i % n], pts[(i + 1) % n]
        ctx.curve_to(p0[0], p0[1], p0[0], p0[1], (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    ctx.close_path()


def draw_fq(ctx, cs, u, mode):
    V = View(u)
    demon = mode == "demon"
    skin = hexc(cs["skin"])
    if demon:
        skin = mix(skin, (0.82, 0.78, 0.82), 0.45)
    shade = mix(skin, (0.55, 0.3, 0.28), 0.3)
    deep = mix(shade, (0.2, 0.05, 0.05), 0.55)
    hair, sheen = hexc(cs["hair"]), hexc(cs["sheen"])
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    hs = cs["hair_style"]
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # ---------- back hair
    ctx.set_source_rgb(*hair)
    if hs in ("long_back", "royal_long"):
        P(ctx, [V.p(-0.46, -0.42), (*V.p(-0.66, 0.0), *V.p(-0.66, 0.5), *V.p(-0.7, 1.1)), V.p(0.7, 1.1),
                (*V.p(0.66, 0.5), *V.p(0.66, 0.0), *V.p(0.46, -0.42))])
        ctx.fill()
    elif hs == "bun":
        ell(ctx, *V.p(0.0, -0.62), 0.17, 0.13)
        ctx.fill()
    elif hs == "pigtails":
        for side in (-1, 1):
            ell(ctx, *V.p(side * 0.55, 0.05), 0.12, 0.2, side * 0.3)
            ctx.fill()
            ctx.set_source_rgb(*c3)
            ell(ctx, *V.p(side * 0.48, -0.12), 0.05, 0.035)
            ctx.fill()
            ctx.set_source_rgb(*hair)
    elif hs == "guru":
        P(ctx, [V.p(-0.46, -0.1), (*V.p(-0.58, 0.3), *V.p(-0.56, 0.7), *V.p(-0.5, 0.95)), V.p(0.5, 0.95),
                (*V.p(0.56, 0.7), *V.p(0.58, 0.3), *V.p(0.46, -0.1))])
        ctx.fill()
    # ---------- neck + outfit
    ctx.set_source_rgb(*shade)
    P(ctx, [V.p(-0.15, 0.42), V.p(0.15, 0.42), V.p(0.17, 0.9), V.p(-0.17, 0.9)])
    ctx.fill()
    ctx.set_source_rgb(*c1)
    out = cs["outfit"]
    P(ctx, [V.p(-1.0, 1.5), (*V.p(-0.95, 1.0), *V.p(-0.6, 0.86), *V.p(-0.18, 0.84)), V.p(0.0, 1.0 if out != "armor" else 1.1),
            V.p(0.18, 0.84), (*V.p(0.6, 0.86), *V.p(0.95, 1.0), *V.p(1.0, 1.5))])
    ctx.fill()
    if out == "armor":
        ctx.set_source_rgb(*c3)
        P(ctx, [V.p(-0.18, 0.84), V.p(0.0, 1.1), V.p(0.18, 0.84)])
        ctx.fill()
        ctx.set_source_rgb(*c2)
        for side in (-1, 1):
            P(ctx, [V.p(side * 0.6, 0.92), V.p(side * 0.85, 0.7), V.p(side * 0.78, 0.95)])
            ctx.fill()
        ctx.set_line_width(0.025)
        P(ctx, [V.p(-0.28, 0.62), V.p(-0.18, 0.84), V.p(0.18, 0.84), V.p(0.28, 0.62)], close=False)
        ctx.stroke()
    elif out in ("kurta", "saffron"):
        ctx.set_source_rgb(*c2)
        P(ctx, [V.p(0.2, 0.86), V.p(0.6, 0.92), V.p(-0.2, 1.5), V.p(-0.5, 1.5)])
        ctx.fill()
    elif out in ("saree", "royal"):
        ctx.set_source_rgb(*c3)
        P(ctx, [V.p(0.55, 0.88), (*V.p(0.2, 1.0), *V.p(-0.3, 1.25), *V.p(-0.6, 1.5)), V.p(-0.25, 1.5),
                (*V.p(0.05, 1.3), *V.p(0.4, 1.1), *V.p(0.7, 0.95))])
        ctx.fill()
        ctx.set_source_rgb(*c2)
        ctx.set_line_width(0.03)
        P(ctx, [V.p(0.55, 0.88), (*V.p(0.2, 1.0), *V.p(-0.3, 1.25), *V.p(-0.6, 1.5))], close=False)
        ctx.stroke()
        if out == "royal":                       # gold necklace
            ctx.set_line_width(0.02)
            P(ctx, [V.p(-0.17, 0.72), (*V.p(-0.1, 0.86), *V.p(0.1, 0.86), *V.p(0.17, 0.72))], close=False)
            ctx.stroke()
            ctx.set_source_rgb(*hexc("#c0102a"))
            ell(ctx, *V.p(0.0, 0.84), 0.025, 0.03)
            ctx.fill()
    elif out == "vest":
        ctx.set_source_rgb(*c3)
        for side in (-1, 1):
            P(ctx, [V.p(side * 0.15, 0.86), V.p(side * 0.5, 0.92), V.p(side * 0.45, 1.5), V.p(side * 0.1, 1.5)])
            ctx.fill()
        ctx.set_source_rgb(*skin)
        P(ctx, [V.p(-0.15, 0.86), V.p(0.15, 0.86), V.p(0.1, 1.5), V.p(-0.1, 1.5)])
        ctx.fill()
    elif out == "frock":
        ctx.set_source_rgb(*c2)
        ctx.set_line_width(0.04)
        P(ctx, [V.p(-0.2, 0.86), (*V.p(-0.1, 0.96), *V.p(0.1, 0.96), *V.p(0.2, 0.86))], close=False)
        ctx.stroke()
    if cs.get("thread"):
        ctx.set_source_rgb(*c3)
        ctx.set_line_width(0.012)
        P(ctx, [V.p(-0.15, 0.68), (*V.p(-0.08, 0.8), *V.p(0.08, 0.8), *V.p(0.15, 0.68))], close=False)
        ctx.stroke()
    # ---------- ears
    for side in (-1, 1):
        if u > 0.3 and side > 0:
            continue
        ex = side * 0.43
        ctx.set_source_rgb(*skin)
        ell(ctx, *V.p(ex, 0.04), 0.07, 0.11)
        ctx.fill()
        ctx.set_source_rgb(*shade)
        ell(ctx, *V.p(ex, 0.05), 0.035, 0.065)
        ctx.fill()
        if cs.get("earring"):
            ctx.set_source_rgb(*hexc(cs["earring"]))
            ctx.arc(*V.p(ex, 0.18), 0.028, 0, TAU)
            ctx.fill()
    # ---------- face
    outline = face_outline(cs, V)
    smooth_path(ctx, outline)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    smooth_path(ctx, outline)
    ctx.clip()
    if u > 0.3:                                              # far-side cel shadow
        ctx.set_source_rgb(*shade)
        P(ctx, [V.p(0.25, -0.6), (*V.p(0.33, -0.2), *V.p(0.34, 0.1), *V.p(0.28, 0.3)),
                (*V.p(0.2, 0.45), *V.p(0.1, 0.55), *V.p(0.05, 0.7)), (0.7, 0.7), (0.7, -0.6)])
        ctx.fill()
    else:                                                    # soft symmetric cheek/jaw shading
        for side in (-1, 1):
            ctx.set_source_rgba(*shade, 0.55)
            P(ctx, [V.p(side * 0.46, -0.1), (*V.p(side * 0.38, 0.2), *V.p(side * 0.3, 0.4), *V.p(side * 0.12, 0.62)),
                    V.p(side * 0.6, 0.62)])
            ctx.fill()
    ctx.set_source_rgba(*deep, 0.35)                         # hairline shadow
    P(ctx, [(-0.5, -0.3), (*V.p(-0.1, -0.22), *V.p(0.2, -0.24), *V.p(0.5, -0.2)), (0.5, -0.7), (-0.5, -0.7)])
    ctx.fill()
    if cs["age"] >= 2:                                       # age lines
        ctx.set_source_rgba(*deep, 0.5)
        ctx.set_line_width(0.008)
        for k in range(2):
            P(ctx, [V.p(-0.2, -0.18 - k * 0.04), (*V.p(-0.05, -0.2 - k * 0.04), *V.p(0.1, -0.2 - k * 0.04), *V.p(0.25, -0.18 - k * 0.04))],
              close=False)
            ctx.stroke()
        for side in (-1, 1):
            P(ctx, [V.p(side * 0.12, 0.26), (*V.p(side * 0.16, 0.32), *V.p(side * 0.17, 0.38), *V.p(side * 0.16, 0.42))], close=False)
            ctx.stroke()
    if demon:
        ctx.set_source_rgba(0.35, 0.02, 0.15, 0.85)
        ctx.set_line_width(0.009)
        for pts in (((-0.36, 0.42), (-0.31, 0.28), (-0.34, 0.15), (-0.29, 0.03)), ((0.36, 0.3), (0.3, 0.2), (0.32, 0.1))):
            P(ctx, [V.p(*q) for q in pts], close=False)
            ctx.stroke()
    ctx.restore()
    # ---------- beard
    if cs.get("beard") == "stubble_mustache":
        ctx.save()
        smooth_path(ctx, outline)
        ctx.clip()
        ctx.set_source_rgba(*hair, 0.28)
        P(ctx, [V.p(-0.45, 0.15), (*V.p(-0.3, 0.3), *V.p(-0.1, 0.3), *V.p(0.0, 0.32)), (*V.p(0.1, 0.3), *V.p(0.3, 0.3), *V.p(0.45, 0.15)),
                (0.6, 0.7), (-0.6, 0.7)])
        ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(*hair)
        P(ctx, [V.p(-0.15, 0.36), (*V.p(-0.08, 0.3), *V.p(0.08, 0.3), *V.p(0.15, 0.36)), (*V.p(0.08, 0.34), *V.p(-0.08, 0.34), *V.p(-0.15, 0.36))])
        ctx.fill()
    elif cs.get("beard") == "long_white":
        ctx.set_source_rgb(*hair)
        P(ctx, [V.p(-0.4, 0.1), (*V.p(-0.42, 0.5), *V.p(-0.25, 0.8), *V.p(0.0, 1.05)), (*V.p(0.25, 0.8), *V.p(0.42, 0.5), *V.p(0.4, 0.1)),
                (*V.p(0.3, 0.3), *V.p(0.15, 0.3), *V.p(0.0, 0.42)), (*V.p(-0.15, 0.3), *V.p(-0.3, 0.3), *V.p(-0.4, 0.1))])
        ctx.fill()
        ctx.set_source_rgba(0.75, 0.72, 0.68, 0.8)
        ctx.set_line_width(0.008)
        for k in range(-3, 4):
            P(ctx, [V.p(k * 0.06, 0.45), (*V.p(k * 0.06, 0.65), *V.p(k * 0.04, 0.85), *V.p(k * 0.02, 0.98))], close=False)
            ctx.stroke()
        P(ctx, [V.p(-0.18, 0.36), (*V.p(-0.08, 0.28), *V.p(0.08, 0.28), *V.p(0.18, 0.36)), (*V.p(0.08, 0.33), *V.p(-0.08, 0.33), *V.p(-0.18, 0.36))])
        ctx.set_source_rgb(*hair)
        ctx.fill()
    # ---------- nose, mouth
    ctx.set_source_rgb(*deep)
    ctx.set_line_width(0.011)
    if u > 0.3:
        P(ctx, [V.p(0.02, -0.02), (*V.p(0.03, 0.08), *V.p(0.06, 0.18), *V.p(0.09, 0.24)), (*V.p(0.07, 0.27), *V.p(0.03, 0.27), *V.p(0.0, 0.25))],
          close=False)
        ctx.stroke()
    else:
        for side in (-1, 1):
            P(ctx, [V.p(side * 0.035, 0.24), (*V.p(side * 0.05, 0.27), *V.p(side * 0.02, 0.28), *V.p(0.0, 0.27))], close=False)
            ctx.stroke()
        ctx.set_source_rgba(*shade, 0.9)
        P(ctx, [V.p(0.03, 0.0), (*V.p(0.05, 0.1), *V.p(0.06, 0.18), *V.p(0.04, 0.24)), V.p(0.02, 0.22)])
        ctx.fill()
    mouth_y = 0.37 if not cs["child"] else 0.34
    lip_col = mix(skin, (0.7, 0.25, 0.3), 0.55 if cs["fem"] else 0.4)
    if cs["fem"]:
        ctx.set_source_rgb(*lip_col)
        P(ctx, [V.p(-0.07, mouth_y), (*V.p(-0.03, mouth_y - 0.03), *V.p(0.03, mouth_y - 0.03), *V.p(0.07, mouth_y)),
                (*V.p(0.03, mouth_y + 0.04), *V.p(-0.03, mouth_y + 0.04), *V.p(-0.07, mouth_y))])
        ctx.fill()
    ctx.set_source_rgb(*deep)
    ctx.set_line_width(0.011)
    if cs.get("expr") == "scared":
        ctx.set_source_rgb(*mix(deep, (0, 0, 0), 0.4))
        ell(ctx, *V.p(0.0, mouth_y + 0.015), 0.055, 0.04)
        ctx.fill()
    smirk = 0.015 if cs.get("smirk") else (0.0 if not cs["child"] else -0.015)
    if cs.get("expr") in ("worried", "scared"):
        smirk = -0.02
    P(ctx, [V.p(-0.07, mouth_y), (*V.p(-0.02, mouth_y + 0.01), *V.p(0.03, mouth_y + 0.01), *V.p(0.08, mouth_y - smirk))], close=False)
    ctx.stroke()
    # ---------- eyes
    iris = hexc("#d81020") if demon else hexc(cs["iris"])
    big = cs["child"] or cs["fem"]
    for ex in (-0.17, 0.17):
        far = u > 0.3 and ex > 0
        cx, cy = V.p(ex, 0.02)
        w = (0.16 if not cs["child"] else 0.17) * (0.8 if far else 1.0)
        hgt = 0.055 if not big else 0.07
        if cs["child"]:
            hgt = 0.08
        ctx.save()
        P(ctx, [(cx - w / 2, cy + 0.005), (cx - w / 4, cy - hgt, cx + w / 4, cy - hgt * 1.05, cx + w / 2, cy - 0.005),
                (cx + w / 4, cy + hgt * 0.8, cx - w / 4, cy + hgt * 0.85, cx - w / 2, cy + 0.005)])
        ctx.set_source_rgb(0.97, 0.95, 0.93)
        ctx.fill_preserve()
        ctx.clip()
        ir = hgt * 0.62
        ix = cx + 0.006 * u
        cy = cy - cs.get("look", 0.0) * hgt * 0.35
        if demon:
            g = cairo.RadialGradient(ix, cy, 0, ix, cy, 0.09)
            g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.9)
            g.add_color_stop_rgba(1, 1, 0.1, 0.15, 0)
            ctx.set_source(g)
            ctx.paint()
        g = cairo.RadialGradient(ix, cy - 0.01, 0.002, ix, cy, ir)
        g.add_color_stop_rgb(0, *mix(iris, (1, 1, 1), 0.35))
        g.add_color_stop_rgb(1, *mix(iris, (0, 0, 0), 0.4))
        ctx.set_source(g)
        ctx.arc(ix, cy, ir, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(0.04, 0.02, 0.03)
        if demon:
            ell(ctx, ix, cy, 0.006, ir * 0.9)
        else:
            ctx.arc(ix, cy, ir * 0.42, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ix + ir * 0.35, cy - ir * 0.4, ir * 0.24, 0, TAU)
        ctx.fill()
        ctx.restore()
        ctx.set_source_rgb(0.06, 0.03, 0.05)
        P(ctx, [(cx - w / 2 - 0.01, cy + 0.01), (cx - w / 4, cy - hgt * 1.25, cx + w / 4, cy - hgt * 1.3, cx + w / 2 + 0.015, cy - 0.015),
                (cx + w / 4, cy - hgt * 0.9, cx - w / 4, cy - hgt * 0.9, cx - w / 2 + 0.01, cy + 0.005)])
        ctx.fill()
        if cs["fem"]:                                         # lash flick
            out_x = cx + w / 2 if ex > 0 else cx - w / 2
            d = 1 if ex > 0 else -1
            P(ctx, [(out_x, cy - 0.01), (out_x + d * 0.03, cy - 0.04), (out_x - d * 0.005, cy - 0.025)])
            ctx.fill()
    # ---------- brows
    ctx.set_source_rgb(*mix(hair if cs["age"] < 3 else hexc("#bdb6ac"), skin, 0.08))
    for ex in (-0.17, 0.17):
        far = u > 0.3 and ex > 0
        cx, cy = V.p(ex, -0.09 if not cs["fem"] else -0.1)
        w = (0.18 if not cs["fem"] else 0.16) * (0.8 if far else 1.0)
        th = 0.03 if not cs["fem"] else 0.018
        tilt = (-0.1 if cs["name"] == "RAKTAASUR" else 0.0) + (-0.15 if demon else 0)
        if cs.get("expr") in ("worried", "scared"):
            tilt = 0.28
            cy -= 0.02
        elif cs.get("expr") == "cold":
            tilt = -0.22
        d = 1 if ex > 0 else -1
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(d * tilt)
        P(ctx, [(-w / 2, th / 2), (-w / 4, -th, w / 4, -th * 1.2, w / 2, 0), (w / 4, -th * 0.2, -w / 4, th * 0.2, -w / 2, th / 2)])
        ctx.fill()
        ctx.restore()
    # ---------- marks on the forehead
    if cs.get("bindi"):
        ctx.set_source_rgb(*hexc("#c0102a"))
        ctx.arc(*V.p(0.0, -0.17), 0.022, 0, TAU)
        ctx.fill()
    if cs.get("tilak"):
        ctx.set_source_rgb(*hexc("#f0f0e8"))
        for k in range(3):
            P(ctx, [V.p(-0.1, -0.3 + k * 0.035), V.p(0.1, -0.3 + k * 0.035)], close=False)
            ctx.set_line_width(0.012)
            ctx.stroke()
        ctx.set_source_rgb(*hexc("#c0102a"))
        ctx.arc(*V.p(0.0, -0.265), 0.014, 0, TAU)
        ctx.fill()
    if cs.get("nath"):
        ctx.set_source_rgb(*hexc(cs["earring"]))
        ctx.set_line_width(0.008)
        ctx.arc(*V.p(-0.05, 0.26), 0.04, 0.3, TAU - 1.2)
        ctx.stroke()
    # ---------- front hair
    ctx.set_source_rgb(*hair)
    if hs == "long_back":
        P(ctx, [V.p(-0.46, 0.0), (*V.p(-0.52, -0.45), *V.p(-0.25, -0.7), *V.p(0.05, -0.68)),
                (*V.p(0.35, -0.66), *V.p(0.52, -0.45), *V.p(0.46, -0.1)), (*V.p(0.4, -0.3), *V.p(0.25, -0.38), *V.p(0.1, -0.4)),
                (*V.p(-0.05, -0.42), *V.p(-0.25, -0.35), *V.p(-0.38, -0.18))])
        ctx.fill()
        for a, b in ((-0.02, 0.04), (0.08, 0.16), (-0.12, -0.18)):
            P(ctx, [V.p(a - 0.03, -0.45), (*V.p(a, -0.25), *V.p(b, -0.15), *V.p(b, -0.05)), (*V.p(a + 0.04, -0.25), *V.p(a + 0.05, -0.4), *V.p(a + 0.04, -0.46))])
            ctx.fill()
    elif hs == "messy":
        P(ctx, [V.p(-0.46, 0.05), (*V.p(-0.55, -0.45), *V.p(-0.25, -0.74), *V.p(0.08, -0.72)),
                (*V.p(0.4, -0.7), *V.p(0.56, -0.45), *V.p(0.47, -0.08)), V.p(0.36, -0.22), V.p(0.28, -0.14), V.p(0.2, -0.28),
                V.p(0.1, -0.12), V.p(0.0, -0.28), V.p(-0.1, -0.14), V.p(-0.18, -0.3), V.p(-0.3, -0.16), V.p(-0.36, -0.28),
                V.p(-0.42, -0.08)])
        ctx.fill()
    elif hs == "royal_long":
        P(ctx, [V.p(-0.47, 0.3), (*V.p(-0.55, -0.45), *V.p(-0.25, -0.66), *V.p(0.0, -0.64)),
                (*V.p(0.25, -0.66), *V.p(0.55, -0.45), *V.p(0.47, 0.3)), (*V.p(0.42, -0.1), *V.p(0.3, -0.38), *V.p(0.0, -0.42)),
                (*V.p(-0.3, -0.38), *V.p(-0.42, -0.1), *V.p(-0.47, 0.3))])
        ctx.fill()
    elif hs == "bun":
        P(ctx, [V.p(-0.44, 0.05), (*V.p(-0.5, -0.45), *V.p(-0.2, -0.62), *V.p(0.0, -0.6)),
                (*V.p(0.2, -0.62), *V.p(0.5, -0.45), *V.p(0.44, 0.05)), (*V.p(0.4, -0.25), *V.p(0.2, -0.4), *V.p(0.0, -0.4)),
                (*V.p(-0.2, -0.4), *V.p(-0.4, -0.25), *V.p(-0.44, 0.05))])
        ctx.fill()
        ctx.set_source_rgb(*hexc("#c0102a"))
        ctx.set_line_width(0.016)
        P(ctx, [V.p(0.0, -0.6), V.p(0.0, -0.42)], close=False)
        ctx.stroke()
    elif hs == "short":
        P(ctx, [V.p(-0.44, -0.05), (*V.p(-0.5, -0.45), *V.p(-0.2, -0.64), *V.p(0.05, -0.62)),
                (*V.p(0.35, -0.62), *V.p(0.52, -0.42), *V.p(0.44, -0.05)), (*V.p(0.4, -0.28), *V.p(0.2, -0.34), *V.p(0.0, -0.33)),
                (*V.p(-0.2, -0.34), *V.p(-0.4, -0.28), *V.p(-0.44, -0.05))])
        ctx.fill()
    elif hs == "pigtails":
        P(ctx, [V.p(-0.46, 0.0), (*V.p(-0.52, -0.45), *V.p(-0.25, -0.62), *V.p(0.0, -0.6)),
                (*V.p(0.25, -0.62), *V.p(0.52, -0.45), *V.p(0.46, 0.0)), V.p(0.36, -0.2), V.p(0.25, -0.28), V.p(0.12, -0.2),
                V.p(0.0, -0.3), V.p(-0.12, -0.2), V.p(-0.25, -0.28), V.p(-0.36, -0.2)])
        ctx.fill()
    elif hs == "guru":
        ctx.set_source_rgb(*mix(skin, (1, 1, 1), 0.08))                       # bald crown
        ell(ctx, *V.p(0.0, -0.42), 0.4, 0.2)
        ctx.fill()
        ctx.set_source_rgb(*hair)
        P(ctx, [V.p(-0.46, 0.0), (*V.p(-0.5, -0.3), *V.p(-0.4, -0.4), *V.p(-0.3, -0.42)), V.p(-0.34, 0.0)])
        ctx.fill()
        P(ctx, [V.p(0.46, 0.0), (*V.p(0.5, -0.3), *V.p(0.4, -0.4), *V.p(0.3, -0.42)), V.p(0.34, 0.0)])
        ctx.fill()
        ell(ctx, *V.p(0.0, -0.62), 0.09, 0.07)                                # topknot
        ctx.fill()
    ctx.set_source_rgba(*sheen, 0.7)
    ctx.set_line_width(0.016)
    P(ctx, [V.p(-0.3, -0.5), (*V.p(-0.15, -0.62), *V.p(0.05, -0.64), *V.p(0.22, -0.58))], close=False)
    ctx.stroke()
    # ---------- crown / tikka / horns
    if cs.get("crown"):
        gold = c2
        ctx.set_source_rgb(*mix(gold, (0, 0, 0), 0.35))
        P(ctx, [V.p(-0.42, -0.4), (*V.p(-0.1, -0.5), *V.p(0.2, -0.5), *V.p(0.46, -0.38)), V.p(0.46, -0.32),
                (*V.p(0.2, -0.42), *V.p(-0.1, -0.42), *V.p(-0.42, -0.34))])
        ctx.fill()
        ctx.set_source_rgb(*gold)
        for k in range(5):
            cx = -0.32 + k * 0.17
            P(ctx, [V.p(cx - 0.04, -0.45), V.p(cx, -0.6 - (0.06 if k == 2 else 0)), V.p(cx + 0.04, -0.45)])
            ctx.fill()
        ctx.set_source_rgb(*hexc("#c0102a"))
        P(ctx, [V.p(0.0, -0.5), V.p(0.04, -0.44), V.p(0.0, -0.38), V.p(-0.04, -0.44)])
        ctx.fill()
        if demon:
            for side in (-1, 1):
                bx = side * 0.28
                ctx.set_source_rgb(0.08, 0.04, 0.06)
                P(ctx, [V.p(bx - 0.05, -0.5), (*V.p(bx + side * 0.08, -0.85), *V.p(bx + side * 0.3, -1.0), *V.p(bx + side * 0.22, -1.25)),
                        (*V.p(bx + side * 0.14, -1.0), *V.p(bx + side * 0.0, -0.82), *V.p(bx + 0.05, -0.5))])
                ctx.fill()
                ctx.set_source_rgba(1, 0.15, 0.2, 0.85)
                ctx.set_line_width(0.008)
                P(ctx, [V.p(bx, -0.55), V.p(bx + side * 0.06, -0.78), V.p(bx + side * 0.14, -0.95)], close=False)
                ctx.stroke()
    if cs.get("tikka"):
        ctx.set_source_rgb(*c2)
        ctx.set_line_width(0.01)
        P(ctx, [V.p(0.0, -0.64), V.p(0.0, -0.4)], close=False)
        ctx.stroke()
        ctx.set_source_rgb(*hexc("#c0102a"))
        ell(ctx, *V.p(0.0, -0.37), 0.025, 0.032)
        ctx.fill()
        ctx.set_source_rgb(*c2)                                                # small gold crown band
        P(ctx, [V.p(-0.4, -0.38), (*V.p(-0.15, -0.5), *V.p(0.15, -0.5), *V.p(0.4, -0.38)), V.p(0.4, -0.35),
                (*V.p(0.15, -0.46), *V.p(-0.15, -0.46), *V.p(-0.4, -0.35))])
        ctx.fill()


# ====================================================================== profile (facing right)
def draw_side(ctx, cs, mode):
    demon = mode == "demon"
    skin = hexc(cs["skin"])
    if demon:
        skin = mix(skin, (0.82, 0.78, 0.82), 0.45)
    shade = mix(skin, (0.55, 0.3, 0.28), 0.3)
    deep = mix(shade, (0.2, 0.05, 0.05), 0.55)
    hair = hexc(cs["hair"])
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    hs, fem, ch = cs["hair_style"], cs["fem"], cs["child"]
    j = cs["jaw"]
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*hair)                                                  # back hair
    if hs in ("long_back", "royal_long", "guru"):
        P(ctx, [(-0.1, -0.55), (-0.5, -0.5, -0.6, 0.2, -0.62, 1.05), (-0.25, 1.05), (-0.3, 0.4, -0.2, 0.1, -0.1, -0.1)])
        ctx.fill()
    if hs == "bun":
        ell(ctx, -0.42, -0.3, 0.16, 0.13)
        ctx.fill()
    if hs == "pigtails":
        ell(ctx, -0.42, 0.1, 0.12, 0.22, 0.3)
        ctx.fill()
    ctx.set_source_rgb(*shade)                                                 # neck
    P(ctx, [(-0.2, 0.35), (0.12, 0.4), (0.14, 0.92), (-0.25, 0.92)])
    ctx.fill()
    ctx.set_source_rgb(*c1)
    P(ctx, [(-0.9, 1.5), (-0.85, 1.0, -0.6, 0.85, -0.2, 0.84), (0.15, 0.86), (0.6, 0.95, 0.8, 1.1, 0.85, 1.5)])
    ctx.fill()
    if cs["outfit"] == "armor":
        ctx.set_source_rgb(*c2)
        P(ctx, [(-0.4, 0.9), (-0.55, 0.65), (-0.48, 0.92)])
        ctx.fill()
    # head silhouette
    chin_y = 0.58 if not ch else 0.5
    nose = 0.52 if not ch else 0.47

    def head():
        P(ctx, [(-0.38, -0.1), (-0.42, -0.45, -0.1, -0.62, 0.15, -0.55), (0.35, -0.5, 0.44, -0.3, 0.44, -0.15),
                (0.44, -0.05, 0.45, 0.0, nose - 0.02, 0.14), (nose, 0.18), (0.44, 0.22),
                (0.45, 0.27, 0.43, 0.3, 0.42, 0.32), (0.44, 0.36, 0.42, 0.4, 0.4, 0.42),
                (0.4, 0.5, 0.3 * j + 0.1, chin_y, 0.18, chin_y), (0.0, chin_y - 0.04 + 0.05 * (1 - j), -0.12, 0.45, -0.18, 0.4),
                (-0.3, 0.25, -0.4, 0.1, -0.38, -0.1)])
    head()
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    head()
    ctx.clip()
    ctx.set_source_rgba(*shade, 0.8)
    P(ctx, [(-0.45, -0.6), (-0.2, -0.3, -0.25, 0.2, -0.05, 0.6), (-0.6, 0.6)])
    ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(*skin)                                                  # ear
    ell(ctx, -0.12, 0.05, 0.07, 0.11)
    ctx.fill()
    ctx.set_source_rgb(*shade)
    ell(ctx, -0.115, 0.06, 0.035, 0.065)
    ctx.fill()
    if cs.get("earring"):
        ctx.set_source_rgb(*hexc(cs["earring"]))
        ctx.arc(-0.12, 0.2, 0.028, 0, TAU)
        ctx.fill()
    # eye (side almond), brow, mouth line
    iris = hexc("#d81020") if demon else hexc(cs["iris"])
    ex, ey = 0.32, 0.0
    hgt = 0.05 if not (fem or ch) else 0.065
    P(ctx, [(ex - 0.06, ey), (ex - 0.02, ey - hgt, ex + 0.04, ey - hgt * 0.6, ex + 0.06, ey - 0.005),
            (ex + 0.03, ey + hgt * 0.6, ex - 0.03, ey + hgt * 0.5, ex - 0.06, ey)])
    ctx.set_source_rgb(0.97, 0.95, 0.93)
    ctx.fill()
    ctx.set_source_rgb(*iris)
    ell(ctx, ex + 0.025, ey, 0.022, hgt * 0.6)
    ctx.fill()
    ctx.set_source_rgb(0.06, 0.03, 0.05)
    P(ctx, [(ex - 0.065, ey + 0.005), (ex - 0.02, ey - hgt * 1.2, ex + 0.04, ey - hgt * 0.8, ex + 0.07, ey - 0.01),
            (ex + 0.03, ey - hgt * 0.5, ex - 0.02, ey - hgt * 0.7, ex - 0.06, ey + 0.005)])
    ctx.fill()
    ctx.set_source_rgb(*mix(hair if cs["age"] < 3 else hexc("#bdb6ac"), skin, 0.08))
    P(ctx, [(ex - 0.08, -0.1), (ex - 0.02, -0.14, ex + 0.05, -0.13, ex + 0.1, -0.1), (ex + 0.02, -0.11, ex - 0.04, -0.09, ex - 0.08, -0.08)])
    ctx.fill()
    ctx.set_source_rgb(*deep)
    ctx.set_line_width(0.011)
    P(ctx, [(0.42, 0.33), (0.38, 0.335), (0.34, 0.33)], close=False)
    ctx.stroke()
    if fem:
        ctx.set_source_rgb(*mix(skin, (0.7, 0.25, 0.3), 0.55))
        ell(ctx, 0.42, 0.34, 0.02, 0.03)
        ctx.fill()
    if cs.get("bindi"):
        ctx.set_source_rgb(*hexc("#c0102a"))
        ctx.arc(0.43, -0.16, 0.02, 0, TAU)
        ctx.fill()
    # beard
    if cs.get("beard") == "long_white":
        ctx.set_source_rgb(*hair)
        P(ctx, [(-0.15, 0.25), (0.1, 0.35, 0.35, 0.35, 0.42, 0.38), (0.45, 0.6, 0.3, 0.9, 0.1, 1.05), (-0.05, 0.7, -0.2, 0.45, -0.15, 0.25)])
        ctx.fill()
    elif cs.get("beard") == "stubble_mustache":
        ctx.set_source_rgba(*hair, 0.3)
        P(ctx, [(-0.15, 0.3), (0.1, 0.42, 0.3, 0.45, 0.42, 0.38), (0.4, 0.5, 0.3, 0.58, 0.18, 0.58), (0.0, 0.55, -0.15, 0.45, -0.15, 0.3)])
        ctx.fill()
        ctx.set_source_rgb(*hair)
        P(ctx, [(0.32, 0.3), (0.38, 0.28, 0.43, 0.29, 0.45, 0.31), (0.4, 0.32, 0.35, 0.32, 0.32, 0.3)])
        ctx.fill()
    # front hair / top
    ctx.set_source_rgb(*hair)
    if hs == "guru":
        ctx.set_source_rgb(*mix(skin, (1, 1, 1), 0.08))
        P(ctx, [(-0.38, -0.1), (-0.42, -0.45, -0.1, -0.62, 0.15, -0.55), (0.35, -0.5, 0.42, -0.35, 0.43, -0.25), (0.0, -0.3)])
        ctx.fill()
        ctx.set_source_rgb(*hair)
        ell(ctx, -0.05, -0.62, 0.09, 0.07)
        ctx.fill()
    else:
        top = {"long_back": -0.62, "royal_long": -0.6, "bun": -0.6, "messy": -0.7, "short": -0.62, "pigtails": -0.6}[hs]
        fringe = {"long_back": 0.3, "royal_long": 0.25, "bun": 0.3, "messy": 0.4, "short": 0.36, "pigtails": 0.38}[hs]
        P(ctx, [(-0.4, 0.05), (-0.48, -0.45, -0.15, top - 0.04, 0.15, top), (0.38, top + 0.04, 0.48, -0.35, fringe + 0.06, -0.2),
                (fringe, -0.28), (0.2, -0.32, -0.05, -0.25, -0.15, -0.05), (-0.25, 0.05)])
        ctx.fill()
        if hs == "messy":
            for tx, ty in ((0.42, -0.22), (0.36, -0.15), (0.28, -0.22)):
                P(ctx, [(tx - 0.06, ty - 0.08), (tx, ty), (tx - 0.02, ty - 0.1)])
                ctx.fill()
    if cs.get("crown"):
        ctx.set_source_rgb(*c2)
        P(ctx, [(-0.3, -0.45), (0.0, -0.58, 0.25, -0.58, 0.42, -0.45), (0.42, -0.4), (0.2, -0.52, 0.0, -0.52, -0.3, -0.4)])
        ctx.fill()
        for k in range(4):
            cx = -0.2 + k * 0.17
            P(ctx, [(cx - 0.04, -0.52), (cx, -0.7), (cx + 0.04, -0.53)])
            ctx.fill()
        if demon:
            ctx.set_source_rgb(0.08, 0.04, 0.06)
            P(ctx, [(0.0, -0.55), (0.1, -0.9, -0.1, -1.05, -0.3, -1.15), (-0.12, -0.95, -0.05, -0.8, -0.1, -0.55)])
            ctx.fill()
    if cs.get("tikka"):
        ctx.set_source_rgb(*c2)
        P(ctx, [(-0.25, -0.45), (0.05, -0.58, 0.3, -0.55, 0.42, -0.42), (0.42, -0.38), (0.25, -0.5, 0.05, -0.53, -0.25, -0.41)])
        ctx.fill()


def draw_head(ctx, x, y, s, who, view="front", mode="human", expr=None, look=0.0):
    cs = dict(CAST[who], expr=expr, look=look)
    ctx.save()
    ctx.translate(x, y)
    sc = s * (0.82 if cs["child"] else 1.0)
    ctx.scale(sc, sc)
    if view == "side":
        draw_side(ctx, cs, mode)
    else:
        draw_fq(ctx, cs, 0.0 if view == "front" else 0.55, mode)
    ctx.restore()


# ====================================================================== sheets
SIDE_COL = {"DARK": "#ff3a4a", "LIGHT": "#ffd166", "LIGHT (with dark blood)": "#ffb06a", "FAMILY": "#7fd4a8"}


def text(ctx, s, x, y, size, col, font="Inter Display Black", anchor="c"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    w = ctx.text_extents(s).x_advance
    ctx.set_source_rgb(*hexc(col))
    ctx.move_to(x - w / 2 if anchor == "c" else x, y)
    ctx.show_text(s)


def sheet(who, mode="human", suffix=""):
    cs = CAST[who]
    W, H = 1920, 1080
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    dark = cs["side"] == "DARK" or mode == "demon"
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#1b1424" if dark else "#2a2030"))
    g.add_color_stop_rgb(1, *hexc("#0e0a14" if dark else "#1a1420"))
    ctx.set_source(g)
    ctx.paint()
    for k, (view, label) in enumerate((("front", "FRONT"), ("3q", "3/4 VIEW"), ("side", "SIDE"))):
        cx = 340 + k * 620
        gl = cairo.RadialGradient(cx, 560, 30, cx, 560, 360)
        col = (0.8, 0.1, 0.15) if dark else (0.95, 0.75, 0.45)
        gl.add_color_stop_rgba(0, *col, 0.35)
        gl.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(gl)
        ctx.paint()
        ctx.save()
        ctx.rectangle(cx - 300, 150, 600, 830)
        ctx.clip()
        draw_head(ctx, cx, 560, 380, who, view, mode)
        ctx.restore()
        text(ctx, label, cx, 1040, 28, "#bfb4c8")
    name = cs["name"] + (" - DEMON FORM" if mode == "demon" else "")
    text(ctx, name, 60, 90, 64, "#f3e6c8", anchor="l")
    text(ctx, cs["role"], 60, 135, 30, "#c9b8c8", "Inter Display", anchor="l")
    side = cs["side"]
    tag = "SIDE: " + side
    ctx.select_font_face("Inter Display Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(30)
    tw = ctx.text_extents(tag).x_advance
    ctx.set_source_rgb(*hexc(SIDE_COL[side]))
    ctx.rectangle(W - tw - 100, 55, tw + 40, 52)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#1a1020"))
    ctx.move_to(W - tw - 80, 92)
    ctx.show_text(tag)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{who}{suffix}.png")
    surf.write_to_png(path)
    return path


def lineup(path):
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#221a2c"))
    g.add_color_stop_rgb(1, *hexc("#100c16"))
    ctx.set_source(g)
    ctx.paint()
    text(ctx, "SON vs FATHER", W / 2, 100, 72, "#f3e6c8")
    text(ctx, "THE CAST", W / 2, 150, 30, "#ff6a6a")
    order = [("raktaasur", "human", 0), ("raktaasur", "demon", 1), ("arjun", "human", 2), ("nila", "human", 3),
             ("lakshmi", "human", 4), ("shankar", "human", 5), ("chinni", "human", 6), ("guru", "human", 7)]
    for who, mode, k in order:
        col, row = k % 2, k // 2
        cx, cy = 270 + col * 540, 380 + row * 410
        ctx.save()
        ctx.rectangle(cx - 260, cy - 200, 520, 390)
        ctx.clip()
        draw_head(ctx, cx, cy, 250, who, "3q", mode)
        ctx.restore()
        cs = CAST[who]
        nm = cs["name"] + (" (DEMON)" if mode == "demon" else "")
        text(ctx, nm, cx, cy + 215, 30, SIDE_COL[cs["side"]] if mode == "human" else "#ff3a4a")
    surf.write_to_png(path)


if __name__ == "__main__":
    for who in CAST:
        print(sheet(who))
    print(sheet("raktaasur", "demon", "_demon"))
    lineup(os.path.join(OUT, "cast_lineup.png"))
    print("done")
