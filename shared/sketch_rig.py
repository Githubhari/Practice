"""STYLE A (new) - MANGA SKETCH: pencil/ink sketch on white paper, soft grey tones, messy stroke hair,
big manga eyes, hatching for shadows, hand-lettered bubbles. Drawn from scratch (not the old template).

sketch_char(ctx, x, y, s, who, expr="neutral", turn=1)    turn = +1 faces screen-right, -1 faces left
"""
import math
import random

import cairo

TAU = 2 * math.pi
PEN = (0.12, 0.11, 0.13)
GREY_HAIR = (0.62, 0.62, 0.64)
GREY_CLOTH = (0.8, 0.8, 0.82)
GREY_DARK = (0.38, 0.38, 0.4)
PAPER = (0.985, 0.98, 0.97)


def bez(p0, p1, p2, p3, n=18):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


class Pen:
    """Sketchy pencil: every line is laid down 2-3 times with a slight, smooth wobble."""

    def __init__(self, ctx, s, seed):
        self.c, self.s, self.r = ctx, s, random.Random(seed)

    def line(self, pts, w=2.2, passes=2, jit=1.4, col=PEN, a=0.9, taper=True):
        c, r = self.c, self.r
        for p in range(passes):
            ph, fr = r.uniform(0, TAU), r.uniform(1.5, 3.0)
            amp = jit / self.s * (1.0 if p == 0 else 1.6)
            n = len(pts)
            q = [(x + amp * math.sin(ph + i / n * fr * TAU), y + amp * math.cos(ph * 1.3 + i / n * fr * TAU))
                 for i, (x, y) in enumerate(pts)]
            # overshoot a little at the ends like a real sketch
            if p and n > 2:
                dx, dy = q[-1][0] - q[-2][0], q[-1][1] - q[-2][1]
                dl = math.hypot(dx, dy) + 1e-9
                q.append((q[-1][0] + dx / dl * 0.015, q[-1][1] + dy / dl * 0.015))
            if taper and n > 3:
                k = max(2, n // 4)
                segs = [(q[:k + 1], 0.55), (q[k:n - k + 1], 1.0), (q[n - k:], 0.5)]
            else:
                segs = [(q, 1.0)]
            for sg, f in segs:
                if len(sg) < 2:
                    continue
                c.move_to(*sg[0])
                for pt in sg[1:]:
                    c.line_to(*pt)
                c.set_source_rgba(*col, a * (1.0 if p == 0 else 0.45))
                c.set_line_width(1.6 * w * f * (1.0 if p == 0 else 0.6) / self.s)
                c.stroke()

    def curve(self, *ctrl, **kw):
        self.line(bez(*ctrl), **kw)

    def fill(self, pts, col, a=1.0):
        c = self.c
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(*col, a)
        c.fill()

    def hatch(self, clip_pts, ang=0.9, gap=7, w=1.1, a=0.55):
        c = self.c
        c.save()
        c.move_to(*clip_pts[0])
        for p in clip_pts[1:]:
            c.line_to(*p)
        c.close_path()
        c.clip()
        x0, y0, x1, y1 = c.clip_extents()
        d = gap / self.s
        L = max(x1 - x0, y1 - y0) * 1.5
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        k = -L
        while k < L:
            ox, oy = cx + math.cos(ang + math.pi / 2) * k, cy + math.sin(ang + math.pi / 2) * k
            self.line([(ox - math.cos(ang) * L, oy - math.sin(ang) * L), (ox + math.cos(ang) * L, oy + math.sin(ang) * L)],
                      w, 1, 0.6, a=a, taper=False)
            k += d
        c.restore()


CAST = {
    "raktaasur": dict(name="RAKTAASUR", hair="long_sleek", eyes="sharp", crown=True, outfit="armor", jaw=0.95, tone=GREY_DARK),
    "nila": dict(name="QUEEN NILA", hair="queen", eyes="soft", fem=True, tikka=True, outfit="saree", jaw=0.82,
                 tone=(0.3, 0.3, 0.33)),
    "arjun": dict(name="ARJUN", hair="messy", eyes="hero", outfit="kurta", thread=True, jaw=0.9, tone=(0.86, 0.86, 0.88)),
    "agni": dict(name="AGNI", hair="wild", eyes="hero", outfit="jacket", jaw=0.9, tone=(0.55, 0.55, 0.57)),
}

EXPR = {
    "neutral": {}, "calm": dict(eyes_closed=True, mouth="small_open"), "smirk": dict(mouth="smirk", lid=0.35),
    "shock": dict(mouth="shock", pupil=0.45, brow=1, sweat=True), "shout": dict(mouth="shout", brow=-1),
    "cry": dict(mouth="sad", brow=1, tears=True), "grin": dict(mouth="grin", sparkle=True), "angry": dict(mouth="grit", brow=-1),
}


def sketch_char(ctx, x, y, s, who, expr="neutral", turn=1, body=True, seed=0):
    cs = CAST[who]
    e = dict(EXPR[expr]) if isinstance(expr, str) else dict(expr)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * turn, s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pen = Pen(ctx, s, sum(map(ord, who)) * 7 + seed)
    fem = cs.get("fem", False)
    j = cs["jaw"]
    hair_back(pen, cs)
    if body:
        draw_body(pen, cs)
    # neck
    nk = [(-0.12, 0.3), (-0.14, 0.72), (0.16, 0.72), (0.15, 0.32)]
    pen.fill(nk, PAPER)
    pen.line(bez((-0.12, 0.32), (-0.12, 0.5), (-0.13, 0.62), (-0.15, 0.74)), 2.4)
    pen.line(bez((0.15, 0.34), (0.15, 0.5), (0.15, 0.62), (0.17, 0.74)), 2.4)
    pen.hatch([(-0.14, 0.36), (0.16, 0.36), (0.16, 0.5), (-0.14, 0.44)], 0.8, 6, 1.0, 0.5)     # shadow under the jaw
    if cs.get("thread"):
        pen.curve((-0.14, 0.58), (-0.05, 0.7), (0.08, 0.7), (0.16, 0.58), w=2.0)
        ctx.arc(0.01, 0.68, 0.025, 0, TAU)
        ctx.set_source_rgb(*GREY_DARK)
        ctx.fill()
    # head: cranium + manga jaw (3/4, facing +x)
    face = (bez((-0.38, -0.25), (-0.42, 0.05), (-0.36, 0.25), (-0.22, 0.4)) +
            bez((-0.22, 0.4), (-0.12, 0.5), (0.0, 0.55 * j + 0.03), (0.08, 0.56 * j + 0.03))[1:] +
            bez((0.08, 0.56 * j + 0.03), (0.2, 0.45), (0.32, 0.3), (0.36, 0.05))[1:] +
            bez((0.36, 0.05), (0.4, -0.2), (0.32, -0.5), (0.0, -0.58))[1:] +
            bez((0.0, -0.58), (-0.3, -0.58), (-0.4, -0.45), (-0.38, -0.25))[1:])
    pen.fill(face, PAPER)
    # ear (near side = left)
    ear = bez((-0.37, -0.02), (-0.5, -0.08), (-0.5, 0.16), (-0.34, 0.2))
    pen.fill(ear, PAPER)
    pen.line(ear, 2.2)
    pen.curve((-0.39, 0.02), (-0.45, 0.02), (-0.45, 0.12), (-0.38, 0.14), w=1.2)
    pen.line(face[: len(face) * 3 // 5], 2.6)                                  # jaw + chin (heavier)
    # eyes
    for k, ex in enumerate((-0.15, 0.17)):
        eye(pen, cs, e, ex, far=(k == 1))
    # brows
    b = e.get("brow", -0.5 if cs["eyes"] == "sharp" else 0)
    for k, ex in enumerate((-0.15, 0.17)):
        w = 0.15 if k == 0 else 0.11
        iy = -0.1 + 0.04 * max(0, -b) - 0.035 * max(0, b)
        oy = -0.13 + 0.02 * max(0, b)
        inner, outer = (ex + (0.06 if k == 0 else -0.05), iy), (ex - w * 0.55 if k == 0 else ex + w * 0.55, oy)
        pen.curve(inner, (inner[0] * 0.6 + outer[0] * 0.4, oy - 0.03), (outer[0] * 0.8 + inner[0] * 0.2, oy - 0.02), outer,
                  w=3.0 if not fem else 2.0)
    # nose: just a tiny manga mark
    pen.curve((0.07, 0.17), (0.09, 0.21), (0.085, 0.24), (0.05, 0.25), w=1.8)
    mouth(pen, e, fem)
    if e.get("tears"):
        for ex in (-0.15, 0.17):
            pen.curve((ex - 0.02, 0.15), (ex - 0.04, 0.25), (ex - 0.02, 0.35), (ex - 0.03, 0.45), w=1.6, col=GREY_DARK)
            pen.curve((ex + 0.02, 0.15), (ex + 0.01, 0.25), (ex + 0.03, 0.35), (ex + 0.02, 0.45), w=1.6, col=GREY_DARK)
    if e.get("sweat"):
        pen.curve((0.3, -0.3), (0.36, -0.22), (0.35, -0.14), (0.3, -0.14), w=2.0)
        pen.curve((0.3, -0.3), (0.25, -0.22), (0.25, -0.15), (0.3, -0.14), w=2.0)
    for k in range(3):                                                     # blush hatch marks
        if fem or e.get("tears"):
            pen.line([(-0.24 + k * 0.035, 0.16), (-0.26 + k * 0.035, 0.21)], 1.3, 1, a=0.6)
            pen.line([(0.18 + k * 0.03, 0.16), (0.16 + k * 0.03, 0.21)], 1.3, 1, a=0.6)
    hair_front(pen, cs)
    if cs.get("crown"):
        cr = [(-0.4, -0.46)]
        for k in range(7):
            t = k / 6
            xx = -0.4 + t * 0.76
            cr += [(xx + 0.055, -0.55 - 0.06 * math.sin(math.pi * t) - (0.12 if k == 3 else 0.06)), (xx + 0.11, -0.5 - 0.06 * math.sin(math.pi * t))]
        cr += [(0.37, -0.42), (0.0, -0.5)]
        pen.fill(cr, (0.88, 0.88, 0.9))
        pen.line(cr + [cr[0]], 2.2, taper=False)
        ctx.arc(-0.01, -0.53, 0.03, 0, TAU)
        ctx.set_source_rgb(*GREY_DARK)
        ctx.fill()
    if cs.get("tikka"):
        pen.line([(0.0, -0.58), (0.0, -0.4)], 1.4)
        ctx.arc(0.0, -0.37, 0.03, 0, TAU)
        ctx.set_source_rgb(*GREY_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*PEN)
        ctx.set_line_width(1.5 / s)
        ctx.stroke()
        ctx.arc(-0.01, -0.12, 0.015, 0, TAU)                                 # bindi
        ctx.set_source_rgb(*PEN)
        ctx.fill()
    if e.get("sparkle"):
        sparkle(ctx, -0.55, -0.5, 0.08, s)
    ctx.restore()


def eye(pen, cs, e, ex, far):
    c = pen.c
    kind = cs["eyes"]
    w = 0.15 if not far else 0.11
    h = {"sharp": 0.05, "soft": 0.085, "hero": 0.08}[kind] * (0.9 if far else 1.0)
    ey = 0.07
    if e.get("eyes_closed"):
        pen.curve((ex - w / 2, ey), (ex - w / 4, ey + h * 0.5), (ex + w / 4, ey + h * 0.5), (ex + w / 2, ey - 0.01), w=3.0)
        return
    lid = e.get("lid", 0.25 if kind == "sharp" else 0.0)
    up = bez((ex - w / 2, ey + 0.01), (ex - w / 4, ey - h * 1.2), (ex + w / 4, ey - h * 1.25), (ex + w / 2, ey - 0.02))
    lo = bez((ex + w / 2, ey - 0.02), (ex + w / 4, ey + h * 0.9), (ex - w / 4, ey + h * 0.9), (ex - w / 2, ey + 0.01))
    pen.fill(up + lo, (1, 1, 1))
    c.save()
    c.move_to(*up[0])
    for p in up[1:] + lo[1:]:
        c.line_to(*p)
    c.close_path()
    c.clip()
    pr = e.get("pupil", 1.0)
    ir = h * 0.85 * (1 if pr > 0.6 else 0.6)
    ix, iy = ex + 0.01, ey + 0.005
    c.arc(ix, iy, ir, 0, TAU)
    c.set_source_rgb(*(0.55, 0.55, 0.58) if kind != "sharp" else (0.72, 0.72, 0.75))
    c.fill()
    pen.line([(ix + ir * math.cos(a), iy + ir * math.sin(a)) for a in [k / 24 * TAU for k in range(25)]], 1.6, 1, 0.4)
    c.arc(ix, iy, ir * 0.45 * pr, 0, TAU)
    c.set_source_rgb(*PEN)
    c.fill()
    c.arc(ix - ir * 0.35, iy - ir * 0.4, ir * 0.25, 0, TAU)
    c.set_source_rgb(1, 1, 1)
    c.fill()
    if lid:
        c.rectangle(ex - w, ey - h * 1.5, w * 2, h * 1.5 * lid + h * 0.3)
        c.set_source_rgb(*PAPER)
        c.fill()
    c.restore()
    pen.line(up, 4.2 if kind != "sharp" else 3.6)                                 # heavy lash line
    if lid:
        pen.line([(ex - w / 2, ey - h * 0.2), (ex + w / 2, ey - h * 0.45)], 2.4)
    pen.line(lo[:9], 1.4, 1)
    pen.curve((ex - w * 0.3, ey - h * 1.5), (ex, ey - h * 1.75), (ex + w * 0.3, ey - h * 1.7), (ex + w * 0.5, ey - h * 1.3), w=1.2,
              passes=1)
    if cs.get("fem"):
        pen.line([(ex + w / 2, ey - 0.02), (ex + w / 2 + 0.035, ey - 0.06)], 2.6)


def mouth(pen, e, fem):
    m = e.get("mouth", "neutral")
    c = pen.c
    my = 0.36
    if m == "neutral":
        pen.curve((0.0, my), (0.03, my + 0.01), (0.07, my + 0.01), (0.1, my - 0.005), w=2.0)
    elif m == "smirk":
        pen.curve((-0.01, my + 0.01), (0.04, my + 0.02), (0.09, my), (0.13, my - 0.04), w=2.2)
    elif m == "small_open":
        pts = bez((0.0, my), (0.03, my - 0.01), (0.08, my - 0.01), (0.1, my)) + bez((0.1, my), (0.08, my + 0.04), (0.03, my + 0.04), (0.0, my))[1:]
        pen.fill(pts, GREY_DARK)
        pen.line(pts, 1.8)
    else:
        if m in ("shout", "grin"):
            pts = bez((-0.08, my - 0.04), (0.0, my - 0.06), (0.12, my - 0.06), (0.17, my - 0.04)) + \
                  bez((0.17, my - 0.04), (0.16, my + 0.16), (-0.05, my + 0.17), (-0.08, my - 0.04))[1:]
        elif m == "shock":
            pts = [(0.05 + 0.045 * math.cos(a), my + 0.02 + 0.06 * math.sin(a)) for a in [k / 20 * TAU for k in range(21)]]
        elif m == "sad":
            pts = bez((-0.02, my + 0.03), (0.02, my - 0.03), (0.09, my - 0.03), (0.13, my + 0.03)) + \
                  bez((0.13, my + 0.03), (0.09, my + 0.06), (0.02, my + 0.06), (-0.02, my + 0.03))[1:]
        else:  # grit
            pts = bez((-0.05, my), (0.02, my - 0.02), (0.1, my - 0.02), (0.15, my)) + bez((0.15, my), (0.1, my + 0.05), (0.02, my + 0.05), (-0.05, my))[1:]
        pen.fill(pts, (0.3, 0.3, 0.32))
        if m in ("shout", "grin", "grit"):
            c.save()
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
            c.clip()
            c.rectangle(-0.2, my - 0.08, 0.5, 0.06 if m != "grit" else 0.2)
            c.set_source_rgb(1, 1, 1)
            c.fill()
            if m in ("shout", "grin"):
                c.arc(0.05, my + 0.15, 0.08, 0, TAU)
                c.set_source_rgb(0.6, 0.6, 0.62)
                c.fill()
            c.restore()
        pen.line(pts, 2.4)


def sparkle(c, x, y, r, s):
    c.move_to(x, y - r)
    for k in range(1, 9):
        a = -math.pi / 2 + k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.18
        c.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
    c.close_path()
    c.set_source_rgb(1, 1, 1)
    c.fill_preserve()
    c.set_source_rgb(*PEN)
    c.set_line_width(2 / s)
    c.stroke()


# ---------------------------------------------------------------------- hair (many sketchy locks)
def lock(pen, root, tip, w, bend, tone, seed_shift=0.0, strands=3):
    rx, ry = root
    tx, ty = tip
    dx, dy = tx - rx, ty - ry
    ln = math.hypot(dx, dy) + 1e-9
    nx, ny = -dy / ln, dx / ln
    mx, my = (rx + tx) / 2 + nx * bend, (ry + ty) / 2 + ny * bend
    a = bez((rx + nx * w, ry + ny * w), (mx + nx * w * 0.7, my + ny * w * 0.7), (mx * 0.4 + tx * 0.6, my * 0.4 + ty * 0.6), tip, 14)
    b = bez((rx - nx * w, ry - ny * w), (mx - nx * w * 0.7, my - ny * w * 0.7), (mx * 0.4 + tx * 0.6, my * 0.4 + ty * 0.6), tip, 14)
    pen.fill(a + b[::-1], tone)
    pen.line(a, 2.0)
    pen.line(b, 2.0)
    for k in range(strands):                                           # inner strand lines
        f = (k + 1) / (strands + 1) * 2 - 1
        q = bez((rx + nx * w * f, ry + ny * w * f), (mx + nx * w * f * 0.6, my + ny * w * f * 0.6), (mx * 0.4 + tx * 0.6, my * 0.4 + ty * 0.6),
                (tx * 0.92 + rx * 0.08, ty * 0.92 + ry * 0.08), 10)
        pen.line(q, 1.0, 1, 0.8, a=0.55)


def cap(pen, tone, top):
    p = bez((-0.4, -0.05), (-0.48, -0.5), (-0.25, top), (0.0, top)) + bez((0.0, top), (0.28, top), (0.45, -0.5), (0.38, -0.05))[1:] + \
        [(0.3, -0.3), (-0.3, -0.3)]
    pen.fill(p, tone)


def hair_back(pen, cs):
    st, tone = cs["hair"], cs["tone"]
    r = random.Random(len(st))
    if st in ("long_sleek", "queen"):
        L = 1.25 if st == "queen" else 0.95
        for k in range(9):
            x0 = -0.42 + k * 0.1
            lock(pen, (x0 * 0.9, -0.3), (x0 * 1.45 + r.uniform(-0.04, 0.04), L + r.uniform(-0.06, 0.06)), 0.08, 0.03, tone, strands=4)
    elif st in ("messy", "wild"):
        cap(pen, tone, -0.72 if st == "messy" else -0.68)
        n = 11
        for k in range(n):
            ang = math.pi * (0.85 + k / (n - 1) * 1.3)
            ln = (0.55 if st == "messy" else 0.7) + r.uniform(-0.05, 0.06)
            lock(pen, (math.cos(ang) * 0.2, -0.22 + math.sin(ang) * 0.2), (math.cos(ang) * ln, -0.22 + math.sin(ang) * ln * 1.05),
                 0.11, 0.1 * (1 if k % 2 else -1), tone)


def hair_front(pen, cs):
    st, tone = cs["hair"], cs["tone"]
    r = random.Random(len(st) * 3)
    if st in ("messy", "wild"):                                         # front hair mass with a jagged fringe edge
        top = -0.72 if st == "messy" else -0.68
        zig = [(-0.4, -0.05), (-0.36, -0.3), (-0.3, -0.16), (-0.22, -0.34), (-0.14, -0.14), (-0.05, -0.32), (0.04, -0.12),
               (0.12, -0.3), (0.2, -0.13), (0.27, -0.3), (0.34, -0.1), (0.38, -0.05)]
        if st == "wild":
            zig = [(x, y - 0.06) for x, y in zig]
        p = bez((0.38, -0.05), (0.45, -0.5), (0.28, top), (0.0, top)) + bez((0.0, top), (-0.25, top), (-0.48, -0.5), (-0.4, -0.05))[1:] + zig
        pen.fill(p, tone)
        pen.line(zig, 2.2, taper=False)
    if st == "messy":                                                   # messy fringe falling over the forehead
        for k in range(5):
            ang = math.pi * (1.1 + k * 0.2)
            lock(pen, (math.cos(ang) * 0.12, -0.5), (math.cos(ang) * 0.52, -0.42 + math.sin(ang) * 0.36), 0.085, 0.09, tone)
        for k in range(8):
            rx = -0.38 + k * 0.1
            lock(pen, (rx * 0.6, -0.58), (rx + 0.04 + r.uniform(0.0, 0.05), -0.2 - r.uniform(0, 0.12)), 0.065, 0.06 + r.uniform(-0.03, 0.03), tone)
    elif st == "wild":
        for k in range(6):
            ang = math.pi * (1.15 + k * 0.14)
            lock(pen, (math.cos(ang) * 0.12, -0.5), (math.cos(ang) * 0.5, -0.6 + math.sin(ang) * 0.62), 0.09, 0.07, tone, strands=4)
        for k in range(5):
            rx = -0.3 + k * 0.14
            lock(pen, (rx * 0.6, -0.55), (rx + 0.06, -0.2 - r.uniform(0, 0.08)), 0.06, 0.04, tone)
    elif st == "long_sleek":
        for k in range(9):                                              # swept back over the skull
            f = k / 8
            x0 = -0.38 + f * 0.74
            sg = 1 if x0 > 0 else -1
            lock(pen, (x0 * 0.4, -0.52), (sg * 0.42, -0.1 - 0.3 * (1 - abs(x0) / 0.38)), 0.06, -sg * 0.07, tone)
        lock(pen, (0.02, -0.52), (-0.1, -0.08), 0.022, 0.06, tone, strands=1)
        lock(pen, (0.08, -0.52), (0.06, -0.14), 0.018, -0.04, tone, strands=1)
    elif st == "queen":
        for sd in (-1, 1):
            for k in range(4):
                lock(pen, (sd * (0.02 + k * 0.06), -0.58), (sd * (0.4 + k * 0.03), 0.05 + k * 0.08), 0.06, sd * 0.13, tone)
            for k in range(2):
                lock(pen, (sd * 0.38, -0.1), (sd * (0.46 + k * 0.06), 1.2 + k * 0.05), 0.06, sd * 0.04, tone, strands=4)


# ---------------------------------------------------------------------- body
def draw_body(pen, cs):
    out = cs["outfit"]
    sh = (bez((-0.95, 1.6), (-0.95, 1.1), (-0.8, 0.85), (-0.45, 0.8)) + bez((-0.45, 0.8), (-0.3, 0.76), (-0.2, 0.72), (-0.15, 0.7))[1:] +
          [(0.16, 0.7)] + bez((0.16, 0.7), (0.24, 0.73), (0.35, 0.77), (0.5, 0.8))[1:] + bez((0.5, 0.8), (0.82, 0.86), (0.95, 1.1), (0.95, 1.6))[1:])
    pen.fill(sh + [(0.95, 1.7), (-0.95, 1.7)], GREY_CLOTH if out != "armor" else (0.55, 0.55, 0.58))
    pen.line(sh, 2.8)
    if out == "armor":
        for sd in (-1, 1):
            p = bez((sd * 0.35, 0.78), (sd * 0.7, 0.66), (sd * 1.0, 0.8), (sd * 1.0, 1.1)) + [(sd * 0.55, 1.05)]
            pen.fill(p, (0.4, 0.4, 0.43))
            pen.line(p + [p[0]], 2.4, taper=False)
        pen.line([(-0.28, 0.76), (0.0, 1.1), (0.3, 0.76)], 2.6)
        for sd in (-1, 1):                                              # high collar
            p = [(sd * 0.15, 0.7), (sd * 0.3, 0.45), (sd * 0.34, 0.8)]
            pen.fill(p, (0.3, 0.3, 0.33))
            pen.line(p + [p[0]], 2.2, taper=False)
        pen.hatch([(0.3, 0.8), (0.95, 0.9), (0.95, 1.7), (0.4, 1.7)], 0.9, 6, 1.0, 0.45)
    elif out == "saree":
        p = bez((0.5, 0.8), (0.2, 0.95), (-0.25, 1.25), (-0.6, 1.7)) + bez((-0.2, 1.7), (0.1, 1.35), (0.45, 1.05), (0.75, 0.9))
        pen.fill(p, (0.6, 0.6, 0.63))
        pen.line(p[:19], 2.4)
        pen.line(p[19:], 2.4)
        for k in range(3):
            pen.curve((0.45 - k * 0.1, 0.88), (0.15 - k * 0.1, 1.05), (-0.1 - k * 0.1, 1.35), (-0.35 - k * 0.05, 1.7), w=1.1, passes=1)
        pen.curve((-0.14, 0.7), (-0.06, 0.84), (0.08, 0.84), (0.16, 0.7), w=1.8)
    elif out == "kurta":
        pen.line([(0.0, 0.74), (0.0, 1.7)], 2.0)
        for k in range(3):
            pen.c.arc(0.0, 0.9 + k * 0.14, 0.02, 0, TAU)
            pen.c.set_source_rgb(*PEN)
            pen.c.fill()
        for k in range(4):                                              # cloth folds
            pen.curve((0.3 + k * 0.1, 0.85), (0.35 + k * 0.1, 1.1), (0.32 + k * 0.1, 1.3), (0.35 + k * 0.12, 1.6), w=1.1, passes=1)
        pen.hatch([(0.5, 0.82), (0.95, 0.95), (0.95, 1.7), (0.6, 1.7)], 0.9, 7, 1.0, 0.4)
    elif out == "jacket":
        for sd in (-1, 1):
            p = [(sd * 0.15, 0.7), (sd * 0.25, 1.0), (sd * 0.2, 1.7), (sd * 0.55, 1.7), (sd * 0.45, 0.82)]
            pen.fill(p, (0.55, 0.55, 0.58))
            pen.line(p[:4], 2.4, taper=False)
        pen.hatch([(0.25, 1.0), (0.55, 1.0), (0.55, 1.7), (0.2, 1.7)], 0.9, 6, 1.0, 0.5)


def hand_reach(pen, x, y, k=1.0):
    """Big open palm reaching toward the viewer (foreshortened), like a dramatic manga panel."""
    c = pen.c
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    palm = bez((-0.25, 0.25), (-0.3, 0.0), (-0.22, -0.18), (0.0, -0.2)) + bez((0.0, -0.2), (0.22, -0.2), (0.3, 0.0), (0.25, 0.25))[1:] + \
        bez((0.25, 0.25), (0.15, 0.4), (-0.15, 0.4), (-0.25, 0.25))[1:]
    fingers = [(-0.22, -0.12, -0.55, -0.45, 0.065), (-0.08, -0.2, -0.22, -0.72, 0.07), (0.05, -0.2, 0.08, -0.78, 0.07),
               (0.17, -0.16, 0.36, -0.64, 0.065), (0.25, 0.05, 0.62, -0.1, 0.075)]
    for fx, fy, tx, ty, w in fingers:
        dx, dy = tx - fx, ty - fy
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * w, dx / ln * w
        p = bez((fx + nx, fy + ny), (fx + dx * 0.5 + nx * 1.1, fy + dy * 0.5 + ny * 1.1), (tx + nx * 1.2, ty + ny * 1.2), (tx, ty), 12) + \
            bez((tx, ty), (tx - nx * 1.2, ty - ny * 1.2), (fx + dx * 0.5 - nx * 1.1, fy + dy * 0.5 - ny * 1.1), (fx - nx, fy - ny), 12)[1:]
        pen.fill(p, PAPER)
        pen.line(p, 2.6)
        for f in (0.38, 0.66):                                          # knuckle creases
            cx, cy = fx + dx * f, fy + dy * f
            pen.line([(cx - nx * 0.7, cy - ny * 0.7), (cx + nx * 0.7, cy + ny * 0.7)], 1.0, 1, a=0.6)
    pen.fill(palm, PAPER)
    pen.line(palm, 2.8)
    pen.curve((-0.18, 0.0), (-0.05, 0.08), (0.08, 0.06), (0.18, -0.05), w=1.2, passes=1)
    pen.curve((-0.15, 0.15), (0.0, 0.18), (0.1, 0.12), (0.2, 0.05), w=1.0, passes=1)
    c.restore()
