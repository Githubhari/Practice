"""STYLE B (new) - angular Indian TV-cartoon look: geometric faces (sharp jaws, wedge noses), thin dark outlines,
rich flat colours + one hard shade, half-lidded eyes with small pupils, thick brows, every character a DIFFERENT shape.
Hand-built per character (no shared face template).

angular(ctx, x, y, s, who, expr="neutral")
"""
import math

import cairo

TAU = 2 * math.pi
LINE = (0.1, 0.05, 0.08)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def P(c, pts, fill, s, lw=3.0, line=True, a=1.0):
    lw *= 1.5
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    if isinstance(fill, cairo.Pattern):
        c.set_source(fill)
    else:
        c.set_source_rgba(*fill, a)
    if line:
        c.fill_preserve()
        c.set_source_rgb(*LINE)
        c.set_line_width(lw / s)
        c.stroke()
    else:
        c.fill()


def L(c, pts, s, lw=3.0, col=LINE):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgb(*col)
    c.set_line_width(lw / s)
    c.stroke()


def eye(c, s, cx, cy, w, h, iris, pupil=0.32, lid=0.35, tilt=0.0, lashes=False, look=(0.15, 0.1)):
    """Angular almond eye: white, iris + tiny pupil, heavy lid cutting the top, thick lash edge."""
    pts = [(cx - w / 2, cy + tilt), (cx - w / 4, cy - h), (cx + w / 3, cy - h * 0.95 - tilt), (cx + w / 2, cy - tilt),
           (cx + w / 4, cy + h * 0.7), (cx - w / 4, cy + h * 0.65)]
    P(c, pts, (1, 1, 1), s, 2.5)
    c.save()
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.clip()
    ix, iy = cx + look[0] * w, cy + look[1] * h
    if iris:
        c.arc(ix, iy, h * 0.62, 0, TAU)
        c.set_source_rgb(*iris)
        c.fill()
    c.arc(ix, iy, h * pupil, 0, TAU)
    c.set_source_rgb(*LINE)
    c.fill()
    c.arc(ix + h * 0.12, iy - h * 0.15, h * 0.1, 0, TAU)
    c.set_source_rgb(1, 1, 1)
    c.fill()
    if lid > 0:
        top = cy - h - 0.05
        cut = cy - h + h * 2 * lid
        c.move_to(cx - w, top)
        c.line_to(cx + w, top)
        c.line_to(cx + w, cut - tilt * 2)
        c.line_to(cx - w, cut + tilt * 2)
        c.close_path()
        c.set_source_rgb(*LID)
        c.fill()
        L(c, [(cx - w / 2, cut + tilt * 2 + 0.005), (cx + w / 2, cut - tilt * 2)], s, 3.5)
    c.restore()
    L(c, [pts[0], pts[1], pts[2], pts[3]], s, 5.0)
    if lashes:
        for k in range(3):
            x0, y0 = pts[2][0] + (pts[3][0] - pts[2][0]) * k / 3, pts[2][1] + (pts[3][1] - pts[2][1]) * k / 3
            L(c, [(x0, y0), (x0 + w * 0.18, y0 - h * 0.45)], s, 3.0)


LID = (0.8, 0.6, 0.5)


def angular(ctx, x, y, s, who, expr="neutral"):
    global LID
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    {"raktaasur": raktaasur, "nila": nila, "arjun": arjun, "agni": agni, "shankar": shankar}[who](ctx, s, expr)
    ctx.restore()


# ====================================================================== RAKTAASUR - tall, razor jaw, slick widow's peak
def raktaasur(c, s, expr):
    global LID
    skin, shade = hexc("#c98a66"), hexc("#9a5f48")
    LID = shade
    hair, coat, gold, red = hexc("#16121e"), hexc("#2a1838"), hexc("#e2b232"), hexc("#a3122a")
    P(c, [(-0.42, -0.4), (0.42, -0.4), (0.5, 0.6), (0.56, 1.05), (0.3, 0.85), (-0.3, 0.85), (-0.56, 1.05), (-0.5, 0.6)], hair, s)
    # body: long coat, high collar, gold trim, raised clawed hand
    P(c, [(-1.0, 1.9), (-0.92, 1.05), (-0.45, 0.82), (0.45, 0.82), (0.92, 1.05), (1.0, 1.9)], coat, s)
    P(c, [(0.45, 0.82), (0.92, 1.05), (1.0, 1.9), (0.55, 1.9)], hexc("#1c1026"), s, line=False)
    P(c, [(-0.16, 0.72), (-0.45, 0.4), (-0.42, 0.95), (-0.12, 1.15)], hexc("#3a2250"), s)
    P(c, [(0.16, 0.72), (0.45, 0.4), (0.42, 0.95), (0.12, 1.15)], hexc("#3a2250"), s)
    L(c, [(-0.45, 0.4), (-0.42, 0.95), (-0.12, 1.15)], s, 5, gold)
    L(c, [(0.45, 0.4), (0.42, 0.95), (0.12, 1.15)], s, 5, gold)
    P(c, [(0, 1.0), (0.06, 1.1), (0, 1.22), (-0.06, 1.1)], red, s)
    # neck
    P(c, [(-0.1, 0.45), (0.1, 0.45), (0.14, 0.85), (-0.14, 0.85)], shade, s)
    # head: long inverted pentagon with a razor chin
    head = [(-0.33, -0.55), (0.33, -0.57), (0.37, -0.08), (0.32, 0.28), (0.1, 0.66), (0.02, 0.7), (-0.1, 0.6), (-0.32, 0.28),
            (-0.37, -0.08)]
    P(c, head, skin, s)
    P(c, [(0.33, -0.57), (0.37, -0.08), (0.32, 0.28), (0.1, 0.66), (0.02, 0.7), (0.14, 0.3), (0.2, -0.1)], shade, s, line=False)
    P(c, [(-0.37, -0.12), (-0.46, -0.05), (-0.44, 0.15), (-0.34, 0.2)], skin, s)          # ear
    # slick hair with a sharp widow's peak
    P(c, [(-0.4, -0.05), (-0.42, -0.6), (-0.15, -0.78), (0.2, -0.78), (0.44, -0.6), (0.4, -0.05), (0.33, -0.4), (0.12, -0.42),
          (0.0, -0.28), (-0.12, -0.42), (-0.33, -0.4)], hair, s)
    L(c, [(0.05, -0.75), (0.2, -0.5)], s, 2.5, hexc("#4a4070"))
    L(c, [(-0.1, -0.74), (-0.25, -0.5)], s, 2.5, hexc("#4a4070"))
    # crown
    P(c, [(-0.38, -0.66), (-0.36, -0.92), (-0.22, -0.74), (-0.1, -1.0), (0.02, -0.76), (0.15, -1.04), (0.25, -0.76), (0.38, -0.95),
          (0.42, -0.66)], gold, s)
    P(c, [(0.02, -0.85), (0.06, -0.78), (0.02, -0.7), (-0.02, -0.78)], red, s, 2)
    # brows: thick, sharp, angled down to the centre
    ang = expr in ("shout", "angry")
    P(c, [(-0.3, -0.24), (-0.05, -0.16 + (0.04 if ang else 0)), (-0.05, -0.11 + (0.04 if ang else 0)), (-0.28, -0.18)], hair, s, 2)
    P(c, [(0.3, -0.25), (0.06, -0.16 + (0.04 if ang else 0)), (0.06, -0.11 + (0.04 if ang else 0)), (0.28, -0.19)], hair, s, 2)
    lid = 0.45 if expr in ("neutral", "smirk") else 0.15
    eye(c, s, -0.17, -0.03, 0.2, 0.065, hexc("#e0a21c"), 0.3, lid, 0.012)
    eye(c, s, 0.17, -0.03, 0.19, 0.065, hexc("#e0a21c"), 0.3, lid, -0.012)
    # long wedge nose
    P(c, [(0.0, -0.08), (0.08, 0.2), (-0.02, 0.24)], shade, s, 2.5)
    # thin moustache + pointed goatee
    P(c, [(-0.17, 0.36), (-0.05, 0.3), (0.0, 0.32), (0.05, 0.3), (0.17, 0.36), (0.05, 0.34), (0.0, 0.36), (-0.05, 0.34)], hair, s, 1.5)
    P(c, [(-0.04, 0.5), (0.04, 0.5), (0.0, 0.68)], hair, s, 1.5)
    if expr == "shout":
        P(c, [(-0.12, 0.38), (0.12, 0.38), (0.08, 0.5), (-0.08, 0.5)], hexc("#5a0a18"), s)
        P(c, [(-0.11, 0.38), (0.11, 0.38), (0.1, 0.41), (-0.1, 0.41)], (1, 1, 1), s, 1.5)
    else:
        L(c, [(-0.1, 0.42), (0.04, 0.42), (0.13, 0.37)], s, 4)
    _hand_claw(c, s, 0.95, 1.05, hexc("#c98a66"), hexc("#9a5f48"))


def _hand_claw(c, s, x, y, skin, shade):
    c.save()
    c.translate(x, y)
    c.rotate(-0.35)
    P(c, [(-0.12, 0.25), (-0.15, 0.0), (0.12, -0.02), (0.14, 0.24)], skin, s)
    for k, (dx, ln) in enumerate(((-0.12, 0.28), (-0.04, 0.34), (0.04, 0.33), (0.11, 0.26))):
        P(c, [(dx - 0.03, 0.0), (dx - 0.025, -ln), (dx, -ln - 0.06), (dx + 0.03, -ln), (dx + 0.035, 0.0)], skin, s, 2.5)
        P(c, [(dx - 0.02, -ln), (dx, -ln - 0.06), (dx + 0.025, -ln)], hexc("#2a1838"), s, 1.5)
    P(c, [(0.12, 0.12), (0.3, 0.0), (0.32, 0.04), (0.14, 0.2)], skin, s, 2.5)
    P(c, [(-0.15, 0.25), (0.14, 0.24), (0.18, 0.45), (-0.18, 0.45)], hexc("#2a1838"), s)
    c.restore()


# ====================================================================== NILA - heart-shaped face, big almond eyes, long angular hair
def nila(c, s, expr):
    global LID
    skin, shade = hexc("#e0a882"), hexc("#b87a5e")
    LID = shade
    hair, blouse, saree, gold = hexc("#1e1228"), hexc("#3d2fa8"), hexc("#d0203a"), hexc("#f2c552")
    P(c, [(-0.42, -0.45), (0.42, -0.45), (0.55, 0.4), (0.62, 1.35), (0.3, 1.2), (0.0, 1.35), (-0.3, 1.2), (-0.62, 1.35), (-0.55, 0.4)], hair, s)
    P(c, [(-0.85, 1.9), (-0.8, 1.0), (-0.4, 0.82), (0.4, 0.82), (0.8, 1.0), (0.85, 1.9)], blouse, s)
    P(c, [(0.4, 0.82), (0.8, 1.0), (0.4, 1.5), (-0.3, 1.9), (-0.65, 1.9), (0.05, 1.25)], saree, s)
    L(c, [(0.4, 0.82), (0.05, 1.25), (-0.65, 1.9)], s, 6, gold)
    P(c, [(-0.09, 0.42), (0.09, 0.42), (0.12, 0.85), (-0.12, 0.85)], shade, s)
    P(c, [(-0.14, 0.75), (0.0, 0.86), (0.14, 0.75), (0.0, 0.9)], gold, s, 2)
    head = [(-0.34, -0.5), (0.34, -0.5), (0.38, 0.0), (0.26, 0.32), (0.0, 0.58), (-0.26, 0.32), (-0.38, 0.0)]
    P(c, head, skin, s)
    P(c, [(0.34, -0.5), (0.38, 0.0), (0.26, 0.32), (0.0, 0.58), (0.16, 0.2), (0.22, -0.2)], shade, s, line=False)
    # hair: centre part with angular curtains
    P(c, [(0.0, -0.72), (-0.36, -0.62), (-0.45, -0.2), (-0.42, 0.3), (-0.34, -0.05), (-0.25, -0.38), (0.0, -0.5)], hair, s)
    P(c, [(0.0, -0.72), (0.36, -0.62), (0.45, -0.2), (0.42, 0.3), (0.34, -0.05), (0.25, -0.38), (0.0, -0.5)], hair, s)
    L(c, [(-0.15, -0.66), (-0.33, -0.3)], s, 2.5, hexc("#4a3a6a"))
    L(c, [(0.15, -0.66), (0.33, -0.3)], s, 2.5, hexc("#4a3a6a"))
    L(c, [(0.0, -0.72), (0.0, -0.42)], s, 3, gold)
    P(c, [(0.0, -0.44), (0.04, -0.38), (0.0, -0.32), (-0.04, -0.38)], saree, s, 2)
    c.arc(0.0, -0.2, 0.022, 0, TAU)
    c.set_source_rgb(*saree)
    c.fill()
    scared = expr in ("shock", "cry")
    by = -0.02 if scared else 0.0
    P(c, [(-0.28, -0.14 + by), (-0.06, -0.19 + by * 2), (-0.06, -0.16 + by * 2), (-0.27, -0.11 + by)], hair, s, 1.5)
    P(c, [(0.28, -0.14 + by), (0.06, -0.19 + by * 2), (0.06, -0.16 + by * 2), (0.27, -0.11 + by)], hair, s, 1.5)
    eh = 0.09 if scared else 0.075
    pup = 0.2 if expr == "shock" else 0.34
    eye(c, s, -0.16, 0.02, 0.2, eh, hexc("#6a3a22"), pup, 0.0 if scared else 0.2, 0.0, True, (0.0, 0.0))
    eye(c, s, 0.16, 0.02, 0.19, eh, hexc("#6a3a22"), pup, 0.0 if scared else 0.2, 0.0, True, (0.0, 0.0))
    P(c, [(0.01, 0.06), (0.05, 0.22), (-0.02, 0.24)], shade, s, 2)
    c.arc(-0.06, 0.22, 0.03, 0.3, TAU - 1.2)
    c.set_source_rgb(*gold)
    c.set_line_width(3 / s)
    c.stroke()
    if expr == "shock":
        P(c, [(-0.04, 0.34), (0.04, 0.34), (0.05, 0.44), (-0.05, 0.44)], hexc("#5a0a18"), s)
        for k in range(3):                                            # fear lines on the forehead
            L(c, [(-0.15 + k * 0.1, -0.42), (-0.15 + k * 0.1, -0.3)], s, 3, hexc("#5a4a8a"))
    elif expr == "cry":
        P(c, [(-0.08, 0.38), (0.08, 0.38), (0.05, 0.42), (-0.05, 0.42)], hexc("#5a0a18"), s)
        for sd in (-1, 1):
            P(c, [(sd * 0.13, 0.08), (sd * 0.19, 0.08), (sd * 0.2, 0.45), (sd * 0.14, 0.42)], hexc("#7fc8ff"), s, 2)
    else:
        P(c, [(-0.08, 0.35), (0.0, 0.33), (0.08, 0.35), (0.0, 0.39)], hexc("#b0303a"), s, 2)
    if scared:                                                        # hands raised to her chest
        for sd in (-1, 1):
            P(c, [(sd * 0.1, 1.05), (sd * 0.3, 1.0), (sd * 0.32, 1.18), (sd * 0.12, 1.22)], skin, s)
            for k in range(3):
                L(c, [(sd * (0.14 + k * 0.05), 1.03), (sd * (0.14 + k * 0.05), 1.16)], s, 2)


# ====================================================================== ARJUN - square jaw teen, big angular spikes, big grin
def arjun(c, s, expr):
    global LID
    skin, shade = hexc("#c98660"), hexc("#9a5c42")
    LID = shade
    hair, kurta, gold, red = hexc("#1e1410"), hexc("#c0392b"), hexc("#f1c40f"), hexc("#e0102a")
    P(c, [(-0.95, 1.9), (-0.9, 1.05), (-0.42, 0.85), (0.42, 0.85), (0.9, 1.05), (0.95, 1.9)], kurta, s)
    P(c, [(0.42, 0.85), (0.9, 1.05), (0.95, 1.9), (0.5, 1.9)], hexc("#8e2a20"), s, line=False)
    L(c, [(0.0, 0.88), (0.0, 1.9)], s, 3)
    for k in range(3):
        c.arc(0.0, 1.0 + k * 0.16, 0.025, 0, TAU)
        c.set_source_rgb(*gold)
        c.fill()
    P(c, [(-0.13, 0.42), (0.13, 0.42), (0.16, 0.88), (-0.16, 0.88)], shade, s)
    L(c, [(-0.14, 0.62), (0.0, 0.72), (0.14, 0.62)], s, 4, red)
    head = [(-0.4, -0.45), (0.4, -0.47), (0.44, 0.05), (0.38, 0.36), (0.18, 0.55), (-0.18, 0.55), (-0.38, 0.36), (-0.44, 0.05)]
    P(c, head, skin, s)
    P(c, [(0.4, -0.47), (0.44, 0.05), (0.38, 0.36), (0.18, 0.55), (0.12, 0.4), (0.26, 0.0)], shade, s, line=False)
    for sd in (-1, 1):
        P(c, [(sd * 0.43, -0.08), (sd * 0.56, -0.12), (sd * 0.55, 0.12), (sd * 0.42, 0.16)], skin, s)
    # big angular spikes
    spikes = [(-0.5, -0.05), (-0.62, -0.42), (-0.42, -0.4), (-0.52, -0.82), (-0.24, -0.6), (-0.2, -1.0), (0.02, -0.66),
              (0.14, -1.05), (0.24, -0.66), (0.5, -0.92), (0.44, -0.52), (0.66, -0.5), (0.5, -0.05), (0.38, -0.3), (0.26, -0.18),
              (0.18, -0.36), (0.05, -0.2), (-0.06, -0.38), (-0.18, -0.2), (-0.28, -0.36), (-0.38, -0.2)]
    P(c, spikes, hair, s)
    for a, b in (((-0.2, -0.9), (-0.15, -0.6)), ((0.12, -0.95), (0.1, -0.62)), ((0.44, -0.82), (0.32, -0.6))):
        L(c, [a, b], s, 2.5, hexc("#5a3e30"))
    ang = expr in ("angry", "shout", "determined")
    for sd in (-1, 1):
        P(c, [(sd * 0.32, -0.2), (sd * 0.05, -0.12 + (0.05 if ang else 0)), (sd * 0.05, -0.05 + (0.05 if ang else 0)),
              (sd * 0.3, -0.12)], hair, s, 2)
    eye(c, s, -0.17, 0.04, 0.2, 0.08, hexc("#5a3218"), 0.32, 0.15 if ang else 0.05, 0.0, False, (0.1, 0.05))
    eye(c, s, 0.17, 0.04, 0.2, 0.08, hexc("#5a3218"), 0.32, 0.15 if ang else 0.05, 0.0, False, (0.1, 0.05))
    P(c, [(0.02, 0.05), (0.12, 0.25), (-0.04, 0.27)], shade, s, 2.5)
    if expr in ("smile", "neutral", "shout"):
        big = expr == "shout"
        mouth = [(-0.22, 0.34), (0.22, 0.34), (0.15, 0.52 if big else 0.46), (-0.15, 0.52 if big else 0.46)]
        P(c, mouth, hexc("#5a0a18"), s)
        P(c, [(-0.21, 0.34), (0.21, 0.34), (0.19, 0.39), (-0.19, 0.39)], (1, 1, 1), s, 2)
        P(c, [(-0.1, 0.48 if big else 0.43), (0.1, 0.48 if big else 0.43), (0.06, 0.51 if big else 0.455), (-0.06, 0.51 if big else 0.455)],
          hexc("#d05a60"), s, line=False)
    else:
        P(c, [(-0.15, 0.38), (0.15, 0.38), (0.15, 0.44), (-0.15, 0.44)], (1, 1, 1), s, 3)
        for k in range(-2, 3):
            L(c, [(k * 0.05, 0.38), (k * 0.05, 0.44)], s, 2)
    # fist pump
    P(c, [(-0.95, 1.05), (-1.15, 0.6), (-1.0, 0.52), (-0.82, 0.95)], kurta, s)
    P(c, [(-1.22, 0.62), (-1.24, 0.38), (-0.98, 0.34), (-0.96, 0.58)], skin, s)
    for k in range(3):
        L(c, [(-1.2 + k * 0.07, 0.38), (-1.2 + k * 0.07, 0.48)], s, 2.5)


# ====================================================================== AGNI - wiry, flame hair, sharp grin
def agni(c, s, expr):
    global LID
    skin, shade = hexc("#b8784e"), hexc("#8a5236")
    LID = shade
    hair, tip, jacket, inner = hexc("#2a1410"), hexc("#ff7a1a"), hexc("#e8560e"), hexc("#ffd23f")
    P(c, [(-0.85, 1.9), (-0.8, 1.0), (-0.36, 0.8), (0.36, 0.8), (0.8, 1.0), (0.85, 1.9)], jacket, s)
    P(c, [(-0.16, 0.8), (0.16, 0.8), (0.24, 1.9), (-0.24, 1.9)], inner, s)
    P(c, [(-0.1, 0.4), (0.1, 0.4), (0.12, 0.82), (-0.12, 0.82)], shade, s)
    head = [(-0.35, -0.5), (0.35, -0.5), (0.4, 0.0), (0.34, 0.3), (0.08, 0.58), (-0.08, 0.58), (-0.34, 0.3), (-0.4, 0.0)]
    P(c, head, skin, s)
    P(c, [(0.35, -0.5), (0.4, 0.0), (0.34, 0.3), (0.08, 0.58), (0.1, 0.4), (0.22, 0.0)], shade, s, line=False)
    for sd in (-1, 1):
        P(c, [(sd * 0.39, -0.08), (sd * 0.52, -0.16), (sd * 0.5, 0.1), (sd * 0.38, 0.14)], skin, s)
    flames = [(-0.45, -0.1), (-0.6, -0.6), (-0.4, -0.5), (-0.45, -1.0), (-0.2, -0.7), (-0.1, -1.25), (0.08, -0.72), (0.22, -1.15),
              (0.3, -0.66), (0.55, -0.95), (0.45, -0.5), (0.6, -0.42), (0.45, -0.1), (0.3, -0.3), (0.1, -0.22), (-0.05, -0.36),
              (-0.2, -0.22), (-0.32, -0.34)]
    g = cairo.LinearGradient(0, -0.25, 0, -1.2)
    g.add_color_stop_rgb(0, *hair)
    g.add_color_stop_rgb(0.45, *hexc("#a8320c"))
    g.add_color_stop_rgb(1, *tip)
    P(c, flames, g, s)
    ang = expr in ("shout", "angry")
    for sd in (-1, 1):
        P(c, [(sd * 0.3, -0.2), (sd * 0.05, -0.12 + (0.05 if ang else 0)), (sd * 0.05, -0.06 + (0.05 if ang else 0)),
              (sd * 0.28, -0.13)], hair, s, 2)
    eye(c, s, -0.16, 0.03, 0.19, 0.07, hexc("#d0581a"), 0.3, 0.25, 0.01, False, (0.15, 0.0))
    eye(c, s, 0.16, 0.03, 0.18, 0.07, hexc("#d0581a"), 0.3, 0.25, -0.01, False, (0.15, 0.0))
    P(c, [(0.02, 0.04), (0.1, 0.24), (-0.03, 0.26)], shade, s, 2.5)
    if expr == "shout":
        P(c, [(-0.2, 0.32), (0.2, 0.3), (0.12, 0.54), (-0.12, 0.54)], hexc("#5a0a18"), s)
        P(c, [(-0.19, 0.32), (0.19, 0.3), (0.18, 0.36), (-0.18, 0.37)], (1, 1, 1), s, 2)
    else:                                                              # sharp lopsided grin
        P(c, [(-0.2, 0.35), (0.22, 0.28), (0.14, 0.44), (-0.1, 0.44)], hexc("#5a0a18"), s)
        P(c, [(-0.19, 0.35), (0.21, 0.29), (0.19, 0.34), (-0.17, 0.39)], (1, 1, 1), s, 2)
    # pointing hand
    P(c, [(0.8, 1.05), (1.05, 0.7), (1.15, 0.78), (0.92, 1.12)], jacket, s)
    P(c, [(1.02, 0.66), (1.18, 0.6), (1.22, 0.78), (1.1, 0.82)], skin, s)
    P(c, [(1.16, 0.62), (1.42, 0.5), (1.44, 0.56), (1.2, 0.68)], skin, s, 2.5)


# ====================================================================== SHANKAR - burly blacksmith, huge moustache (bonus for range)
def shankar(c, s, expr):
    global LID
    skin, shade = hexc("#a8693f"), hexc("#7a4a2c")
    LID = shade
    hair, vest = hexc("#1a1210"), hexc("#5a3a22")
    P(c, [(-1.15, 1.9), (-1.1, 1.0), (-0.5, 0.78), (0.5, 0.78), (1.1, 1.0), (1.15, 1.9)], skin, s)
    P(c, [(-1.15, 1.9), (-1.1, 1.0), (-0.5, 0.78), (-0.3, 1.9)], vest, s)
    P(c, [(1.15, 1.9), (1.1, 1.0), (0.5, 0.78), (0.3, 1.9)], vest, s)
    head = [(-0.42, -0.45), (0.42, -0.45), (0.5, 0.05), (0.48, 0.4), (0.25, 0.62), (-0.25, 0.62), (-0.48, 0.4), (-0.5, 0.05)]
    P(c, [(-0.2, 0.4), (0.2, 0.4), (0.3, 0.85), (-0.3, 0.85)], shade, s)
    P(c, head, skin, s)
    P(c, [(0.42, -0.45), (0.5, 0.05), (0.48, 0.4), (0.25, 0.62), (0.2, 0.4), (0.3, 0.0)], shade, s, line=False)
    P(c, [(-0.46, -0.1), (-0.48, -0.55), (-0.2, -0.68), (0.25, -0.68), (0.48, -0.55), (0.46, -0.1), (0.36, -0.38), (-0.36, -0.38)], hair, s)
    for sd in (-1, 1):
        P(c, [(sd * 0.36, -0.22), (sd * 0.05, -0.18), (sd * 0.05, -0.1), (sd * 0.34, -0.12)], hair, s, 2)
    eye(c, s, -0.18, 0.02, 0.18, 0.06, None, 0.4, 0.35, 0.0, False, (0.1, 0.1))
    eye(c, s, 0.18, 0.02, 0.17, 0.06, None, 0.4, 0.35, 0.0, False, (0.1, 0.1))
    P(c, [(-0.04, 0.0), (0.12, 0.24), (0.04, 0.3), (-0.1, 0.28)], shade, s, 2.5)
    P(c, [(-0.38, 0.4), (-0.25, 0.3), (0.0, 0.33), (0.25, 0.3), (0.38, 0.4), (0.3, 0.46), (0.15, 0.4), (0.0, 0.43), (-0.15, 0.4),
          (-0.3, 0.46)], hair, s, 2)
    for k in range(14):
        xx = -0.35 + k * 0.05
        L(c, [(xx, 0.5 + (k % 2) * 0.03), (xx + 0.01, 0.53 + (k % 2) * 0.03)], s, 2.5, (0.3, 0.2, 0.15))
