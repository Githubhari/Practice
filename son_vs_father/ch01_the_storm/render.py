"""THE HIDDEN PRINCE - Chapter 1: THE STORM  (1080x1920, 53 s, no voice, subtitles only).

The Demon King Raktaasur takes Queen Nila from her palace on the night of a storm.
The REASON is deliberately hidden - only Guru Vishwa knows it (revealed in a later chapter).
Usage: python render.py [--preview t1,t2,...]
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(ROOT, "guardians"))
import manhwa2 as mh  # noqa: E402
from cinematic import finish  # noqa: E402

spec = importlib.util.spec_from_file_location("trailer_kit", os.path.join(ROOT, "guardians", "trailer", "render.py"))
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
text, glow, prog, ease_io, ease_out, ease_in, lerp, hexc = (kit.text, kit.glow, kit.prog, kit.ease_io, kit.ease_out,
                                                         kit.ease_in, kit.lerp, kit.hexc)
FONT, FONT_BLACK = kit.FONT, kit.FONT_BLACK
TAU = 2 * math.pi
W, H, FPS = 1080, 1920, 30
DUR = 53.0
NFRAMES = int(DUR * FPS)
FRAMES = os.path.join(HERE, "frames")
MUSIC = os.path.join(ROOT, "music", "the_storm_theme.wav")

GOLD, RED, MOON = hexc("#ffc94a"), hexc("#ff3040"), hexc("#cfe0ff")
INK = (0.02, 0.012, 0.03)
# scene starts
S_HOOK, S_TITLE, S_PALACE, S_DARK, S_ARRIVE, S_EYES, S_TAKEN, S_TIKKA, S_GURU, S_END = (0, 5, 9, 17, 22, 30, 35, 40, 44, 50)
FLASHES = [0.8, 2.2, 5.0, 19.6, 22.0, 25.4, 35.0, 37.5]
HITS = [(5.0, 18), (22.0, 30), (25.4, 14), (32.0, 16), (35.0, 45), (37.5, 25), (50.0, 22)]

SUBS = [
    (0.6, 2.6, ["Some stories begin with love..."], None),
    (2.8, 4.8, ["This one began", "with a STORM."], RED),
    (9.6, 12.2, ["The Kingdom of Light."], None),
    (12.5, 16.6, ["and its Queen...", "NILA."], GOLD),
    (17.6, 21.6, ["That night,", "every lamp went out."], None),
    (22.6, 25.0, ["No army. No war."], None),
    (25.6, 29.6, ["Just one man...", "RAKTAASUR."], RED),
    (30.4, 32.0, ["He did not come", "for the kingdom."], None),
    (32.3, 34.8, ["He came", "for HER."], RED),
    (40.6, 43.8, ["All that was left...", "was this."], GOLD),
    (44.4, 47.0, ["WHY did he take her?"], RED),
    (47.3, 49.8, ["Only one man knows.", "And one day... he will tell."], GOLD),
]


# ====================================================================== helpers
def flash(t):
    v = 0.0
    for f in FLASHES:
        if t >= f:
            d = t - f
            v = max(v, math.exp(-d * 9) + 0.6 * math.exp(-max(0, d - 0.12) * 12) * (d > 0.12))
    return min(1.0, v)


def shake(t):
    amp = sum(s * math.exp(-(t - ts) * 7) for ts, s in HITS if t >= ts)
    r = random.Random(int(t * FPS) * 7 + 1)
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def vgrad(ctx, stops, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, c in stops:
        g.add_color_stop_rgb(k, *c)
    ctx.set_source(g)
    ctx.paint()


def rain(ctx, t, n=260, a=0.35, slant=0.22, col=(0.75, 0.82, 1.0), length=70):
    r = random.Random(4242)
    ctx.set_line_width(2)
    for _ in range(n):
        x0, sp, ph, ln = r.uniform(-200, W + 200), r.uniform(1800, 2600), r.random(), r.uniform(0.6, 1.3) * length
        y = ((ph + t * sp / H) % 1.0) * (H + 300) - 150
        x = x0 + slant * y
        ctx.set_source_rgba(*col, a * r.uniform(0.4, 1))
        ctx.move_to(x, y)
        ctx.line_to(x + slant * ln, y + ln)
        ctx.stroke()


def clouds(ctx, t, col, a=0.8, y0=0, y1=700, n=16, seed=3, speed=18):
    r = random.Random(seed)
    for _ in range(n):
        x = (r.uniform(-300, W + 300) + t * speed * r.uniform(0.6, 1.4)) % (W + 600) - 300
        y, rad = r.uniform(y0, y1), r.uniform(180, 380)
        g = cairo.RadialGradient(x, y, 0, x, y, rad)
        g.add_color_stop_rgba(0, *col, a * r.uniform(0.5, 1))
        g.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(g)
        ctx.arc(x, y, rad, 0, TAU)
        ctx.fill()


def bolt(ctx, t, t0, x0, x1, seed, col=(0.85, 0.9, 1.0)):
    if t0 <= t < t0 + 0.35:
        a = 1 - (t - t0) / 0.35
        kit.lightning(ctx, x0, -20, x1, 900 + seed % 300, seed, col, 6, a)


def tinted(ctx, draw, tint=None, rim=None):
    """Draw something into a group, then light it: tint (rgba) multiplies over, rim adds a side light."""
    ctx.push_group()
    draw()
    if tint:
        ctx.set_operator(cairo.OPERATOR_ATOP)
        ctx.set_source_rgba(*tint)
        ctx.paint()
    if rim:
        (x0, y0, x1, y1), col, a = rim
        g = cairo.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgba(0, *col, a)
        g.add_color_stop_rgba(0.45, *col, 0)
        ctx.set_operator(cairo.OPERATOR_ATOP)
        ctx.set_source(g)
        ctx.paint()
    ctx.pop_group_to_source()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.paint()


def zoom(ctx, k, cx=W / 2, cy=H / 2):
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    ctx.translate(-cx, -cy)


# ====================================================================== silhouettes
def king_sil(ctx, x, y, s, t, reach=0.0, col=INK, eyes=0.0, eye_col=GOLD):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_source_rgb(*col)
    w = math.sin(t * 3.1) * 0.03
    ctx.move_to(-0.19, -0.78)                                    # cape
    ctx.curve_to(-0.32, -0.5, -0.36 + w, -0.2, -0.42 + w * 2, 0.02)
    ctx.curve_to(-0.2, -0.02 + w, 0.0, 0.03, 0.12, 0.0)
    ctx.line_to(0.19, -0.78)
    ctx.fill()
    ctx.move_to(-0.1, 0.0)                                       # legs
    ctx.line_to(-0.08, -0.46)
    ctx.line_to(0.09, -0.46)
    ctx.line_to(0.11, 0.0)
    ctx.line_to(0.03, 0.0)
    ctx.line_to(0.0, -0.3)
    ctx.line_to(-0.03, 0.0)
    ctx.fill()
    ctx.move_to(-0.2, -0.79)                                     # torso
    ctx.curve_to(-0.22, -0.82, 0.22, -0.82, 0.2, -0.79)
    ctx.line_to(0.11, -0.44)
    ctx.line_to(-0.11, -0.44)
    ctx.fill()
    for side in (-1, 1):                                         # pauldron spikes
        ctx.move_to(side * 0.14, -0.8)
        ctx.line_to(side * 0.26, -0.86)
        ctx.line_to(side * 0.21, -0.76)
        ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.055)
    ctx.move_to(-0.19, -0.76)                                    # left arm
    ctx.line_to(-0.23, -0.42)
    ctx.stroke()
    ang = lerp(math.pi / 2 - 0.15, math.pi * 0.06, ease_io(reach))
    ex, ey = 0.19 + math.cos(ang) * 0.36, -0.76 + math.sin(ang) * 0.36
    ctx.move_to(0.19, -0.76)
    ctx.line_to(ex, ey)
    ctx.stroke()
    ctx.move_to(-0.06, -0.86)                                    # long hair behind
    ctx.curve_to(-0.12, -0.8, -0.13, -0.7, -0.1, -0.62)
    ctx.line_to(0.08, -0.66)
    ctx.line_to(0.06, -0.86)
    ctx.fill()
    mh.ell(ctx, 0.0, -0.88, 0.062, 0.078)                        # head
    ctx.fill()
    ctx.rectangle(-0.03, -0.82, 0.06, 0.05)                      # neck
    ctx.fill()
    for k in range(5):                                           # crown
        cx = -0.05 + k * 0.025
        ctx.move_to(cx - 0.012, -0.94)
        ctx.line_to(cx, -1.0 - (0.02 if k == 2 else 0))
        ctx.line_to(cx + 0.012, -0.94)
        ctx.fill()
    ctx.restore()
    if eyes > 0:
        for dx in (-0.022, 0.022):
            ex_, ey_ = x + dx * s, y - 0.89 * s
            glow(ctx, ex_, ey_, 0.05 * s, eye_col, 0.8 * eyes)
            ctx.set_source_rgba(*mh.mix(eye_col, (1, 1, 1), 0.5), eyes)
            mh.ell(ctx, ex_, ey_, 0.009 * s, 0.004 * s)
            ctx.fill()


def queen_sil(ctx, x, y, s, t, col=INK, recoil=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(-0.08 * recoil)
    ctx.set_source_rgb(*col)
    w = math.sin(t * 2.7) * 0.04
    ctx.move_to(-0.06, -0.72)                                    # pallu flowing behind
    ctx.curve_to(-0.2, -0.6, -0.3 + w, -0.4, -0.38 + w * 2, -0.25)
    ctx.line_to(-0.3 + w, -0.2)
    ctx.curve_to(-0.2, -0.35, -0.12, -0.45, -0.05, -0.5)
    ctx.fill()
    ctx.move_to(-0.13, -0.76)                                    # body + saree
    ctx.curve_to(-0.14, -0.78, 0.14, -0.78, 0.13, -0.76)
    ctx.curve_to(0.09, -0.6, 0.08, -0.5, 0.07, -0.45)
    ctx.curve_to(0.12, -0.25, 0.16, -0.1, 0.18 + w * 0.5, 0.0)
    ctx.line_to(-0.17, 0.0)
    ctx.curve_to(-0.14, -0.15, -0.1, -0.3, -0.07, -0.45)
    ctx.curve_to(-0.08, -0.55, -0.1, -0.65, -0.13, -0.76)
    ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.04)
    hand = ease_io(recoil)
    ctx.move_to(0.11, -0.73)                                     # arm (raises to chest when afraid)
    ctx.curve_to(0.15, -0.6, lerp(0.14, 0.05, hand), lerp(-0.5, -0.66, hand), lerp(0.12, 0.02, hand),
                 lerp(-0.44, -0.66, hand))
    ctx.stroke()
    ctx.move_to(-0.11, -0.73)
    ctx.line_to(-0.13, -0.45)
    ctx.stroke()
    ctx.move_to(-0.05, -0.86)                                    # long hair
    ctx.curve_to(-0.11, -0.75, -0.1, -0.6, -0.08, -0.5)
    ctx.line_to(0.06, -0.62)
    ctx.line_to(0.05, -0.86)
    ctx.fill()
    mh.ell(ctx, 0.0, -0.86, 0.052, 0.066)
    ctx.fill()
    ctx.rectangle(-0.022, -0.82, 0.044, 0.07)
    ctx.fill()
    ctx.restore()


# ====================================================================== sets
def palace(ctx, cx, base, s, body, win_a, lit=1.0, t=0.0):
    """Chandragiri palace: central dome, two towers, lit windows (lit = how many still glow)."""
    ctx.save()
    ctx.translate(cx, base)
    ctx.scale(s, s)
    ctx.set_source_rgb(*body)
    ctx.rectangle(-1.0, -0.5, 2.0, 0.5)
    ctx.fill()
    ctx.rectangle(-0.45, -0.85, 0.9, 0.4)
    ctx.fill()
    ctx.arc(0, -0.85, 0.36, math.pi, 0)                          # main dome
    ctx.fill()
    ctx.move_to(-0.03, -1.21)
    ctx.line_to(0, -1.4)
    ctx.line_to(0.03, -1.21)
    ctx.fill()
    for side in (-1, 1):
        ctx.rectangle(side * 0.8 - 0.11, -1.0, 0.22, 1.0)          # towers
        ctx.fill()
        ctx.arc(side * 0.8, -1.0, 0.13, math.pi, 0)
        ctx.fill()
        ctx.move_to(side * 0.8 - 0.015, -1.13)
        ctx.line_to(side * 0.8, -1.25)
        ctx.line_to(side * 0.8 + 0.015, -1.13)
        ctx.fill()
        ctx.arc(side * 0.45, -0.5, 0.15, math.pi, 0)               # side domes
        ctx.fill()
    r = random.Random(11)
    wins = [(x, y) for y in (-0.36, -0.18) for x in np.linspace(-0.9, 0.9, 11)]
    wins += [(x, -0.7) for x in (-0.3, -0.1, 0.1, 0.3)] + [(sd * 0.8, y) for sd in (-1, 1) for y in (-0.8, -0.55, -0.3)]
    for k, (x, y) in enumerate(wins):
        on = r.random() < lit
        if not on:
            continue
        fl = 0.85 + 0.15 * math.sin(t * 9 + k)
        glow(ctx, x, y, 0.09, (1.0, 0.7, 0.3), 0.35 * win_a * fl)
        ctx.set_source_rgba(1.0, 0.78, 0.4, win_a * fl)
        ctx.rectangle(x - 0.022, y - 0.05, 0.044, 0.08)
        ctx.fill()
        ctx.arc(x, y - 0.05, 0.022, math.pi, 0)
        ctx.fill()
    ctx.restore()


def diya(ctx, x, y, s, t, life=1.0, seed=0):
    ctx.set_source_rgb(0.45, 0.2, 0.08)
    ctx.move_to(x - 28 * s, y)
    ctx.curve_to(x - 20 * s, y + 20 * s, x + 20 * s, y + 20 * s, x + 28 * s, y)
    ctx.close_path()
    ctx.fill()
    if life <= 0:
        r = random.Random(seed)                                   # smoke wisp after it dies
        ctx.set_source_rgba(0.6, 0.6, 0.65, 0.25)
        ctx.set_line_width(3 * s)
        ctx.move_to(x, y - 6 * s)
        ctx.curve_to(x + 10 * s * math.sin(t * 2 + seed), y - 40 * s, x - 10 * s, y - 70 * s,
                     x + 8 * s * math.sin(t * 3 + r.random()), y - 110 * s)
        ctx.stroke()
        return
    fl = 1 + 0.12 * math.sin(t * 23 + seed) + 0.08 * math.sin(t * 37 + seed * 2)
    h = 46 * s * fl * life
    glow(ctx, x, y - h * 0.4, 160 * s * life, (1.0, 0.6, 0.2), 0.45 * life)
    for col, k in (((1.0, 0.45, 0.1), 1.0), ((1.0, 0.85, 0.4), 0.6)):
        ctx.set_source_rgb(*col)
        ctx.move_to(x - 9 * s * k, y - 4 * s)
        ctx.curve_to(x - 10 * s * k, y - h * 0.5 * k, x + math.sin(t * 9 + seed) * 4 * s, y - h * k,
                     x + math.sin(t * 9 + seed) * 4 * s, y - h * k)
        ctx.curve_to(x + 10 * s * k, y - h * 0.5 * k, x + 9 * s * k, y - 4 * s, x, y - 2 * s)
        ctx.close_path()
        ctx.fill()


def balcony(ctx, floor_y, col, rail_col):
    ctx.set_source_rgb(*col)
    ctx.rectangle(0, floor_y, W, H - floor_y)
    ctx.fill()
    ctx.set_source_rgb(*rail_col)
    ctx.rectangle(0, floor_y - 190, W, 26)                       # railing top
    ctx.fill()
    for k in range(13):
        x = 20 + k * 87
        ctx.move_to(x - 14, floor_y)
        ctx.curve_to(x - 26, floor_y - 60, x - 4, floor_y - 120, x - 10, floor_y - 164)
        ctx.line_to(x + 10, floor_y - 164)
        ctx.curve_to(x + 4, floor_y - 120, x + 26, floor_y - 60, x + 14, floor_y)
        ctx.fill()
    ctx.rectangle(0, floor_y - 6, W, 14)
    ctx.fill()


def storm_sky(ctx, t, red=0.0):
    top = mh.mix((0.03, 0.04, 0.1), (0.16, 0.0, 0.03), red)
    mid = mh.mix((0.09, 0.1, 0.2), (0.35, 0.03, 0.06), red)
    vgrad(ctx, [(0, top), (0.6, mid), (1, (0.02, 0.02, 0.04))])
    clouds(ctx, t, mh.mix((0.2, 0.22, 0.32), (0.4, 0.05, 0.08), red), 0.6, -100, 800, 18, 5, 30)


# ====================================================================== scenes
def s_hook(ctx, t):
    storm_sky(ctx, t, 0.15)
    f = flash(t)
    ctx.set_source_rgba(0.75, 0.8, 1.0, 0.75 * f)
    ctx.paint()
    bolt(ctx, t, 0.8, 200, 380, 17)
    bolt(ctx, t, 2.2, 860, 700, 29)
    # cliff + lone king silhouette, closer after the second flash
    near = ease_out(prog(t, 2.2, 2.4))
    s = lerp(560, 1050, near)
    ctx.set_source_rgb(*INK)
    ctx.move_to(0, 1500)
    ctx.curve_to(300, 1420, 600, 1380, W, 1400)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.fill()
    vis = max(f, 0.18 + 0.2 * near)
    rim = mh.mix(INK, (0.55, 0.6, 0.85), vis)
    king_sil(ctx, W / 2 + 10, 1440, s * 1.003, t, col=rim)
    king_sil(ctx, W / 2 + 4, 1440, s, t, eyes=ease_out(prog(t, 2.5, 3.0)))
    rain(ctx, t, a=0.3)


def s_title(ctx, t):
    lt = t - S_TITLE
    storm_sky(ctx, t, 0.5)
    f = flash(t)
    ctx.set_source_rgba(0.8, 0.2, 0.25, 0.5 * f)
    ctx.paint()
    bolt(ctx, t, 5.0, 540, 600, 41, (1.0, 0.5, 0.55))
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.paint()
    a = ease_out(prog(lt, 0.0, 0.5)) * (1 - ease_io(prog(lt, 3.5, 4.0)))
    k = 1 + 0.25 * (1 - ease_out(prog(lt, 0, 0.6)))
    ctx.save()
    zoom(ctx, k, W / 2, 900)
    text(ctx, "THE", W / 2, 760, 80, RED, a, FONT_BLACK, 24, glow_col=RED)
    text(ctx, "HIDDEN", W / 2, 920, 160, (0.95, 0.9, 0.8), a, FONT_BLACK, 10)
    text(ctx, "PRINCE", W / 2, 1070, 160, GOLD, a, FONT_BLACK, 10, glow_col=(1.0, 0.6, 0.2))
    ctx.restore()
    b = ease_io(prog(lt, 0.9, 1.5)) * (1 - ease_io(prog(lt, 3.5, 4.0)))
    text(ctx, "C H A P T E R   1", W / 2, 1210, 38, GOLD, b, FONT, 4)
    text(ctx, "THE STORM", W / 2, 1300, 72, (1, 1, 1), b, FONT_BLACK, 8, glow_col=(0.6, 0.7, 1.0))
    rain(ctx, t, a=0.25)


def s_palace(ctx, t):
    lt = t - S_PALACE
    if lt < 3.2:                                                  # establishing: palace under the moon
        k = 1 + 0.04 * lt
        ctx.save()
        zoom(ctx, k, W / 2, 1000)
        vgrad(ctx, [(0, (0.03, 0.05, 0.14)), (0.55, (0.12, 0.14, 0.3)), (1, (0.04, 0.04, 0.08))])
        glow(ctx, 780, 420, 380, MOON, 0.35)
        ctx.set_source_rgb(0.93, 0.95, 1.0)
        ctx.arc(780, 420, 95, 0, TAU)
        ctx.fill()
        clouds(ctx, t, (0.3, 0.32, 0.45), 0.35, 300, 600, 8, 9, 10)
        r = random.Random(5)
        for _ in range(90):
            ctx.set_source_rgba(1, 1, 1, r.uniform(0.2, 0.8) * (0.7 + 0.3 * math.sin(t * 3 + r.random() * 9)))
            ctx.arc(r.uniform(0, W), r.uniform(0, 800), r.uniform(0.8, 2.2), 0, TAU)
            ctx.fill()
        palace(ctx, W / 2, 1380, 470, (0.42, 0.46, 0.62), 1.0, 1.0, t)
        ctx.set_source_rgb(0.05, 0.06, 0.12)                          # reflecting lake
        ctx.rectangle(0, 1380, W, H)
        ctx.fill()
        ctx.save()
        ctx.rectangle(0, 1380, W, H)
        ctx.clip()
        ctx.translate(0, 2760)
        ctx.scale(1, -1)
        ctx.push_group()
        palace(ctx, W / 2, 1380, 470, (0.35, 0.36, 0.45), 0.6, 1.0, t)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(0.2)
        ctx.restore()
        for k2 in range(6):
            ctx.set_source_rgba(0.8, 0.85, 1, 0.12)
            y = 1400 + k2 * 70 + 10 * math.sin(t * 1.5 + k2)
            ctx.rectangle(W / 2 - 300 + 40 * math.sin(t + k2), y, 600 - k2 * 60, 3)
            ctx.fill()
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 1 - ease_io(prog(lt, 0, 0.6)))
        ctx.paint()
        return
    # close-up: Queen Nila in moonlight, diyas glowing
    ct = lt - 3.2
    vgrad(ctx, [(0, (0.05, 0.06, 0.16)), (1, (0.1, 0.06, 0.1))])
    glow(ctx, 860, 300, 600, MOON, 0.25)
    k = 1.0 + 0.035 * ct
    ctx.save()
    zoom(ctx, k, W / 2, 800)
    tinted(ctx, lambda: mh.draw_head(ctx, W / 2 - 20, 720, 700, "nila", "3q"),
           tint=(0.15, 0.2, 0.45, 0.18), rim=((W, 0, 0, H), (0.75, 0.85, 1.0), 0.35))
    ctx.restore()
    for k3, x in enumerate((140, 330, 750, 940)):
        diya(ctx, x, 1690, 1.3, t, 1.0, k3)
    ctx.set_source_rgba(0, 0, 0, 1 - ease_io(prog(ct, 0, 0.35)))
    ctx.paint()


def s_dark(ctx, t):
    lt = t - S_DARK
    red = ease_io(prog(lt, 0.0, 4.5))
    if lt < 2.4:                                                 # palace lights die
        storm_sky(ctx, t, red)
        glow(ctx, 780, 420, 300, MOON, 0.3 * (1 - red))
        palace(ctx, W / 2, 1380, 470, mh.mix((0.42, 0.46, 0.62), (0.15, 0.1, 0.14), red), 1.0, 1 - ease_in(prog(lt, 0.2, 2.2)), t)
        ctx.set_source_rgb(0.04, 0.03, 0.06)
        ctx.rectangle(0, 1380, W, H)
        ctx.fill()
        rain(ctx, t, a=0.3 * red + 0.05)
        return
    ct = lt - 2.4                                                 # Nila looks up, afraid; last diyas die
    vgrad(ctx, [(0, mh.mix((0.06, 0.05, 0.14), (0.2, 0.02, 0.05), red)), (1, (0.05, 0.03, 0.06))])
    f = flash(t)
    k = 1.06 + 0.04 * ct
    ctx.save()
    zoom(ctx, k, W / 2, 800)
    tinted(ctx, lambda: mh.draw_head(ctx, W / 2 - 20, 740, 700, "nila", "3q", expr="worried", look=1.0),
           tint=(0.35, 0.05, 0.12, 0.22), rim=((W, 0, 0, H), (1.0, 0.85, 0.9), 0.25 + 0.6 * f))
    ctx.restore()
    for k3, x in enumerate((140, 330, 750, 940)):
        life = 1 - ease_in(prog(ct, 0.2 + k3 * 0.25, 0.4 + k3 * 0.25))
        diya(ctx, x, 1690, 1.3, t, life, k3)
    ctx.set_source_rgba(0.9, 0.9, 1, 0.5 * f)
    ctx.paint()
    rain(ctx, t, a=0.2)


def stage(ctx, t, red=0.8):
    storm_sky(ctx, t, red)
    f = flash(t)
    ctx.set_source_rgba(0.9, 0.85, 1.0, 0.6 * f)
    ctx.paint()
    balcony(ctx, 1500, (0.05, 0.04, 0.07), (0.09, 0.07, 0.11))
    return f


def s_arrive(ctx, t):
    lt = t - S_ARRIVE
    if lt < 3.4:                                                  # wide: he stands on the railing
        f = stage(ctx, t)
        bolt(ctx, t, 22.0, 700, 820, 53, (1, 0.6, 0.65))
        land = ease_out(prog(lt, 0.0, 0.35))
        ky = lerp(400, 1310, land)
        rim = mh.mix(INK, (0.8, 0.5, 0.6), 0.25 + 0.75 * f)
        king_sil(ctx, 792, ky, 560, t, col=rim)
        king_sil(ctx, 785, ky, 560, t, eyes=ease_out(prog(lt, 0.8, 1.3)))
        queen_sil(ctx, 240, 1560, 520, t, col=mh.mix(INK, (0.7, 0.6, 0.8), 0.2 + 0.6 * f), recoil=ease_out(prog(lt, 0.4, 1.2)))
        if land < 1:
            ctx.set_source_rgba(0, 0, 0, 0)
        rain(ctx, t, a=0.3)
        return
    ct = lt - 3.4                                                 # reveal: the handsome king
    vgrad(ctx, [(0, (0.12, 0.02, 0.05)), (0.6, (0.06, 0.02, 0.05)), (1, (0.02, 0.01, 0.03))])
    clouds(ctx, t, (0.3, 0.04, 0.07), 0.5, 0, 900, 10, 21, 20)
    f = flash(t)
    k = 1.12 - 0.05 * ease_out(prog(ct, 0, 4.6))
    ctx.save()
    zoom(ctx, k, W / 2, 820)
    tinted(ctx, lambda: mh.draw_head(ctx, W / 2 + 30, 780, 720, "raktaasur", "3q", expr="cold"),
           tint=(0.25, 0.02, 0.06, 0.25), rim=((0, 0, W, H * 0.6), (1.0, 0.5, 0.45), 0.35 + 0.5 * f))
    ctx.restore()
    ctx.set_source_rgba(1, 0.85, 0.85, 0.45 * f)
    ctx.paint()
    rain(ctx, t, a=0.25)


def s_eyes(ctx, t):
    lt = t - S_EYES
    vgrad(ctx, [(0, (0.04, 0.0, 0.02)), (1, (0.0, 0.0, 0.0))])
    if lt < 2.0:                                                   # Nila, scared, rain on her face
        k = 1.25 + 0.05 * lt
        ctx.save()
        zoom(ctx, k, W / 2, 860)
        tinted(ctx, lambda: mh.draw_head(ctx, W / 2 - 20, 820, 700, "nila", "3q", expr="scared"),
               tint=(0.3, 0.02, 0.08, 0.28), rim=((W, 0, 0, H), (1.0, 0.6, 0.6), 0.3))
        ctx.restore()
        rain(ctx, t, a=0.2)
        return
    # extreme close-up of his eyes - for one heartbeat they burn RED (a hint of what he is)
    ct = lt - 2.0
    demon = 1.0 if 0.0 <= ct < 1.25 else 0.0
    k = 2.7 + 0.12 * ct
    ctx.save()
    ctx.translate(W / 2, 980)
    ctx.scale(k, k)
    ctx.translate(-W / 2, -830)
    tinted(ctx, lambda: mh.draw_head(ctx, W / 2, 820, 560, "raktaasur", "front", "demon" if demon else "human",
                                     expr="cold"),
           tint=(0.25, 0.0, 0.05, 0.3))
    ctx.restore()
    if demon:
        glow(ctx, W / 2, 1000, 700, RED, 0.25 * (1 - ct / 1.25))
    # letterbox for the extreme close-up
    ctx.set_source_rgb(0, 0, 0)
    ctx.rectangle(0, 0, W, 700)
    ctx.rectangle(0, 1290, W, H)
    ctx.fill()


def s_taken(ctx, t):
    lt = t - S_TAKEN
    f = stage(ctx, t, 1.0)
    bolt(ctx, t, 35.0, 520, 560, 77, (1, 0.5, 0.55))
    bolt(ctx, t, 37.5, 300, 200, 91, (1, 0.5, 0.55))
    walk = ease_io(prog(lt, 0.2, 1.6))
    kx = lerp(700, 470, walk)
    gone = ease_in(prog(lt, 2.3, 2.6))
    if gone < 1:
        a = 1 - gone
        ctx.push_group()
        queen_sil(ctx, 240, 1560, 520, t, col=mh.mix(INK, (0.7, 0.6, 0.8), 0.2 + 0.6 * f), recoil=1.0)
        king_sil(ctx, kx, 1520, 600, t, reach=ease_io(prog(lt, 0.8, 1.8)), col=INK, eyes=1.0)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
    # shadow swallows them both
    sm = ease_out(prog(lt, 1.6, 2.8)) * (1 - ease_io(prog(lt, 3.4, 4.8)))
    if sm > 0:
        r = random.Random(7)
        for _ in range(70):
            ang, dist = r.uniform(0, TAU), r.uniform(0, 1)
            cx = 380 + math.cos(ang) * dist * 520 * sm
            cy = 1250 + math.sin(ang) * dist * 620 * sm - 120 * lt
            rad = r.uniform(80, 220) * sm
            g = cairo.RadialGradient(cx, cy, 0, cx, cy, rad)
            g.add_color_stop_rgba(0, 0.02, 0.0, 0.03, 0.95 * sm)
            g.add_color_stop_rgba(0.7, 0.15, 0.0, 0.05, 0.5 * sm)
            g.add_color_stop_rgba(1, 0.5, 0.02, 0.08, 0)
            ctx.set_source(g)
            ctx.arc(cx, cy, rad, 0, TAU)
            ctx.fill()
        rr = random.Random(int(t * FPS))
        for _ in range(40):                                        # embers
            ctx.set_source_rgba(1, rr.uniform(0.2, 0.5), 0.1, rr.uniform(0.4, 1) * sm)
            ctx.arc(rr.uniform(0, W), rr.uniform(700, 1700), rr.uniform(2, 5), 0, TAU)
            ctx.fill()
    ctx.set_source_rgba(1, 0.9, 0.95, ease_out(prog(lt, 2.3, 2.45)) * (1 - ease_io(prog(lt, 2.45, 3.2))))
    ctx.paint()
    rain(ctx, t, a=0.3)
    ctx.set_source_rgba(0, 0, 0, ease_io(prog(lt, 4.4, 5.0)))
    ctx.paint()


def s_tikka(ctx, t):
    lt = t - S_TIKKA
    vgrad(ctx, [(0, (0.02, 0.02, 0.04)), (0.5, (0.07, 0.06, 0.1)), (1, (0.12, 0.1, 0.14))])
    # wet marble floor tiles in perspective
    ctx.set_source_rgba(0.6, 0.6, 0.75, 0.12)
    ctx.set_line_width(2)
    hy = 500
    for k in range(-8, 9):
        ctx.move_to(W / 2 + k * 40, hy)
        ctx.line_to(W / 2 + k * 420, H)
        ctx.stroke()
    for k in range(1, 12):
        y = hy + (H - hy) * (k / 11) ** 1.8
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        ctx.stroke()
    f = flash(t + 0.0)
    kz = 1.0 + 0.06 * lt
    ctx.save()
    zoom(ctx, kz, W / 2, 1150)
    cx, cy = W / 2, 1150
    # reflection glow
    glow(ctx, cx, cy + 40, 360, (1, 0.75, 0.3), 0.18)
    glow(ctx, cx + 60, cy, 200, RED, 0.22 + 0.1 * math.sin(lt * 3))
    # broken gold band (half circle, flattened by perspective)
    ctx.set_source_rgb(*GOLD)
    ctx.set_line_width(14)
    ctx.save()
    ctx.translate(cx - 60, cy)
    ctx.scale(1, 0.35)
    ctx.arc(0, 0, 300, math.pi * 1.05, math.pi * 1.85)
    ctx.restore()
    ctx.stroke()
    ctx.set_line_width(5)                                            # chain
    ctx.move_to(cx - 60, cy - 105)
    ctx.curve_to(cx - 20, cy - 60, cx + 40, cy - 40, cx + 70, cy + 10)
    ctx.stroke()
    ctx.set_source_rgb(*mh.mix(GOLD, (0, 0, 0), 0.3))
    for k in range(9):
        p = k / 8
        x = lerp(cx - 60, cx + 70, p)
        y = lerp(cy - 105, cy + 10, p ** 1.3)
        ctx.arc(x, y, 6, 0, TAU)
        ctx.fill()
    ctx.set_source_rgb(*GOLD)                                        # pendant + ruby
    mh.ell(ctx, cx + 82, cy + 30, 34, 26)
    ctx.fill()
    g = cairo.RadialGradient(cx + 76, cy + 22, 2, cx + 82, cy + 30, 26)
    g.add_color_stop_rgb(0, 1, 0.5, 0.55)
    g.add_color_stop_rgb(1, 0.55, 0.0, 0.06)
    ctx.set_source(g)
    mh.ell(ctx, cx + 82, cy + 30, 24, 18)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9)
    ctx.arc(cx + 74, cy + 22, 5, 0, TAU)
    ctx.fill()
    ctx.restore()
    # raindrops hitting the floor: ripples
    r = random.Random(99)
    for _ in range(26):
        x, y0, ph = r.uniform(0, W), r.uniform(700, H), r.random()
        a = (lt * 0.9 + ph) % 1.0
        rad = 10 + 90 * a
        ctx.set_source_rgba(0.7, 0.75, 0.9, 0.35 * (1 - a))
        ctx.set_line_width(2)
        ctx.save()
        ctx.translate(x, y0)
        ctx.scale(1, 0.3)
        ctx.arc(0, 0, rad, 0, TAU)
        ctx.restore()
        ctx.stroke()
    rain(ctx, t, n=120, a=0.15)
    ctx.set_source_rgba(0.8, 0.8, 1, 0.3 * f)
    ctx.paint()
    ctx.set_source_rgba(0, 0, 0, 1 - ease_io(prog(lt, 0, 0.8)))
    ctx.paint()


def s_guru(ctx, t):
    lt = t - S_GURU
    if lt < 3.1:                                                     # a forest far away: someone already knows
        vgrad(ctx, [(0, (0.02, 0.03, 0.06)), (0.6, (0.07, 0.07, 0.12)), (1, (0.02, 0.02, 0.03))])
        glow(ctx, W / 2, 1050, 620, (1.0, 0.75, 0.45), 0.25)
        ctx.set_source_rgb(0.95, 0.88, 0.75)
        ctx.arc(W / 2, 1050, 190, 0, TAU)
        ctx.fill()
        ctx.set_source_rgb(*INK)                                     # banyan tree
        ctx.move_to(-50, 640)
        ctx.curve_to(200, 420, 880, 420, W + 50, 640)
        ctx.curve_to(W + 50, 760, 400, 700, 260, 720)
        ctx.line_to(250, 1500)
        ctx.line_to(90, 1500)
        ctx.line_to(110, 720)
        ctx.curve_to(40, 700, -50, 760, -50, 640)
        ctx.fill()
        ctx.set_line_width(4)
        r = random.Random(3)
        for _ in range(26):                                          # aerial roots
            x = r.choice([r.uniform(0, 330), r.uniform(800, W)])
            ctx.move_to(x, 650 + r.uniform(0, 60))
            ctx.line_to(x + r.uniform(-15, 15), 1500)
            ctx.stroke()
        ctx.rectangle(0, 1500, W, H)
        ctx.fill()
        # meditating guru silhouette with a saffron rim
        for col, dx in (((1.0, 0.55, 0.15), 4), (INK, 0)):
            ctx.set_source_rgb(*col)
            gx, gy = W / 2 + dx, 1500
            ctx.move_to(gx - 170, gy)
            ctx.curve_to(gx - 160, gy - 80, gx + 160, gy - 80, gx + 170, gy)
            ctx.fill()
            ctx.move_to(gx - 95, gy - 50)
            ctx.curve_to(gx - 100, gy - 200, gx + 100, gy - 200, gx + 95, gy - 50)
            ctx.fill()
            ctx.arc(gx, gy - 250, 52, 0, TAU)
            ctx.fill()
            ctx.arc(gx, gy - 312, 20, 0, TAU)
            ctx.fill()
        r = random.Random(8)
        for _ in range(30):                                          # fireflies
            x = r.uniform(0, W) + 30 * math.sin(t * r.uniform(0.5, 1.2) + r.random() * 9)
            y = r.uniform(900, 1700) + 20 * math.cos(t * 0.8 + r.random() * 9)
            glow(ctx, x, y, 18, (1, 0.9, 0.4), 0.6 * (0.5 + 0.5 * math.sin(t * 4 + x)))
        ctx.set_source_rgba(0, 0, 0, 1 - ease_io(prog(lt, 0, 0.7)))
        ctx.paint()
        return
    ct = lt - 3.1                                                    # the guru opens his eyes
    vgrad(ctx, [(0, (0.08, 0.05, 0.03)), (1, (0.02, 0.01, 0.01))])
    glow(ctx, W / 2, 800, 600, (1.0, 0.6, 0.2), 0.25)
    k = 1.0 + 0.05 * ct
    ctx.save()
    zoom(ctx, k, W / 2, 800)
    tinted(ctx, lambda: mh.draw_head(ctx, W / 2, 660, 600, "guru", "3q"),
           tint=(0.3, 0.12, 0.0, 0.15), rim=((0, 0, W, H), (1.0, 0.7, 0.35), 0.3))
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 1 - ease_io(prog(ct, 0, 0.3)))
    ctx.paint()


def s_end(ctx, t):
    lt = t - S_END
    ctx.set_source_rgb(0.01, 0.0, 0.01)
    ctx.paint()
    glow(ctx, W / 2, 900, 500, RED, 0.18 * ease_out(prog(lt, 0, 0.5)))
    a = ease_out(prog(lt, 0.0, 0.5))
    text(ctx, "THE HIDDEN PRINCE", W / 2, 820, 84, (0.95, 0.9, 0.8), a, FONT_BLACK, 6)
    text(ctx, "CHAPTER 2  ·  SOON", W / 2, 920, 44, GOLD, a, FONT, 4)
    b = ease_out(prog(lt, 0.8, 1.3))
    text(ctx, "Follow to know WHY.", W / 2, 1100, 58, RED, b, FONT_BLACK, 2, glow_col=RED)


SCENES = [(S_HOOK, s_hook), (S_TITLE, s_title), (S_PALACE, s_palace), (S_DARK, s_dark), (S_ARRIVE, s_arrive),
          (S_EYES, s_eyes), (S_TAKEN, s_taken), (S_TIKKA, s_tikka), (S_GURU, s_guru), (S_END, s_end)]


def subs(ctx, t):
    for t0, t1, lines, acc in SUBS:
        a = ease_io(prog(t, t0, t0 + 0.35)) * (1 - ease_io(prog(t, t1 - 0.35, t1)))
        if a <= 0:
            continue
        y0 = 1500 - (len(lines) - 1) * 45
        g = cairo.LinearGradient(0, y0 - 160, 0, y0 + 130)             # dark band behind the words
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.35, 0, 0, 0, 0.55 * a)
        g.add_color_stop_rgba(0.75, 0, 0, 0, 0.55 * a)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source(g)
        ctx.rectangle(0, y0 - 160, W, 290 + (len(lines) - 1) * 90)
        ctx.fill()
        for j, ln in enumerate(lines):
            hi = acc is not None and j == len(lines) - 1
            for dx, dy in ((-3, 3), (3, 3), (0, 5), (-2, -2), (2, -2)):     # dark outline for any background
                text(ctx, ln, W / 2 + dx, y0 + j * 90 + dy, 74 if hi else 60, (0, 0, 0), a * 0.75,
                     FONT_BLACK if hi else FONT, 2)
            text(ctx, ln, W / 2, y0 + j * 90, 74 if hi else 60, acc if hi else (1, 0.96, 0.9), a,
                 FONT_BLACK if hi else FONT, 2, glow_col=acc if hi else None)


def render(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    sx, sy = shake(t)
    ctx.save()
    ctx.translate(sx, sy)
    for k, (t0, fn) in enumerate(SCENES):
        t1 = SCENES[k + 1][0] if k + 1 < len(SCENES) else DUR + 1
        if t0 <= t < t1:
            fn(ctx, t)
    ctx.restore()
    subs(ctx, t)
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    rgb = finish(arr[..., [2, 1, 0]].copy(), bloom=0.35, streak=0.25, grade=0.6)
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb[..., 2], rgb[..., 1], rgb[..., 0]
    surf.mark_dirty()
    kit.post(surf, t, 0)
    surf.mark_dirty()
    return surf


def write_frame(i):
    render(i).write_to_png(os.path.join(FRAMES, f"f{i:04d}.png"))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
        for ts in sys.argv[2].split(","):
            render(int(float(ts) * FPS)).write_to_png(os.path.join(HERE, "preview", f"p{float(ts):05.1f}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    todo = range(NFRAMES)
    if len(sys.argv) > 2 and sys.argv[1] == "--only":                 # re-render only some time ranges
        rngs = [tuple(map(float, r.split("-"))) for r in sys.argv[2].split(",")]
        todo = [i for i in range(NFRAMES) if any(a <= i / FPS < b for a, b in rngs)]
    with Pool(4) as pool:
        for k, _ in enumerate(pool.imap_unordered(write_frame, todo, chunksize=8)):
            if k % 150 == 0:
                print(k, "/", NFRAMES, flush=True)
    mp4 = os.path.join(HERE, "the_hidden_prince_ch01_the_storm.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FRAMES, "f%04d.png"), "-i", MUSIC,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-tune", "grain",
                    "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
