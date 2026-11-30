"""WALK - the Korean-style cast walking toward camera (cut-out walk cycle), 1080x1920, ~19 s, with aura phonk.

Rig: legs lift + bend at the knee in turn, arms swing opposite to the legs, body bobs + sways, coat tails /
gown / robe hems swing, perspective floor scrolls toward the viewer.
Usage: python walk.py [--preview t1,t2]
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import korean_rig as kr  # noqa: E402
import shade3d  # noqa: E402

W, H, FPS = 1080, 1920, 30
DUR = 19.0
FRAMES = os.path.join(HERE, "frames")
MUSIC_DIR = os.path.join(HERE, "..", "..", "music")
STEP = 0.95                        # seconds per full walk cycle (two steps)
TAU = 2 * math.pi
LINE = kr.LINE

CASTS = {
    "hidden": dict(solo=[("arjun", 1.6), ("raktaasur", 5.0), ("nila", 8.4), ("guru", 11.8)],
                   bg={"arjun": (0.98, 0.88, 0.82), "raktaasur": (0.86, 0.9, 0.97), "nila": (0.96, 0.92, 0.78), "guru": (0.88, 0.9, 0.84)},
                   info={"arjun": ("ARJUN", "THE HIDDEN PRINCE"), "raktaasur": ("RAKTAASUR", "THE DEMON KING"),
                         "nila": ("QUEEN NILA", "THE LOST QUEEN"), "guru": ("GURU VISHWA", "THE ONE WHO KNOWS")},
                   title=("THE HIDDEN", "PRINCE", 150, 190), order=["guru", "raktaasur", "arjun", "nila"],
                   end=("THE HIDDEN PRINCE", "CHAPTER 1  ·  COMING SOON"), music="aura_phonk_01.mp3",
                   out="hidden_prince_cast_walk.mp4", bindu=False),
    "guardians": dict(solo=[("agni", 1.6), ("vajra", 5.0), ("varuna", 8.4), ("bhumi", 11.8)],
                      bg={"agni": (1.0, 0.86, 0.76), "vajra": (0.84, 0.9, 1.0), "varuna": (0.8, 0.95, 0.93), "bhumi": (0.9, 0.93, 0.82)},
                      info={"agni": ("AGNI", "LORD OF FIRE"), "vajra": ("VAJRA", "THE LIGHTNING"), "varuna": ("VARUNA", "MASTER OF STORMS"),
                            "bhumi": ("BHUMI", "THE UNBREAKABLE")},
                      title=("GUARDIANS OF", "THE LAST LIGHT", 120, 130), order=["bhumi", "agni", "varuna", "vajra"],
                      end=("GUARDIANS OF THE LAST LIGHT", "NEW LOOK  ·  SAME LIGHT"), music="bindu_last_light_theme.mp3",
                      out="guardians_cast_walk.mp4", bindu=True),
}
CFG = CASTS[os.environ.get("WALK_CAST", "hidden")]
SOLO, BG, INFO = CFG["solo"], CFG["bg"], CFG["info"]
SOLO_LEN = 3.4
T_GROUP = 15.2
_bindu = None


def bindu(c, x, y, R, t):
    """Bindu (the last star) from episode 5, hopping."""
    global _bindu
    if _bindu is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("ep05", os.path.join(HERE, "..", "..", "guardians", "ep05_bindu_origin", "render.py"))
        _bindu = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_bindu)
    hop = abs(math.sin(t * math.pi / 0.42)) * 60
    c.save()
    c.translate(x, y + 20)
    c.scale(1 - 0.0015 * hop, 0.14)
    c.arc(0, 0, R * 1.1, 0, TAU)
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.12)
    c.fill()
    _bindu.bindu(c, x, y - hop, R, t, 1.0, (0.2, -0.2), "open", 0.9, 1.0, 0.3)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ====================================================================== body drawing in body units
def poly(c, pts, fill, lw):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgb(*fill)
    c.fill_preserve()
    c.set_source_rgb(*LINE)
    c.set_line_width(lw)
    c.stroke()


def limb(c, pts, w0, w1, fill, lw):
    """Thick tapered limb along a polyline (hip->knee->ankle or shoulder->elbow->wrist)."""
    L, R = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        d = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / d, dx / d
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    poly(c, L + R[::-1], fill, lw)


def walker(c, x, y, k, who, ph):
    """x, y = eye line on screen; k = body scale; ph = walk phase (radians)."""
    cs = kr.PEOPLE[who]
    skin = kr.hexc(cs["skin"])
    c1, c2, c3 = kr.hexc(cs["c1"]), kr.hexc(cs["c2"]), kr.hexc(cs["c3"])
    out = cs["outfit"]
    fem = cs["fem"]
    build = cs.get("build", 1.0)
    sw = (92 if fem else 112) * build
    lift = [max(0.0, math.sin(ph)), max(0.0, math.sin(ph + math.pi))]          # [left, right] foot lift 0..1
    bob = 5 * math.cos(2 * ph)                     # smooth: one gentle rise per step, no sharp kinks
    sway = 3.5 * math.sin(ph)
    lw = 2.4 / k
    hx, hy = x + sway * k, y + bob * k             # head locked to the body (no separate wobble)
    ph_ = kr.Pen(c, hx, hy, k * 1.14, "color")
    kr.hair_back(ph_, cs)
    c.save()
    c.translate(x + sway * k, y - 34 * k + bob * k)
    c.scale(k, k)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # ground shadow (undo the bob so it stays on the floor)
    c.save()
    c.translate(-sway, 1322 - bob)
    c.scale(1, 0.14)
    c.arc(0, 0, 150, 0, TAU)
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.13)
    c.fill()

    def legs():
        for i, sd in enumerate((-1, 1)):
            lf = lift[i]
            hip = (sd * 40, 600)
            knee = (sd * (42 + 14 * lf), 940 - 30 * lf)
            ankle = (sd * (40 + 4 * lf), 1280 - 70 * lf - bob * 0.0)
            col = kr.hexc("#1a1a22") if out == "king" else kr.hexc("#22222c")
            limb(c, [hip, knee, ankle], 70, 52, col, lw)
            s = 1.0 - 0.12 * lf                                                 # lifted foot slightly smaller/turned
            ax, ay = ankle
            poly(c, [(ax - sd * 22 * s, ay - 4), (ax + sd * 34 * s, ay - 4), (ax + sd * 44 * s, ay + 32 * s), (ax - sd * 26 * s, ay + 36 * s)],
                 kr.hexc("#16141a"), lw)

    def hem_feet():
        for i, sd in enumerate((-1, 1)):
            lf = lift[i]
            fx, fy = sd * 38, 1296 - 40 * lf
            poly(c, [(fx - 24, fy), (fx + 24, fy), (fx + 28, fy + 26), (fx - 28, fy + 26)], kr.hexc("#3a2a20"), lw)

    if out in kr.OUTFIT:
        legs()
        top_k, outer_k, tails = kr.OUTFIT[out]
        top = {"c1": c1, "c2": c2, "c3": c3}[top_k]
        poly(c, [(-sw, 190), (sw, 190), (92 * build, 610), (-92 * build, 610)], top, lw)
        if out == "hoodie":                                                    # hood ring + zip + pocket
            poly(c, [(-60, 176), (60, 176), (44, 214), (-44, 214)], kr.mix(c1, (0, 0, 0), 0.2), lw)
            c.move_to(0, 214)
            c.line_to(0, 600)
            c.set_source_rgb(*c3)
            c.set_line_width(5)
            c.stroke()
            poly(c, [(-60, 470), (60, 470), (70, 580), (-70, 580)], kr.mix(c1, (0, 0, 0), 0.12), lw)
            poly(c, [(-sw * 0.95, 600), (sw * 0.95, 600), (sw * 0.98, 640), (-sw * 0.98, 640)], kr.mix(c1, (0, 0, 0), 0.2), lw)
        if outer_k:
            outer = {"c1": c1, "c2": c2, "c3": c3}[outer_k]
            for i, sd in enumerate((-1, 1)):
                swing = (26 if tails > 800 else 6) * math.sin(ph + (0 if sd < 0 else math.pi)) * -1
                pts = [(sd * 26, 170), (sd * (sw + 8), 196), (sd * (sw + 6), min(600, tails)), (sd * (sw + 10) + swing, tails),
                       (sd * 40 + swing * 0.6, tails), (sd * 36, min(520, tails - 40)), (sd * 10, 240)]
                poly(c, pts, outer, lw)
                if out == "king":
                    c.move_to(sd * 10, 240)
                    c.line_to(sd * 36, 520)
                    c.line_to(sd * 40 + swing * 0.6, tails)
                    c.set_source_rgb(*c2)
                    c.set_line_width(5)
                    c.stroke()
                    poly(c, [(sd * 20, 170), (sd * 46, 112), (sd * 54, 196), (sd * 30, 206)], kr.mix(c1, (1, 1, 1), 0.12), lw)
                if out == "bomber":                                            # ribbed hem + cuffs stripe
                    poly(c, [(sd * 40, tails - 30), (sd * (sw + 10), tails - 30), (sd * (sw + 10), tails), (sd * 40, tails)], c3, lw)
                if out == "utility":                                           # chest pockets
                    poly(c, [(sd * 50, 300), (sd * 96, 300), (sd * 96, 360), (sd * 50, 360)], kr.mix(outer, (0, 0, 0), 0.2), lw)
                if out == "trench":                                            # belt
                    poly(c, [(sd * 30, 560), (sd * (sw + 8), 560), (sd * (sw + 8), 590), (sd * 30, 590)], kr.mix(outer, (0, 0, 0), 0.25), lw)
        if out == "coat":
            poly(c, [(-74, 566), (74, 566), (76, 604), (-76, 604)], kr.hexc("#141418"), lw)
        elif out == "king":
            poly(c, [(0, 236), (10, 254), (0, 272), (-10, 254)], c2, lw)
    else:
        hem_feet()
        hs = 16 * math.sin(ph)
        if out == "gown":
            poly(c, [(-sw, 190), (sw, 190), (76, 600), (126 + hs, 1296), (-126 + hs, 1296), (-76, 600)], c1, lw)
            poly(c, [(40, 620), (116 + hs, 1294), (70 + hs, 1294), (14, 650)], kr.mix(c1, (0, 0, 0), 0.25), lw * 0.5)
            c.move_to(-122 + hs, 1276)
            c.line_to(122 + hs, 1276)
            c.set_source_rgb(*c2)
            c.set_line_width(5)
            c.stroke()
            poly(c, [(70, 196), (40, 300), (-40, 420), (-80, 600), (-40, 610), (10, 440), (60, 300), (100, 230)], c3, lw)
        else:  # robe
            poly(c, [(-sw, 190), (sw, 190), (104, 560), (134 + hs, 1304), (-134 + hs, 1304), (-104, 560)], c1, lw)
            poly(c, [(30, 580), (124 + hs, 1302), (84 + hs, 1302), (10, 620)], kr.mix(c1, (0.5, 0.4, 0.3), 0.25), lw * 0.5)
            poly(c, [(-70, 200), (60, 560), (110, 560), (-20, 190)], c2, lw)
            for kk in range(12):
                a = math.pi * (0.15 + kk / 11 * 0.7)
                c.arc(math.cos(a) * 50, 170 + math.sin(a) * 80, 6, 0, TAU)
                c.set_source_rgb(*c3)
                c.fill()
    # arms swing opposite to the same-side leg (forward arm rises a little and comes toward the body)
    for i, sd in enumerate((-1, 1)):
        s = math.sin(ph + (math.pi if sd < 0 else 0))
        sh = (sd * (sw - 4), 206)
        el = (sd * (sw + 20 - 4 * s), 450 - 12 * abs(s))
        wr = (sd * (sw + 16 - 16 * s), 680 - 46 * max(0.0, s) + 10 * max(0.0, -s))
        limb(c, [sh, el, wr], 56, 44, c1, lw)
        wx, wy = wr
        kr.hand(c, wx, wy - 10, -sd, skin, lw, s=1.75 + 0.12 * s)
    c.restore()
    kr.head(ph_, cs, back=False)


# ====================================================================== scene
def floor(c, t, top_col, floor_col, speed=1.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top_col)
    g.add_color_stop_rgb(1, *[v * 0.92 for v in top_col])
    c.set_source(g)
    c.paint()
    hz = 1080
    c.rectangle(0, hz, W, H - hz)
    c.set_source_rgb(*floor_col)
    c.fill()
    # floor stripes rush toward the viewer (we walk forward)
    for kk in range(14):
        z = ((kk + t * 1.6 * speed) % 14) / 14
        y = hz + (H - hz) * z ** 2.2
        hh = 4 + 40 * z ** 2
        c.rectangle(0, y, W, hh)
        c.set_source_rgba(1, 1, 1, 0.18 + 0.25 * z)
        c.fill()
    for sd in (-1, 1):                                                       # converging side lines
        c.move_to(W / 2 + sd * 40, hz)
        c.line_to(W / 2 + sd * 900, H)
        c.set_source_rgba(0, 0, 0, 0.08)
        c.set_line_width(3)
        c.stroke()


def text(c, s, x, y, size, col, font="Bangers", a=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    c.move_to(x - c.text_extents(s).x_advance / 2, y)
    c.set_source_rgba(*col, a)
    c.show_text(s)


LINES = [kr.LINE, kr.INK, (0.08, 0.06, 0.08)]


def layer3d(c, draw):
    surf = shade3d.render3d(W, H, draw, LINES)
    c.set_source_surface(surf, 0, 0)
    c.paint()


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    ph = t / STEP * TAU
    if t < SOLO[0][1]:                                                       # title
        c.set_source_rgb(1.0, 0.97, 0.93)
        c.paint()
        a = ease(t / 0.4)
        l1, l2, s1, s2 = CFG["title"]
        text(c, l1, W / 2, 860, s1, (0.1, 0.09, 0.1), a=a)
        text(c, l2, W / 2, 860 + s2 * 0.92, s2, (0.65, 0.12, 0.17), a=a)
        if CFG["bindu"]:
            bindu(c, W / 2, 1480, 70, t)
        text(c, "MEET THE CAST", W / 2, 1140, 54, (0.3, 0.28, 0.3), "Inter Display Black", a=ease((t - 0.5) / 0.4))
    elif t < T_GROUP:
        for who, t0 in SOLO:
            if t0 <= t < t0 + SOLO_LEN:
                lt = t - t0
                floor(c, t, BG[who], [v * 0.82 for v in BG[who]])
                k = 0.84 + 0.05 * lt                                        # creeping closer while walking
                layer3d(c, lambda cc: walker(cc, W / 2, 1560 - 1290 * k, k, who, ph))
                nm, role = INFO[who]
                a = ease((lt - 0.25) / 0.35) * (1 - ease((lt - SOLO_LEN + 0.35) / 0.3))
                c.rectangle(0, 1590, W, 210)
                c.set_source_rgba(0.08, 0.06, 0.08, 0.82 * a)
                c.fill()
                text(c, nm, W / 2, 1680, 120, (1, 1, 1), a=a)
                text(c, role, W / 2, 1745, 44, (1.0, 0.8, 0.35), "Inter Display Black", a=a)
                f = 1 - ease(lt / 0.25)                                     # quick flash on each cut
                c.set_source_rgba(1, 1, 1, f)
                c.paint()
    else:                                                                    # everyone together
        lt = t - T_GROUP
        floor(c, t, (1.0, 0.95, 0.88), (0.88, 0.8, 0.72))
        order = CFG["order"]

        def group(cc):
            for i, who in enumerate(order):
                x = 170 + i * 247
                kk = 0.46
                walker(cc, x, 1480 - 1290 * kk + (i % 2) * 24, kk, who, ph + i * 0.7)
        layer3d(c, group)
        a = ease((lt - 0.3) / 0.4)
        if CFG["bindu"]:
            bindu(c, W / 2 + 330 - lt * 40, 1530, 42, t)
        e1, e2 = CFG["end"]
        text(c, e1, W / 2, 1700, 110 if len(e1) < 20 else 78, (0.1, 0.09, 0.1), a=a)
        text(c, e2, W / 2, 1780, 44, (0.65, 0.12, 0.17), "Inter Display Black", a=a)
        c.set_source_rgba(1, 1, 1, 1 - ease(lt / 0.25))
        c.paint()
    return surf


def write(i):
    frame(i / FPS).write_to_png(os.path.join(FRAMES, f"f{i:04d}.png"))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for s in sys.argv[2].split(","):
            frame(float(s)).write_to_png(os.path.join(HERE, "preview", f"p{float(s):05.2f}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    n = int(DUR * FPS)
    with Pool(4) as p:
        p.map(write, range(n), chunksize=10)
    mp4 = os.path.join(HERE, CFG["out"])
    MUSIC = os.path.join(MUSIC_DIR, CFG["music"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%04d.png"),
                    "-i", MUSIC, "-af", f"afade=t=out:st={DUR - 1.2}:d=1.2", "-c:v", "libx264", "-preset", "slow", "-crf", "23",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
