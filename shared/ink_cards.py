"""INK CARDS - fresh manga ink look (solid black hair masses + white shine bands, heavy upper lids,
screentone dot fields, clean even lines) for BOTH series, presented as character cards.

Usage: python ink_cards.py -> ink_cards/hidden_prince_leads.png, ink_cards/hidden_prince_family.png, ink_cards/guardians.png
"""
import math
import os

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "ink_cards")
TAU = 2 * math.pi
BLK, WHT = (0.07, 0.07, 0.08), (1, 1, 1)
G1, G2, G3 = (0.22, 0.22, 0.24), (0.42, 0.42, 0.44), (0.78, 0.78, 0.8)
LW = 3.0


# ====================================================================== drawing helpers (pixel space)
def path(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]:
        if len(p) == 6:
            c.curve_to(*p)
        else:
            c.line_to(*p)
    if close:
        c.close_path()


def shape(c, pts, fill, line=True, lw=LW, close=True):
    path(c, pts, close)
    if fill is not None and close:
        c.set_source_rgb(*fill)
        c.fill_preserve() if line else c.fill()
    if line:
        c.set_source_rgb(*BLK)
        c.set_line_width(lw)
        c.stroke()


def stroke(c, pts, lw=LW, col=BLK):
    path(c, pts, close=False)
    c.set_source_rgb(*col)
    c.set_line_width(lw)
    c.stroke()


def ellipse(c, x, y, rx, ry):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, TAU)
    c.restore()


def screentone(c, x, y, w, h, cx, cy, rx, ry, gap=9, r=1.6):
    """Dot screentone field that fades out inside a white oval (behind the portrait)."""
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    for j in range(int(h / gap) + 1):
        for i in range(int(w / gap) + 1):
            px, py = x + i * gap + (gap / 2 if j % 2 else 0), y + j * gap
            d = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if d < 1.0:
                continue
            rr = r * min(1.0, (d - 1.0) * 2.5 + 0.3)
            c.arc(px, py, rr, 0, TAU)
            c.set_source_rgb(0.62, 0.62, 0.64)
            c.fill()
    c.restore()


# ====================================================================== the head (front-ish, manga proportions)
class Head:
    """x, y = centre of the eye line; k = scale (1.0 ~ 150 px wide face)."""

    def __init__(self, c, x, y, k=1.0):
        self.c, self.x, self.y, self.k = c, x, y, k

    def P(self, px, py):
        return (self.x + px * self.k, self.y + py * self.k)

    def pts(self, lst):
        out = []
        for p in lst:
            out.append(tuple(v for i in range(0, len(p), 2) for v in self.P(p[i], p[i + 1])))
        return out

    def face(self, jaw=1.0, chin=1.0, fem=False, old=False):
        w = 70 if not fem else 64
        face = self.pts([(-w, -70), (-w, 10), (-w + 6, 45 * jaw, -42 * jaw, 92 * chin, -14, 112 * chin), (0, 116 * chin),
                         (14, 112 * chin, 42 * jaw, 92 * chin, w - 6, 45 * jaw), (w, 10), (w, -70)])
        # neck + chin shadow band
        shape(self.c, self.pts([(-26, 90), (26, 90), (28, 175), (-28, 175)]), WHT)
        shape(self.c, self.pts([(-26, 100), (-8, 116), (8, 116), (26, 100), (27, 128), (-27, 128)]), G3, line=False)
        shape(self.c, face, WHT)
        for sd in (-1, 1):                                            # ears
            ex = sd * w
            shape(self.c, self.pts([(ex, -8), (ex + sd * 12, -14, ex + sd * 16, 10, ex + sd * 12, 22), (ex + sd * 6, 34, ex, 30, ex, 30)]),
                  WHT, lw=2.4)
            stroke(self.c, self.pts([(ex + sd * 4, -4), (ex + sd * 9, 4, ex + sd * 8, 16, ex + sd * 4, 22)]), 1.6)
        if old:
            for k in range(2):
                stroke(self.c, self.pts([(-30, -50 + k * 9), (-10, -53 + k * 9, 10, -53 + k * 9, 30, -50 + k * 9)]), 1.4)
            for sd in (-1, 1):
                stroke(self.c, self.pts([(sd * 14, 48), (sd * 22, 60, sd * 22, 70, sd * 20, 78)]), 1.4)

    def eyes(self, kind="sharp", look=0.0, iris=G2, lid=1.0, closed=False, wide=False, lash=False):
        """kind: sharp (narrow, heavy lid) | soft | hero (round) | old."""
        c = self.c
        for sd in (-1, 1):
            ex = sd * 30
            w = 30 if kind != "hero" else 28
            h = {"sharp": 8, "soft": 12, "hero": 13, "old": 7}[kind] * (1.5 if wide else 1.0)
            if closed:
                stroke(c, self.pts([(ex - w / 2, 6), (ex - w / 4, 12, ex + w / 4, 12, ex + w / 2, 5)]), 3.4)
                continue
            top = -h
            white = self.pts([(ex - w / 2, 4), (ex - w / 4, top, ex + w / 4, top, ex + w / 2, 1), (ex + w / 4, h * 0.9, ex - w / 4, h * 0.9, ex - w / 2, 4)])
            shape(c, white, WHT, line=False)
            c.save()
            path(c, white)
            c.clip()
            ix, iy = self.P(ex + look * 6, 2)
            ir = h * 0.9 * self.k
            c.arc(ix, iy, ir, 0, TAU)
            c.set_source_rgb(*iris)
            c.fill()
            c.arc(ix, iy, ir * (0.32 if wide else 0.5), 0, TAU)
            c.set_source_rgb(*BLK)
            c.fill()
            c.arc(ix - ir * 0.35, iy - ir * 0.35, ir * 0.25, 0, TAU)
            c.set_source_rgb(*WHT)
            c.fill()
            if lid > 0:                                               # heavy upper lid shadow
                shape(c, self.pts([(ex - w, top - 4), (ex + w, top - 4), (ex + w, top + h * 0.75 * lid), (ex - w, top + h * 0.75 * lid)]),
                      G1, line=False)
            c.restore()
            # thick lash line, slightly longer at the outer corner
            stroke(c, self.pts([(ex - sd * w / 2, 4), (ex - sd * w / 4, top - 1, ex + sd * w / 4, top - 1, ex + sd * (w / 2 + 5), -1)]),
                   5.0 if kind != "old" else 3.6)
            stroke(c, self.pts([(ex + sd * w / 2, 2), (ex + sd * w / 4, h * 0.9, ex - sd * w / 6, h * 0.95, ex - sd * w / 3, h * 0.7)]), 1.6)
            if lash:
                for k in range(2):
                    ox = ex + sd * (w / 2 + 3)
                    stroke(c, self.pts([(ox, -1 + k * 3), (ox + sd * 8, -6 + k * 4)]), 2.4)

    def brows(self, kind="flat", thick=7, col=BLK):
        """kind: flat | angry (inner down) | worried (inner up) | arch."""
        for sd in (-1, 1):
            inner = {"flat": -22, "angry": -16, "worried": -30, "arch": -24}[kind]
            outer = {"flat": -24, "angry": -27, "worried": -20, "arch": -22}[kind]
            pk = {"flat": -26, "angry": -26, "worried": -26, "arch": -32}[kind]
            pts = self.pts([(sd * 10, inner), (sd * 26, pk, sd * 38, pk, sd * 48, outer), (sd * 48, outer + thick * 0.6),
                            (sd * 36, pk + thick, sd * 24, pk + thick, sd * 10, inner + thick)])
            shape(self.c, pts, col, line=False)

    def nose(self, big=False):
        stroke(self.c, self.pts([(4, 14), (6, 32 if not big else 38), (0, 40 if not big else 46)]), 2.4)
        self.c.arc(*self.P(-5, 44 if not big else 50), 1.8 * self.k, 0, TAU)
        self.c.set_source_rgb(*BLK)
        self.c.fill()

    def mouth(self, kind="flat"):
        c = self.c
        if kind == "flat":
            stroke(c, self.pts([(-12, 66), (-4, 68, 6, 68, 13, 65)]), 2.6)
        elif kind == "smirk":
            stroke(c, self.pts([(-12, 67), (-2, 69, 8, 67, 16, 60)]), 2.8)
        elif kind == "smile":
            stroke(c, self.pts([(-16, 62), (-8, 72, 8, 72, 16, 62)]), 2.8)
        elif kind == "grin":
            shape(c, self.pts([(-18, 60), (18, 60), (12, 78, -12, 78, -18, 60)]), BLK)
            shape(c, self.pts([(-16, 61), (16, 61), (14, 66), (-14, 66)]), WHT, line=False)
        elif kind == "sad":
            stroke(c, self.pts([(-13, 70), (-5, 64, 5, 64, 13, 70)]), 2.6)
        elif kind == "open":
            shape(c, self.pts([(-8, 64), (8, 64), (6, 78, -6, 78, -8, 64)]), BLK)

    def lips(self, col=G2):
        shape(self.c, self.pts([(-12, 66), (-4, 62), (0, 64), (4, 62), (12, 66), (4, 72, -4, 72, -12, 66)]), col, line=False)
        stroke(self.c, self.pts([(-13, 66), (-4, 67, 4, 67, 13, 66)]), 2.2)


def shine(c, h, pts_band):
    """White shine band across black hair (the signature of this style)."""
    path(c, h.pts(pts_band), close=True)
    c.set_source_rgb(*WHT)
    c.fill()


def body(c, h, col=G1, wide=1.0, collar=None):
    sw = 125 * wide
    shape(c, h.pts([(-sw, 330), (-sw, 230, -sw + 20, 195, -40, 178), (-28, 172), (28, 172), (40, 178, sw - 20, 195, sw, 230), (sw, 330)]), col)


# ====================================================================== THE HIDDEN PRINCE cast
def arjun(c, h):
    body(c, h, G1)
    shape(c, h.pts([(-28, 172), (0, 200), (28, 172), (22, 166), (0, 186), (-22, 166)]), WHT)               # kurta neckline
    stroke(c, h.pts([(0, 200), (0, 330)]), 2.0, WHT)
    for k in range(3):
        c.arc(*h.P(8, 220 + k * 30), 4 * h.k, 0, TAU)
        c.set_source_rgb(*WHT)
        c.fill()
    # back hair mass (messy)
    shape(c, h.pts([(-84, 10), (-96, -40), (-80, -96), (-40, -126), (10, -132), (60, -118), (90, -84), (96, -30), (84, 12)]), BLK)
    h.face(jaw=1.0)
    stroke(c, h.pts([(-27, 140), (-10, 158, 10, 158, 27, 140)]), 2.6)                                         # red thread
    c.arc(*h.P(0, 158), 5 * h.k, 0, TAU)
    c.set_source_rgb(*BLK)
    c.fill()
    h.eyes("hero", look=0.3)
    h.brows("angry", 7)
    h.nose()
    h.mouth("flat")
    # messy fringe: pointed locks falling over the forehead
    shape(c, h.pts([(-80, 8), (-84, -60), (-56, -110), (0, -124), (56, -112), (84, -62), (80, 8), (70, -30), (58, -10), (50, -46),
                    (34, -18), (24, -50), (10, -22), (-2, -54), (-16, -20), (-28, -52), (-42, -16), (-52, -46), (-66, -8), (-70, -34)]), BLK)
    shape(c, h.pts([(28, -130), (40, -150), (36, -122)]), BLK)                                                # cowlick
    shine(c, h, [(-52, -94), (-20, -108, 20, -108, 54, -94), (50, -86), (20, -98, -20, -98, -50, -86)])


def raktaasur(c, h):
    # long hair behind
    shape(c, h.pts([(-80, -40), (-96, 60, -100, 160, -92, 250), (92, 250), (100, 160, 96, 60, 80, -40)]), BLK)
    body(c, h, G1, 1.08)
    for sd in (-1, 1):                                                                                       # high collar
        shape(c, h.pts([(sd * 28, 172), (sd * 54, 110), (sd * 62, 196), (sd * 34, 206)]), G2)
    shape(c, h.pts([(-40, 200), (0, 250), (40, 200), (34, 196), (0, 236), (-34, 196)]), WHT)                  # gold trim V
    shape(c, h.pts([(0, 236), (8, 248), (0, 262), (-8, 248)]), BLK)
    for sd in (-1, 1):                                                                                       # pauldrons
        shape(c, h.pts([(sd * 70, 190), (sd * 116, 186, sd * 138, 210, sd * 140, 250), (sd * 92, 242)]), G2)
    h.face(jaw=1.05, chin=1.05)
    h.eyes("sharp", look=-0.2, lid=1.2)
    h.brows("angry", 6)
    h.nose()
    h.mouth("smirk")
    # sleek hair: swept back with a centre part and two strands on the forehead
    shape(c, h.pts([(-80, 0), (-86, -70), (-50, -118), (0, -126), (50, -118), (86, -70), (80, 0), (72, -54, 40, -76, 8, -78),
                    (2, -70), (-4, -78), (-40, -76, -72, -54, -80, 0)]), BLK)
    stroke(c, h.pts([(-6, -76), (-16, -52, -12, -40, -18, -30)]), 3.0)
    stroke(c, h.pts([(4, -76), (10, -46, 4, -30, 12, -12)]), 2.4)
    shine(c, h, [(-56, -96), (-24, -112, 24, -112, 56, -96), (52, -88), (24, -102, -24, -102, -52, -88)])
    # crown
    pts = [(-74, -96)]
    for k in range(7):
        x = -74 + k * 24.6
        pts += [(x + 12.3, -150 - (22 if k == 3 else 8 * (k % 2)))]
        pts += [(x + 24.6, -112 + 6 * abs(k - 3) / 3)]
    pts += [(74, -92), (40, -104, -40, -104, -74, -92)]
    shape(c, h.pts(pts), WHT)
    shape(c, h.pts([(0, -126), (7, -116), (0, -106), (-7, -116)]), BLK)


def nila(c, h):
    shape(c, h.pts([(-76, -50), (-96, 60, -104, 200, -108, 330), (108, 330), (104, 200, 96, 60, 76, -50)]), BLK)  # long hair
    body(c, h, G1, 0.92)
    shape(c, h.pts([(70, 190), (20, 230, -40, 290, -80, 330), (-30, 330), (10, 290, 60, 245, 104, 214)]), G2)  # saree pallu
    stroke(c, h.pts([(70, 190), (20, 230, -40, 290, -80, 330)]), 4.0, WHT)
    stroke(c, h.pts([(-26, 150), (-12, 170, 12, 170, 26, 150)]), 3.0, WHT)                                     # necklace
    h.face(fem=True, jaw=0.85, chin=0.92)
    h.eyes("soft", look=0.0, lid=0.5, lash=True)
    h.brows("arch", 4)
    h.nose()
    h.lips()
    for sd in (-1, 1):                                                                                       # jhumka
        ex, ey = h.P(sd * 70, 34)
        k = h.k
        c.move_to(ex, ey)
        c.line_to(ex, ey + 8 * k)
        c.set_source_rgb(*BLK)
        c.set_line_width(2)
        c.stroke()
        c.arc(ex, ey + 16 * k, 8 * k, math.pi, 0)
        c.close_path()
        c.set_source_rgb(*WHT)
        c.fill_preserve()
        c.set_source_rgb(*BLK)
        c.stroke()
    # centre-parted curtains
    shape(c, h.pts([(0, -124), (-50, -118, -82, -80, -84, -20), (-80, 60), (-66, 0), (-62, -50, -40, -82, 0, -90)]), BLK)
    shape(c, h.pts([(0, -124), (50, -118, 82, -80, 84, -20), (80, 60), (66, 0), (62, -50, 40, -82, 0, -90)]), BLK)
    shine(c, h, [(-62, -84), (-40, -106, -16, -112, -4, -112), (-6, -104), (-20, -102, -40, -96, -58, -76)])
    shine(c, h, [(62, -84), (40, -106, 16, -112, 4, -112), (6, -104), (20, -102, 40, -96, 58, -76)])
    stroke(c, h.pts([(0, -124), (0, -96)]), 2.2, WHT)                                                          # maang tikka
    shape(c, h.pts([(0, -96), (8, -86), (0, -74), (-8, -86)]), WHT)
    c.arc(*h.P(0, -38), 4.5 * h.k, 0, TAU)                                                                     # bindi
    c.set_source_rgb(*BLK)
    c.fill()
    c.arc(*h.P(-10, 46), 7 * h.k, 0.4, TAU - 1.2)                                                              # nose ring
    c.set_source_rgb(*BLK)
    c.set_line_width(2)
    c.stroke()


def guru(c, h):
    body(c, h, G3, 0.98)
    shape(c, h.pts([(-70, 186), (40, 330), (100, 330), (-20, 186)]), G2)                                       # robe sash
    shape(c, h.pts([(-82, 0), (-92, 80, -84, 160, -70, 230), (70, 230), (84, 160, 92, 80, 82, 0)]), WHT)       # long white hair
    for k in range(-3, 4):
        stroke(c, h.pts([(k * 22, 20), (k * 24, 120, k * 26, 180, k * 24, 228)]), 1.4, G2)
    h.face(old=True)
    h.eyes("old", look=0.0, lid=1.4)
    h.brows("flat", 6, G2)
    h.nose(big=True)
    # long white beard over the mouth and chest
    shape(c, h.pts([(-60, 40), (-64, 120, -40, 200, 0, 250), (40, 200, 64, 120, 60, 40), (40, 70, 20, 60, 0, 62), (-20, 60, -40, 70, -60, 40)]), WHT)
    for k in range(-4, 5):
        stroke(c, h.pts([(k * 10, 80), (k * 11, 140, k * 9, 190, k * 4, 236)]), 1.2, G2)
    shape(c, h.pts([(-30, 58), (-12, 50), (0, 54), (12, 50), (30, 58), (12, 60), (0, 58), (-12, 60)]), WHT)    # moustache
    # bald crown + topknot, temple hair
    shape(c, h.pts([(-70, -50), (-62, -110, -30, -126, 0, -126), (30, -126, 62, -110, 70, -50)]), WHT, line=False)
    stroke(c, h.pts([(-70, -60), (-62, -110, -30, -126, 0, -126), (30, -126, 62, -110, 70, -60)]), LW)
    shape(c, h.pts([(-14, -126), (-18, -150, 18, -150, 14, -126)]), WHT)
    for k in range(3):                                                                                       # tilak
        stroke(c, h.pts([(-24, -64 + k * 9), (24, -64 + k * 9)]), 2.4)
    c.arc(*h.P(0, -52), 4 * h.k, 0, TAU)
    c.set_source_rgb(*BLK)
    c.fill()


def lakshmi(c, h):
    body(c, h, G2, 0.95)
    shape(c, h.pts([(70, 190), (20, 230, -40, 290, -80, 330), (-30, 330), (10, 290, 60, 245, 104, 214)]), G1)
    h.face(fem=True, jaw=0.95, chin=0.95)
    h.eyes("soft", look=0.0, lid=0.3, lash=True)
    h.brows("worried", 4)
    h.nose()
    h.lips(G3)
    h.mouth("smile")
    shape(c, h.pts([(-80, 0), (-84, -70), (-50, -116), (0, -124), (50, -116), (84, -70), (80, 0), (70, -50, 40, -84, 0, -86),
                    (-40, -84, -70, -50, -80, 0)]), BLK)
    ellipse(c, *h.P(0, -138), 34 * h.k, 24 * h.k)                                                              # bun
    c.set_source_rgb(*BLK)
    c.fill()
    shine(c, h, [(-50, -96), (-20, -110, 20, -110, 50, -96), (46, -88), (20, -100, -20, -100, -46, -88)])
    stroke(c, h.pts([(0, -124), (0, -88)]), 3.0, G2)                                                           # sindoor
    c.arc(*h.P(0, -38), 5 * h.k, 0, TAU)
    c.set_source_rgb(*BLK)
    c.fill()


def shankar(c, h):
    body(c, h, G3, 1.2)
    for sd in (-1, 1):                                                                                       # leather vest
        shape(c, h.pts([(sd * 28, 172), (sd * 40, 330), (sd * 150, 330), (sd * 150, 230, sd * 120, 196, sd * 46, 178)]), G1)
    h.face(jaw=1.12, chin=1.0, old=True)
    h.eyes("old", look=0.0, lid=0.9)
    h.brows("flat", 9)
    h.nose(big=True)
    # stubble dots + big moustache
    import random
    r = random.Random(4)
    for _ in range(120):
        x, y = r.uniform(-56, 56), r.uniform(56, 108)
        if (x / 60) ** 2 + ((y - 70) / 50) ** 2 < 1.2 and y < 112 - abs(x) * 0.5:
            c.arc(*h.P(x, y), 1.1 * h.k, 0, TAU)
            c.set_source_rgb(*G1)
            c.fill()
    shape(c, h.pts([(-44, 64), (-26, 50), (0, 54), (26, 50), (44, 64), (28, 62), (0, 62), (-28, 62)]), BLK)
    stroke(c, h.pts([(-10, 72), (0, 74), (10, 72)]), 2.4)
    shape(c, h.pts([(-80, -10), (-84, -80), (-40, -116), (20, -118), (70, -100), (84, -60), (80, -10), (66, -58), (0, -70), (-66, -58)]), BLK)
    shine(c, h, [(-48, -92), (-10, -106, 30, -104, 56, -90), (52, -82), (24, -96, -10, -98, -44, -84)])


def chinni(c, h):
    body(c, h, G3, 0.8)
    stroke(c, h.pts([(-28, 176), (-14, 190, 14, 190, 28, 176)]), 6.0, G2)
    for sd in (-1, 1):                                                                                       # pigtails
        ellipse(c, *h.P(sd * 92, -10), 22 * h.k, 40 * h.k)
        c.set_source_rgb(*BLK)
        c.fill()
        shape(c, h.pts([(sd * 74, -40), (sd * 86, -54), (sd * 96, -38), (sd * 86, -26)]), WHT)               # ribbons
    h.face(fem=True, jaw=0.8, chin=0.85)
    h.eyes("hero", look=0.2, lid=0.0, lash=True)
    h.brows("arch", 4)
    h.nose()
    h.mouth("grin")
    shape(c, h.pts([(-78, 6), (-82, -64), (-50, -110), (0, -118), (50, -110), (82, -64), (78, 6), (66, -40), (40, -56), (20, -40), (0, -60),
                    (-20, -40), (-40, -56), (-66, -40)]), BLK)
    shine(c, h, [(-48, -90), (-16, -104, 16, -104, 48, -90), (44, -82), (16, -96, -16, -96, -44, -82)])
    c.arc(*h.P(0, -30), 4.5 * h.k, 0, TAU)
    c.set_source_rgb(*BLK)
    c.fill()


# ====================================================================== GUARDIANS OF THE LAST LIGHT
def agni(c, h):
    body(c, h, G1, 1.0)
    for sd in (-1, 1):
        shape(c, h.pts([(sd * 28, 172), (sd * 44, 330), (sd * 64, 330), (sd * 50, 180)]), G3)
    # flame hair: tall licking spikes
    spikes = [(-80, 10), (-100, -60), (-76, -54), (-90, -130), (-50, -96), (-44, -170), (-10, -110), (6, -190), (24, -112), (56, -170),
              (56, -100), (96, -130), (80, -54), (100, -60), (80, 10)]
    shape(c, h.pts(spikes), BLK)
    h.face(jaw=0.95)
    h.eyes("hero", look=0.4, lid=0.6)
    h.brows("angry", 8)
    h.nose()
    h.mouth("grin")
    shape(c, h.pts([(-80, 6), (-84, -64), (-50, -108), (0, -118), (50, -108), (84, -64), (80, 6), (68, -40), (52, -20), (40, -56), (22, -28),
                    (6, -62), (-10, -28), (-26, -58), (-44, -22), (-58, -50), (-70, -16)]), BLK)
    shine(c, h, [(-30, -140), (-10, -170, 4, -176, 8, -184), (14, -170), (0, -150, -16, -138, -24, -128)])      # flame-shaped shine
    shine(c, h, [(-50, -96), (-20, -108, 20, -108, 50, -96), (46, -88), (20, -100, -20, -100, -46, -88)])


def vajra(c, h):
    body(c, h, G2, 1.04)
    shape(c, h.pts([(-28, 172), (0, 210), (28, 172)]), WHT)
    # tight curls
    for k in range(14):
        a = math.pi * (1.0 + k / 13)
        ellipse(c, *h.P(math.cos(a) * 74, -40 + math.sin(a) * 78), 22 * h.k, 20 * h.k)
        c.set_source_rgb(*BLK)
        c.fill()
    h.face(jaw=1.0)
    h.eyes("hero", look=-0.3, lid=0.4)
    h.brows("flat", 7)
    h.nose()
    h.mouth("smile")
    shape(c, h.pts([(-80, -10), (-82, -70), (-40, -112), (40, -112), (82, -70), (80, -10), (64, -54), (30, -64), (0, -58), (-30, -64), (-64, -54)]), BLK)
    for k in range(6):
        ellipse(c, *h.P(-60 + k * 24, -66), 15 * h.k, 13 * h.k)
        c.set_source_rgb(*BLK)
        c.fill()
    shine(c, h, [(-30, -104), (-12, -100), (-20, -86), (2, -90), (-16, -66), (-10, -84), (-30, -82)])            # lightning-bolt shine


def varuna(c, h):
    shape(c, h.pts([(-78, -40), (-104, 40, -86, 120, -106, 200), (-70, 280, -40, 300, 0, 300), (40, 300, 70, 280, 106, 200),
                    (86, 120, 104, 40, 78, -40)]), BLK)                                                         # wavy long hair
    body(c, h, G2, 0.9)
    for k in range(4):                                                                                       # wave pattern on the top
        y = 220 + k * 26
        stroke(c, h.pts([(-100, y), (-60, y - 10, -40, y + 10, 0, y), (40, y - 10, 60, y + 10, 100, y)]), 2.0, G3)
    h.face(fem=True, jaw=0.88, chin=0.92)
    h.eyes("soft", look=-0.2, lid=0.6, lash=True)
    h.brows("arch", 4)
    h.nose()
    h.lips()
    shape(c, h.pts([(-80, 40), (-86, -70), (-40, -118), (20, -122), (70, -104), (86, -60), (82, 0), (60, -56), (20, -84), (-30, -70), (-60, -30),
                    (-70, 30)]), BLK)                                                                          # side-swept fringe
    shine(c, h, [(-20, -110), (20, -112, 50, -102, 66, -88), (60, -80), (40, -96, 10, -102, -18, -100)])


def bhumi(c, h):
    body(c, h, G1, 1.25)
    h.face(jaw=1.15, chin=1.0)
    h.eyes("sharp", look=0.0, lid=0.8)
    h.brows("flat", 9)
    h.nose(big=True)
    # big curly beard
    for k in range(16):
        a = math.pi * (0.05 + k / 15 * 0.9)
        ellipse(c, *h.P(math.cos(a) * 62, 60 + math.sin(a) * 66), 18 * h.k, 16 * h.k)
        c.set_source_rgb(*BLK)
        c.fill()
    shape(c, h.pts([(-62, 30), (-50, 70), (-20, 62), (0, 66), (20, 62), (50, 70), (62, 30), (66, 110, 0, 140, -66, 110)]), BLK)
    stroke(c, h.pts([(-12, 74), (0, 78), (12, 74)]), 2.4, WHT)
    for k in range(13):
        a = math.pi * (1.0 + k / 12)
        ellipse(c, *h.P(math.cos(a) * 76, -40 + math.sin(a) * 74), 22 * h.k, 20 * h.k)
        c.set_source_rgb(*BLK)
        c.fill()
    shape(c, h.pts([(-80, -10), (-82, -70), (-40, -110), (40, -110), (82, -70), (80, -10), (60, -56), (0, -66), (-60, -56)]), BLK)
    shine(c, h, [(-46, -90), (-10, -102, 20, -102, 50, -90), (46, -82), (20, -94, -10, -94, -42, -82)])


# ====================================================================== card sheet
def font(name, size):
    path_ = os.path.join(FONTS, name)
    if not os.path.exists(path_):
        path_ = {"Inter": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                 "InterBold": "/usr/share/fonts/opentype/inter/Inter-Bold.otf"}[name]
    return ImageFont.truetype(path_, size, layout_engine=ImageFont.Layout.RAQM)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def sheet(fname, kicker, title, blurb, cards):
    W, H = 1600, 1040
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(0.95, 0.945, 0.93)
    c.paint()
    n = len(cards)
    cw, gap = 350, 24
    x0 = (W - (n * cw + (n - 1) * gap)) / 2
    for k, (fn, *_rest) in enumerate(cards):
        x = x0 + k * (cw + gap)
        c.rectangle(x, 182, cw, 800)
        c.set_source_rgb(1, 1, 1)
        c.fill_preserve()
        c.set_source_rgb(*BLK)
        c.set_line_width(3.5)
        c.stroke()
        px, py, pw, ph = x + 24, 200, cw - 48, 400
        c.set_source_rgb(1, 1, 1)
        c.rectangle(px, py, pw, ph)
        c.fill()
        screentone(c, px, py, pw, ph, x + cw / 2, py + 200, 118, 160)
        c.save()
        c.rectangle(px, py, pw, ph)
        c.clip()
        fn(c, Head(c, x + cw / 2, py + 175, 0.9))
        c.restore()
    surf.flush()
    arr = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W]
    img = Image.fromarray(arr[..., [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    d.text((64, 56), kicker, font=font("InterBold", 15), fill=(70, 70, 74), spacing=4)
    d.text((62, 80), title, font=font("ArchivoBlack.ttf", 64), fill=(18, 18, 20))
    for j, ln in enumerate(wrap(d, blurb, font("Inter", 17), 440)):
        d.text((1096, 76 + j * 24), ln, font=font("Inter", 17), fill=(70, 70, 74))
    tel = font("NotoSansTelugu.ttf", 17)
    for k, (fn, name, telugu, role, text) in enumerate(cards):
        x = x0 + k * (cw + gap)
        f = font("ArchivoBlack.ttf", 32 if len(name) < 14 else 27)
        d.text((x + cw / 2 - d.textlength(name, font=f) / 2, 616), name, font=f, fill=(18, 18, 20))
        rf = font("InterBold", 15)
        tw = d.textlength(telugu, font=tel)
        rw = d.textlength("  ·  " + role, font=rf)
        sx = x + cw / 2 - (tw + rw) / 2
        d.text((sx, 652), telugu, font=tel, fill=(60, 60, 64))
        d.text((sx + tw, 657), "  ·  " + role, font=rf, fill=(60, 60, 64))
        bf = font("Inter", 16)
        for j, ln in enumerate(wrap(d, text, bf, cw - 56)):
            d.text((x + cw / 2 - d.textlength(ln, font=bf) / 2, 690 + j * 23), ln, font=bf, fill=(55, 55, 58))
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, fname))


if __name__ == "__main__":
    sheet("hidden_prince_leads.png", "THE HIDDEN PRINCE  ·  ORIGINAL DESIGNS", "The Leads",
          "Black-and-white ink with screentone. Sharp jawlines, heavy upper lids, solid black hair with white shine bands.",
          [(arjun, "Arjun", "అర్జున్", "The hidden prince", "Raised in a village and never told the truth. The red thread on his neck hides what he really is."),
           (raktaasur, "Raktaasur", "రక్తాసుర్", "The demon king", "Handsome, calm, never in a hurry. When his eyes turn red, a kingdom goes dark."),
           (nila, "Queen Nila", "నీల", "The lost queen", "Taken on the night of the storm. Nobody knows why. Not yet."),
           (guru, "Guru Vishwa", "గురు విశ్వ", "The one who knows", "Has kept one secret for eighteen years. When he speaks, everything changes.")])
    sheet("hidden_prince_family.png", "THE HIDDEN PRINCE  ·  ORIGINAL DESIGNS", "The Family",
          "The village family who raised Arjun as their own. Warm, simple, and the first thing the darkness comes for.",
          [(lakshmi, "Lakshmi", "లక్ష్మి", "The mother who raised him", "Found a crying baby at her door one stormy night and never asked a single question."),
           (shankar, "Shankar", "శంకర్", "The blacksmith father", "Big hands, bigger heart. Taught Arjun to hold a hammer before he could hold a sword."),
           (chinni, "Chinni", "చిన్ని", "The little sister", "Loud, fearless, and the only one who can make Arjun laugh.")])
    sheet("guardians.png", "GUARDIANS OF THE LAST LIGHT  ·  ORIGINAL DESIGNS", "The Guardians",
          "Four ordinary kids. Four elements. One last light to protect from Andhakaar.",
          [(agni, "Agni", "అగ్ని", "Lord of fire", "Lost every light he loved, so now he burns brighter than all of them."),
           (vajra, "Vajra", "వజ్ర", "The lightning", "Always last to arrive. Never last to strike."),
           (varuna, "Varuna", "వరుణ", "Master of storms", "Was afraid of the sea. Now the sea is afraid of her."),
           (bhumi, "Bhumi", "భూమి", "The unbreakable", "Called useless his whole life. Stands still while the world shakes.")])
    print("done")
