"""1950s UPA-modernist portraits: shoulders up, abstract geometric faces, flat colour blocks (slightly
off-register from the minimal linework), asymmetric shapes, centred framing, solid white background.
Usage: python upa_portraits.py -> upa/<name>.png (1080x1350) + upa/upa_sheet.png
"""
import math
import os

import cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "upa")
W, H = 1080, 1350
TAU = 2 * math.pi
BLACK = (0.1, 0.09, 0.1)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def poly(c, pts, col, dx=0, dy=0):
    c.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for x, y in pts[1:]:
        c.line_to(x + dx, y + dy)
    c.close_path()
    c.set_source_rgb(*col)
    c.fill()


def circ(c, x, y, r, col, ry=None):
    c.save()
    c.translate(x, y)
    c.scale(1, (ry or r) / r)
    c.arc(0, 0, r, 0, TAU)
    c.restore()
    c.set_source_rgb(*col)
    c.fill()


def line(c, pts, w=4, col=BLACK, close=False):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()
    c.set_source_rgb(*col)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_MITER)
    c.stroke()


def arc_line(c, x, y, r, a0, a1, w=4, col=BLACK):
    c.arc(x, y, r, a0, a1)
    c.set_source_rgb(*col)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


# ---------------------------------------------------------------------- Raktaasur: tall, tilted, sharp
def raktaasur(c):
    skin, gold, red, plum = hexc("#d9a066"), hexc("#e8b520"), hexc("#c0312b"), hexc("#3b2340")
    poly(c, [(200, 1350), (300, 1000), (540, 930), (800, 990), (900, 1350)], red)                     # shoulders
    poly(c, [(470, 930), (540, 1120), (610, 930)], BLACK)                                             # collar wedge
    poly(c, [(380, 960), (470, 930), (500, 1060)], plum)
    poly(c, [(610, 930), (720, 970), (590, 1070)], plum)
    poly(c, [(500, 820), (585, 820), (575, 960), (505, 960)], skin)                                   # neck
    # head: tall tilted trapezoid with a razor chin; colour block shifted off the line (UPA off-register)
    head = [(395, 330), (690, 300), (705, 560), (640, 760), (560, 880), (450, 720), (380, 560)]
    poly(c, head, skin, dx=18, dy=8)
    line(c, head, 3.5, close=True)
    poly(c, [(395, 330), (690, 300), (700, 400), (560, 450), (540, 375), (470, 450), (385, 420)], BLACK)  # slick hair, widow's peak
    poly(c, [(690, 300), (760, 380), (770, 760), (700, 640)], BLACK)                                 # hair falling behind
    for k, (x, h) in enumerate(((430, 90), (520, 150), (610, 100))):                                 # crown: three off-centre triangles
        poly(c, [(x - 38, 322 - k * 3), (x, 322 - h - k * 3), (x + 38, 318 - k * 3)], gold)
    circ(c, 520, 292, 14, red)
    # eyes - deliberately different: left is a flat almond with a gold dot, right a sharp lid wedge
    poly(c, [(430, 520), (495, 500), (515, 525), (450, 538)], (1, 1, 1))
    circ(c, 478, 520, 11, gold)
    circ(c, 478, 520, 5, BLACK)
    line(c, [(422, 518), (520, 494)], 6)
    poly(c, [(585, 505), (665, 490), (655, 520), (595, 525)], (1, 1, 1))
    circ(c, 625, 512, 11, gold)
    circ(c, 625, 512, 5, BLACK)
    poly(c, [(578, 500), (672, 482), (668, 496), (582, 510)], BLACK)
    poly(c, [(410, 470), (520, 455), (520, 470), (420, 488)], BLACK)                                  # brows: heavy wedges
    poly(c, [(575, 452), (690, 430), (684, 448), (580, 470)], BLACK)
    poly(c, [(545, 530), (500, 690), (560, 690)], hexc("#b97f4c"))                                   # long nose block
    line(c, [(548, 535), (505, 688), (558, 688)], 3)
    line(c, [(478, 760), (560, 768), (615, 735)], 4.5)                                               # one-sided smirk
    line(c, [(615, 735), (628, 722)], 3)


# ---------------------------------------------------------------------- Nila: egg face, one long hair panel
def nila(c):
    skin, navy, coral, gold, red, teal = (hexc("#f2c9a8"), hexc("#1d2b5e"), hexc("#ee6c4d"), hexc("#e8b520"),
                                          hexc("#c0312b"), hexc("#2a7f86"))
    circ(c, 470, 520, 300, teal, 330)                                                                # off-centre backing disc
    poly(c, [(220, 1350), (300, 1010), (540, 950), (780, 1010), (860, 1350)], navy)                  # shoulders
    poly(c, [(700, 990), (820, 1080), (420, 1350), (300, 1350)], coral)                              # saree: one big diagonal
    line(c, [(700, 990), (300, 1350)], 6, gold)
    poly(c, [(505, 840), (575, 840), (580, 970), (500, 970)], skin)
    poly(c, [(360, 340), (440, 300), (460, 1060), (330, 1100)], BLACK)                              # long hair panel on one side only
    c.save()
    c.translate(18, 6)
    c.translate(545, 590)
    c.scale(1, 1.35)
    c.arc(0, 0, 190, 0, TAU)                                                                         # egg-shaped face, off-register
    c.restore()
    c.set_source_rgb(*skin)
    c.fill()
    c.save()
    c.translate(545, 590)
    c.scale(1, 1.35)
    c.arc(0, 0, 190, 0, TAU)
    c.restore()
    c.set_source_rgb(*BLACK)
    c.set_line_width(3.5)
    c.stroke()
    poly(c, [(360, 470), (420, 360), (545, 330), (680, 370), (735, 470), (640, 400), (545, 390), (450, 410)], BLACK)  # hair cap
    line(c, [(545, 335), (545, 445)], 3, gold)                                                       # tikka
    poly(c, [(545, 440), (560, 462), (545, 484), (530, 462)], red)
    circ(c, 548, 520, 10, red)                                                                       # bindi
    circ(c, 470, 590, 16, BLACK)                                                                     # eyes: one big dot, one smaller with lashes
    circ(c, 465, 584, 5, (1, 1, 1))
    for a in (-2.4, -2.0, -1.6):
        line(c, [(470 + 18 * math.cos(a), 590 + 18 * math.sin(a)), (470 + 34 * math.cos(a), 590 + 34 * math.sin(a))], 3.5)
    circ(c, 625, 595, 12, BLACK)
    for a in (-1.5, -1.1, -0.7):
        line(c, [(625 + 14 * math.cos(a), 595 + 14 * math.sin(a)), (625 + 28 * math.cos(a), 595 + 28 * math.sin(a))], 3.5)
    line(c, [(430, 550), (500, 538)], 4)                                                             # brows: one tilted worried
    line(c, [(600, 540), (665, 552)], 4)
    line(c, [(552, 610), (535, 690), (560, 694)], 3)                                                 # nose: one angle
    poly(c, [(520, 760), (548, 746), (578, 760), (548, 776)], red)                                   # lips: a small diamond
    circ(c, 395, 700, 16, gold)                                                                      # jhumka (single, asymmetric)
    poly(c, [(380, 700), (395, 740), (410, 700)], gold)


# ---------------------------------------------------------------------- Arjun: square head, swoop of hair
def arjun(c):
    skin, mustard, navy, red = hexc("#c98b5a"), hexc("#e3a72f"), hexc("#22325c"), hexc("#c0312b")
    poly(c, [(210, 1350), (290, 1020), (540, 960), (790, 1020), (870, 1350)], mustard)
    poly(c, [(290, 1020), (470, 975), (420, 1350), (210, 1350)], navy)                              # open coat: two blocks
    poly(c, [(790, 1020), (610, 975), (680, 1350), (870, 1350)], navy)
    poly(c, [(495, 820), (590, 820), (595, 985), (490, 985)], skin)
    line(c, [(492, 900), (542, 930), (594, 900)], 3.5, red)                                          # red thread
    circ(c, 542, 930, 8, red)
    head = [(370, 400), (700, 380), (720, 700), (640, 850), (450, 860), (360, 700)]                   # boxy head
    poly(c, head, skin, dx=-16, dy=10)
    line(c, head, 3.5, close=True)
    # the comma swoop: one big black block sweeping across, ending in a round curl
    poly(c, [(350, 470), (380, 300), (560, 250), (720, 300), (740, 420), (690, 470), (640, 420), (560, 470), (470, 430), (420, 500)], BLACK)
    circ(c, 640, 470, 30, BLACK)
    circ(c, 652, 470, 13, skin)
    poly(c, [(405, 555), (500, 540), (500, 560), (410, 575)], BLACK)                                 # brows: uneven bars
    poly(c, [(585, 548), (690, 530), (690, 552), (585, 570)], BLACK)
    circ(c, 455, 615, 13, BLACK)                                                                     # eyes: two dots at different heights
    circ(c, 640, 605, 13, BLACK)
    circ(c, 450, 610, 4, (1, 1, 1))
    circ(c, 635, 600, 4, (1, 1, 1))
    line(c, [(548, 625), (520, 720), (560, 720)], 3.5)                                               # L-shaped nose
    poly(c, [(495, 775), (585, 770), (580, 800), (500, 805)], BLACK)                                 # mouth: determined slot
    poly(c, [(505, 778), (575, 774), (573, 784), (507, 788)], (1, 1, 1))


# ---------------------------------------------------------------------- Guru: big circle, triangle beard
def guru(c):
    skin, saffron, white, ochre = hexc("#d8a273"), hexc("#e8822b"), hexc("#f4f1ea"), hexc("#b5562a")
    c.arc(540, 1350, 360, math.pi, 0)                                                               # shoulders: a half disc
    c.set_source_rgb(*saffron)
    c.fill()
    poly(c, [(330, 1080), (610, 1350), (520, 1350), (300, 1130)], ochre)
    circ(c, 548, 560, 230, skin)                                                                     # head: a big circle, off-register line
    c.arc(530, 552, 230, 0, TAU)
    c.set_source_rgb(*BLACK)
    c.set_line_width(3.5)
    c.stroke()
    circ(c, 540, 300, 42, white)                                                                     # topknot
    line(c, [(470, 288), (612, 270)], 6, ochre)
    poly(c, [(318, 520), (330, 420), (380, 560)], white)                                             # side hair tufts (uneven)
    poly(c, [(770, 500), (752, 410), (712, 540)], white)
    for k in range(3):                                                                               # tilak
        line(c, [(490, 430 + k * 16), (590, 425 + k * 16)], 5, white)
    circ(c, 540, 470, 9, hexc("#c0312b"))
    arc_line(c, 470, 560, 28, 0.2, math.pi - 0.2, 5)                                                  # eyes closed: two calm arcs
    arc_line(c, 615, 552, 24, 0.25, math.pi - 0.25, 5)
    line(c, [(430, 515), (500, 525)], 4, white)
    line(c, [(585, 520), (650, 508)], 4, white)
    line(c, [(548, 575), (565, 650), (535, 655)], 3.5)
    poly(c, [(420, 690), (690, 680), (560, 1040)], white)                                            # beard: one long triangle
    line(c, [(420, 690), (560, 1040), (690, 680)], 3.5)
    poly(c, [(450, 690), (540, 665), (640, 690), (540, 700)], white)
    line(c, [(450, 690), (540, 665), (640, 690)], 3.5)
    for k in range(9):                                                                               # rosary dots, asymmetric arc
        a = math.pi * (0.2 + k * 0.08)
        circ(c, 540 + math.cos(a) * 250, 1080 + math.sin(a) * 120, 11, ochre)


PORTRAITS = [("raktaasur", raktaasur), ("nila", nila), ("arjun", arjun), ("guru", guru)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    tiles = []
    for name, fn in PORTRAITS:
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        c = cairo.Context(surf)
        c.set_source_rgb(1, 1, 1)
        c.paint()
        fn(c)
        path = os.path.join(OUT, f"{name}.png")
        surf.write_to_png(path)
        tiles.append(Image.open(path))
    sheet = Image.new("RGB", (W, H), "white")
    for k, im in enumerate(tiles):
        sheet.paste(im.resize((W // 2, H // 2)), ((k % 2) * W // 2, (k // 2) * H // 2))
    sheet.save(os.path.join(OUT, "upa_sheet.png"))
    print("done")
