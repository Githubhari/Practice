"""Hand-style pencil portrait: RAKTAASUR (human form), 3/4 view turned to the viewer's left, light from top-left.
Usage: python sketch_raktaasur.py -> human_sketches/raktaasur.png
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pencil import Sheet, bez, chain  # noqa: E402

W, H = 1080, 1350
U, CX, CY = 600, 560, 560


def P(x, y):
    return (CX + x * U, CY + y * U)


def B(*pts, n=40):
    return bez(*[P(*p) for p in pts], n=n)


def poly(*pts):
    return [P(*p) for p in pts]


def draw(sh, crown=True):
    r = random.Random(3)
    # ---------------- construction (faint, like the artist's first pass)
    sh.construct([P(0.12 + 0.4 * math.cos(a), -0.14 + 0.4 * math.sin(a)) for a in [k / 60 * math.tau for k in range(61)]])
    sh.construct(B((-0.02, -0.55), (-0.12, -0.2), (-0.12, 0.2), (-0.04, 0.62)))           # centre line (turned)
    sh.construct(B((-0.3, 0.02), (-0.1, 0.0), (0.15, 0.0), (0.36, 0.02)))                 # eye line
    sh.construct(B((-0.3, 0.24), (-0.1, 0.23), (0.15, 0.23), (0.34, 0.24)))               # nose line

    # ---------------- long hair behind (flowing strokes)
    for k in range(70):
        x0 = r.uniform(0.15, 0.55)
        y0 = r.uniform(-0.5, -0.1)
        sh.curve(P(x0, y0), P(x0 + 0.12, y0 + 0.3), P(x0 + 0.12 + r.uniform(-0.05, 0.05), 0.55), P(x0 + 0.08 + r.uniform(-0.04, 0.1), 1.0 + r.uniform(-0.1, 0.1)),
                 dark=r.uniform(0.25, 0.6), w=1.4, passes=1, seg=90, jitter=1.0)
    sh.hatch(poly((0.38, -0.2), (0.62, 0.1), (0.66, 1.0), (0.4, 1.0), (0.4, 0.4)), ang=1.35, gap=4.5, dark=0.45, w=1.2, length=90)
    sh.smudge(poly((0.4, -0.2), (0.62, 0.1), (0.66, 1.0), (0.42, 1.0)), 0.15)

    # ---------------- neck + shoulders (armor + collar, loose)
    sh.curve(P(0.04, 0.55), P(0.03, 0.68), P(0.01, 0.8), P(-0.02, 0.95), dark=0.7, w=2.2)          # throat
    sh.curve(P(0.02, 0.66), P(-0.01, 0.69), P(-0.01, 0.72), P(0.02, 0.74), dark=0.4, w=1.6, passes=2)  # adam's apple
    sh.curve(P(0.34, 0.38), P(0.36, 0.6), P(0.38, 0.8), P(0.42, 0.95), dark=0.6, w=2.0)           # back of neck
    sh.hatch(poly((0.04, 0.55), (0.34, 0.4), (0.36, 0.7), (0.1, 0.75), (0.03, 0.66)), ang=-1.1, gap=5, dark=0.45)
    sh.smudge(poly((0.04, 0.56), (0.34, 0.42), (0.36, 0.62), (0.05, 0.64)), 0.22)
    # high collar
    sh.curve(P(-0.2, 1.0), P(-0.24, 0.86), P(-0.22, 0.72), P(-0.16, 0.62), dark=0.85, w=2.8)
    sh.curve(P(-0.16, 0.62), P(-0.12, 0.74), P(-0.1, 0.86), P(-0.1, 1.0), dark=0.6, w=2.0)
    sh.curve(P(0.48, 0.92), P(0.52, 0.75), P(0.5, 0.6), P(0.44, 0.5), dark=0.8, w=2.6)
    sh.hatch(poly((-0.22, 0.72), (-0.16, 0.62), (-0.1, 0.86), (-0.12, 1.0), (-0.2, 1.0)), ang=-0.4, gap=4, dark=0.6, cross=True)
    # shoulders / pauldrons
    sh.curve(P(-0.2, 1.0), P(-0.4, 1.02), P(-0.7, 1.08), P(-0.85, 1.3), dark=0.8, w=2.6)
    sh.curve(P(0.48, 0.92), P(0.7, 0.95), P(0.9, 1.05), P(1.0, 1.3), dark=0.8, w=2.6)
    sh.curve(P(-0.35, 1.02), P(-0.5, 0.92), P(-0.75, 0.95), P(-0.88, 1.12), dark=0.7, w=2.2)      # pauldron edge
    sh.curve(P(0.55, 0.95), P(0.72, 0.86), P(0.92, 0.92), P(1.02, 1.1), dark=0.7, w=2.2)
    sh.hatch(poly((0.5, 0.95), (1.0, 1.05), (1.05, 1.4), (0.5, 1.4)), ang=-0.6, gap=5, dark=0.5, cross=True)
    sh.hatch(poly((-0.85, 1.1), (-0.1, 1.0), (0.0, 1.4), (-0.85, 1.4)), ang=-0.6, gap=8, dark=0.25)
    sh.curve(P(-0.1, 1.05), P(0.05, 1.12), P(0.2, 1.12), P(0.4, 1.02), dark=0.6, w=2.0)          # gold trim V
    sh.curve(P(-0.08, 1.1), P(0.06, 1.18), P(0.2, 1.18), P(0.38, 1.08), dark=0.45, w=1.6)

    # ---------------- face contour (front plane on the left)
    face = chain(B((-0.2, -0.42), (-0.25, -0.3), (-0.28, -0.15), (-0.27, -0.05)),              # forehead -> brow ridge
                 B((-0.27, -0.05), (-0.25, 0.0), (-0.24, 0.03), (-0.26, 0.09)),                 # eye socket dip
                 B((-0.26, 0.09), (-0.28, 0.14), (-0.27, 0.22), (-0.24, 0.3)),                  # cheekbone
                 B((-0.24, 0.3), (-0.21, 0.4), (-0.16, 0.47), (-0.12, 0.52)),                   # cheek -> jaw
                 B((-0.12, 0.52), (-0.1, 0.56), (-0.06, 0.6), (0.0, 0.61)))                     # chin
    sh.stroke(face, dark=0.85, w=2.6, passes=3)
    jaw = chain(B((0.0, 0.61), (0.1, 0.61), (0.24, 0.56), (0.32, 0.46)), B((0.32, 0.46), (0.35, 0.4), (0.35, 0.3), (0.33, 0.2)))
    sh.hatch(poly((-0.24, 0.16), (-0.12, 0.2), (-0.14, 0.34), (-0.22, 0.36)), ang=-1.2, gap=5, dark=0.3)    # far cheek hollow
    sh.curve(P(0.0, 0.14), P(0.03, 0.22), P(0.06, 0.3), P(0.08, 0.36), dark=0.35, w=1.6, passes=2)           # cheekbone plane edge
    sh.stroke(jaw, dark=0.9, w=2.8, passes=3)
    # ear
    ear = chain(B((0.3, 0.0), (0.36, -0.05), (0.43, -0.02), (0.43, 0.08)), B((0.43, 0.08), (0.43, 0.16), (0.38, 0.22), (0.33, 0.22)))
    sh.stroke(ear, dark=0.75, w=2.2)
    sh.curve(P(0.34, 0.03), P(0.39, 0.01), P(0.41, 0.08), P(0.37, 0.14), dark=0.5, w=1.6, passes=2)
    sh.hatch(poly((0.33, 0.02), (0.4, 0.04), (0.39, 0.15), (0.34, 0.18)), ang=1.2, gap=3.5, dark=0.45)

    # ---------------- shading on the face (light from top-left -> right/near side in shadow)
    cheek_plane = poly((0.06, 0.08), (0.2, 0.06), (0.31, 0.15), (0.32, 0.4), (0.2, 0.5), (0.12, 0.34), (0.08, 0.2))
    sh.hatch(cheek_plane, ang=-1.0, gap=4.5, dark=0.5, length=45)
    sh.smudge(cheek_plane, 0.16)
    sh.hatch(poly((0.1, -0.42), (0.3, -0.38), (0.32, -0.05), (0.2, -0.1), (0.12, -0.2)), ang=-1.0, gap=5, dark=0.4)   # temple
    sh.hatch(poly((0.02, 0.5), (0.2, 0.48), (0.28, 0.44), (0.1, 0.6), (0.0, 0.61)), ang=-0.8, gap=4, dark=0.55)       # under jaw
    sh.smudge_ellipse(*P(-0.04, 0.03), 0.06 * U, 0.035 * U, 0.22)                         # nose-bridge / inner socket
    sh.smudge_ellipse(*P(0.07, -0.01), 0.09 * U, 0.04 * U, 0.2)                           # near eye socket
    sh.smudge_ellipse(*P(-0.19, 0.0), 0.05 * U, 0.03 * U, 0.18)                           # far eye socket
    sh.hatch(poly((-0.08, 0.04), (-0.02, 0.06), (-0.04, 0.22), (-0.1, 0.24)), ang=1.3, gap=4, dark=0.35)               # nose side

    # ---------------- eyes (narrow, sharp, half-lidded = dangerous)
    def eye(cx, w, h, far):
        x0, x1 = cx - w / 2, cx + w / 2
        up = B((x0, 0.02), (x0 + w * 0.25, -h), (x1 - w * 0.2, -h * 1.05), (x1, -0.005))
        lo = B((x1, -0.005), (x1 - w * 0.25, h * 0.6), (x0 + w * 0.3, h * 0.65), (x0, 0.02))
        sh.stroke(up, dark=1.0, w=4.6 if not far else 3.8, passes=4)                     # heavy upper lid
        sh.stroke(lo, dark=0.4, w=1.4, passes=2)
        sh.curve(P(x0 + w * 0.15, -h * 1.5), P(x0 + w * 0.4, -h * 2.2), P(x1 - w * 0.2, -h * 2.2), P(x1 + 0.005, -h * 1.0),
                 dark=0.5, w=1.6, passes=2)                                              # lid crease
        ix = cx - w * 0.08                                                                # gaze toward the left
        ir = h * 0.95
        iris = [P(ix + ir * math.cos(a), 0.005 + ir * math.sin(a)) for a in [k / 30 * math.tau for k in range(31)]]
        sh.stroke(iris, dark=0.55, w=1.4, passes=2, fade=False)
        for k in range(26):                                                               # radial iris strokes
            a = k / 26 * math.tau
            sh.line(P(ix + ir * 0.35 * math.cos(a), 0.005 + ir * 0.35 * math.sin(a)), P(ix + ir * 0.95 * math.cos(a), 0.005 + ir * 0.95 * math.sin(a)),
                    dark=0.3, w=1.0, passes=1, overshoot=0)
        sh.fill_dark(iris, 0.3)
        sh.fill_dark([P(ix + ir * 0.38 * math.cos(a), 0.005 + ir * 0.38 * math.sin(a)) for a in [k / 20 * math.tau for k in range(21)]], 0.92)
        sh.fill_dark(chain(up, B((x1, -0.005), (x1 - w * 0.2, -h * 0.55), (x0 + w * 0.25, -h * 0.5), (x0, 0.02))), 0.55)   # lid shadow
        sh.erase([P(ix + ir * 0.25 + 0.009 * math.cos(a), -ir * 0.25 + 0.009 * math.sin(a)) for a in [k / 12 * math.tau for k in range(13)]])  # catch-light
        sh.line(P(x1, -0.005), P(x1 + w * 0.15, -h * 0.5), dark=0.8, w=2.4, passes=2)       # outer flick
    eye(0.07, 0.15, 0.03, False)
    eye(-0.18, 0.09, 0.027, True)

    # brows: thick, angled down toward the nose (cold, sharp)
    for (a, b, c, d) in (((-0.02, -0.07), (0.05, -0.1), (0.12, -0.115), (0.19, -0.09)), ((-0.25, -0.1), (-0.2, -0.11), (-0.14, -0.1), (-0.09, -0.07))):
        for k in range(8):
            o = k * 0.0035
            sh.curve(P(a[0], a[1] + o), P(b[0], b[1] + o), P(c[0], c[1] + o), P(d[0], d[1] + o * 0.5), dark=0.85, w=2.6, passes=1, seg=40)
        for k in range(18):                                                               # hair strokes in the brow
            t = k / 17
            x = a[0] + (d[0] - a[0]) * t
            y = a[1] + (d[1] - a[1]) * t - 0.012 * math.sin(math.pi * t)
            sh.line(P(x, y + 0.01), P(x + 0.018, y - 0.008), dark=0.55, w=1.3, passes=1, overshoot=0)

    # ---------------- nose (projects to the left)
    sh.curve(P(-0.07, -0.02), P(-0.09, 0.07), P(-0.13, 0.15), P(-0.16, 0.21), dark=0.6, w=2.0)          # bridge edge
    sh.curve(P(-0.16, 0.21), P(-0.17, 0.24), P(-0.13, 0.26), P(-0.1, 0.25), dark=0.85, w=2.4)           # tip + underside
    sh.curve(P(-0.1, 0.25), P(-0.07, 0.27), P(-0.04, 0.27), P(-0.02, 0.24), dark=0.75, w=2.2)           # nostril wing
    sh.curve(P(-0.02, 0.24), P(-0.01, 0.21), P(-0.03, 0.18), P(-0.05, 0.18), dark=0.5, w=1.6, passes=2)
    sh.fill_dark(poly((-0.11, 0.25), (-0.08, 0.245), (-0.07, 0.26), (-0.1, 0.262)), 0.85)               # nostril
    sh.hatch(poly((-0.13, 0.26), (-0.02, 0.26), (-0.04, 0.3), (-0.12, 0.3)), ang=-0.3, gap=3.5, dark=0.35)  # cast shadow under nose

    # ---------------- mouth (cold smirk) + philtrum + chin
    sh.curve(P(-0.15, 0.375), P(-0.1, 0.385), P(-0.03, 0.385), P(0.04, 0.36), dark=0.9, w=2.6)
    sh.curve(P(0.04, 0.36), P(0.05, 0.355), P(0.06, 0.35), P(0.065, 0.345), dark=0.7, w=2.0, passes=2)    # smirk corner
    sh.curve(P(-0.13, 0.36), P(-0.1, 0.345), P(-0.07, 0.35), P(-0.05, 0.345), dark=0.4, w=1.4, passes=2)  # upper lip edge
    sh.curve(P(-0.11, 0.41), P(-0.07, 0.425), P(-0.02, 0.42), P(0.01, 0.405), dark=0.45, w=1.6, passes=2) # lower lip
    sh.hatch(poly((-0.1, 0.43), (0.0, 0.42), (-0.02, 0.47), (-0.09, 0.47)), ang=0.2, gap=3.5, dark=0.3)    # under lip
    sh.curve(P(-0.08, 0.28), P(-0.085, 0.31), P(-0.085, 0.33), P(-0.08, 0.345), dark=0.3, w=1.4, passes=1) # philtrum
    for k in range(260):                                                                  # stubble on jaw / chin
        x, y = r.uniform(-0.2, 0.3), r.uniform(0.3, 0.6)
        if (x + 0.05) ** 2 / 0.09 + (y - 0.45) ** 2 / 0.03 < 1 and y > 0.33 + 0.25 * max(0, -x - 0.1):
            sh.line(P(x, y), P(x + 0.004, y + 0.006), dark=0.35, w=1.1, passes=1, overshoot=0)

    # ---------------- hair: swept back, two strands falling on the forehead
    top = chain(B((-0.2, -0.42), (-0.15, -0.58), (0.05, -0.66), (0.25, -0.62)), B((0.25, -0.62), (0.45, -0.56), (0.55, -0.4), (0.55, -0.15)))
    sh.stroke(top, dark=0.9, w=2.8)
    hairline = B((-0.2, -0.42), (-0.1, -0.44), (0.05, -0.4), (0.3, -0.25))
    sh.stroke(hairline, dark=0.6, w=1.8, passes=2)
    for k in range(110):                                                                  # swept-back flow
        t = r.random()
        sx, sy = -0.18 + 0.45 * t, -0.42 + 0.17 * t
        sh.curve(P(sx, sy), P(sx + 0.1, sy - 0.15), P(sx + 0.3, sy - 0.12 + r.uniform(-0.05, 0.05)), P(0.5 + r.uniform(-0.05, 0.08), -0.1 + r.uniform(-0.15, 0.2)),
                 dark=r.uniform(0.3, 0.7), w=1.3, passes=1, seg=80, jitter=0.8)
    hair_shadow = poly((0.0, -0.6), (0.3, -0.6), (0.55, -0.4), (0.55, -0.1), (0.35, -0.2), (0.15, -0.35))
    sh.hatch(hair_shadow, ang=0.5, gap=4, dark=0.5, w=1.3, length=80)
    sh.smudge(hair_shadow, 0.18)
    sh.erase(poly((-0.08, -0.56), (0.08, -0.62), (0.2, -0.61), (0.06, -0.57), (-0.06, -0.52)))            # shine
    for (a, b, c, d) in (((-0.08, -0.44), (-0.14, -0.3), (-0.12, -0.18), (-0.16, -0.06)), ((-0.04, -0.44), (-0.06, -0.32), (-0.02, -0.22), (-0.05, -0.12))):
        for k in range(3):
            o = k * 0.004
            sh.curve(P(a[0] + o, a[1]), P(b[0] + o, b[1]), P(c[0] + o, c[1]), P(d[0] + o * 0.3, d[1]), dark=0.6, w=1.3, passes=1, seg=50)

    # ---------------- crown (in perspective, sits on the hair)
    if crown:
        base = B((-0.22, -0.48), (-0.05, -0.56), (0.25, -0.58), (0.5, -0.48), n=60)
        base2 = B((-0.21, -0.43), (-0.04, -0.5), (0.25, -0.52), (0.5, -0.42), n=60)
        sh.stroke(base, dark=0.85, w=2.4)
        sh.stroke(base2, dark=0.85, w=2.4)
        peaks = []
        for k in range(7):
            t = k / 6
            bx, by = base[int(t * 60)]
            hgt = (0.14 if k == 2 else 0.09) * U * (1 - 0.35 * t)
            peaks.append((bx, by))
            peaks.append((bx + 0.035 * U * (1 - 0.3 * t), by - hgt))
        peaks.append(base[-1])
        sh.stroke(peaks, dark=0.85, w=2.2, passes=2, seg=40)
        sh.hatch(chain(base[30:], base2[::-1][:31]), ang=0.2, gap=3, dark=0.45)
        gx, gy = base[18]
        gem = [(gx + 0.022 * U * math.cos(a), gy + 0.03 * U * math.sin(a) + 0.02 * U) for a in [k / 4 * math.tau for k in range(5)]]
        sh.stroke(gem, dark=0.9, w=2.0, passes=2, seg=30)
        sh.fill_dark(gem, 0.55)


if __name__ == "__main__":
    out = os.path.join(HERE, "human_sketches")
    os.makedirs(out, exist_ok=True)
    sh = Sheet(W, H, seed=11)
    draw(sh)
    sh.render(os.path.join(out, "raktaasur.png"))
    print("ok")
