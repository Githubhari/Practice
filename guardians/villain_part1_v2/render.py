"""ANDHAKAAR - Part 1: PRAKASH (v2, soft character style)  1080x1920, 80.5 s

Same story, timing and score as ../villain_part1_prakash, remade with the soft flat characters
(real faces and emotions) for the memories, the loss and his face turning evil; the dark epic
style is kept for the vortex and the birth of Andhakaar.  Usage: python render.py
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
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, ".."))
import body_rig  # noqa: E402
import soft2  # noqa: E402
from cinematic import finish  # noqa: E402

_spec = importlib.util.spec_from_file_location("part1", os.path.join(HERE, "..", "villain_part1_prakash", "render.py"))
p1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p1)
kit, agni_ep = p1.kit, p1.agni_ep
glow, hexc, text, prog, ease_io, ease_out, ease_in, lerp, TAU = (
    kit.glow, kit.hexc, kit.text, kit.prog, kit.ease_io, kit.ease_out, kit.ease_in, kit.lerp, kit.TAU)
FONT, FONT_BLACK = kit.FONT, kit.FONT_BLACK
W, H, FPS, DUR = p1.W, p1.H, p1.FPS, p1.DUR
NFRAMES = int(FPS * DUR)
FRAMES = os.path.join(HERE, "frames")
person = body_rig.draw_person
RED, GOLD = p1.RED, p1.GOLD
DARK_TXT = (0.25, 0.12, 0.05)
G = 1560
R = random.Random(21)
PALMS = [(60, 1.0), (1010, 1.15), (880, 0.8)]
LANTERNS = p1.LANTERNS
STARS = [(R.uniform(0, W), R.uniform(0, 1100), R.uniform(0.8, 2.4), R.uniform(0, TAU)) for _ in range(160)]


# ------------------------------------------------------------------ soft flat world
def sky(ctx, mode, t=0.0):
    stops = {"sunset": ("#ffd9a8", "#ffb08a", "#f29a9a", "#b98ac2"),
             "dusk": ("#f0a07a", "#c4708a", "#7a5a9a", "#3a3466"),
             "night": ("#3a2a5a", "#2a2050", "#1c1840", "#120f2c")}[mode]
    g = cairo.LinearGradient(0, H, 0, 0)
    for k, c in enumerate(stops):
        g.add_color_stop_rgb(k / 3, *hexc(c))
    ctx.set_source(g)
    ctx.paint()
    if mode == "sunset":
        glow(ctx, 720, 1180, 520, hexc("#fff1c8"), 0.85)
        ctx.set_source_rgb(*hexc("#fff3d0"))
        ctx.arc(720, 1180, 110, 0, TAU)
        ctx.fill()
    else:
        a = 1.0 if mode == "night" else 0.5
        for sx, sy, r, ph in STARS:
            ctx.set_source_rgba(1, 1, 0.95, a * (0.4 + 0.4 * math.sin(t * 1.5 + ph)))
            ctx.arc(sx, sy, r, 0, TAU)
            ctx.fill()


def hills(ctx, mode):
    cols = {"sunset": ("#e8a08a", "#c9837a", "#a8706e"), "dusk": ("#8a5a7a", "#6a4566", "#4a3352"),
            "night": ("#2e2850", "#262044", "#1c1836")}[mode]
    for k, (base, amp, ph) in enumerate(((1290, 70, 1.0), (1370, 50, 3.0), (1440, 35, 5.0))):
        ctx.set_source_rgb(*hexc(cols[k]))
        ctx.move_to(-50, H)
        for x in range(-50, W + 60, 15):
            ctx.line_to(x, base - amp * math.sin(x * 0.005 + ph) - amp * 0.4 * math.sin(x * 0.013 + ph))
        ctx.line_to(W + 60, H)
        ctx.close_path()
        ctx.fill()


def palm(ctx, x, ground, sc, mode, t):
    trunk = {"sunset": "#7a4a3a", "dusk": "#4a2e3a", "night": "#1a1530"}[mode]
    leaf = {"sunset": "#4f8a5a", "dusk": "#33504a", "night": "#151a30"}[mode]
    ctx.set_source_rgb(*hexc(trunk))
    ctx.set_line_width(26 * sc)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    top = (x + 60 * sc, ground - 560 * sc)
    ctx.move_to(x, ground)
    ctx.curve_to(x + 10 * sc, ground - 250 * sc, x + 50 * sc, ground - 420 * sc, *top)
    ctx.stroke()
    ctx.set_source_rgb(*hexc(leaf))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.55 + 0.05 * math.sin(t + k)
        L = 230 * sc
        ex, ey = top[0] + math.cos(a) * L, top[1] + math.sin(a) * L * 0.6 + 60 * sc
        ctx.move_to(*top)
        ctx.curve_to(top[0] + math.cos(a) * L * 0.4, top[1] + math.sin(a) * L * 0.5 - 30 * sc,
                     ex - math.cos(a) * 30 * sc, ey - 40 * sc, ex, ey)
        ctx.curve_to(ex - math.cos(a) * 60 * sc, ey - 10 * sc, top[0] + math.cos(a) * L * 0.4,
                     top[1] + math.sin(a) * L * 0.4, *top)
        ctx.fill()


def hut(ctx, x, ground, w, h, mode, lit=0.0, door=1.0, burnt=0.0):
    wall = {"sunset": "#e0b088", "dusk": "#a87870", "night": "#4a3850"}[mode]
    roof = {"sunset": "#c98a3a", "dusk": "#8a5a3a", "night": "#2e2236"}[mode]
    wall = tuple(lerp(a, b, burnt) for a, b in zip(hexc(wall), (0.08, 0.06, 0.06)))
    roof = tuple(lerp(a, b, burnt) for a, b in zip(hexc(roof), (0.05, 0.04, 0.04)))
    ctx.set_source_rgb(*wall)
    ctx.rectangle(x - w / 2, ground - h * 0.58, w, h * 0.58)
    ctx.fill()
    ctx.set_source_rgb(*roof)                               # thatched roof with a rounded eave
    ctx.move_to(x - w * 0.66, ground - h * 0.55)
    ctx.curve_to(x - w * 0.4, ground - h * 0.95, x - w * 0.1, ground - h * (1.1 - 0.3 * burnt), x, ground - h * (1.12 - 0.3 * burnt))
    ctx.curve_to(x + w * 0.1, ground - h * (1.1 - 0.3 * burnt), x + w * 0.4, ground - h * 0.95, x + w * 0.66, ground - h * 0.55)
    ctx.curve_to(x + w * 0.4, ground - h * 0.5, x - w * 0.4, ground - h * 0.5, x - w * 0.66, ground - h * 0.55)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.12)
    ctx.set_line_width(3)
    for k in range(5):
        ctx.move_to(x - w * 0.5 + k * w * 0.25, ground - h * 0.6)
        ctx.line_to(x - w * 0.3 + k * w * 0.15, ground - h * 0.9)
        ctx.stroke()
    dw, dh = w * 0.26, h * 0.36
    if lit > 0:
        glow(ctx, x, ground - dh / 2, w * 0.7, hexc("#ffb050"), 0.5 * lit * door)
        ctx.set_source_rgba(1, 0.78, 0.4, lit)
    else:
        ctx.set_source_rgb(*tuple(c * 0.4 for c in wall))
    ctx.move_to(x - dw / 2, ground)
    ctx.line_to(x - dw / 2, ground - dh + dw / 2)
    ctx.arc(x, ground - dh + dw / 2, dw / 2, math.pi, TAU)
    ctx.line_to(x + dw / 2, ground)
    ctx.close_path()
    ctx.fill()
    if door < 1.0:
        ctx.set_source_rgb(*hexc("#5a3a26"))
        ctx.rectangle(x - dw / 2, ground - dh, dw * (1 - door), dh)
        ctx.fill()


def ground_strip(ctx, mode, y=G):
    col = {"sunset": "#d9a070", "dusk": "#8a6060", "night": "#2a2238"}[mode]
    ctx.set_source_rgb(*hexc(col))
    ctx.rectangle(-100, y, W + 200, H)
    ctx.fill()


def diya_row(ctx, x0, y, n, t, lit_from=None, gap=70, size=1.0):
    for k in range(n):
        on = 1.0 if lit_from is None else ease_out(prog(t, lit_from + k * 0.6, lit_from + 0.4 + k * 0.6))
        x = x0 + k * gap
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(size, size)
        ctx.translate(-x, -y)
        agni_ep.diya(ctx, x - 22, y, 0.45 * on, t + k)
        ctx.restore()


def narr(ctx, t, items, base=(1, 0.96, 0.9), y0=380):
    p1.narr(ctx, t, items, y0, base)


# ------------------------------------------------------------------ memory scenes
def scene_title(ctx, t):
    sky(ctx, "sunset")
    hills(ctx, "sunset")
    ground_strip(ctx, "sunset")
    a = ease_io(prog(t, p1.T_TITLE + 0.2, p1.T_TITLE + 0.8)) * (1 - ease_io(prog(t, p1.T_VILLAGE - 0.4, p1.T_VILLAGE)))
    text(ctx, "A N D H A K A A R", W / 2, 760, 40, (0.55, 0.12, 0.15), a, FONT_BLACK, 4)
    text(ctx, "PART 1", W / 2, 840, 34, DARK_TXT, a, FONT, 10)
    text(ctx, "PRAKASH", W / 2, 980, 140, (0.4, 0.15, 0.06), a, FONT_BLACK, 14)


def scene_village(ctx, t):
    sky(ctx, "sunset", t)
    hills(ctx, "sunset")
    for px, sc in PALMS:
        palm(ctx, px, G - 40, sc * 0.8, "sunset", t)
    for x, w, h in ((150, 200, 210), (820, 230, 230)):
        hut(ctx, x, G - 30, w, h, "sunset")
    ground_strip(ctx, "sunset", G - 30)
    hut(ctx, 500, G + 40, 380, 360, "sunset", 0.2)
    diya_row(ctx, 380, G + 80, 6, t, None, 48, 1.0)
    narr(ctx, t, [(p1.T_VILLAGE + 0.2, p1.T_DIYAS + 0.1, ["His name was PRAKASH.", "It means LIGHT."], hexc("#8a2a08"))],
         DARK_TXT)


def scene_diyas(ctx, t):
    sky(ctx, "sunset", t)
    hills(ctx, "sunset")
    palm(ctx, 1000, G - 60, 1.0, "sunset", t)
    hut(ctx, 540, G - 40, 760, 660, "sunset", 0.5)
    ground_strip(ctx, "sunset", G - 40)
    bless_on = p1.T_DIYAS + 7.0 <= t < p1.T_GROWN - 0.6
    person(ctx, 300, G + 130, 195, "amma", "bless" if bless_on else "sit", "loving" if bless_on else "happy", t)
    kid_expr = "laugh" if bless_on else ("happy" if t < p1.T_DIYAS + 3.0 else "grin")
    person(ctx, 590 + (10 if bless_on else 0), G + 130, 155, "prakash", "hold", kid_expr, t, (-0.6, -0.3), child=True)
    diya_row(ctx, 250, G + 230, 8, t, p1.T_DIYAS + 3.0, 80, 1.6)
    narr(ctx, t, [(p1.T_DIYAS + 0.3, p1.T_DIYAS + 5.4, ["Every evening, Amma", "made clay lamps..."], False),
                  (p1.T_DIYAS + 5.8, p1.T_GROWN - 0.2, ["...and he lit them for", "the whole village."], False)],
         DARK_TXT)


def scene_grown(ctx, t):
    if t >= p1.T_PROFILE:
        return scene_close(ctx, t)
    grow = ease_io(prog(t, p1.T_GROWN, p1.T_GROWN + 1.6))
    sky(ctx, "dusk", t)
    hills(ctx, "dusk")
    palm(ctx, 1000, G - 60, 1.0, "dusk", t)
    hut(ctx, 540, G - 40, 760, 660, "dusk", 0.8)
    ground_strip(ctx, "dusk", G - 40)
    diya_row(ctx, 120, G + 200, 12, t, None, 75, 1.4)
    person(ctx, 310, G + 150, 190, "amma", "stand", "loving", t, (0.6, -0.2))
    if grow < 1:
        person(ctx, 700, G + 150, 150, "prakash", "stand", "happy", t, (-0.6, 0), child=True, alpha=1 - grow)
    if grow > 0:
        person(ctx, 720, G + 150, 205, "prakash", "stand", "happy", t, (-0.6, -0.1), alpha=grow)
    narr(ctx, t, [(p1.T_GROWN + 0.6, p1.T_PROFILE + 0.2, ["He grew into a", "kind young man."], False)])


def scene_close(ctx, t):
    s = t - p1.T_PROFILE
    sky(ctx, "night", t)
    for lx, ph, sz, sp in LANTERNS[:14]:
        y = 1600 - ((ph + s * 0.06 * sp) % 1.0) * 1700
        glow(ctx, lx, y, sz * 1.4, hexc("#ffb050"), 0.55)
    glow(ctx, W / 2, 1200, 700, hexc("#ff9a40"), 0.35)
    z = 1 + 0.04 * prog(t, p1.T_PROFILE, p1.T_FEST)
    soft2.draw_head(ctx, 330, 1150, 330 * z, "amma", "loving", t, (0.8, 0.0))
    soft2.draw_head(ctx, 760, 1110, 350 * z, "prakash", "loving", t, (-0.8, 0.0))
    narr(ctx, t, [(p1.T_PROFILE + 0.3, p1.T_FEST, ["Amma was", "his whole world."], GOLD)])


def scene_festival(ctx, t):
    s = t - p1.T_FEST
    torch = ease_io(prog(t, p1.T_TORCH, p1.T_BREAK))
    sky(ctx, "night", t)
    hills(ctx, "night")
    for lx, ph, sz, sp in LANTERNS:
        y = 1350 - ((ph + s * 0.05 * sp) % 1.0) * 1450
        glow(ctx, lx, y, sz, hexc("#ffb050"), 0.7)
        ctx.set_source_rgba(1, 0.75, 0.4, 0.95)
        ctx.rectangle(lx - sz * 0.18, y - sz * 0.25, sz * 0.36, sz * 0.5)
        ctx.fill()
    hut(ctx, 540, G - 40, 760, 660, "night", 1.0)
    ground_strip(ctx, "night", G - 40)
    diya_row(ctx, 60, G + 210, 14, t, None, 75, 1.4)
    rise = ease_out(prog(t, p1.T_FEST + 1.5, p1.T_FEST + 9.0))
    lx, ly = 520, lerp(G - 560, 260, rise)
    glow(ctx, lx, ly, 180, hexc("#ffc060"), 0.9)
    ctx.set_source_rgba(1, 0.8, 0.45, 1)
    ctx.rectangle(lx - 30, ly - 42, 60, 84)
    ctx.fill()
    scared = t >= p1.T_TORCH + 0.8
    releasing = t < p1.T_FEST + 2.6
    person(ctx, 300, G + 150, 190, "amma", "raise" if releasing else "stand",
           "worried" if scared else ("laugh" if releasing else "happy"), t, (1, 0) if scared else (0.4, -1))
    person(ctx, 690, G + 150, 205, "prakash", "raise" if releasing else ("reach" if scared else "stand"),
           "shocked" if scared else ("laugh" if releasing else "happy"), t, (1, 0) if scared else (-0.3, -1))
    if torch > 0:
        glow(ctx, W + 100, G - 200, 900 * torch, hexc("#ff3a10"), 0.5 * torch)
        for k in range(4):
            sx = lerp(W + 250 + k * 110, 880 + k * 90, torch)
            p1.draw_soldier(ctx, sx, G + 60, 175, t, k)
    narr(ctx, t, [(p1.T_FEST + 0.3, p1.T_TORCH - 0.2, ["On the night of the", "festival of lights..."], False),
                  (p1.T_TORCH + 0.2, p1.T_BREAK, ["...the king's soldiers came", "for unpaid taxes."], RED)])


def scene_ash(ctx, t):
    s = t - p1.T_ASH
    sky(ctx, "night", t)
    ctx.set_source_rgba(0.15, 0.02, 0.05, 0.6)
    ctx.paint()
    hills(ctx, "night")
    hut(ctx, 200, G - 40, 420, 380, "night", 0.0, 1.0, 1.0)
    p1.flames(ctx, 200, G - 40, 340, 180 * (1 - 0.6 * prog(t, p1.T_ASH, p1.T_TEASE)), t, 0.65)
    for k, x in enumerate((700, 950)):
        shut = ease_io(prog(t, p1.T_ASH + 1.0 + k * 1.3, p1.T_ASH + 1.6 + k * 1.3))
        hut(ctx, x, G - 40, 260, 250, "night", 1.0, 1 - shut)
    ground_strip(ctx, "night", G - 40)
    info = person(ctx, 520, G + 150, 215, "prakash", "cry", "crying", t)
    # the broken diya at his knees: its last ember dies
    bx, by = 520, G + 170
    ctx.set_source_rgb(*hexc("#8a4a24"))
    for side, rot in ((-1, -0.4), (1, 0.4)):
        ctx.save()
        ctx.translate(bx + side * 26, by)
        ctx.rotate(rot)
        ctx.move_to(-22, 0)
        ctx.curve_to(-18, 18, 18, 18, 22, 0)
        ctx.close_path()
        ctx.restore()
        ctx.fill()
    ember = 1 - ease_in(prog(t, p1.T_ASH + 4.6, p1.T_ASH + 5.6))
    if ember > 0:
        glow(ctx, bx, by - 8, 50 * ember, hexc("#ff8a30"), ember)
    for ax, ph, sp, sz, w in p1.ASH:
        y = ((ph + s * sp / 1800) % 1.0) * 1900
        ctx.set_source_rgba(0.7, 0.68, 0.66, 0.55)
        ctx.arc(ax + 20 * math.sin(t + w), y, sz, 0, TAU)
        ctx.fill()
    narr(ctx, t, [(p1.T_ASH + 0.2, p1.T_ASH + 3.3, ["He begged", "for help..."], False),
                  (p1.T_ASH + 3.4, p1.T_TEASE + 0.1, ["No door opened.", "His light went out."], RED)])


def tendrils(ctx, t, t0, t1, n=8, top_y=1150):
    reach = ease_io(prog(t, t0, t1))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        side = -1 if k % 2 else 1
        sx = W / 2 + side * (260 + 50 * k)
        ex, ey = lerp(sx, W / 2 + side * 90, reach), lerp(1800, top_y - 30 * k, reach)
        for wdt, col in ((26 - 2 * k, (0.04, 0.0, 0.06, 0.95)), (2, (1, 0.15, 0.25, 0.5))):
            ctx.set_source_rgba(*col)
            ctx.set_line_width(wdt)
            ctx.move_to(sx, 1950)
            ctx.curve_to(sx, 1650, ex + side * 120 + 30 * math.sin(t * 2 + k), ey + 150, ex, ey)
            ctx.stroke()


def scene_whisper(ctx, t):
    ctx.set_source_rgb(0.03, 0.0, 0.03)
    ctx.paint()
    glow(ctx, W / 2, 1300, 900, (0.5, 0.0, 0.05), 0.45)
    ctx.set_source_rgb(0.02, 0.0, 0.02)
    ctx.rectangle(0, G + 120, W, 400)
    ctx.fill()
    tendrils(ctx, t, p1.T_TEASE, p1.T_RISE)
    rise = ease_io(prog(t, p1.T_RISE, p1.T_RISE + 1.5))
    corrupt = ease_io(prog(t, p1.T_RISE + 0.3, p1.T_FACE))
    if rise < 1:
        person(ctx, W / 2, G + 160, 235, "prakash", "cry", "crying", t, alpha=1 - rise)
    if rise > 0:
        glow(ctx, W / 2, G - 200, 400, (1, 0.1, 0.15), 0.4 * corrupt)
        person(ctx, W / 2, G + 160, 240, "prakash", "stand", "angry", t, (0, 0.3), corrupt=corrupt, alpha=rise)
    if p1.T_TEASE + 3.0 <= t < p1.T_TEASE + 3.07:
        ctx.set_source_rgba(1, 0.1, 0.15, 0.6)
        ctx.paint()
    a = ease_io(prog(t, p1.T_TEASE + 0.4, p1.T_TEASE + 0.8)) * (1 - ease_io(prog(t, p1.T_RISE - 0.3, p1.T_RISE)))
    text(ctx, "The darkness whispered...", W / 2, 360, 60, (1, 0.85, 0.85), a, FONT, 2)
    b = ease_io(prog(t, p1.T_TEASE + 2.9, p1.T_TEASE + 3.1)) * (1 - ease_io(prog(t, p1.T_RISE - 0.3, p1.T_RISE)))
    text(ctx, "\"TAKE THEIRS.\"", W / 2, 470, 96, RED, b, FONT_BLACK, 4, glow_col=hexc("#ff0020"))
    c = ease_io(prog(t, p1.T_RISE + 0.8, p1.T_RISE + 1.2)) * (1 - ease_io(prog(t, p1.T_FACE - 0.3, p1.T_FACE)))
    text(ctx, "And he answered...", W / 2, 360, 60, (1, 0.85, 0.85), c, FONT, 2)
    d = ease_io(prog(t, p1.T_RISE + 2.0, p1.T_RISE + 2.2)) * (1 - ease_io(prog(t, p1.T_FACE - 0.3, p1.T_FACE)))
    text(ctx, "\"YES.\"", W / 2, 480, 120, RED, d, FONT_BLACK, 8, glow_col=hexc("#ff0020"))


def scene_face(ctx, t):
    """The big close-up: tears -> rage -> the red eyes open."""
    ctx.set_source_rgb(0.05, 0.0, 0.03)
    ctx.paint()
    g = cairo.RadialGradient(W / 2, 950, 50, W / 2, 950, 1100)
    g.add_color_stop_rgba(0, 0.45, 0.02, 0.08, 1)
    g.add_color_stop_rgba(1, 0.05, 0.0, 0.03, 1)
    ctx.set_source(g)
    ctx.paint()
    T_ANGRY, T_EVIL = p1.T_FACE + 1.1, p1.T_VORTEX - 0.9
    expr = "crying" if t < T_ANGRY else ("angry" if t < T_EVIL else "evil")
    corrupt = ease_io(prog(t, T_ANGRY, T_EVIL + 0.3))
    z = 1 + 0.12 * prog(t, p1.T_FACE, p1.T_VORTEX)
    sh = 6 * corrupt * math.sin(t * 60) if T_ANGRY < t < T_EVIL else 0
    soft2.draw_head(ctx, W / 2 - 60 + sh, 900, 560 * z, "prakash", expr, t)
    body_rig.draw_cracks(ctx, W / 2 - 60 + sh, 900, 560 * z, corrupt)
    if T_EVIL <= t < T_EVIL + 0.07:
        ctx.set_source_rgba(1, 0.1, 0.15, 0.7)
        ctx.paint()


# ------------------------------------------------------------------ frame
def draw_frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    dx, dy = p1.shake(t)
    ctx.translate(dx, dy)
    ctx.translate(W / 2, H / 2)
    ctx.scale(1.04, 1.04)
    ctx.translate(-W / 2, -H / 2)
    if t < p1.T_TITLE:
        p1.scene_hook(ctx, t)
    elif t < p1.T_VILLAGE:
        scene_title(ctx, t)
    elif t < p1.T_DIYAS:
        scene_village(ctx, t)
    elif t < p1.T_GROWN:
        scene_diyas(ctx, t)
    elif t < p1.T_FEST:
        scene_grown(ctx, t)
    elif t < p1.T_BREAK:
        scene_festival(ctx, t)
    elif t < p1.T_ASH:
        p1.scene_fire(ctx, t)
    elif t < p1.T_TEASE:
        scene_ash(ctx, t)
    elif t < p1.T_FACE:
        scene_whisper(ctx, t)
    elif t < p1.T_VORTEX:
        scene_face(ctx, t)
    elif t < p1.T_ENTRY:
        p1.scene_vortex(ctx, t)
    elif t < p1.T_END:
        p1.scene_birth(ctx, t)
    else:
        p1.scene_endcard(ctx, t)
    ctx.identity_matrix()
    v = cairo.RadialGradient(W / 2, H / 2, H * 0.32, W / 2, H / 2, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(v)
    ctx.paint()
    if t > DUR - 0.6:
        ctx.set_source_rgba(0, 0, 0, prog(t, DUR - 0.6, DUR))
        ctx.paint()
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    rgb = finish(arr[..., [2, 1, 0]].copy(), bloom=0.18, streak=0.2, grade=0.6)
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb[..., 2], rgb[..., 1], rgb[..., 0]
    surf.mark_dirty()
    kit.post(surf, t, 0)
    surf.mark_dirty()
    surf.write_to_png(os.path.join(FRAMES, f"f{i:04d}.png"))


if __name__ == "__main__":
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(os.cpu_count()) as p:
        p.map(draw_frame, range(NFRAMES), chunksize=6)
    wav = os.path.join(HERE, "soundtrack.wav")
    p1.make_audio(wav)
    mp4 = os.path.join(HERE, "andhakaar_part1_prakash_v2.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FRAMES, "f%04d.png"), "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-tune", "grain",
                    "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4],
                   check=True)
    print("wrote", mp4)
