"""STYLE A - anime / manga INK rig (colour), for both series.

Look: tapered black ink lines (thick-thin, like a brush pen), hard cel shading (one shadow tone + highlights),
spiky anime hair built from individual spikes, big expressive anime eyes, manga mouths, blush hatching.

anime(ctx, x, y, s, who, expr="neutral", u=0.35, gaze=(0, 0))
"""
import math
import random

import cairo

from human_rig import View, cubic, ell, hexc, mix, poly

TAU = 2 * math.pi
INK = (0.06, 0.04, 0.07)

CAST = {
    "raktaasur": dict(name="RAKTAASUR", role="The Demon King", series="THE HIDDEN PRINCE", skin="#f0c19f",
                      hair="#17141f", hair_hi="#5b5f9a", iris="#e0a21c", fem=False, sharp=True, hair_style="villain_long",
                      outfit="armor", c1="#1a1720", c2="#d4ad34", c3="#7a0c1e", crown=True),
    "nila": dict(name="QUEEN NILA", role="The Queen", series="THE HIDDEN PRINCE", skin="#f6cfb2", hair="#1a1220",
                 hair_hi="#6a5a9a", iris="#6a3a22", fem=True, hair_style="queen_long", outfit="royal", c1="#2b2780",
                 c2="#e8c060", c3="#b81c30", tikka=True, bindi=True),
    "arjun": dict(name="ARJUN", role="The Hidden Prince", series="THE HIDDEN PRINCE", skin="#ecb994", hair="#2a1c18",
                  hair_hi="#8a6450", iris="#8a4a1e", fem=False, hair_style="shounen", outfit="kurta", c1="#9e2e24",
                  c2="#e0b04a", c3="#d0142c", thread=True),
    "agni": dict(name="AGNI", role="Lord of Fire", series="GUARDIANS OF THE LAST LIGHT", skin="#e6ad86", hair="#2a1410",
                 hair_hi="#ff8a2a", tip="#ff6a10", iris="#d0581a", fem=False, hair_style="flame", outfit="jacket",
                 c1="#d0480e", c2="#ffd23f", c3="#3a1408"),
}

EXPR = {
    "neutral": {},
    "smile": dict(mouth="smile", eye=0.9, blush=0.6),
    "smirk": dict(mouth="smirk", eye=0.75, brow=-0.4),
    "shout": dict(mouth="shout", eye=1.0, brow=-1.0, lines=True),
    "shock": dict(mouth="o", eye=1.25, brow=0.8, iris=0.45, sweat=True),
    "cry": dict(mouth="sad_open", eye=0.85, brow=1.0, tears=True, blush=0.8),
    "angry": dict(mouth="grit", eye=0.85, brow=-1.0),
    "determined": dict(mouth="flat", eye=0.95, brow=-0.6),
}


# ====================================================================== ink primitives
def taper(pts, w, end=0.12, start=0.12, power=0.6):
    """Polygon of a brush stroke along pts: thin at both ends (start/end = relative end widths)."""
    n = len(pts)
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        ln = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / ln, dx / ln
        t = i / (n - 1)
        if t < 0.5:
            k = start + (1 - start) * math.sin(math.pi * t) ** power
        else:
            k = end + (1 - end) * math.sin(math.pi * t) ** power
        ww = w * k / 2
        L.append((x + nx * ww, y + ny * ww))
        R.append((x - nx * ww, y - ny * ww))
    return L + R[::-1]


def ink(c, pts, w, col=INK, a=1.0, **kw):
    poly(c, taper(pts, w, **kw))
    c.set_source_rgba(*col, a)
    c.fill()


def curve(V, p0, p1, p2, p3, n=20):
    return [V.p(*q) for q in cubic(p0, p1, p2, p3, n)]


def spike(c, V, root, tip, w, bend, fill, shade, inkw=0.012, tip_col=None, hi=None):
    rx, ry = root
    tx, ty = tip
    dx, dy = tx - rx, ty - ry
    ln = math.hypot(dx, dy) + 1e-9
    nx, ny = -dy / ln, dx / ln
    mx, my = (rx + tx) / 2 + nx * bend, (ry + ty) / 2 + ny * bend
    a, b = (rx + nx * w, ry + ny * w), (rx - nx * w, ry - ny * w)
    pa = cubic(a, (mx + nx * w * 0.6, my + ny * w * 0.6), (mx * 0.5 + tx * 0.5 + nx * w * 0.2, my * 0.5 + ty * 0.5 + ny * w * 0.2), tip, 16)
    pb = cubic(b, (mx - nx * w * 0.6, my - ny * w * 0.6), (mx * 0.5 + tx * 0.5 - nx * w * 0.2, my * 0.5 + ty * 0.5 - ny * w * 0.2), tip, 16)
    spine = cubic(root, (mx, my), (mx * 0.5 + tx * 0.5, my * 0.5 + ty * 0.5), tip, 16)
    poly(c, [V.p(*p) for p in pa + pb[::-1]])
    c.set_source_rgb(*fill)
    c.fill()
    poly(c, [V.p(*p) for p in spine + pb[::-1]])                      # cel shadow on one side
    c.set_source_rgb(*shade)
    c.fill()
    if tip_col:
        k0 = 7
        poly(c, [V.p(*p) for p in pa[k0:] + pb[k0:][::-1]])
        c.set_source_rgba(*tip_col, 0.9)
        c.fill()
    if hi:
        hs = [V.p(*p) for p in pa[3:8]]
        ink(c, hs, w * 0.5, hi, 0.55)
    for side in (pa, pb):
        ink(c, [V.p(*p) for p in side], inkw, start=0.9, end=0.05)


# ====================================================================== the character
def chaikin(pts, it=3):
    for _ in range(it):
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = out
    return pts


def face_pts(cs):
    if cs["fem"]:
        return [(-0.4, -0.32), (-0.41, -0.02), (-0.385, 0.17), (-0.3, 0.33), (-0.16, 0.46), (0.0, 0.52),
                (0.16, 0.46), (0.3, 0.33), (0.385, 0.17), (0.41, -0.02), (0.4, -0.32), (0.26, -0.55), (0.0, -0.6),
                (-0.26, -0.55)]
    return [(-0.42, -0.32), (-0.43, -0.02), (-0.41, 0.18), (-0.34, 0.35), (-0.18, 0.5), (0.0, 0.56), (0.18, 0.5),
            (0.34, 0.35), (0.41, 0.18), (0.43, -0.02), (0.42, -0.32), (0.27, -0.56), (0.0, -0.61), (-0.27, -0.56)]


def smooth(c, pts):
    n = len(pts)
    c.move_to((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
    for i in range(1, n + 1):
        p0, p1 = pts[i % n], pts[(i + 1) % n]
        c.curve_to(p0[0], p0[1], p0[0], p0[1], (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    c.close_path()


def anime(ctx, x, y, s, who, expr="neutral", u=0.35, gaze=(0.0, 0.0), body=True):
    cs = CAST[who]
    e = dict(EXPR[expr]) if isinstance(expr, str) else dict(expr)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    V = View(u)
    skin = hexc(cs["skin"])
    shade = mix(skin, (0.75, 0.35, 0.4), 0.32)
    hair, hair_hi = hexc(cs["hair"]), hexc(cs["hair_hi"])
    hshade = mix(hair, (0, 0, 0), 0.45)
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    hair_set = HAIR[cs["hair_style"]]
    tip_col = hexc(cs["tip"]) if cs.get("tip") else None
    # back hair
    hair_set["back"](ctx, V, hair, hshade, hair_hi, tip_col)
    if body:
        _body(ctx, V, cs, skin, shade, c1, c2, c3)
    # neck
    nw = 0.12 if cs["fem"] else 0.15
    neck = [V.p(-nw, 0.3), V.p(-nw * 1.05, 0.62), V.p(-nw * 1.4, 0.76), V.p(nw * 1.4, 0.76), V.p(nw * 1.05, 0.62), V.p(nw, 0.3)]
    poly(ctx, neck)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    poly(ctx, neck)
    ctx.clip()
    smooth(ctx, [V.p(px, py + 0.12) for px, py in face_pts(cs)])           # hard chin shadow on the neck
    ctx.set_source_rgb(*shade)
    ctx.fill()
    ctx.restore()
    for sd in (-1, 1):
        ink(ctx, [V.p(sd * nw, 0.42), V.p(sd * nw * 1.03, 0.55), V.p(sd * nw * 1.1, 0.66)], 0.012)
    if cs.get("thread"):
        ink(ctx, curve(V, (-nw * 1.05, 0.58), (-0.05, 0.7), (0.05, 0.7), (nw * 1.05, 0.58)), 0.014, c3, start=0.6, end=0.6)
        ctx.set_source_rgb(*c3)
        ctx.arc(*V.p(0.0, 0.68), 0.02, 0, TAU)
        ctx.fill()
    # ear (near side)
    ex0 = -0.41 if not cs["fem"] else -0.395
    ear = curve(V, (ex0, -0.02), (ex0 - 0.1, -0.08), (ex0 - 0.1, 0.12), (ex0 + 0.01, 0.17))
    poly(ctx, ear)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ink(ctx, ear, 0.012)
    ink(ctx, curve(V, (ex0 - 0.02, 0.0), (ex0 - 0.07, 0.0), (ex0 - 0.06, 0.08), (ex0 - 0.02, 0.11)), 0.007)
    # face
    fp = [V.p(*p) for p in face_pts(cs)]
    smooth(ctx, fp)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    ctx.save()
    smooth(ctx, fp)
    ctx.clip()
    if u > 0.15:                                                          # far-side cel shadow
        poly(ctx, curve(V, (0.3, -0.7), (0.36, -0.2), (0.38, 0.2), (0.12, 0.6)) + [V.p(0.8, 0.6), V.p(0.8, -0.7)])
        ctx.set_source_rgb(*shade)
        ctx.fill()
    hair_set["shadow"](ctx, V, shade)                                     # hair casts a jagged shadow on the forehead
    if e.get("blush"):
        for sd in (-1, 1):
            for k in range(3):
                bx = sd * 0.2 + k * 0.035 - 0.035
                ink(ctx, [V.p(bx + 0.015, 0.15), V.p(bx - 0.012, 0.21)], 0.012, (0.95, 0.4, 0.45), 0.8 * e["blush"])
            ctx.set_source_rgba(1.0, 0.5, 0.55, 0.25 * e["blush"])
            ell(ctx, *V.p(sd * 0.2, 0.18), 0.09, 0.045)
            ctx.fill()
    ctx.restore()
    # face outline: brush stroke along the real edge, heavier at the jaw and chin
    edge = chaikin([V.p(*p) for p in face_pts(cs)], 3)
    n = len(edge)
    lower = edge[int(n * 0.0):] + edge[:1]
    seg = [edge[(i + int(n * 0.02)) % n] for i in range(int(n * 0.70))]
    ink(ctx, seg, 0.022, start=0.15, end=0.15)
    # features
    for ex in (-0.17, 0.17):
        _eye(ctx, V, cs, e, ex, u, gaze)
        _brow(ctx, V, cs, e, ex)
    tipx = 0.035 * u
    ink(ctx, [V.p(0.025 + tipx, 0.15), V.p(0.03 + tipx, 0.2), V.p(0.0 + tipx, 0.225)], 0.011, start=0.1, end=0.6)
    poly(ctx, [V.p(0.03 + tipx, 0.16), V.p(0.065 + tipx, 0.215), V.p(0.03 + tipx, 0.215)])
    ctx.set_source_rgb(*shade)
    ctx.fill()
    _mouth(ctx, V, cs, e, skin)
    if e.get("tears"):
        for sd in (-1, 1):
            tx = sd * 0.17
            pts = curve(V, (tx - 0.02, 0.13), (tx - 0.03, 0.25), (tx - 0.01, 0.35), (tx - 0.02, 0.45))
            ink(ctx, pts, 0.035, (0.6, 0.85, 1.0), 0.85, start=0.5, end=0.3)
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ell(ctx, *V.p(tx - 0.02, 0.47), 0.018, 0.024)
            ctx.fill()
    if e.get("sweat"):
        dx, dy = V.p(0.3, -0.25)
        ctx.move_to(dx, dy - 0.06)
        ctx.curve_to(dx + 0.05, dy, dx + 0.03, dy + 0.05, dx, dy + 0.05)
        ctx.curve_to(dx - 0.03, dy + 0.05, dx - 0.05, dy, dx, dy - 0.06)
        ctx.set_source_rgb(0.75, 0.92, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.008)
        ctx.stroke()
    if cs.get("bindi"):
        ctx.set_source_rgb(*hexc("#c0102a"))
        ctx.arc(*V.p(0.0, -0.13), 0.02, 0, TAU)
        ctx.fill()
    # front hair + accessories
    hair_set["front"](ctx, V, hair, hshade, hair_hi, tip_col)
    if cs.get("crown"):
        _crown(ctx, V, c2)
    if cs.get("tikka"):
        ink(ctx, [V.p(0.0, -0.62), V.p(0.0, -0.36)], 0.008, c2, start=1, end=1)
        ctx.set_source_rgb(*c2)
        ell(ctx, *V.p(0.0, -0.33), 0.035, 0.04)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#c0102a"))
        ell(ctx, *V.p(0.0, -0.33), 0.022, 0.027)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(*V.p(-0.008, -0.342), 0.006, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.006)
        ell(ctx, *V.p(0.0, -0.33), 0.035, 0.04)
        ctx.stroke()
    if e.get("lines"):                                                    # anger cross on the temple
        ax, ay = V.p(-0.3, -0.38)
        for ang in (0.6, 0.6 + math.pi / 2):
            for sd in (-1, 1):
                ctx.move_to(ax + math.cos(ang) * 0.02 * sd, ay + math.sin(ang) * 0.02 * sd)
                ctx.line_to(ax + math.cos(ang) * 0.06 * sd, ay + math.sin(ang) * 0.06 * sd)
        ctx.set_source_rgb(0.85, 0.1, 0.15)
        ctx.set_line_width(0.016)
        ctx.stroke()
    ctx.restore()


def _eye(c, V, cs, e, ex, u, gaze):
    sd = 1 if ex > 0 else -1
    fem, sharp = cs["fem"], cs.get("sharp")
    op = e.get("eye", 1.0)
    h = (0.085 if fem else 0.068) * op * (0.72 if sharp else 1.0)
    ey = 0.05
    inner = (ex - sd * 0.085, ey + 0.005)
    outer = (ex + sd * 0.115, ey - (0.035 if (fem or sharp) else 0.02))
    up_ctrl = (inner, (inner[0] + sd * 0.03, ey - h * 1.25), (outer[0] - sd * 0.05, ey - h * 1.3), outer)
    lo_ctrl = (outer, (outer[0] - sd * 0.03, ey + h * 0.95), (inner[0] + sd * 0.05, ey + h * 0.95), inner)
    up = [V.p(*p) for p in cubic(*up_ctrl, 20)]
    lo = [V.p(*p) for p in cubic(*lo_ctrl, 20)]
    poly(c, up + lo)
    c.set_source_rgb(0.99, 0.98, 0.99)
    c.fill()
    c.save()
    poly(c, up + lo)
    c.clip()
    iris = hexc(cs["iris"])
    isz = e.get("iris", 1.0)
    gx, gy = gaze
    ix, iy = V.p(ex + 0.012 * u + gx * 0.035 + sd * 0.005, ey + 0.01 + gy * 0.025)
    rx, ry = 0.056 * isz, (0.074 if fem else 0.066) * isz * (0.95 if sharp else 1)
    g = cairo.LinearGradient(ix, iy - ry, ix, iy + ry)
    g.add_color_stop_rgb(0, *mix(iris, (0, 0, 0), 0.55))
    g.add_color_stop_rgb(0.55, *iris)
    g.add_color_stop_rgb(1, *mix(iris, (1, 0.95, 0.7), 0.45))
    c.set_source(g)
    ell(c, ix, iy, rx, ry)
    c.fill()
    c.set_source_rgb(*mix(iris, (0, 0, 0), 0.7))
    c.set_line_width(0.008)
    ell(c, ix, iy, rx, ry)
    c.stroke()
    c.set_source_rgb(*INK)
    ell(c, ix, iy + 0.004, rx * (0.3 if sharp else 0.42), ry * (0.75 if sharp else 0.45))
    c.fill()
    poly(c, up + [V.p(outer[0], ey - h * 0.55), V.p(inner[0], ey - h * 0.55)])       # lid shadow band
    c.set_source_rgba(0.55, 0.5, 0.65, 0.35)
    c.fill()
    c.set_source_rgb(1, 1, 1)
    ell(c, ix - rx * 0.35 * sd, iy - ry * 0.4, rx * 0.36, ry * 0.26, -0.4)
    c.fill()
    c.arc(ix + rx * 0.35 * sd, iy + ry * 0.45, rx * 0.14, 0, TAU)
    c.fill()
    c.restore()
    # lash line: thick brush stroke + outer flick
    ink(c, up, 0.034 if fem else 0.027, start=0.25, end=0.8)
    if fem:
        for k, (dx, dy) in enumerate(((0.035, -0.045), (0.045, -0.02))):
            ox, oy = outer
            ink(c, [V.p(ox - sd * 0.02, oy + 0.005 * k), V.p(ox + sd * dx * 0.6, oy + dy * 0.7), V.p(ox + sd * dx, oy + dy)], 0.014,
                start=1.0, end=0.05)
    ink(c, [V.p(*p) for p in cubic(*lo_ctrl, 20)][:12], 0.009, start=0.6, end=0.05)
    ink(c, [V.p(*p) for p in cubic((inner[0] + sd * 0.025, ey - h * 1.2), (inner[0] + sd * 0.06, ey - h * 1.55),
                                   (outer[0] - sd * 0.05, ey - h * 1.55), (outer[0] - sd * 0.01, ey - h * 1.05), 14)], 0.006,
        a=0.6)


def _brow(c, V, cs, e, ex):
    sd = 1 if ex > 0 else -1
    b = e.get("brow", 0.0)
    if cs.get("sharp") and not b:
        b = -0.35
    by = -0.12 - (0.02 if cs["fem"] else 0.0)
    inner = (ex - sd * 0.07, by + 0.035 * max(0, -b) - 0.03 * max(0, b))
    outer = (ex + sd * 0.12, by - 0.01 + 0.025 * max(0, b))
    mid = ((inner[0] + outer[0]) / 2, by - 0.03 + 0.01 * max(0, -b))
    pts = curve(V, inner, (inner[0] * 0.5 + mid[0] * 0.5, mid[1]), (mid[0] + sd * 0.03, mid[1]), outer, 14)
    ink(c, pts, 0.016 if cs["fem"] else 0.026, start=0.9, end=0.1)


def _mouth(c, V, cs, e, skin):
    m = e.get("mouth", "flat")
    my = 0.31
    tipx = 0.02 * 0.35
    if m in ("flat", "neutral"):
        ink(c, curve(V, (-0.06 + tipx, my), (-0.02, my + 0.008), (0.02, my + 0.008), (0.05 + tipx, my - 0.002)), 0.012)
    elif m == "smile":
        ink(c, curve(V, (-0.08, my - 0.02), (-0.04, my + 0.03), (0.04, my + 0.03), (0.08, my - 0.02)), 0.014)
    elif m == "smirk":
        ink(c, curve(V, (-0.06, my + 0.005), (-0.02, my + 0.012), (0.03, my + 0.005), (0.08, my - 0.03)), 0.013, start=0.2,
            end=0.9)
    elif m in ("shout", "sad_open", "o", "grit"):
        if m == "shout":
            pts = curve(V, (-0.11, my - 0.03), (-0.05, my - 0.05), (0.05, my - 0.05), (0.11, my - 0.03)) + \
                  curve(V, (0.11, my - 0.03), (0.1, my + 0.14), (-0.1, my + 0.14), (-0.11, my - 0.03))
        elif m == "sad_open":
            pts = curve(V, (-0.07, my + 0.02), (-0.04, my - 0.03), (0.04, my - 0.03), (0.07, my + 0.02)) + \
                  curve(V, (0.07, my + 0.02), (0.05, my + 0.07), (-0.05, my + 0.07), (-0.07, my + 0.02))
        elif m == "o":
            pts = [V.p(math.cos(a) * 0.04, my + 0.02 + math.sin(a) * 0.05) for a in [k / 20 * TAU for k in range(20)]]
        else:
            pts = curve(V, (-0.09, my), (-0.04, my - 0.02), (0.04, my - 0.02), (0.09, my)) + \
                  curve(V, (0.09, my), (0.05, my + 0.045), (-0.05, my + 0.045), (-0.09, my))
        poly(c, pts)
        c.set_source_rgb(0.35, 0.06, 0.1)
        c.fill()
        c.save()
        poly(c, pts)
        c.clip()
        if m in ("shout", "grit"):
            c.set_source_rgb(1, 1, 1)
            c.rectangle(-0.2, my - 0.06, 0.4, 0.045 if m == "shout" else 0.1)
            c.fill()
            if m == "grit":
                c.set_source_rgb(*INK)
                c.set_line_width(0.004)
                for k in range(-3, 4):
                    c.move_to(*V.p(k * 0.025, my - 0.03))
                    c.line_to(*V.p(k * 0.025, my + 0.05))
                c.stroke()
        if m in ("shout", "sad_open"):
            c.set_source_rgb(0.85, 0.35, 0.4)
            ell(c, *V.p(0.0, my + 0.12 if m == "shout" else my + 0.07), 0.07, 0.04)
            c.fill()
        c.restore()
        ink(c, pts + [pts[0]], 0.012, start=0.8, end=0.8)


def _crown(c, V, gold):
    base = [(-0.44, -0.5), (-0.22, -0.6), (0.0, -0.63), (0.22, -0.6), (0.46, -0.5)]
    pts = []
    for k in range(9):
        t = k / 8
        x = -0.44 + t * 0.9
        y = -0.5 - 0.13 * math.sin(math.pi * t)
        pts.append((x, y))
        if k < 8:
            hh = 0.18 if k == 4 else 0.1
            pts.append((x + 0.056, y - hh - 0.05 * math.sin(math.pi * t)))
    poly(c, [V.p(*p) for p in pts] + [V.p(0.46, -0.42), V.p(0.0, -0.54), V.p(-0.44, -0.42)])
    c.set_source_rgb(*gold)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(0.009)
    c.stroke()
    poly(c, [V.p(0.0, -0.62), V.p(0.04, -0.55), V.p(0.0, -0.48), V.p(-0.04, -0.55)])
    c.set_source_rgb(0.75, 0.05, 0.12)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.stroke()


def _body(c, V, cs, skin, shade, c1, c2, c3):
    sw = 0.92 if cs["fem"] else 1.1
    out = cs["outfit"]
    if out == "armor":
        poly(c, [V.p(-1.25, 1.8), V.p(-1.1, 0.95), V.p(-0.6, 0.8), V.p(0.6, 0.8), V.p(1.1, 0.95), V.p(1.25, 1.8)])
        c.set_source_rgb(*mix(c3, (0, 0, 0), 0.3))
        c.fill()
    sh = curve(V, (-sw, 1.8), (-sw, 1.2), (-sw * 0.9, 0.95), (-0.5, 0.86)) + curve(V, (-0.5, 0.86), (-0.3, 0.8), (-0.2, 0.76), (-0.15, 0.72)) + \
        curve(V, (0.15, 0.72), (0.2, 0.76), (0.3, 0.8), (0.5, 0.86)) + curve(V, (0.5, 0.86), (sw * 0.9, 0.95), (sw, 1.2), (sw, 1.8))
    poly(c, sh)
    c.set_source_rgb(*c1)
    c.fill()
    c.save()
    poly(c, sh)
    c.clip()
    poly(c, curve(V, (0.35, 0.8), (0.5, 1.1), (0.45, 1.4), (0.3, 1.9)) + [V.p(1.5, 1.9), V.p(1.5, 0.8)])
    c.set_source_rgba(0, 0, 0, 0.28)
    c.fill()
    if out == "armor":
        for sd in (-1, 1):
            p = curve(V, (sd * 0.42, 0.86), (sd * 0.8, 0.76), (sd * 1.15, 0.9), (sd * 1.2, 1.2)) + [V.p(sd * 0.6, 1.15)]
            poly(c, p)
            c.set_source_rgb(0.2, 0.18, 0.25)
            c.fill()
            ink(c, p + [p[0]], 0.014, c2, start=1, end=1)
        ink(c, [V.p(-0.32, 0.8), V.p(0.0, 1.2), V.p(0.32, 0.8)], 0.022, c2, start=1, end=1)
        poly(c, [V.p(0, 1.08), V.p(0.05, 1.16), V.p(0, 1.26), V.p(-0.05, 1.16)])
        c.set_source_rgb(*c3)
        c.fill()
        for sd in (-1, 1):
            p = [V.p(sd * 0.15, 0.74), V.p(sd * 0.33, 0.5), V.p(sd * 0.36, 0.86), V.p(sd * 0.2, 0.9)]
            poly(c, p)
            c.set_source_rgb(0.12, 0.1, 0.15)
            c.fill()
            ink(c, p + [p[0]], 0.012, c2, start=1, end=1)
    elif out == "royal":
        p = curve(V, (0.55, 0.84), (0.25, 0.95), (-0.25, 1.3), (-0.6, 1.8)) + curve(V, (-0.2, 1.8), (0.1, 1.4), (0.45, 1.1), (0.8, 0.95))
        poly(c, p)
        c.set_source_rgb(*c3)
        c.fill()
        ink(c, curve(V, (0.55, 0.84), (0.25, 0.95), (-0.25, 1.3), (-0.6, 1.8)), 0.03, c2, start=1, end=1)
        for k in range(3):
            ink(c, curve(V, (0.5 - k * 0.1, 0.92 + k * 0.03), (0.2 - k * 0.1, 1.1), (-0.05 - k * 0.1, 1.4), (-0.3 - k * 0.05, 1.8)), 0.01,
                a=0.5)
        ink(c, curve(V, (-0.15, 0.72), (-0.08, 0.86), (0.08, 0.86), (0.15, 0.72)), 0.02, c2, start=1, end=1)
    elif out == "kurta":
        ink(c, [V.p(0.0, 0.78), V.p(0.0, 1.8)], 0.012)
        for k in range(3):
            c.set_source_rgb(*c2)
            c.arc(*V.p(0.0, 0.9 + k * 0.13), 0.018, 0, TAU)
            c.fill()
        p = curve(V, (0.2, 0.78), (0.45, 0.9), (0.5, 1.2), (0.35, 1.8)) + [V.p(0.15, 1.8), V.p(0.1, 0.82)]
        poly(c, p)
        c.set_source_rgb(*c2)
        c.fill()
        ink(c, p + [p[0]], 0.01, start=1, end=1)
    elif out == "jacket":
        for sd in (-1, 1):
            p = [V.p(sd * 0.15, 0.72), V.p(sd * 0.25, 1.0), V.p(sd * 0.2, 1.8), V.p(sd * 0.55, 1.8), V.p(sd * 0.42, 0.85)]
            poly(c, p)
            c.set_source_rgb(*mix(c1, (0, 0, 0), 0.25))
            c.fill()
            ink(c, p[:4], 0.014, start=1, end=1)
        poly(c, [V.p(-0.15, 0.72), V.p(0.15, 0.72), V.p(0.2, 1.8), V.p(-0.2, 1.8)])
        c.set_source_rgb(*c3)
        c.fill()
    c.restore()
    ink(c, sh, 0.022, start=0.5, end=0.5)


# ====================================================================== hairstyles
def _cap(c, V, col, top=-0.78, line=-0.42):
    poly(c, curve(V, (-0.47, 0.0), (-0.55, -0.55), (-0.3, top), (0.0, top)) + curve(V, (0.0, top), (0.3, top), (0.55, -0.55), (0.47, 0.0)) +
         curve(V, (0.4, -0.05), (0.38, -0.35), (0.2, line), (0.0, line)) + curve(V, (0.0, line), (-0.2, line), (-0.38, -0.35), (-0.4, -0.05)))
    c.set_source_rgb(*col)
    c.fill()


def _shounen_back(c, V, hair, hs, hi, tip):
    for k in range(9):
        ang = math.pi + k / 8 * math.pi
        spike(c, V, (math.cos(ang) * 0.2, -0.35 + math.sin(ang) * 0.2), (math.cos(ang) * 0.68, -0.32 + math.sin(ang) * 0.62),
              0.13, 0.05 * (1 if k % 2 else -1), hair, hs)
    for sd in (-1, 1):
        spike(c, V, (sd * 0.36, -0.2), (sd * 0.56, 0.25), 0.1, sd * 0.04, hair, hs)


def _shounen_front(c, V, hair, hs, hi, tip):
    _cap(c, V, hair, -0.74, -0.42)
    fr = [(-0.38, -0.45, -0.44, -0.02, 0.07), (-0.24, -0.52, -0.25, -0.12, 0.08), (-0.1, -0.56, -0.08, -0.08, 0.08),
          (0.04, -0.56, 0.08, -0.14, 0.08), (0.18, -0.54, 0.22, -0.08, 0.08), (0.32, -0.48, 0.42, -0.05, 0.07)]
    for k, (rx, ry, tx, ty, w) in enumerate(fr):
        spike(c, V, (rx, ry), (tx, ty), w, 0.03 * (1 if k % 2 else -1), hair, hs, hi=hi)
    for k in range(5):
        ang = math.pi * (1.15 + k * 0.17)
        spike(c, V, (math.cos(ang) * 0.15, -0.5 + math.sin(ang) * 0.1), (math.cos(ang) * 0.55, -0.45 + math.sin(ang) * 0.45),
              0.1, 0.05, hair, hs, hi=hi)


def _shounen_shadow(c, V, shade):
    pts = [V.p(-0.5, -0.7)]
    for k, (x, y) in enumerate(((-0.42, -0.02), (-0.33, -0.3), (-0.25, -0.06), (-0.17, -0.3), (-0.08, -0.02), (0.0, -0.3), (0.08, -0.08),
                                (0.15, -0.3), (0.22, -0.02), (0.32, -0.28), (0.42, 0.0))):
        pts.append(V.p(x, y + 0.05))
    pts.append(V.p(0.5, -0.7))
    poly(c, pts)
    c.set_source_rgb(*shade)
    c.fill()


def _flame_back(c, V, hair, hs, hi, tip):
    for k in range(7):
        ang = math.pi * (1.05 + k * 0.15)
        spike(c, V, (math.cos(ang) * 0.2, -0.4 + math.sin(ang) * 0.15), (math.cos(ang) * 0.6, -0.5 + math.sin(ang) * 0.8),
              0.14, 0.08, hair, hs, tip_col=tip)


def _flame_front(c, V, hair, hs, hi, tip):
    _cap(c, V, hair, -0.72, -0.42)
    for k in range(6):
        ang = math.pi * (1.2 + k * 0.12)
        spike(c, V, (math.cos(ang) * 0.12, -0.5 + math.sin(ang) * 0.08), (math.cos(ang) * 0.45 + 0.05, -0.55 + math.sin(ang) * 0.6),
              0.11, 0.07, hair, hs, tip_col=tip, hi=hi)
    for k, (rx, ry, tx, ty) in enumerate(((-0.3, -0.5, -0.42, -0.08), (-0.12, -0.55, -0.2, -0.15), (0.08, -0.55, 0.15, -0.18),
                                          (0.28, -0.5, 0.42, -0.06))):
        spike(c, V, (rx, ry), (tx, ty), 0.08, 0.03, hair, hs, hi=hi)


def _flame_shadow(c, V, shade):
    pts = [V.p(-0.5, -0.7)] + [V.p(x, y + 0.05) for x, y in ((-0.42, -0.06), (-0.3, -0.3), (-0.2, -0.13), (-0.05, -0.32),
                                                               (0.15, -0.16), (0.25, -0.32), (0.42, -0.04))] + [V.p(0.5, -0.7)]
    poly(c, pts)
    c.set_source_rgb(*shade)
    c.fill()


def _villain_back(c, V, hair, hs, hi, tip):
    p = curve(V, (-0.45, -0.45), (-0.7, -0.1), (-0.72, 0.6), (-0.75, 1.15)) + [V.p(-0.55, 1.0), V.p(-0.45, 1.2), V.p(-0.2, 1.0),
                                                                              V.p(0.2, 1.0), V.p(0.45, 1.2), V.p(0.55, 1.0)] + \
        curve(V, (0.75, 1.15), (0.72, 0.6), (0.7, -0.1), (0.45, -0.45))
    poly(c, p)
    c.set_source_rgb(*hs)
    c.fill()
    ink(c, p, 0.014, start=0.3, end=0.3)
    for sd in (-1, 1):
        for k in range(3):
            spike(c, V, (sd * (0.4 + k * 0.05), -0.1), (sd * (0.55 + k * 0.08), 1.0 + 0.1 * k), 0.08, sd * 0.05, hair, hs)


def _villain_front(c, V, hair, hs, hi, tip):
    _cap(c, V, hair, -0.8, -0.48)
    for k in range(8):                                                    # swept-back spikes along the skull
        f = k / 7
        x0 = -0.4 + f * 0.8
        sgn = 1 if x0 >= 0 else -1
        spike(c, V, (x0 * 0.5, -0.5), (sgn * (0.48 + 0.02 * k % 3), -0.15 - 0.3 * (1 - abs(x0) / 0.4)), 0.07, -sgn * 0.08, hair, hs, hi=hi)
    spike(c, V, (0.05, -0.55), (-0.12, -0.08), 0.03, 0.06, hair, hs, 0.009)            # two strands on the forehead
    spike(c, V, (0.12, -0.55), (0.06, -0.12), 0.025, -0.03, hair, hs, 0.008)


def _villain_shadow(c, V, shade):
    pts = [V.p(-0.5, -0.7), V.p(-0.42, -0.35), V.p(-0.15, -0.44), V.p(-0.12, -0.05), V.p(-0.05, -0.42), V.p(0.06, -0.1),
           V.p(0.1, -0.44), V.p(0.42, -0.32), V.p(0.5, -0.7)]
    poly(c, pts)
    c.set_source_rgb(*shade)
    c.fill()


def _queen_back(c, V, hair, hs, hi, tip):
    p = curve(V, (-0.45, -0.45), (-0.75, -0.1), (-0.78, 0.7), (-0.82, 1.5)) + [V.p(0.82, 1.5)] + \
        curve(V, (0.82, 1.5), (0.78, 0.7), (0.75, -0.1), (0.45, -0.45))
    poly(c, p)
    c.set_source_rgb(*hs)
    c.fill()
    ink(c, p[:21], 0.014, start=0.3, end=0.1)
    ink(c, p[-21:], 0.014, start=0.1, end=0.3)


def _queen_front(c, V, hair, hs, hi, tip):
    _cap(c, V, hair, -0.8, -0.46)
    for sd in (-1, 1):                                                    # curtain bangs from the centre part
        for k in range(3):
            spike(c, V, (sd * (0.04 + k * 0.1), -0.66 + k * 0.03), (sd * (0.44 + k * 0.03), 0.12 + k * 0.1), 0.055, sd * 0.16, hair, hs,
                  hi=hi if k == 0 else None)
        for k in range(3):                                                # long locks falling over the shoulders
            spike(c, V, (sd * 0.4, -0.2), (sd * (0.48 + k * 0.06), 1.25 + k * 0.06), 0.06, sd * 0.05, hair, hs)
    ink(c, [V.p(0.0, -0.8), V.p(0.0, -0.6)], 0.008, mix(hair, (1, 1, 1), 0.2), start=0.2, end=0.8)


def _queen_shadow(c, V, shade):
    poly(c, curve(V, (-0.5, -0.7), (-0.5, -0.3), (-0.3, -0.4), (0.0, -0.46)) + curve(V, (0.0, -0.46), (0.3, -0.4), (0.5, -0.3), (0.5, -0.7)))
    c.set_source_rgb(*shade)
    c.fill()
    for sd in (-1, 1):
        poly(c, curve(V, (sd * 0.0, -0.5), (sd * 0.34, -0.45), (sd * 0.4, -0.2), (sd * 0.4, 0.18)) + [V.p(sd * 0.6, 0.2), V.p(sd * 0.6, -0.6)])
        c.fill()


HAIR = {
    "shounen": dict(back=_shounen_back, front=_shounen_front, shadow=_shounen_shadow),
    "flame": dict(back=_flame_back, front=_flame_front, shadow=_flame_shadow),
    "villain_long": dict(back=_villain_back, front=_villain_front, shadow=_villain_shadow),
    "queen_long": dict(back=_queen_back, front=_queen_front, shadow=_queen_shadow),
}


# ====================================================================== manga effects
def focus_lines(ctx, cx, cy, W, H, n=120, inner=380, seed=1, col=(0.05, 0.03, 0.06), a=0.85):
    r = random.Random(seed)
    for _ in range(n):
        ang = r.uniform(0, TAU)
        r0 = inner * r.uniform(0.85, 1.3)
        r1 = max(W, H) * 1.2
        w = r.uniform(4, 16)
        ox, oy = math.cos(ang), math.sin(ang)
        nx, ny = -oy, ox
        ctx.move_to(cx + ox * r0, cy + oy * r0)
        ctx.line_to(cx + ox * r1 + nx * w, cy + oy * r1 + ny * w)
        ctx.line_to(cx + ox * r1 - nx * w, cy + oy * r1 - ny * w)
        ctx.close_path()
        ctx.set_source_rgba(*col, a)
        ctx.fill()


def sparkle(ctx, x, y, r, col=(1, 1, 1), a=1.0):
    ctx.move_to(x, y - r)
    for k in range(1, 9):
        ang = -math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        ctx.line_to(x + math.cos(ang) * rr, y + math.sin(ang) * rr)
    ctx.close_path()
    ctx.set_source_rgba(*col, a)
    ctx.fill()
