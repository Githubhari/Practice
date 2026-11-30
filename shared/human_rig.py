"""HUMAN RIG v3 - semi-realistic painted portraits for both series (The Hidden Prince + Guardians).

What makes it 'human' compared to the flat rigs:
  * soft, blurred light/shadow masks on the skin (eye sockets, cheekbones, nose, jaw, lips) - painted, not flat
  * hair built from tapered LOCKS, each filled with a gradient and dozens of individual strands
  * real eye anatomy: lid crease, lash line, iris gradient + limbal ring + catch-lights, lower lid
  * shaped lips (cupid's bow, fuller lower lip, highlight), nostrils, ears, neck and shoulders
  * an expression system (smile, fear, sad + tears, angry, cold, smirk, laugh) and gaze

portrait(ctx, x, y, s, who, expr="neutral", u=0.45, mode="human", gaze=(0, 0))
    x, y = centre of the face (eye line);  s = pixels per head-unit (face ~1.15 units tall)
    u = head turn (0 front ... 0.6 strong three-quarter)
"""
import math
import random

import cairo
import numpy as np
from scipy import ndimage

TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


# ====================================================================== cast (both series)
CAST = {
    # ---------------- THE HIDDEN PRINCE
    "raktaasur": dict(name="RAKTAASUR", series="THE HIDDEN PRINCE", role="The Demon King", side="DARK",
                      skin="#e2ad8a", hair="#0b0910", hair_hi="#3c3f66", iris="#c9921a", fem=False, jaw=1.05,
                      hair_style="swept_long", outfit="armor", c1="#121016", c2="#c9a227", c3="#6a0a18",
                      crown=True, stubble=0.25, brow_w=1.1),
    "nila": dict(name="QUEEN NILA", series="THE HIDDEN PRINCE", role="The Queen", side="LIGHT",
                 skin="#e8b591", hair="#100a0e", hair_hi="#4a3a5e", iris="#4a2c1c", fem=True, jaw=0.85,
                 hair_style="royal_long", outfit="royal", c1="#24206a", c2="#e2b85a", c3="#a8182a",
                 tikka=True, nath=True, earring="jhumka", bindi=True, lips="#b8505a"),
    "arjun": dict(name="ARJUN", series="THE HIDDEN PRINCE", role="The Hidden Prince", side="LIGHT (dark blood)",
                  skin="#dfa47e", hair="#1a1210", hair_hi="#5a3e30", iris="#5a3218", fem=False, jaw=0.95,
                  hair_style="messy", outfit="kurta", c1="#8e2a22", c2="#d9a441", c3="#c0102a", thread=True),
    # ---------------- GUARDIANS OF THE LAST LIGHT
    "agni": dict(name="AGNI", series="GUARDIANS OF THE LAST LIGHT", role="Lord of Fire", side="GUARDIAN",
                 skin="#d99a72", hair="#1c100c", hair_hi="#ff7a1a", iris="#8a3a10", fem=False, jaw=0.95,
                 hair_style="spiky", outfit="jacket", c1="#c2410c", c2="#ffd23f", c3="#3a1408", fire=True),
    "varuna": dict(name="VARUNA", series="GUARDIANS OF THE LAST LIGHT", role="Master of Storms", side="GUARDIAN",
                   skin="#e3ac88", hair="#16100e", hair_hi="#2ee6c8", iris="#1f5a5a", fem=True, jaw=0.86,
                   hair_style="wavy_side", outfit="wrap", c1="#0f5f63", c2="#bafff2", c3="#06302f",
                   earring="stud", lips="#b0565a"),
}

EXPR = {
    "neutral": {},
    "smile": dict(smile=0.8, eye_open=0.88, cheek=0.6),
    "laugh": dict(smile=1.0, open=0.55, eye_open=0.55, cheek=1.0, brow_up=0.2),
    "fear": dict(brow_in=1.0, brow_up=0.7, eye_open=1.3, open=0.45, smile=-0.2),
    "sad": dict(brow_in=0.9, eye_open=0.78, smile=-0.55, tears=1.0),
    "angry": dict(brow_in=-1.0, eye_open=0.82, smile=-0.35, open=0.18, teeth=1),
    "cold": dict(brow_in=-0.35, eye_open=0.78, smirk=0.35),
    "smirk": dict(smirk=1.0, eye_open=0.85, brow_in=-0.2),
}


# ====================================================================== geometry helpers
class View:
    """Front-space -> turned-head space. Positive u turns the face toward screen-right (far side = +x)."""

    def __init__(self, u):
        self.u = u

    def x(self, x):
        u = self.u
        x2 = x + u * 0.12 * math.cos(max(-1.0, min(1.0, x / 0.5)) * math.pi / 2)
        if x2 > 0:
            x2 *= 1 - 0.16 * u
        return x2

    def p(self, x, y):
        return (self.x(x), y)


def cubic(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def poly(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def segs(c, V, ss, close=True):
    """ss: [('M',x,y), ('L',x,y), ('C',x1,y1,x2,y2,x3,y3)] in front space; mapped through V."""
    for s in ss:
        if s[0] == "M":
            c.move_to(*V.p(*s[1:3]))
        elif s[0] == "L":
            c.line_to(*V.p(*s[1:3]))
        else:
            a, b, d = V.p(*s[1:3]), V.p(*s[3:5]), V.p(*s[5:7])
            c.curve_to(*a, *b, *d)
    if close:
        c.close_path()


def ell(c, x, y, rx, ry, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(max(rx, 1e-4), max(ry, 1e-4))
    c.arc(0, 0, 1, 0, TAU)
    c.restore()


def soft(ctx, build, rgba, sigma):
    """Fill the path made by build(c) as a soft, gaussian-blurred mask (sigma in user units)."""
    m = ctx.get_matrix()
    sig = max(0.6, sigma * math.hypot(m.xx, m.yx))
    build(ctx)
    x0, y0, x1, y1 = ctx.fill_extents()
    ctx.new_path()
    if x1 <= x0 or y1 <= y0:
        return
    pts = [ctx.user_to_device(px, py) for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    pad = 3 * sig + 2
    bx0, by0 = int(min(p[0] for p in pts) - pad), int(min(p[1] for p in pts) - pad)
    bx1, by1 = int(max(p[0] for p in pts) + pad), int(max(p[1] for p in pts) + pad)
    w, h = bx1 - bx0, by1 - by0
    if w <= 0 or h <= 0 or w * h > 9e6:
        return
    surf = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(surf)
    c.translate(-bx0, -by0)
    c.transform(m)
    build(c)
    c.set_source_rgba(0, 0, 0, 1)
    c.fill()
    surf.flush()
    a = np.ndarray((h, surf.get_stride()), np.uint8, surf.get_data())
    a[:, :w] = np.clip(ndimage.gaussian_filter(a[:, :w].astype(np.float32), sig), 0, 255).astype(np.uint8)
    surf.mark_dirty()
    ctx.save()
    ctx.identity_matrix()
    ctx.set_source_rgba(*rgba)
    ctx.mask_surface(surf, bx0, by0)
    ctx.restore()


def lock(c, V, spine, w0, col_a, col_b, strand_dark, strand_light, seed, n_strands=9, taper=1.0, width_px=0.004,
         alpha=1.0):
    """One tapered lock of hair along a cubic spine (front space), filled + strand lines."""
    pts = cubic(*spine, n=30)
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        j0, j1 = max(0, i - 1), min(len(pts) - 1, i + 1)
        dx, dy = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        n = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / n, dx / n
        t = i / (len(pts) - 1)
        w = w0 * (1 - t) ** taper * (0.75 + 0.25 * math.sin(math.pi * min(1, t * 1.6)))
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    outline = [V.p(*p) for p in L + R[::-1]]
    (ax, ay), (bx, by) = V.p(*pts[0]), V.p(*pts[-1])
    g = cairo.LinearGradient(ax, ay, bx, by)
    g.add_color_stop_rgba(0, *col_a, alpha)
    g.add_color_stop_rgba(1, *col_b, alpha)
    poly(c, outline)
    c.set_source(g)
    c.fill()
    r = random.Random(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n_strands):
        f = (k + 0.5) / n_strands * 2 - 1 + r.uniform(-0.08, 0.08)
        end = r.uniform(0.75, 1.0)
        line = []
        for i, (x, y) in enumerate(pts):
            t = i / (len(pts) - 1)
            if t > end:
                break
            lx, ly = L[i]
            rx_, ry_ = R[i]
            kk = (f + 1) / 2
            line.append(V.p(lx + (rx_ - lx) * kk, ly + (ry_ - ly) * kk))
        if len(line) < 2:
            continue
        col = strand_light if r.random() < 0.35 else strand_dark
        poly(c, line, close=False)
        c.set_source_rgba(*col, r.uniform(0.25, 0.6) * alpha)
        c.set_line_width(width_px * r.uniform(0.6, 1.4))
        c.stroke()


# ====================================================================== the portrait
def face_shape(cs):
    j = cs["jaw"]
    if cs["fem"]:
        pts = [(-0.38, -0.42), (-0.405, -0.15), (-0.395, 0.06), (-0.35, 0.27), (-0.25 * j / 0.85, 0.43),
               (-0.1, 0.535), (0.0, 0.555), (0.1, 0.535), (0.25 * j / 0.85, 0.43), (0.35, 0.27), (0.395, 0.06),
               (0.405, -0.15), (0.38, -0.42), (0.2, -0.56), (0.0, -0.59), (-0.2, -0.56)]
    else:
        pts = [(-0.4, -0.42), (-0.42, -0.15), (-0.415, 0.06), (-0.385, 0.28), (-0.31 * j, 0.44), (-0.13, 0.56),
               (0.0, 0.58), (0.13, 0.56), (0.31 * j, 0.44), (0.385, 0.28), (0.415, 0.06), (0.42, -0.15),
               (0.4, -0.42), (0.21, -0.57), (0.0, -0.6), (-0.21, -0.57)]
    return pts


def smooth(c, pts):
    n = len(pts)
    c.move_to((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
    for i in range(1, n + 1):
        p0, p1 = pts[i % n], pts[(i + 1) % n]
        c.curve_to(p0[0], p0[1], p0[0], p0[1], (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    c.close_path()


def portrait(ctx, x, y, s, who, expr="neutral", u=0.45, mode="human", gaze=(0.0, 0.0), body=True):
    cs = CAST[who]
    e = dict(EXPR.get(expr, {})) if isinstance(expr, str) else dict(expr)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    V = View(u)
    demon = mode == "demon"
    skin = hexc(cs["skin"])
    if demon:
        skin = mix(skin, (0.8, 0.76, 0.8), 0.45)
    shade = mix(skin, (0.42, 0.18, 0.2), 0.42)
    deep = mix(skin, (0.18, 0.05, 0.06), 0.72)
    light = mix(skin, (1.0, 0.95, 0.88), 0.45)
    warm = mix(skin, (0.95, 0.35, 0.35), 0.5)
    hair, hair_hi = hexc(cs["hair"]), hexc(cs["hair_hi"])
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    fem = cs["fem"]
    seed = sum(map(ord, who))

    _back_hair(ctx, V, cs, hair, hair_hi, seed)
    if body:
        _body(ctx, V, cs, skin, shade, deep, c1, c2, c3, u)
    _neck(ctx, V, cs, skin, shade, deep)
    _ears(ctx, V, cs, skin, shade, deep, u)

    fpts = [V.p(*p) for p in face_shape(cs)]

    def fshape(c):
        smooth(c, fpts)

    g = cairo.RadialGradient(*V.p(-0.12, -0.12), 0.05, *V.p(0.0, 0.0), 0.75)
    g.add_color_stop_rgb(0, *mix(skin, light, 0.35))
    g.add_color_stop_rgb(0.6, *skin)
    g.add_color_stop_rgb(1, *mix(skin, shade, 0.5))
    fshape(ctx)
    ctx.set_source(g)
    ctx.fill()

    # ---------------- painted light & shadow (clipped to the face)
    ctx.save()
    fshape(ctx)
    ctx.clip()
    far = 0.35 + 0.65 * min(1, u / 0.5)
    soft(ctx, lambda c: segs(c, V, [("M", 0.22, -0.7), ("C", 0.32, -0.3, 0.36, 0.1, 0.24, 0.42), ("L", 0.1, 0.7),
                                    ("L", 0.8, 0.7), ("L", 0.8, -0.7)]), (*shade, 0.7 * far), 0.06)
    soft(ctx, lambda c: segs(c, V, [("M", -0.55, -0.6), ("L", -0.37, -0.6), ("C", -0.42, -0.1, -0.38, 0.3, -0.2, 0.62),
                                    ("L", -0.55, 0.62)]), (*shade, 0.4), 0.05)
    for ex in (-0.165, 0.165):                                       # eye sockets
        soft(ctx, lambda c, ex=ex: ell(c, *V.p(ex, -0.02), 0.11, 0.065), (*shade, 0.48), 0.035)
    soft(ctx, lambda c: ell(c, *V.p(0.0, -0.06), 0.05, 0.04), (*shade, 0.2), 0.03)        # brow-bridge dip
    soft(ctx, lambda c: segs(c, V, [("M", 0.035, -0.02), ("C", 0.07, 0.07, 0.08, 0.15, 0.06, 0.22),
                                    ("L", 0.03, 0.22), ("C", 0.04, 0.12, 0.03, 0.05, 0.015, -0.02)]),
         (*shade, 0.55), 0.012)                                      # far side of the nose
    soft(ctx, lambda c: ell(c, *V.p(0.01, 0.245), 0.07, 0.022), (*deep, 0.35), 0.015)   # under-nose shadow
    soft(ctx, lambda c: segs(c, V, [("M", -0.012, -0.08), ("C", -0.02, 0.0, -0.015, 0.1, -0.01, 0.19),
                                    ("L", 0.012, 0.19), ("C", 0.008, 0.1, 0.008, 0.0, 0.01, -0.08)]),
         (*light, 0.6), 0.01)                                        # nose bridge highlight
    soft(ctx, lambda c: ell(c, *V.p(0.01, 0.2), 0.022, 0.016), (*light, 0.7), 0.008)  # tip highlight
    for sd in (-1, 1):                                               # cheekbone light + blush
        soft(ctx, lambda c, sd=sd: ell(c, *V.p(sd * 0.22, 0.1), 0.08, 0.05, -0.3 * sd), (*light, 0.35 if sd < 0 else 0.15),
             0.04)
        soft(ctx, lambda c, sd=sd: ell(c, *V.p(sd * 0.23, 0.17 - 0.02 * e.get("cheek", 0)), 0.085, 0.05),
             (*warm, (0.26 if fem else 0.14) + 0.12 * e.get("cheek", 0)), 0.045)
        soft(ctx, lambda c, sd=sd: segs(c, V, [("M", sd * 0.36, 0.05), ("C", sd * 0.3, 0.2, sd * 0.26, 0.3, sd * 0.16, 0.42),
                                               ("L", sd * 0.5, 0.42), ("L", sd * 0.5, 0.05)]),
             (*shade, 0.3), 0.04)                                    # under-cheekbone hollow
    soft(ctx, lambda c: ell(c, *V.p(0.0, 0.43), 0.07, 0.025), (*shade, 0.35), 0.018)     # under lower lip
    soft(ctx, lambda c: ell(c, *V.p(-0.02, 0.5), 0.07, 0.035), (*light, 0.3), 0.025)     # chin light
    soft(ctx, lambda c: ell(c, *V.p(-0.08, -0.33), 0.16, 0.08), (*light, 0.35), 0.05)    # forehead light
    soft(ctx, lambda c: segs(c, V, [("M", -0.6, -0.4), ("C", -0.2, -0.3, 0.2, -0.3, 0.6, -0.4), ("L", 0.6, -0.8),
                                    ("L", -0.6, -0.8)]), (*deep, 0.35), 0.03)            # hairline shadow
    if cs.get("stubble"):
        soft(ctx, lambda c: segs(c, V, [("M", -0.4, 0.14), ("C", -0.3, 0.34, -0.15, 0.3, 0.0, 0.31),
                                        ("C", 0.15, 0.3, 0.3, 0.34, 0.4, 0.14), ("L", 0.4, 0.7), ("L", -0.4, 0.7)]),
             (*hair, cs["stubble"] * 0.45), 0.035)
    if demon:
        ctx.set_source_rgba(0.4, 0.02, 0.16, 0.8)
        ctx.set_line_width(0.006)
        for q in (((-0.36, 0.4), (-0.31, 0.26), (-0.35, 0.12), (-0.3, 0.0)), ((0.33, 0.32), (0.28, 0.2), (0.31, 0.08)),
                  ((-0.25, -0.3), (-0.2, -0.38), (-0.24, -0.46))):
            poly(ctx, [V.p(*p) for p in q], close=False)
            ctx.stroke()
    if e.get("tears"):
        for sd in (-1, 1):
            tx = sd * 0.15 + 0.03 * sd
            ctx.set_source_rgba(0.85, 0.92, 1.0, 0.55 * e["tears"])
            ctx.set_line_width(0.012)
            segs(ctx, V, [("M", tx, 0.04), ("C", tx + 0.01, 0.12, tx - 0.01, 0.2, tx + 0.005, 0.3)], close=False)
            ctx.stroke()
            ctx.set_source_rgba(1, 1, 1, 0.8 * e["tears"])
            ctx.arc(*V.p(tx + 0.005, 0.3), 0.009, 0, TAU)
            ctx.fill()
    ctx.restore()

    _nose(ctx, V, cs, skin, shade, deep, u)
    _mouth(ctx, V, cs, e, skin, shade, deep, light)
    for ex in (-0.165, 0.165):
        _eye(ctx, V, cs, e, ex, u, skin, shade, deep, demon, gaze)
    for ex in (-0.165, 0.165):
        _brow(ctx, V, cs, e, ex, u, hair, skin, seed, demon)
    _marks(ctx, V, cs, skin)
    _front_hair(ctx, V, cs, hair, hair_hi, seed)
    _accessories(ctx, V, cs, c1, c2, c3, demon, u)
    ctx.restore()


# ---------------------------------------------------------------------- parts
def _hair_cols(hair, hair_hi):
    return hair, mix(hair, hair_hi, 0.35), mix(hair, (0, 0, 0), 0.5), mix(hair, hair_hi, 0.8)


def _back_hair(c, V, cs, hair, hair_hi, seed):
    st = cs["hair_style"]
    base, mid, dark, hl = _hair_cols(hair, hair_hi)
    if st in ("royal_long", "wavy_side"):
        segs(c, V, [("M", -0.45, -0.45), ("C", -0.75, -0.1, -0.78, 0.6, -0.85, 1.45), ("L", 0.85, 1.45),
                    ("C", 0.78, 0.6, 0.75, -0.1, 0.45, -0.45)])
        c.set_source_rgb(*dark)
        c.fill()
        r = random.Random(seed)
        for k in range(14):
            x0 = -0.5 + k * 0.075
            wav = 0.06 if st == "wavy_side" else 0.02
            lock(c, V, [(x0 * 0.9, -0.3), (x0 * 1.5 - wav, 0.3), (x0 * 1.6 + wav, 0.9), (x0 * 1.7 + r.uniform(-0.05, 0.05), 1.45)],
                 0.07, base, dark, dark, mid, seed + k, 8, 0.4, 0.004)
    elif st == "swept_long":
        segs(c, V, [("M", -0.46, -0.4), ("C", -0.7, -0.05, -0.68, 0.5, -0.66, 1.05), ("L", 0.66, 1.05),
                    ("C", 0.68, 0.5, 0.7, -0.05, 0.46, -0.4)])
        c.set_source_rgb(*dark)
        c.fill()
        for k in range(12):
            x0 = -0.5 + k * 0.09
            lock(c, V, [(x0 * 0.9, -0.35), (x0 * 1.35, 0.2), (x0 * 1.4, 0.7), (x0 * 1.35, 1.05)], 0.075, base, dark,
                 dark, mid, seed + k, 8, 0.5, 0.004)


def _body(c, V, cs, skin, shade, deep, c1, c2, c3, u):
    out = cs["outfit"]
    sw = 0.95 if cs["fem"] else 1.12
    c.save()
    c.translate(0, -0.09)
    if out == "armor":                                               # cape behind
        segs(c, V, [("M", -1.25, 1.75), ("C", -1.2, 1.2, -1.05, 0.95, -0.7, 0.88), ("L", 0.7, 0.88),
                    ("C", 1.05, 0.95, 1.2, 1.2, 1.25, 1.75)])
        c.set_source_rgb(*mix(c3, (0, 0, 0), 0.45))
        c.fill()
    shoulders = [("M", -sw, 1.85), ("C", -sw, 1.3, -sw * 0.95, 1.04, -0.62, 0.95), ("C", -0.38, 0.89, -0.24, 0.84, -0.17, 0.8),
                 ("L", 0.17, 0.8), ("C", 0.24, 0.84, 0.38, 0.89, 0.62, 0.95), ("C", sw * 0.95, 1.04, sw, 1.3, sw, 1.85)]
    g = cairo.LinearGradient(*V.p(-sw, 1.0), *V.p(sw, 1.4))
    g.add_color_stop_rgb(0, *mix(c1, (1, 1, 1), 0.08))
    g.add_color_stop_rgb(1, *mix(c1, (0, 0, 0), 0.45))
    segs(c, V, shoulders)
    c.set_source(g)
    c.fill()
    c.save()
    segs(c, V, shoulders)
    c.clip()
    if out == "armor":
        for sd in (-1, 1):                                           # pauldrons
            segs(c, V, [("M", sd * 0.45, 0.9), ("C", sd * 0.8, 0.82, sd * 1.15, 0.95, sd * 1.2, 1.25),
                        ("L", sd * 0.62, 1.2), ("C", sd * 0.6, 1.05, sd * 0.52, 0.97, sd * 0.45, 0.9)])
            g2 = cairo.LinearGradient(*V.p(sd * 0.5, 0.85), *V.p(sd * 1.1, 1.25))
            g2.add_color_stop_rgb(0, 0.22, 0.2, 0.26)
            g2.add_color_stop_rgb(1, 0.05, 0.04, 0.06)
            c.set_source(g2)
            c.fill_preserve()
            c.set_source_rgb(*c2)
            c.set_line_width(0.018)
            c.stroke()
        segs(c, V, [("M", -0.3, 0.86), ("L", 0.0, 1.25), ("L", 0.3, 0.86)], close=False)
        c.set_source_rgb(*c2)
        c.set_line_width(0.025)
        c.stroke()
        c.set_source_rgb(*c3)
        segs(c, V, [("M", 0.0, 1.12), ("L", 0.05, 1.2), ("L", 0.0, 1.3), ("L", -0.05, 1.2)])
        c.fill()
        for sd in (-1, 1):                                           # high collar
            segs(c, V, [("M", sd * 0.17, 0.82), ("C", sd * 0.22, 0.7, sd * 0.3, 0.6, sd * 0.33, 0.55),
                        ("L", sd * 0.36, 0.9), ("L", sd * 0.2, 0.92)])
            c.set_source_rgb(0.1, 0.08, 0.12)
            c.fill_preserve()
            c.set_source_rgb(*c2)
            c.set_line_width(0.012)
            c.stroke()
    elif out == "royal":
        soft(c, lambda q: segs(q, V, [("M", -0.6, 0.95), ("C", -0.3, 1.05, 0.3, 1.05, 0.6, 0.95), ("L", 0.6, 1.8),
                                      ("L", -0.6, 1.8)]), (0, 0, 0, 0.25), 0.05)
        pallu = [("M", 0.55, 0.9), ("C", 0.25, 1.0, -0.25, 1.35, -0.6, 1.8), ("L", -0.15, 1.8),
                 ("C", 0.1, 1.45, 0.45, 1.15, 0.8, 1.0)]
        g3 = cairo.LinearGradient(*V.p(0.6, 0.9), *V.p(-0.4, 1.8))
        g3.add_color_stop_rgb(0, *mix(c3, (1, 0.8, 0.7), 0.15))
        g3.add_color_stop_rgb(1, *mix(c3, (0, 0, 0), 0.35))
        segs(c, V, pallu)
        c.set_source(g3)
        c.fill()
        for k in range(4):                                           # folds
            f = 0.2 + k * 0.18
            segs(c, V, [("M", 0.6 - f * 0.2, 0.95 + f * 0.05), ("C", 0.3 - f * 0.3, 1.1 + f * 0.1, 0.0 - f * 0.2, 1.4,
                                                               -0.4 + f * 0.25, 1.8)], close=False)
            c.set_source_rgba(0, 0, 0, 0.18)
            c.set_line_width(0.01)
            c.stroke()
        for off in (0.0, 0.035):
            segs(c, V, [("M", 0.55 + off * 0.5, 0.9 + off), ("C", 0.25, 1.0 + off, -0.25, 1.35 + off, -0.6 + off, 1.8 + off)],
                 close=False)
            c.set_source_rgb(*c2)
            c.set_line_width(0.016)
            c.stroke()
    elif out == "kurta":
        segs(c, V, [("M", 0.0, 0.85), ("L", 0.0, 1.75)], close=False)
        c.set_source_rgba(*c2, 0.8)
        c.set_line_width(0.02)
        c.stroke()
        for k in range(3):
            c.arc(*V.p(0.0, 0.98 + k * 0.12), 0.015, 0, TAU)
            c.fill()
        segs(c, V, [("M", 0.2, 0.86), ("C", 0.4, 0.95, 0.5, 1.2, 0.3, 1.75), ("L", 0.1, 1.75),
                    ("C", 0.25, 1.3, 0.2, 1.0, 0.1, 0.88)])
        c.set_source_rgba(*c2, 0.9)
        c.fill()
    elif out == "jacket":
        for sd in (-1, 1):                                           # open jacket + collar
            segs(c, V, [("M", sd * 0.17, 0.8), ("C", sd * 0.24, 0.95, sd * 0.26, 1.2, sd * 0.2, 1.75),
                        ("L", sd * 0.55, 1.75), ("C", sd * 0.5, 1.3, sd * 0.4, 1.0, sd * 0.38, 0.9)])
            c.set_source_rgb(*mix(c1, (0, 0, 0), 0.25))
            c.fill()
        segs(c, V, [("M", -0.17, 0.82), ("L", 0.17, 0.82), ("L", 0.2, 1.75), ("L", -0.2, 1.75)])
        c.set_source_rgb(*c3)
        c.fill()
        soft(c, lambda q: ell(q, *V.p(0.0, 1.1), 0.18, 0.12), (*c2, 0.35), 0.05)   # ember glow on the chest
    elif out == "wrap":
        segs(c, V, [("M", -0.55, 0.92), ("C", -0.2, 1.0, 0.2, 1.3, 0.4, 1.75), ("L", 0.9, 1.75),
                    ("C", 0.6, 1.3, 0.2, 1.0, -0.2, 0.9)])
        c.set_source_rgb(*mix(c1, (1, 1, 1), 0.15))
        c.fill()
        for k in range(5):
            y = 1.15 + k * 0.12
            segs(c, V, [("M", -0.9, y), ("C", -0.5, y - 0.05, -0.3, y + 0.05, 0.0, y), ("C", 0.3, y - 0.05, 0.5, y + 0.05, 0.9, y)],
                 close=False)
            c.set_source_rgba(*c2, 0.18)
            c.set_line_width(0.008)
            c.stroke()
    soft(c, lambda q: segs(q, V, [("M", -1.3, 0.8), ("L", -0.4, 0.8), ("C", -0.6, 1.1, -0.8, 1.4, -0.9, 1.8),
                                  ("L", -1.3, 1.8)]), (1, 1, 1, 0.06), 0.06)
    c.restore()
    c.restore()


def _neck(c, V, cs, skin, shade, deep):
    nw = 0.15 if cs["fem"] else 0.19
    pts = [("M", -nw, 0.3), ("C", -nw, 0.5, -nw * 1.05, 0.62, -nw * 1.3, 0.76), ("C", -0.08, 0.82, 0.08, 0.82, nw * 1.3, 0.76),
           ("C", nw * 1.05, 0.62, nw, 0.5, nw, 0.3)]
    g = cairo.LinearGradient(*V.p(-nw, 0.5), *V.p(nw, 0.5))
    g.add_color_stop_rgb(0, *skin)
    g.add_color_stop_rgb(1, *shade)
    segs(c, V, pts)
    c.set_source(g)
    c.fill()
    c.save()
    segs(c, V, pts)
    c.clip()
    soft(c, lambda q: smooth(q, [V.p(x, y + 0.08) for x, y in face_shape(cs)]), (*deep, 0.6), 0.04)   # jaw shadow
    if not cs["fem"]:
        soft(c, lambda q: segs(q, V, [("M", -0.12, 0.45), ("L", -0.02, 0.85), ("L", 0.0, 0.85), ("L", -0.08, 0.45)]),
             (*shade, 0.35), 0.02)
    soft(c, lambda q: ell(q, *V.p(0.0, 0.79), 0.08, 0.03), (*shade, 0.4), 0.02)             # collarbone notch
    c.restore()
    if cs.get("thread"):
        segs(c, V, [("M", -nw, 0.62), ("C", -0.08, 0.78, 0.08, 0.78, nw, 0.62)], close=False)
        c.set_source_rgb(*hexc(cs["c3"]))
        c.set_line_width(0.012)
        c.stroke()
        c.arc(*V.p(0.0, 0.76), 0.018, 0, TAU)
        c.fill()


def _ears(c, V, cs, skin, shade, deep, u):
    for sd in (-1, 1):
        if sd > 0 and u > 0.28:
            continue
        x0 = sd * 0.405
        segs(c, V, [("M", x0, -0.04), ("C", x0 + sd * 0.09, -0.1, x0 + sd * 0.1, 0.05, x0 + sd * 0.06, 0.14),
                    ("C", x0 + sd * 0.04, 0.2, x0 + sd * 0.01, 0.21, x0 - sd * 0.01, 0.18)])
        c.set_source_rgb(*mix(skin, shade, 0.2))
        c.fill()
        segs(c, V, [("M", x0 + sd * 0.02, -0.02), ("C", x0 + sd * 0.07, -0.05, x0 + sd * 0.07, 0.06, x0 + sd * 0.035, 0.11)],
             close=False)
        c.set_source_rgba(*deep, 0.6)
        c.set_line_width(0.01)
        c.stroke()
        if cs.get("earring") == "jhumka":
            ex, ey = V.p(x0 + sd * 0.03, 0.2)
            c.set_source_rgb(*hexc(cs["c2"]))
            c.set_line_width(0.006)
            c.move_to(ex, ey)
            c.line_to(ex, ey + 0.05)
            c.stroke()
            c.arc(ex, ey + 0.09, 0.045, math.pi, 0)
            c.close_path()
            c.fill()
            for k in range(5):
                c.arc(ex - 0.04 + k * 0.02, ey + 0.1, 0.007, 0, TAU)
                c.fill()
            c.set_source_rgb(*hexc(cs["c3"]))
            c.arc(ex, ey + 0.06, 0.012, 0, TAU)
            c.fill()
        elif cs.get("earring") == "stud":
            c.set_source_rgb(*hexc(cs["c2"]))
            c.arc(*V.p(x0 + sd * 0.03, 0.18), 0.014, 0, TAU)
            c.fill()


def _eye(c, V, cs, e, ex, u, skin, shade, deep, demon, gaze):
    sd = 1 if ex > 0 else -1
    far = ex > 0
    fem = cs["fem"]
    op = e.get("eye_open", 1.0)
    h = (0.056 if fem else 0.046) * op
    cx, cy = ex, 0.0
    iw = 0.088
    inner = (cx - sd * iw, cy + 0.008)
    outer = (cx + sd * iw, cy - (0.012 if fem else 0.004))
    up = [("M", *inner), ("C", inner[0] + sd * 0.035, cy - h * 1.25, outer[0] - sd * 0.04, cy - h * 1.15, *outer)]
    low = [("C", outer[0] - sd * 0.03, cy + h * 0.7, inner[0] + sd * 0.04, cy + h * 0.75, *inner)]
    # lid crease
    cr = 0.03 + 0.015 * op
    segs(c, V, [("M", inner[0] + sd * 0.01, inner[1] - 0.03), ("C", inner[0] + sd * 0.04, cy - h - cr - 0.01,
                                                                outer[0] - sd * 0.03, cy - h - cr, outer[0] + sd * 0.008, outer[1] - 0.015)],
         close=False)
    c.set_source_rgba(*deep, 0.45)
    c.set_line_width(0.007)
    c.stroke()
    # white
    c.save()
    segs(c, V, up + low)
    c.set_source_rgb(0.93, 0.9, 0.88)
    c.fill_preserve()
    c.clip()
    iris = hexc("#d81020") if demon else hexc(cs["iris"])
    ir = 0.039
    gx, gy = gaze
    ix, iy = V.p(cx + 0.012 * u + gx * 0.03, cy - 0.004 + gy * 0.02)
    if far:
        ix -= 0.004
    g = cairo.RadialGradient(ix, iy - ir * 0.3, ir * 0.1, ix, iy, ir)
    g.add_color_stop_rgb(0, *mix(iris, (1, 0.95, 0.8), 0.35))
    g.add_color_stop_rgb(0.7, *iris)
    g.add_color_stop_rgb(1, *mix(iris, (0, 0, 0), 0.6))
    c.set_source(g)
    c.arc(ix, iy, ir, 0, TAU)
    c.fill()
    c.set_source_rgba(0, 0, 0, 0.5)                                    # limbal ring
    c.set_line_width(0.005)
    c.arc(ix, iy, ir * 0.97, 0, TAU)
    c.stroke()
    c.set_source_rgb(0.02, 0.01, 0.02)
    if demon:
        ell(c, ix, iy, 0.006, ir * 0.85)
    else:
        c.arc(ix, iy, ir * (0.36 if op < 1.2 else 0.28), 0, TAU)
    c.fill()
    soft(c, lambda q: segs(q, V, [("M", inner[0] - sd * 0.02, cy - h * 1.6), ("L", outer[0] + sd * 0.02, cy - h * 1.6),
                                  ("L", outer[0] + sd * 0.02, cy - h * 0.25), ("L", inner[0] - sd * 0.02, cy - h * 0.25)]),
         (0.1, 0.03, 0.03, 0.45), 0.012)                               # upper lid shadow on the eyeball
    c.set_source_rgba(1, 1, 1, 0.95)
    c.arc(ix + ir * 0.35, iy - ir * 0.38, ir * 0.22, 0, TAU)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.5)
    c.arc(ix - ir * 0.35, iy + ir * 0.35, ir * 0.1, 0, TAU)
    c.fill()
    if demon:
        soft(c, lambda q: q.arc(ix, iy, ir * 1.2, 0, TAU), (1, 0.15, 0.1, 0.4), 0.02)
    c.restore()
    # upper lash line (thick, tapering) + lower lid line
    segs(c, V, up + [("C", outer[0] - sd * 0.04, cy - h * 1.05, inner[0] + sd * 0.035, cy - h * 1.12,
                      inner[0] + sd * 0.005, inner[1] - 0.004)])
    c.set_source_rgb(0.05, 0.03, 0.04)
    c.fill()
    c.set_line_width(0.012 if fem else 0.009)
    segs(c, V, up, close=False)
    c.stroke()
    if fem:                                                            # lashes
        for k in range(4):
            t = 0.55 + k * 0.1
            p = cubic(inner, (inner[0] + sd * 0.035, cy - h * 1.25), (outer[0] - sd * 0.04, cy - h * 1.15), outer, 10)
            px, py = p[int(t * 10)]
            segs(c, V, [("M", px, py), ("C", px + sd * 0.01, py - 0.02, px + sd * 0.02, py - 0.025, px + sd * 0.028, py - 0.028)],
                 close=False)
            c.set_line_width(0.0035)
            c.stroke()
        segs(c, V, [("M", *outer), ("L", outer[0] + sd * 0.025, outer[1] - 0.015)], close=False)
        c.set_line_width(0.009)
        c.stroke()
    segs(c, V, [("M", outer[0] - sd * 0.01, outer[1] + 0.008)] + low, close=False)
    c.set_source_rgba(*deep, 0.55)
    c.set_line_width(0.006)
    c.stroke()
    c.set_source_rgba(0.95, 0.6, 0.6, 0.6)                             # tear duct
    c.arc(*V.p(inner[0] + sd * 0.004, inner[1]), 0.007, 0, TAU)
    c.fill()


def _brow(c, V, cs, e, ex, u, hair, skin, seed, demon):
    sd = 1 if ex > 0 else -1
    bi, bu = e.get("brow_in", 0.0), e.get("brow_up", 0.0)
    if cs["name"] == "RAKTAASUR" and not bi:
        bi = -0.25
    if demon:
        bi -= 0.4
    y0 = -0.105 - 0.03 * bu
    inner = (ex - sd * 0.075, y0 + 0.012 + 0.03 * max(0, -bi) - 0.035 * max(0, bi))
    peak = (ex + sd * 0.035, y0 - 0.025 - 0.006 * max(0, -bi) + 0.004 * max(0, bi))
    outer = (ex + sd * 0.1, y0 + 0.01 + 0.012 * max(0, bi))
    th = (0.026 if not cs["fem"] else 0.016) * cs.get("brow_w", 1.0)
    col = mix(hair, skin, 0.12)
    pts_top = cubic(inner, (inner[0] + sd * 0.03, inner[1] - th * 0.6), (peak[0] - sd * 0.02, peak[1] - th * 0.3), outer, 16)
    pts_bot = cubic(outer, (peak[0], peak[1] + th * 0.9), (inner[0] + sd * 0.04, inner[1] + th * 0.9),
                    (inner[0], inner[1] + th * 0.8), 16)
    poly(c, [V.p(*p) for p in pts_top + pts_bot])
    c.set_source_rgba(*col, 0.82)
    c.fill()
    r = random.Random(seed + int(ex * 100))
    c.set_line_width(0.0035)
    for k in range(26):
        t = k / 25
        px, py = pts_top[int(t * 16)]
        bx, by = pts_bot[16 - int(t * 16)]
        f = r.random()
        x0, y0_ = px + (bx - px) * f, py + (by - py) * f
        ang = (-0.9 if t < 0.3 else -0.25) * sd
        dx, dy = math.cos(ang) * 0.016 * sd, math.sin(ang) * 0.016
        c.move_to(*V.p(x0, y0_))
        c.line_to(*V.p(x0 + dx, y0_ + dy * (1 if t < 0.3 else 0.4) - 0.004))
        c.set_source_rgba(*mix(col, (0, 0, 0), 0.3), 0.3)
        c.stroke()


def _nose(c, V, cs, skin, shade, deep, u):
    tipx = 0.03 * u
    segs(c, V, [("M", 0.03 + tipx * 0.3, -0.04), ("C", 0.05 + tipx * 0.5, 0.06, 0.07 + tipx, 0.15, 0.06 + tipx, 0.215)], close=False)
    c.set_source_rgba(*deep, 0.35)
    c.set_line_width(0.007)
    c.stroke()
    for sd in (-1, 1):                                                 # nostril wings
        segs(c, V, [("M", sd * 0.055 + tipx, 0.18), ("C", sd * 0.075 + tipx, 0.2, sd * 0.07 + tipx, 0.24, sd * 0.04 + tipx, 0.245)],
             close=False)
        c.set_source_rgba(*deep, 0.45 if sd < 0 else 0.3)
        c.set_line_width(0.006)
        c.stroke()
        c.set_source_rgba(*deep, 0.5)
        ell(c, *V.p(sd * 0.025 + tipx, 0.238), 0.011, 0.005, 0.3 * sd)
        c.fill()


def _mouth(c, V, cs, e, skin, shade, deep, light):
    fem = cs["fem"]
    my = 0.335
    sm, op, smirk = e.get("smile", 0.0), e.get("open", 0.0), e.get("smirk", 0.0)
    hw = 0.1 + 0.02 * max(0, sm)
    lc = (-hw, my - 0.025 * sm + 0.005)
    rc = (hw, my - 0.025 * sm - 0.022 * smirk + 0.005)
    lip = hexc(cs["lips"]) if cs.get("lips") else mix(skin, (0.6, 0.25, 0.28), 0.4)
    upper_t = 0.028 if fem else 0.018
    lower_t = (0.042 if fem else 0.032)
    gap = 0.07 * op
    # opening
    if op > 0.02:
        segs(c, V, [("M", *lc), ("C", -0.05, my - 0.012, 0.05, my - 0.012, *rc),
                    ("C", 0.05, my + gap + 0.01, -0.05, my + gap + 0.01, *lc)])
        c.set_source_rgb(0.18, 0.04, 0.06)
        c.fill_preserve()
        c.save()
        c.clip()
        c.set_source_rgb(0.95, 0.93, 0.9)
        c.rectangle(-0.2, my - 0.03, 0.4, 0.028 + 0.01 * e.get("teeth", 0))
        c.fill()
        c.restore()
    # upper lip
    segs(c, V, [("M", *lc), ("C", -0.06, my - upper_t * 0.6, -0.035, my - upper_t * 1.25, -0.012, my - upper_t * 1.1),
                ("L", 0.0, my - upper_t * 0.85), ("L", 0.012, my - upper_t * 1.1),
                ("C", 0.035, my - upper_t * 1.25, 0.06, my - upper_t * 0.6, *rc),
                ("C", 0.05, my - 0.004, -0.05, my - 0.004, *lc)])
    c.set_source_rgb(*mix(lip, (0.2, 0.05, 0.07), 0.25))
    c.fill()
    # lower lip
    ly = my + gap
    segs(c, V, [("M", *lc), ("C", -0.05, ly + 0.004, 0.05, ly + 0.004, *rc),
                ("C", 0.07, ly + lower_t * 1.2, -0.07, ly + lower_t * 1.2, *lc)])
    g = cairo.LinearGradient(*V.p(0, ly), *V.p(0, ly + lower_t))
    g.add_color_stop_rgb(0, *mix(lip, (0.2, 0.05, 0.07), 0.15))
    g.add_color_stop_rgb(1, *lip)
    c.set_source(g)
    c.fill()
    soft(c, lambda q: ell(q, *V.p(-0.01, ly + lower_t * 0.55), 0.035, 0.009), (1, 0.92, 0.88, 0.5 if fem else 0.3), 0.006)
    # mouth line + corners
    segs(c, V, [("M", lc[0] - 0.006, lc[1] - 0.003), ("C", -0.05, my - 0.004, 0.05, my - 0.004, rc[0] + 0.006, rc[1] - 0.003)],
         close=False)
    c.set_source_rgba(*deep, 0.85)
    c.set_line_width(0.008)
    c.stroke()
    if sm > 0.3:                                                       # smile lines
        for sd, cp in ((-1, lc), (1, rc)):
            segs(c, V, [("M", sd * 0.1, 0.2), ("C", sd * 0.15, 0.25, sd * 0.15, 0.31, cp[0] + sd * 0.02, cp[1] + 0.01)], close=False)
            c.set_source_rgba(*shade, 0.6 * sm)
            c.set_line_width(0.008)
            c.stroke()


def _marks(c, V, cs, skin):
    if cs.get("bindi"):
        c.set_source_rgb(*hexc("#b0102a"))
        c.arc(*V.p(0.0, -0.17), 0.018, 0, TAU)
        c.fill()
    if cs.get("nath"):
        c.set_source_rgb(*hexc(cs["c2"]))
        c.set_line_width(0.006)
        c.arc(*V.p(-0.05, 0.235), 0.035, 0.5, TAU - 1.3)
        c.stroke()


def cap(c, V, col, top, line):
    """Skull volume of hair above the face: top = crown height, line = hairline height at the centre."""
    segs(c, V, [("M", -0.47, -0.05), ("C", -0.53, -0.5, -0.3, top, 0.0, top), ("C", 0.3, top, 0.53, -0.5, 0.47, -0.05),
                ("L", 0.4, -0.08), ("C", 0.39, -0.35, 0.22, line, 0.0, line), ("C", -0.22, line, -0.39, -0.35, -0.4, -0.08)])
    c.set_source_rgb(*col)
    c.fill()


def _front_hair(c, V, cs, hair, hair_hi, seed):
    st = cs["hair_style"]
    base, mid, dark, hl = _hair_cols(hair, hair_hi)
    r = random.Random(seed * 3)
    if st == "royal_long":
        # centre part, hair swept over both temples behind the ears and down the shoulders
        cap(c, V, base, -0.8, -0.46)
        for sd in (-1, 1):
            for k in range(8):
                f = k / 7
                lock(c, V, [(sd * 0.01, -0.79 + f * 0.04), (sd * (0.3 + f * 0.03), -0.79 + f * 0.1),
                            (sd * (0.47 + f * 0.01), -0.52 + f * 0.16), (sd * (0.46 + f * 0.01), -0.05 + f * 0.05)],
                     0.04, mid, base, dark, hl, seed + k * sd, 7, 0.6, 0.003)
            for k in range(3):                                         # front locks over the shoulders
                lock(c, V, [(sd * 0.42, -0.1), (sd * (0.48 + 0.02 * k), 0.3), (sd * (0.5 + 0.04 * k), 0.8),
                            (sd * (0.55 + 0.05 * k), 1.35 + 0.05 * k)], 0.05, base, dark, dark, mid, seed + 40 + k * sd, 8, 0.5,
                     0.0035)
        soft(c, lambda q: segs(q, V, [("M", -0.36, -0.62), ("C", -0.22, -0.74, -0.08, -0.77, -0.03, -0.76), ("L", -0.05, -0.71),
                                      ("C", -0.14, -0.71, -0.26, -0.65, -0.38, -0.56)]), (*hl, 0.45), 0.014)
    elif st == "swept_long":
        cap(c, V, base, -0.82, -0.5)
        for k in range(14):
            f = k / 13
            x0 = -0.42 + f * 0.84
            sgn = 1 if x0 >= 0 else -1
            lock(c, V, [(x0 * 0.5, -0.52), (x0 * 0.8, -0.8), (sgn * (0.3 + abs(x0) * 0.4), -0.78), (sgn * 0.47, -0.2 - 0.25 * (1 - abs(x0) / 0.42))],
                 0.045, mid, base, dark, hl, seed + k, 7, 0.4, 0.003)
        for k, (a, b) in enumerate(((-0.04, 0.05), (0.08, 0.16))):    # two strands falling on the forehead
            lock(c, V, [(a, -0.52), (a - 0.03, -0.42), (b, -0.3), (b + 0.02, -0.18)], 0.011, base, dark, dark, mid,
                 seed + 90 + k, 3, 1.0, 0.0018)
        soft(c, lambda q: segs(q, V, [("M", -0.3, -0.74), ("C", -0.1, -0.8, 0.1, -0.8, 0.3, -0.74), ("L", 0.26, -0.7),
                                      ("C", 0.1, -0.75, -0.1, -0.75, -0.27, -0.69)]), (*hl, 0.5), 0.014)
    elif st == "messy":
        cap(c, V, base, -0.78, -0.45)
        for k in range(14):
            f = k / 13
            x0 = -0.42 + f * 0.84
            ln = r.uniform(0.0, 0.14)
            lock(c, V, [(x0 * 0.4, -0.74), (x0 * 0.8 - 0.06, -0.8), (x0 * 1.05 - 0.04, -0.58),
                        (x0 * 1.1 + 0.07 + r.uniform(-0.03, 0.03), -0.4 + ln * (1 - abs(x0)) )],
                 0.075, mid, base, dark, hl, seed + k, 8, 0.7, 0.003)
    elif st == "spiky":
        cap(c, V, base, -0.72, -0.45)
        for k in range(10):
            f = k / 9
            ang = -math.pi / 2 + (f - 0.5) * 2.0
            rx, ry = math.cos(ang) * 0.32, -0.45 + math.sin(ang) * 0.2
            tx, ty = rx * 1.45, -0.45 + math.sin(ang) * 0.42 - 0.05 * abs(math.sin(k * 1.7))
            lock(c, V, [(rx * 0.4, -0.55), (rx * 1.1, ry - 0.05), (tx * 0.9, ty * 0.95), (tx, ty)], 0.1, base,
                 mix(base, hl, 0.6), dark, hl, seed + k, 9, 1.1, 0.004)
        for k in range(5):                                             # fringe spikes
            x0 = -0.3 + k * 0.15
            lock(c, V, [(x0, -0.55), (x0 + 0.03, -0.45), (x0 + 0.06, -0.35), (x0 + 0.08, -0.26)], 0.05, base, dark, dark, hl,
                 seed + 60 + k, 5, 1.3, 0.003)
    elif st == "wavy_side":
        cap(c, V, base, -0.8, -0.46)
        for k in range(9):                                             # side-swept fringe (part on her right)
            f = k / 8
            lock(c, V, [(0.2 - f * 0.05, -0.6), (0.0 - f * 0.2, -0.58 + f * 0.04), (-0.3 - f * 0.12, -0.42 + f * 0.15),
                        (-0.44 - f * 0.06, -0.05 + f * 0.2)], 0.045, mid, base, dark, hl, seed + k, 7, 0.5, 0.003)
        for k in range(3):
            lock(c, V, [(-0.43, 0.0), (-0.52, 0.35), (-0.45, 0.75), (-0.55 - 0.04 * k, 1.3)], 0.055, base, dark, dark, mid,
                 seed + 70 + k, 8, 0.4, 0.0035)
        soft(c, lambda q: segs(q, V, [("M", 0.15, -0.6), ("C", 0.0, -0.6, -0.15, -0.55, -0.28, -0.45), ("L", -0.26, -0.42),
                                      ("C", -0.12, -0.52, 0.0, -0.56, 0.15, -0.56)]), (*mix(hl, base, 0.4), 0.22), 0.02)


def _accessories(c, V, cs, c1, c2, c3, demon, u):
    if cs.get("crown"):
        c.save()
        c.translate(0, -0.13)
        band = [("M", -0.45, -0.42), ("C", -0.15, -0.53, 0.15, -0.53, 0.47, -0.4), ("L", 0.47, -0.33),
                ("C", 0.15, -0.45, -0.15, -0.45, -0.45, -0.35)]
        g = cairo.LinearGradient(*V.p(0, -0.53), *V.p(0, -0.33))
        g.add_color_stop_rgb(0, *mix(c2, (1, 1, 0.9), 0.35))
        g.add_color_stop_rgb(1, *mix(c2, (0.2, 0.1, 0), 0.45))
        segs(c, V, band)
        c.set_source(g)
        c.fill()
        for k in range(7):
            cx = -0.36 + k * 0.12
            hgt = 0.14 + (0.08 if k == 3 else 0.03 * (k % 2))
            base_y = -0.47 + 0.035 * abs(cx) ** 1.5 * 4
            segs(c, V, [("M", cx - 0.035, base_y), ("C", cx - 0.01, base_y - hgt * 0.5, cx - 0.005, base_y - hgt * 0.8, cx, base_y - hgt),
                        ("C", cx + 0.005, base_y - hgt * 0.8, cx + 0.01, base_y - hgt * 0.5, cx + 0.035, base_y)])
            c.set_source(g)
            c.fill()
        c.set_source_rgb(*hexc("#b0081e"))
        segs(c, V, [("M", 0.0, -0.52), ("L", 0.04, -0.45), ("L", 0.0, -0.37), ("L", -0.04, -0.45)])
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.7)
        c.arc(*V.p(-0.01, -0.47), 0.008, 0, TAU)
        c.fill()
        if demon:
            for sd in (-1, 1):
                bx = sd * 0.28
                segs(c, V, [("M", bx - 0.05, -0.5), ("C", bx + sd * 0.08, -0.85, bx + sd * 0.3, -1.0, bx + sd * 0.22, -1.25),
                            ("C", bx + sd * 0.14, -1.0, bx + sd * 0.0, -0.82, bx + 0.05, -0.5)])
                g2 = cairo.LinearGradient(*V.p(bx, -0.5), *V.p(bx + sd * 0.22, -1.25))
                g2.add_color_stop_rgb(0, 0.12, 0.05, 0.07)
                g2.add_color_stop_rgb(1, 0.35, 0.08, 0.1)
                c.set_source(g2)
                c.fill()
        c.restore()
    if cs.get("tikka"):
        c.set_source_rgb(*c2)
        c.set_line_width(0.007)
        segs(c, V, [("M", 0.0, -0.79), ("L", 0.0, -0.5)], close=False)
        c.stroke()
        for sd in (-1, 1):
            segs(c, V, [("M", 0.0, -0.79), ("C", sd * 0.2, -0.78, sd * 0.38, -0.68, sd * 0.45, -0.5)], close=False)
            c.set_line_width(0.006)
            c.stroke()
        c.set_source_rgb(*c2)
        ell(c, *V.p(0.0, -0.475), 0.032, 0.036)
        c.fill()
        g = cairo.RadialGradient(*V.p(-0.008, -0.485), 0.002, *V.p(0.0, -0.475), 0.025)
        g.add_color_stop_rgb(0, 1, 0.45, 0.5)
        g.add_color_stop_rgb(1, 0.5, 0.0, 0.06)
        c.set_source(g)
        ell(c, *V.p(0.0, -0.475), 0.022, 0.026)
        c.fill()
    if cs.get("crown") is None and cs.get("fire"):
        pass


# ====================================================================== look-test sheet
if __name__ == "__main__":
    import os
    import sys
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, "look_test_v3")
    os.makedirs(out, exist_ok=True)
    W, H = 1080, 1350
    for who in (sys.argv[1:] or CAST):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        cs = CAST[who]
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.16, 0.13, 0.18)
        g.add_color_stop_rgb(1, 0.06, 0.05, 0.08)
        ctx.set_source(g)
        ctx.paint()
        portrait(ctx, W / 2, 600, 540, who, "neutral", 0.45)
        surf.write_to_png(os.path.join(out, f"{who}.png"))
        print(who)
