"""KOREAN (manhwa) humans - brand-new rig. Slim V-line faces, long almond eyes with a double-lid line, straight
soft brows, small lips, long necks, and SMOOTH layered Korean hairstyles (comma bangs, curtain middle part,
see-through air bangs, two-block). Two render styles share the same people:
    style="ink"   -> black-and-white manga ink + screentone (bust cards)
    style="color" -> clean manga linework + flat colour, full body, ~7-head proportions
"""
import math

import cairo

TAU = 2 * math.pi
INK = (0.08, 0.07, 0.09)
LINE = (0.17, 0.11, 0.1)       # warm dark line for the colour style


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


class Pen:
    def __init__(self, c, x, y, k, style):
        self.c, self.x, self.y, self.k, self.style = c, x, y, k, style
        self.line = INK if style == "ink" else LINE

    def P(self, px, py):
        return (self.x + px * self.k, self.y + py * self.k)

    def path(self, pts, close=True):
        c = self.c
        c.move_to(*self.P(*pts[0][:2]))
        for p in pts[1:]:
            if len(p) == 6:
                c.curve_to(*self.P(p[0], p[1]), *self.P(p[2], p[3]), *self.P(p[4], p[5]))
            else:
                c.line_to(*self.P(*p))
        if close:
            c.close_path()

    def shape(self, pts, fill, lw=2.6, line=True):
        self.path(pts)
        if fill is not None:
            self.c.set_source_rgb(*fill)
            self.c.fill_preserve() if line else self.c.fill()
        if line:
            self.c.set_source_rgb(*self.line)
            self.c.set_line_width(lw * max(0.55, self.k))
            self.c.stroke()
        else:
            self.c.new_path()

    def stroke(self, pts, lw=2.4, col=None):
        self.path(pts, close=False)
        self.c.set_source_rgb(*(col or self.line))
        self.c.set_line_width(lw * max(0.55, self.k))
        self.c.stroke()

    def dot(self, x, y, r, col):
        self.c.arc(*self.P(x, y), r * self.k, 0, TAU)
        self.c.set_source_rgb(*col)
        self.c.fill()


# ====================================================================== people
PEOPLE = {
    "arjun": dict(name="Arjun", role="The hidden prince", hair="comma", skin="#f1c7a8", hair_col="#1c1a24", hair_hi="#4a4e6a",
                  iris="#3a2418", fem=False, brow="straight", mouth="soft", outfit="coat", c1="#1f2a44", c2="#f3f0ea",
                  c3="#b0182a", thread=True),
    "raktaasur": dict(name="Raktaasur", role="The demon king", hair="curtain", skin="#ecc0a2", hair_col="#101014", hair_hi="#3a3a52",
                      iris="#c9921a", fem=False, brow="sharp", mouth="smirk", outfit="king", c1="#141218", c2="#c9a23a",
                      c3="#7a0c1e", circlet=True, sharp=True),
    "nila": dict(name="Queen Nila", role="The lost queen", hair="air_bangs", skin="#f6d2b8", hair_col="#1a1418", hair_hi="#5a4660",
                 iris="#3a2420", fem=True, brow="soft", mouth="lips", outfit="gown", c1="#2b3a8a", c2="#e2c16a", c3="#b8203a",
                 tikka=True),
    "guru": dict(name="Guru Vishwa", role="The one who knows", hair="elder", skin="#e2b494", hair_col="#e9e6e0", hair_hi="#ffffff",
                 iris="#2a2220", fem=False, brow="elder", mouth="soft", outfit="robe", c1="#f1ece2", c2="#d9822b", c3="#7a4a2a",
                 old=True),
    # ---------------- GUARDIANS OF THE LAST LIGHT
    "agni": dict(name="Agni", role="Lord of fire", hair="upswept", skin="#e9b892", hair_col="#1d1412", hair_hi="#ff7a1a",
                 iris="#7a3612", fem=False, brow="sharp", mouth="smirk", outfit="bomber", c1="#e8601c", c2="#1c1a20", c3="#ffd23f"),
    "vajra": dict(name="Vajra", role="The lightning", hair="perm", skin="#f0c6a6", hair_col="#241c1c", hair_hi="#7fd4ff",
                  iris="#2a3a52", fem=False, brow="straight", mouth="soft", outfit="hoodie", c1="#2f6fd0", c2="#e9f2ff", c3="#ffe14a"),
    "varuna": dict(name="Varuna", role="Master of storms", hair="c_curl", skin="#f5d0b5", hair_col="#16222a", hair_hi="#2ee6c8",
                   iris="#1f5a5a", fem=True, brow="soft", mouth="lips", outfit="trench", c1="#11706f", c2="#e8f7f4", c3="#0b3d40"),
    "bhumi": dict(name="Bhumi", role="The unbreakable", hair="crop", skin="#d9a27c", hair_col="#1a1410", hair_hi="#8bd450",
                  iris="#3a2a1a", fem=False, brow="straight", mouth="soft", outfit="utility", c1="#4f6b2a", c2="#e8dcc0", c3="#6b4a2a",
                  beard=True, build=1.22),
}

# walker / full-body outfit table: top colour key, outer layer colour key, outer length (None = no outer layer)
OUTFIT = {"coat": ("c2", "c1", 980), "king": ("c3", "c1", 1090), "bomber": ("c2", "c1", 640), "hoodie": ("c1", None, None),
          "trench": ("c2", "c1", 1060), "utility": ("c2", "c1", 660)}


# ---------------------------------------------------------------------- face
def face(p, cs):
    st, fem = p.style, cs["fem"]
    skin = hexc(cs["skin"]) if st == "color" else (1, 1, 1)
    shade = mix(skin, (0.85, 0.55, 0.5), 0.35) if st == "color" else (0.82, 0.82, 0.84)
    w = 54 if fem else 57
    # long slim neck + chin shadow
    p.shape([(-20, 80), (20, 80), (22, 168), (-22, 168)], skin, 2.2)
    p.shape([(-20, 92), (0, 112), (20, 92), (21, 120), (-21, 120)], shade, line=False)
    # ears (mostly hidden by hair later)
    for sd in (-1, 1):
        p.shape([(sd * w, -6), (sd * (w + 9), -12, sd * (w + 12), 12, sd * (w + 7), 24), (sd * (w + 2), 32, sd * w, 28, sd * w, 28)], skin, 2.0)
    # V-line face
    outline = [(-w, -64), (-w - 2, 4), (-w + 3, 40, -34, 78, -12, 100), (0, 106), (12, 100, 34, 78, w - 3, 40), (w + 2, 4), (w, -64)]
    p.shape(outline, skin, 2.6)
    if st == "color":                                                     # soft cheek blush + side shade
        for sd in (-1, 1):
            c = p.c
            cx, cy = p.P(sd * 32, 40)
            g = cairo.RadialGradient(cx, cy, 0, cx, cy, 20 * p.k)
            g.add_color_stop_rgba(0, 1.0, 0.55, 0.55, 0.35 if fem else 0.18)
            g.add_color_stop_rgba(1, 1.0, 0.55, 0.55, 0)
            c.set_source(g)
            c.arc(cx, cy, 20 * p.k, 0, TAU)
            c.fill()
    if cs.get("old"):
        for k in range(2):
            p.stroke([(-26, -46 + k * 8), (-8, -49 + k * 8, 8, -49 + k * 8, 26, -46 + k * 8)], 1.2)
        for sd in (-1, 1):
            p.stroke([(sd * 12, 44), (sd * 20, 54, sd * 20, 62, sd * 18, 70)], 1.2)


def eyes(p, cs, expr):
    st = p.style
    iris = hexc(cs["iris"]) if st == "color" else (0.35, 0.35, 0.37)
    sharp, fem, old = cs.get("sharp"), cs["fem"], cs.get("old")
    for sd in (-1, 1):
        ex, ey = sd * 25, 10
        w = 34
        h = 7.5 if sharp else (10 if fem else 8.5)
        if old:
            h = 6
        inner, outer = (ex - sd * w / 2, ey + 2), (ex + sd * w / 2, ey - (4 if (sharp or fem) else 1.5))
        white = [inner, (inner[0] + sd * w * 0.25, ey - h, outer[0] - sd * w * 0.25, ey - h * 1.05, *outer),
                 (outer[0] - sd * w * 0.25, ey + h * 0.85, inner[0] + sd * w * 0.3, ey + h * 0.8, *inner)]
        p.shape(white, (1, 1, 1), line=False)
        c = p.c
        c.save()
        p.path(white)
        c.clip()
        ir = h * 1.0
        ix, iy = ex + sd * 1.0, ey + 0.5
        p.dot(ix, iy, ir, iris)
        if st == "color":                                                  # lighter lower iris
            p.dot(ix, iy + ir * 0.35, ir * 0.6, mix(iris, (1, 0.9, 0.75), 0.35))
        p.dot(ix, iy, ir * 0.48, INK)
        p.dot(ix - ir * 0.35, iy - ir * 0.38, ir * 0.26, (1, 1, 1))
        p.dot(ix + ir * 0.4, iy + ir * 0.35, ir * 0.12, (1, 1, 1))
        p.shape([(ex - w, ey - h - 3), (ex + w, ey - h - 3), (ex + w, ey - h * 0.35), (ex - w, ey - h * 0.35)],
                (0.55, 0.5, 0.55) if st == "ink" else mix(hexc(cs["skin"]), (0.4, 0.25, 0.3), 0.45), line=False)
        c.restore()
        # upper lash line (thick, longer at the outer corner) + thin double-eyelid line + light lower lid
        p.stroke([inner, (inner[0] + sd * w * 0.25, ey - h - 1, outer[0] - sd * w * 0.25, ey - h * 1.05 - 1, outer[0] + sd * 3, outer[1] - 1)],
                 3.6 if not old else 2.6)
        p.stroke([(inner[0] + sd * 6, ey - h - 3), (inner[0] + sd * w * 0.4, ey - h - 7, outer[0] - sd * 8, ey - h - 7, outer[0] - sd * 1, outer[1] - 5)], 1.2)
        p.stroke([(outer[0] - sd * 2, outer[1] + 2), (outer[0] - sd * w * 0.3, ey + h * 0.85, inner[0] + sd * w * 0.4, ey + h * 0.85,
                   inner[0] + sd * w * 0.2, ey + h * 0.6)], 1.1)
        if fem:
            p.stroke([(outer[0], outer[1] - 1), (outer[0] + sd * 6, outer[1] - 6)], 2.0)
            p.stroke([(outer[0] - sd * 4, outer[1] - 3), (outer[0] + sd * 2, outer[1] - 9)], 1.6)


def brows(p, cs):
    kind = cs["brow"]
    col = hexc(cs["hair_col"]) if p.style == "color" else INK
    if kind == "elder":
        col = (0.6, 0.58, 0.56)
    for sd in (-1, 1):
        if kind == "sharp":
            pts = [(sd * 10, -12), (sd * 26, -18, sd * 38, -20, sd * 46, -17), (sd * 45, -14), (sd * 36, -16, sd * 24, -14, sd * 10, -8)]
        elif kind == "soft":
            pts = [(sd * 12, -15), (sd * 26, -19, sd * 38, -19, sd * 45, -15), (sd * 44, -13), (sd * 36, -16, sd * 24, -16, sd * 12, -12)]
        elif kind == "elder":
            pts = [(sd * 10, -14), (sd * 26, -18, sd * 40, -16, sd * 50, -8), (sd * 48, -6), (sd * 38, -12, sd * 24, -12, sd * 10, -10)]
        else:  # straight
            pts = [(sd * 10, -14), (sd * 26, -17, sd * 38, -17, sd * 46, -14), (sd * 45, -11), (sd * 36, -13, sd * 24, -12, sd * 10, -9)]
        p.shape(pts, col, line=False)


def nose_mouth(p, cs):
    p.stroke([(4, 22), (6, 36), (3, 44)], 1.8)                               # slim bridge shadow line
    p.stroke([(-4, 46), (0, 48), (4, 46)], 1.6)
    m = cs["mouth"]
    lip = mix(hexc(cs["skin"]), (0.85, 0.35, 0.4), 0.5) if p.style == "color" else (0.6, 0.6, 0.62)
    if m == "lips":
        p.shape([(-11, 64), (-4, 60), (0, 62), (4, 60), (11, 64), (5, 70, -5, 70, -11, 64)], lip, line=False)
        p.stroke([(-12, 64), (-4, 65, 4, 65, 12, 64)], 1.8)
    elif m == "smirk":
        p.stroke([(-10, 65), (-2, 67, 6, 66, 13, 60)], 2.2)
        p.shape([(-6, 68), (4, 68), (0, 71)], lip, line=False)
    else:
        p.stroke([(-9, 64), (-3, 66, 3, 66, 9, 64)], 2.0)
        p.shape([(-5, 67), (5, 67), (0, 70)], lip, line=False)


# ---------------------------------------------------------------------- Korean hairstyles
def hair_cols(p, cs):
    if p.style == "ink":
        base = INK if cs["hair"] != "elder" else (1, 1, 1)
        return base, (1, 1, 1) if cs["hair"] != "elder" else (0.82, 0.82, 0.84), (0.3, 0.3, 0.32)
    base = hexc(cs["hair_col"])
    return base, mix(base, hexc(cs["hair_hi"]), 0.5), mix(base, (0, 0, 0), 0.4)


def shine(p, pts, col):
    p.shape(pts, col, line=False)


def hair_back(p, cs):
    base, hi, dark = hair_cols(p, cs)
    st = cs["hair"]
    if st == "air_bangs":                                                   # long straight, softly waved ends
        p.shape([(-62, -60), (-80, 40, -78, 150, -86, 230), (-60, 250, -30, 240, 0, 246), (30, 240, 60, 250, 86, 230),
                 (78, 150, 80, 40, 62, -60)], base)
    elif st == "curtain":                                                   # nape-length layers behind
        p.shape([(-66, -50), (-76, 30, -74, 90, -66, 130), (-30, 150, 30, 150, 66, 130), (74, 90, 76, 30, 66, -50)], base)
    elif st == "c_curl":                                                    # long waves ending in an inward C-curl
        p.shape([(-62, -60), (-82, 40, -76, 140, -84, 200), (-90, 236, -56, 250, -40, 226), (-20, 236, 20, 236, 40, 226),
                 (56, 250, 90, 236, 84, 200), (76, 140, 82, 40, 62, -60)], base)
    elif st == "elder":                                                     # long white hair down the back
        p.shape([(-62, -40), (-74, 50, -66, 150, -36, 230), (-10, 244, 10, 244, 36, 230), (66, 150, 74, 50, 62, -40)], base)
        for k in range(-3, 4):
            p.stroke([(k * 18, 0), (k * 20, 100, k * 21, 160, k * 19, 216)], 1.0, (0.7, 0.7, 0.72))


def hair_front(p, cs):
    base, hi, dark = hair_cols(p, cs)
    st = cs["hair"]
    if st == "comma":
        # two-block: short faded sides, full rounded top, bangs swept to one side ending in a comma curl
        p.shape([(-60, -10), (-64, -50), (-56, -60), (-50, -30), (-52, 0)], dark if p.style == "color" else (0.45, 0.45, 0.47), 1.6)
        p.shape([(60, -10), (64, -50), (56, -60), (50, -30), (52, 0)], dark if p.style == "color" else (0.45, 0.45, 0.47), 1.6)
        top = [(-62, -46), (-70, -100, -30, -130, 10, -128), (52, -126, 72, -96, 64, -46),
               (58, -30), (52, -50, 44, -40, 40, -14),                       # right side lock falling past the brow
               (38, -2, 26, 2, 22, -10),                                   # the comma curl
               (28, -12, 34, -20, 30, -34),
               (18, -36, 6, -40, -8, -40),
               (-24, -42, -40, -46, -50, -56),
               (-56, -52, -60, -50, -62, -46)]
        p.shape(top, base, 2.6)
        for a, b in (((-30, -120), (10, -46)), ((0, -124), (32, -40)), ((24, -122), (46, -50))):     # lock separations
            p.stroke([a, (a[0] + 10, a[1] + 30, b[0] - 14, b[1] - 28, *b)], 1.6, hi if p.style == "ink" else mix(base, (0, 0, 0), 0.5))
        shine(p, [(-40, -100), (-28, -112, -14, -117, -2, -118), (-4, -112), (-16, -110, -28, -104, -38, -94)], hi)
        shine(p, [(10, -118), (22, -117, 34, -112, 44, -104), (40, -100), (30, -106, 20, -110, 10, -112)], hi)
    elif st == "curtain":
        # middle part, long curtain bangs curving outward past the cheekbones, layered and flicked at the ends
        cap = [(-60, -40), (-66, -100, -30, -128, 0, -124), (30, -128, 66, -100, 60, -40)]
        p.shape(cap + [(40, -80, 10, -88, 0, -96), (-10, -88, -40, -80, -60, -40)], base, 2.6)
        for sd in (-1, 1):
            p.shape([(0, -98), (sd * 30, -88, sd * 54, -60, sd * 58, -10), (sd * 62, 40, sd * 70, 70, sd * 80, 86),
                     (sd * 66, 84), (sd * 54, 60, sd * 48, 30, sd * 44, -4), (sd * 40, -40, sd * 22, -70, 0, -80)], base, 2.4)
            p.stroke([(sd * 8, -88), (sd * 34, -70, sd * 46, -30, sd * 52, 30)], 1.4, hi if p.style == "ink" else mix(base, (0, 0, 0), 0.5))
        shine(p, [(-48, -92), (-30, -112, -12, -118, -4, -116), (-6, -108), (-16, -108, -32, -100, -44, -84)], hi)
        shine(p, [(48, -92), (30, -112, 12, -118, 4, -116), (6, -108), (16, -108, 32, -100, 44, -84)], hi)
    elif st == "air_bangs":
        cap = [(-62, -30), (-68, -100, -30, -128, 0, -126), (30, -128, 68, -100, 62, -30)]
        p.shape(cap + [(50, -60, 30, -70, 0, -70), (-30, -70, -50, -60, -62, -30)], base, 2.6)
        # see-through bangs: thin separated wisps over the forehead
        for k, x0 in enumerate((-44, -30, -16, -2, 12, 26, 40)):
            tip = -30 + (k % 3) * 5
            bend = -6 if x0 < 0 else 6
            p.shape([(x0 - 8, -74), (x0 - 6, -56, x0 + bend - 2, -44, x0 + bend, tip), (x0 + bend + 1, tip + 1),
                     (x0 + bend + 4, -46, x0 + 8, -58, x0 + 8, -74)], base, 1.3)
        for sd in (-1, 1):                                                  # face-framing side locks
            p.shape([(sd * 56, -50), (sd * 62, 20, sd * 58, 90, sd * 70, 150), (sd * 54, 150), (sd * 46, 80, sd * 50, 10, sd * 48, -40)], base, 2.2)
        shine(p, [(-46, -96), (-34, -110, -20, -116, -8, -118), (-10, -112), (-22, -110, -34, -104, -44, -90)], hi)
        shine(p, [(8, -118), (20, -116, 34, -110, 46, -96), (44, -90), (34, -104, 22, -110, 10, -112)], hi)
        for sd in (-1, 1):
            p.stroke([(sd * 58, 0), (sd * 66, 80, sd * 66, 150, sd * 76, 220)], 1.4, hi if p.style == "ink" else mix(base, (1, 1, 1), 0.2))
    elif st == "upswept":
        # textured hair swept UP and back off the forehead (k-pop "up" style), fiery tips, two loose strands
        up = [(-60, -40), (-70, -100, -50, -150, -10, -168), (30, -182, 70, -160, 66, -110), (64, -80, 64, -60, 60, -40),
              (44, -64, 20, -74, 0, -76), (-20, -74, -44, -66, -60, -40)]
        p.shape(up, base, 2.6)
        for a, b in (((-36, -84), (-24, -156)), ((-8, -80), (12, -170)), ((22, -78), (48, -156))):
            p.stroke([a, (a[0] + 4, a[1] - 40, b[0] - 10, b[1] + 30, *b)], 1.6, hi if p.style == "ink" else mix(base, (0, 0, 0), 0.4))
        shine(p, [(-20, -164), (10, -180, 40, -176, 58, -150), (52, -144), (34, -164, 8, -168, -16, -156)], hi)
        p.shape([(-6, -76), (-14, -50, -8, -36, -18, -20), (-14, -20), (-2, -38, -6, -54, 2, -76)], base, 1.4)      # loose strands
        p.shape([(10, -76), (14, -54, 8, -44, 14, -30), (18, -31), (14, -46, 20, -56, 16, -76)], base, 1.4)
    elif st == "perm":
        # Korean shadow-perm: soft fluffy curls falling over the forehead
        p.shape([(-62, -30), (-70, -100, -30, -130, 0, -128), (30, -130, 70, -100, 62, -30), (40, -60, -40, -60, -62, -30)], base, 2.6)
        for k, x0 in enumerate((-50, -30, -10, 10, 30, 50)):
            cy = -46 + (k % 2) * 6
            c = p.c
            c.arc(*p.P(x0, cy), 15 * p.k, 0, TAU)
            c.set_source_rgb(*base)
            c.fill_preserve()
            c.set_source_rgb(*p.line)
            c.set_line_width(1.6 * max(0.55, p.k))
            c.stroke()
            p.stroke([(x0 - 6, cy + 2), (x0, cy + 8, x0 + 6, cy + 4, x0 + 4, cy - 4)], 1.2, hi if p.style == "ink" else mix(base, (1, 1, 1), 0.25))
        for sd in (-1, 1):
            for k in range(2):
                c.arc(*p.P(sd * (60 + k * 4), -10 + k * 26), 13 * p.k, 0, TAU)
                c.set_source_rgb(*base)
                c.fill_preserve()
                c.set_source_rgb(*p.line)
                c.stroke()
        shine(p, [(-40, -100), (-20, -116, 20, -116, 40, -100), (36, -94), (18, -108, -18, -108, -36, -94)], hi)
    elif st == "c_curl":
        cap = [(-62, -30), (-68, -100, -30, -128, 0, -126), (30, -128, 68, -100, 62, -30)]
        p.shape(cap + [(54, -60, 40, -76, 20, -80), (-30, -80, -54, -60, -62, -30)], base, 2.6)
        # deep side part, fringe sweeping across the forehead
        p.shape([(26, -124), (-10, -118, -50, -90, -60, -40), (-62, 10), (-46, -30, -30, -60, -6, -64), (14, -70, 22, -96, 26, -124)], base, 2.2)
        for sd in (-1, 1):
            p.shape([(sd * 56, -50), (sd * 64, 40, sd * 58, 120, sd * 74, 176), (sd * 80, 200, sd * 60, 214, sd * 50, 196),
                     (sd * 46, 120, sd * 50, 30, sd * 48, -40)], base, 2.2)
        shine(p, [(-44, -92), (-26, -112, -6, -118, 14, -118), (12, -110), (-6, -110, -24, -104, -40, -86)], hi)
    elif st == "crop":
        # short textured crop with a straight fringe
        p.shape([(-62, -30), (-68, -96, -34, -122, 0, -122), (34, -122, 68, -96, 62, -30), (56, -56), (40, -68), (30, -60), (16, -70),
                 (2, -62), (-12, -70), (-26, -60), (-40, -68), (-56, -56)], base, 2.6)
        shine(p, [(-40, -100), (-16, -112, 16, -112, 40, -100), (36, -94), (16, -104, -16, -104, -36, -94)], hi)
    elif st == "elder":
        p.shape([(-60, -40), (-64, -100, -30, -124, 0, -124), (30, -124, 64, -100, 60, -40), (40, -66, 0, -72, -40, -66)], base, 2.4)
        p.shape([(-16, -126), (-20, -158, 20, -158, 16, -126)], base, 2.2)                 # topknot
        p.stroke([(-34, -146), (34, -138)], 3.0, hexc("#7a4a2a") if p.style == "color" else INK)   # hairpin
        for k in range(-2, 3):
            p.stroke([(k * 14, -118), (k * 16, -90, k * 20, -70, k * 24, -62)], 1.0, (0.7, 0.7, 0.72))


def beard_elder(p, cs):
    base, hi, dark = hair_cols(p, cs)
    p.shape([(-30, 56), (-14, 50), (0, 54), (14, 50), (30, 56), (20, 62), (0, 60), (-20, 62)], base, 1.8)      # moustache
    p.shape([(-22, 74), (-26, 120, -14, 170, 0, 200), (14, 170, 26, 120, 22, 74), (10, 80, -10, 80, -22, 74)], base, 2.0)
    for k in range(-2, 3):
        p.stroke([(k * 7, 84), (k * 8, 130, k * 6, 170, k * 2, 196)], 1.0, (0.7, 0.7, 0.72))


def accessories(p, cs):
    gold = hexc(cs["c2"]) if p.style == "color" else (1, 1, 1)
    if cs.get("circlet"):
        p.shape([(-62, -76), (-30, -90, 30, -90, 62, -76), (62, -72), (30, -86, -30, -86, -62, -72)], gold, 1.6)
        p.shape([(0, -100), (8, -88), (0, -76), (-8, -88)], hexc("#a3122a") if p.style == "color" else INK, 1.8)
    if cs.get("tikka"):
        p.stroke([(0, -126), (0, -72)], 1.8, gold if p.style == "color" else INK)
        p.shape([(0, -74), (6, -66), (0, -56), (-6, -66)], gold, 1.6)
    if cs.get("thread"):
        p.stroke([(-21, 140), (-8, 154, 8, 154, 21, 140)], 2.4, hexc(cs["c3"]) if p.style == "color" else INK)
        p.dot(0, 152, 4, hexc(cs["c3"]) if p.style == "color" else INK)


def head(p, cs, expr="neutral", back=True):
    if back:
        hair_back(p, cs)
    face(p, cs)
    eyes(p, cs, expr)
    brows(p, cs)
    nose_mouth(p, cs)
    if cs["hair"] == "elder":
        beard_elder(p, cs)
    if cs.get("beard"):
        base, hi, dark = hair_cols(p, cs)
        p.shape([(-58, 20), (-56, 60, -36, 96, -12, 108), (0, 112), (12, 108, 36, 96, 56, 60), (58, 20), (46, 50, 30, 76, 14, 80),
                 (6, 72), (-6, 72), (-14, 80), (-30, 76, -46, 50, -58, 20)], base, 2.0)
        p.shape([(-26, 58), (-10, 52), (0, 55), (10, 52), (26, 58), (12, 62), (0, 60), (-12, 62)], base, 1.6)
        p.stroke([(-10, 68), (0, 70), (10, 68)], 2.0, mix(hexc(cs["skin"]), (0.6, 0.3, 0.3), 0.5) if p.style == "color" else (1, 1, 1))
    hair_front(p, cs)
    accessories(p, cs)


# ---------------------------------------------------------------------- hands with fingers
def hand(c, wx, wy, sd, skin, lw, line=LINE, s=1.0):
    """Relaxed hanging hand in body units: palm + four slightly curled fingers + thumb on the inner side.
    sd = -1 for the character's right hand (screen left), +1 for the other."""
    c.save()
    c.translate(wx, wy)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    lw = lw / s
    fingers = [(-11, 28), (-3.7, 34), (3.7, 32), (11, 25)]            # x across the hand (outer -> inner), length
    fw = 6.2
    paths = []
    for i, (fx, ln) in enumerate(fingers):
        x0 = fx * -sd
        curl = -sd * 3                                                  # tips curl gently toward the body
        paths.append([(x0, 36), (x0 + curl * 0.3, 36 + ln * 0.6), (x0 + curl, 36 + ln)])
    for col, w in ((line, fw + 2 * lw), (skin, fw)):
        for pts in paths:
            c.move_to(*pts[0])
            c.curve_to(*pts[1], *pts[1], *pts[2])
            c.set_source_rgb(*col)
            c.set_line_width(w)
            c.stroke()
    palm = [(-15, 2), (15, 2), (16, 30), (12, 42), (-12, 42), (-16, 30)]
    c.move_to(*palm[0])
    for pt in palm[1:]:
        c.line_to(*pt)
    c.close_path()
    c.set_source_rgb(*skin)
    c.fill_preserve()
    c.set_source_rgb(*line)
    c.set_line_width(lw)
    c.stroke()
    for i in range(1, 3):                                               # knuckle hints
        x = (-3.5 + (i - 1) * 7) * -sd
        c.move_to(x, 38)
        c.line_to(x, 44)
        c.set_source_rgb(*line)
        c.set_line_width(lw * 0.6)
        c.stroke()
    tx = 15 * sd                                                        # thumb on the inner side
    for col, w in ((line, 9.5 + 2 * lw), (skin, 9.5)):
        c.move_to(tx, 10)
        c.curve_to(tx + sd * 6, 22, tx + sd * 6, 30, tx + sd * 2, 40)
        c.set_source_rgb(*col)
        c.set_line_width(w)
        c.stroke()
    c.restore()


# ---------------------------------------------------------------------- bust (ink style)
def bust(c, x, y, k, who, style="ink"):
    cs = PEOPLE[who]
    p = Pen(c, x, y, k, style)
    dark, mid, light = (0.2, 0.2, 0.22), (0.42, 0.42, 0.44), (0.82, 0.82, 0.84)
    sw = 118 if not cs["fem"] else 100
    hair_back(p, cs)
    out = cs["outfit"]
    col = {"coat": dark, "king": dark, "gown": dark, "robe": light, "bomber": dark, "hoodie": mid, "trench": mid, "utility": dark}[out]
    p.shape([(-sw, 330), (-sw, 230, -sw + 20, 196, -36, 176), (-22, 168), (22, 168), (36, 176, sw - 20, 196, sw, 230), (sw, 330)], col)
    if out == "coat":
        p.shape([(-22, 168), (0, 230), (22, 168)], (1, 1, 1), 2.0)                     # white shirt V
        for sd in (-1, 1):
            p.shape([(sd * 22, 168), (sd * 50, 180), (sd * 26, 260), (sd * 4, 232)], mid, 2.0)   # lapels
    elif out == "king":
        for sd in (-1, 1):
            p.shape([(sd * 22, 168), (sd * 44, 118), (sd * 52, 192), (sd * 30, 200)], mid, 2.0)  # high collar
        p.stroke([(-36, 196), (0, 246), (36, 196)], 3.0, (1, 1, 1))
    elif out == "gown":
        p.shape([(60, 186), (10, 226, -40, 290, -70, 330), (-24, 330), (14, 290, 56, 240, 96, 212)], mid, 2.0)
        p.stroke([(60, 186), (10, 226, -40, 290, -70, 330)], 3.0, (1, 1, 1))
    elif out == "robe":
        p.shape([(-60, 190), (40, 330), (90, 330), (-14, 186)], mid, 2.0)
    head(p, cs, back=False)


# ---------------------------------------------------------------------- full body (colour style), ~7 heads
def full(c, x, y, k, who):
    """x, y = eye line of the head. Body hangs below (feet at about y + 1330*k)."""
    cs = PEOPLE[who]
    ph = Pen(c, x, y, k * 1.14, "color")                 # head a touch bigger than the body scale
    p = Pen(c, x, y - 34 * k, k, "color")                # body lifted -> natural neck length
    skin = hexc(cs["skin"])
    c1, c2, c3 = hexc(cs["c1"]), hexc(cs["c2"]), hexc(cs["c3"])
    fem = cs["fem"]
    sw = 92 if fem else 112
    hair_back(ph, cs)
    out = cs["outfit"]
    # legs / lower garment
    if out == "gown":
        p.shape([(-70, 560), (70, 560), (120, 1290), (-120, 1290)], c1)
        p.shape([(40, 600), (110, 1290), (60, 1290), (10, 640)], mix(c1, (0, 0, 0), 0.25), line=False)
        p.stroke([(-120, 1270), (120, 1270)], 4, c2)
        for sd in (-1, 1):
            p.shape([(sd * 50, 1290), (sd * 52, 1320), (sd * 10, 1320), (sd * 12, 1290)], hexc("#3a2a20"))
    elif out == "robe":
        p.shape([(-100, 540), (100, 540), (130, 1300), (-130, 1300)], c1)
        p.shape([(30, 560), (120, 1300), (80, 1300), (10, 600)], mix(c1, (0.5, 0.4, 0.3), 0.25), line=False)
        for sd in (-1, 1):
            p.shape([(sd * 60, 1300), (sd * 62, 1325), (sd * 18, 1325), (sd * 20, 1300)], hexc("#6a4a2a"))
    else:
        trous = hexc("#1a1a22") if out == "king" else hexc("#22222c")
        for sd in (-1, 1):
            p.shape([(sd * 6, 600), (sd * 74, 580), (sd * 66, 1280), (sd * 20, 1280)], trous)
            shoe = [(sd * 16, 1278), (sd * 70, 1278), (sd * 76 + sd * 14, 1320), (sd * 12, 1322)]
            p.shape(shoe, hexc("#16141a"))
    # torso
    if out == "coat":
        p.shape([(-sw, 190), (sw, 190), (88, 600), (-88, 600)], c2)                          # white shirt
        for sd in (-1, 1):                                                              # long open coat to the knee
            p.shape([(sd * 26, 170), (sd * (sw + 6), 196), (sd * (sw + 4), 600), (sd * 120, 980), (sd * 40, 980), (sd * 36, 520),
                     (sd * 10, 240)], c1)
        p.shape([(-74, 560), (74, 560), (76, 600), (-76, 600)], hexc("#141418"))           # belt
    elif out == "king":
        p.shape([(-sw, 190), (sw, 190), (96, 620), (-96, 620)], c3)
        for sd in (-1, 1):
            p.shape([(sd * 22, 170), (sd * (sw + 8), 196), (sd * (sw + 8), 620), (sd * 134, 1090), (sd * 30, 1090), (sd * 26, 600),
                     (sd * 8, 230)], c1)
            p.stroke([(sd * 8, 230), (sd * 26, 600), (sd * 30, 1090)], 4, c2)
            p.shape([(sd * 20, 170), (sd * 46, 112), (sd * 54, 196), (sd * 30, 206)], mix(c1, (1, 1, 1), 0.12))   # high collar
        p.shape([(0, 236), (10, 254), (0, 272), (-10, 254)], c2)
    elif out == "gown":
        p.shape([(-sw, 190), (sw, 190), (76, 600), (-76, 600)], c1)
        p.shape([(70, 196), (20, 260, -40, 420, -80, 600), (-40, 610), (10, 440, 60, 300, 100, 230)], c3)     # silk sash
        p.stroke([(70, 196), (20, 260, -40, 420, -80, 600)], 3.2, c2)
        p.stroke([(-20, 186), (0, 200, 0, 200, 20, 186)], 3, c2)
    elif out == "robe":
        p.shape([(-sw, 190), (sw, 190), (104, 560), (-104, 560)], c1)
        p.shape([(-70, 200), (60, 560), (110, 560), (-20, 190)], c2)                         # saffron sash
        for k in range(12):                                                             # prayer beads
            a = math.pi * (0.15 + k / 11 * 0.7)
            p.dot(math.cos(a) * 50, 170 + math.sin(a) * 80, 6, c3)
    # arms (relaxed, hands at the sides)
    sleeve = {"coat": c1, "king": c1, "gown": c1, "robe": c1}[out]
    for sd in (-1, 1):
        p.shape([(sd * (sw - 6), 196), (sd * (sw + 22), 230), (sd * (sw + 26), 680), (sd * (sw + 2), 684), (sd * (sw - 10), 300)], sleeve)
        c.save()
        c.translate(p.x, p.y)
        c.scale(p.k, p.k)
        hand(c, sd * (sw + 14), 672, -sd, skin, 2.2 / max(0.3, p.k) * 0.5, s=1.75)
        c.restore()
    head(ph, cs, back=False)
