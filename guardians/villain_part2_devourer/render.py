"""ANDHAKAAR - Part 2: THE DEVOURER  (1080x1920, ~91 s) - cut to the RUDRA rage theme.

Prakash is gone. Andhakaar returns to the king's palace, then to the village that shut its doors,
swallows every light - even the stars. For a moment he still holds Amma's broken lamp... then crushes it.
Usage: python render.py   (needs ../../music/rudra_rage.wav; run music/rudra_rage.py first if missing)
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
import soft2  # noqa: E402
from cinematic import finish  # noqa: E402

_spec = importlib.util.spec_from_file_location("p1v2", os.path.join(HERE, "..", "villain_part1_v2", "render.py"))
v2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v2)
p1, kit = v2.p1, v2.kit
glow, hexc, text, prog, ease_io, ease_out, ease_in, lerp, TAU = (
    kit.glow, kit.hexc, kit.text, kit.prog, kit.ease_io, kit.ease_out, kit.ease_in, kit.lerp, kit.TAU)
FONT, FONT_BLACK = kit.FONT, kit.FONT_BLACK
RED, GOLD = p1.RED, p1.GOLD
W, H, FPS = 1080, 1920, 30
FRAMES = os.path.join(HERE, "frames")
MUSIC = os.path.join(HERE, "..", "..", "music", "rudra_rage.wav")

# RUDRA section times (140 bpm)
B = 60 / 140
BAR = 4 * B
T_BUILD, T_DROP1, T_BRK, T_DROP2, T_BREAK, T_FINAL, T_END = 6.857, 20.571, 34.286, 41.143, 54.857, 61.714, 78.857
DUR = 90.7
NFRAMES = int(FPS * DUR)
END_HITS = [T_END + b * B for b in (0, 3, 6, 7, 8.5, 9, 9.5, 10, 12)]
R = random.Random(31)
TORCHES = [(x, y) for x, y in ((120, 1180), (300, 1150), (780, 1150), (960, 1180), (200, 1420), (880, 1420))]
STARS = [(R.uniform(0, W), R.uniform(0, 1000), R.uniform(1.0, 3.0), R.uniform(0, TAU)) for _ in range(220)]
WINDOWS = [(x, R.uniform(1330, 1420)) for x in range(70, W, 115)]


def bar_hits(t0, t1):
    return [t0 + k * BAR for k in range(int((t1 - t0) / BAR) + 1)]


SHAKES = [(0.2, 25), (3.4, 25), (T_DROP1, 45), (T_DROP2, 45), (T_FINAL, 50)]
SHAKES += [(h, 14) for h in bar_hits(T_DROP1, T_BRK) + bar_hits(T_DROP2, T_BREAK) + bar_hits(T_FINAL, T_END)]
SHAKES += [(h, 40) for h in END_HITS]


def shake(t):
    amp = sum(s * math.exp(-(t - ts) * 6) for ts, s in SHAKES if t >= ts)
    r = random.Random(int(t * FPS))
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def flash(ctx, t, times, col=(1, 0.12, 0.15), a=0.4, d=0.07):
    for h in times:
        if h <= t < h + d:
            ctx.set_source_rgba(*col, a)
            ctx.paint()


def narr(ctx, t, items, y0=360):
    v2.narr(ctx, t, items, base=(1, 0.92, 0.9), y0=y0)


def andhakaar(ctx, x, ground, sc, t, **kw):
    p1.draw_andhakaar(ctx, x, ground, sc, t, **kw)


def light_orb(ctx, x0, y0, x1, y1, p, col, size=14):
    """An orb of light pulled along an arc from (x0,y0) into (x1,y1); p in 0..1."""
    if p <= 0 or p >= 1:
        return
    cx, cy = (x0 + x1) / 2 + 160 * math.sin(x0 * 0.01), min(y0, y1) - 220
    for k in range(8):
        q = max(0.0, p - k * 0.025)
        x = (1 - q) ** 2 * x0 + 2 * (1 - q) * q * cx + q * q * x1
        y = (1 - q) ** 2 * y0 + 2 * (1 - q) * q * cy + q * q * y1
        glow(ctx, x, y, size * 3 * (1 - k / 8), col, 0.7 * (1 - k / 8))


# ------------------------------------------------------------------ scenes
def scene_intro(ctx, t):
    ctx.set_source_rgb(0.02, 0.0, 0.02)
    ctx.paint()
    eyes = ease_out(prog(t, 0.2, 0.5))
    glow(ctx, W / 2, 900, 900, (0.5, 0.0, 0.06), 0.4 * eyes)
    andhakaar(ctx, W / 2, 1750, 0.62, t, form=eyes, eyes=eyes, aura=eyes, cracks=ease_out(prog(t, 3.4, 3.8)))
    flash(ctx, t, (0.2, 3.4), a=0.5)
    a = ease_io(prog(t, 1.0, 1.4)) * (1 - ease_io(prog(t, T_BUILD - 0.4, T_BUILD)))
    text(ctx, "Prakash was gone.", W / 2, 1820 - 1500, 64, (1, 1, 1), a, FONT, 2)
    b = ease_io(prog(t, 3.6, 3.9)) * (1 - ease_io(prog(t, T_BUILD - 0.4, T_BUILD)))
    text(ctx, "Only ANDHAKAAR remained.", W / 2, 420, 60, RED, b, FONT_BLACK, 2, glow_col=hexc("#ff0020"))


def palace(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#0c0818"))
    g.add_color_stop_rgb(1, *hexc("#2a1426"))
    ctx.set_source(g)
    ctx.paint()
    for sx, sy, r, ph in STARS[:120]:
        ctx.set_source_rgba(1, 1, 0.95, 0.5 + 0.3 * math.sin(t + ph))
        ctx.arc(sx, sy, r * 0.8, 0, TAU)
        ctx.fill()
    ctx.set_source_rgb(*hexc("#1a1020"))
    ctx.rectangle(80, 700, 920, 820)
    ctx.fill()
    for x, w, h in ((540, 300, 420), (230, 180, 300), (850, 180, 300)):      # domes
        ctx.move_to(x - w / 2, 720)
        ctx.curve_to(x - w / 2, 720 - h * 0.9, x + w / 2, 720 - h * 0.9, x + w / 2, 720)
        ctx.close_path()
        ctx.fill()
        ctx.rectangle(x - 4, 720 - h * 0.72 - 60, 8, 60)
        ctx.fill()
    ctx.set_source_rgb(*hexc("#0a0610"))
    for k in range(5):                                                         # arches
        x = 170 + k * 185
        ctx.move_to(x - 60, 1520)
        ctx.line_to(x - 60, 1180)
        ctx.curve_to(x - 60, 1080, x + 60, 1080, x + 60, 1180)
        ctx.line_to(x + 60, 1520)
        ctx.close_path()
        ctx.fill()
    ctx.set_source_rgb(*hexc("#140a14"))
    ctx.rectangle(0, 1520, W, 400)
    ctx.fill()


def torch(ctx, x, y, t, life=1.0):
    ctx.set_source_rgb(0.1, 0.06, 0.04)
    ctx.rectangle(x - 5, y, 10, 70)
    ctx.fill()
    if life <= 0:
        ctx.set_source_rgba(0.6, 0.6, 0.6, 0.3)
        ctx.set_line_width(3)
        ctx.move_to(x, y)
        ctx.curve_to(x + 10, y - 40, x - 10, y - 80, x + 5, y - 120)
        ctx.stroke()
        return
    fl = (1 + 0.15 * math.sin(t * 23 + x)) * life
    glow(ctx, x, y - 20, 160 * fl, hexc("#ff7a20"), 0.6)
    glow(ctx, x, y - 20, 40 * fl, hexc("#ffd080"), 1.0)


def scene_palace(ctx, t):
    """He walks through the gate; torches die as he passes; soldiers retreat."""
    palace(ctx, t)
    walk = ease_io(prog(t, T_BUILD, T_DROP1))
    for k, (x, y) in enumerate(TORCHES):
        die = T_BUILD + 3.0 + k * 1.4
        torch(ctx, x, y, t, 1 - ease_in(prog(t, die, die + 0.35)))
    sc = lerp(0.25, 0.5, walk)
    fog = ease_out(prog(t, T_BUILD, T_BUILD + 2))
    glow(ctx, W / 2, 1500, 600, (0.4, 0.0, 0.05), 0.5 * fog)
    andhakaar(ctx, W / 2, lerp(1540, 1700, walk), sc, t)
    for k in range(4):                                                         # soldiers backing away
        side = -1 if k % 2 else 1
        x = W / 2 + side * lerp(260 + 60 * k, 380 + 90 * k, walk)
        p1.draw_soldier(ctx, x, 1700 + 10 * k, 170, t * 1.5, k)
    narr(ctx, t, [(T_BUILD + 0.5, T_BUILD + 6.2, ["He returned to", "the king's palace..."], False),
                  (T_BUILD + 6.6, T_DROP1 - 0.2, ["...where the soldiers who", "burned his home lived."], RED)])


def tendril(ctx, x0, y0, x1, y1, t, k, w=20):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for wd, col in ((w, (0.05, 0.0, 0.07, 0.95)), (2.5, (1, 0.15, 0.25, 0.7))):
        ctx.set_source_rgba(*col)
        ctx.set_line_width(wd)
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + (x1 - x0) * 0.3, y0 - 200 + 40 * math.sin(t * 3 + k), x1 - (x1 - x0) * 0.2, y1 - 150, x1, y1)
        ctx.stroke()


def scene_rage(ctx, t):
    """Drop 1: tendrils lash out on every bar; soldiers are swallowed into smoke; the king trembles."""
    palace(ctx, t)
    for (x, y) in TORCHES:
        torch(ctx, x, y, t, 0)
    hits = bar_hits(T_DROP1, T_BRK)
    n_hit = sum(1 for h in hits if t >= h)
    ax, ag = W / 2, 1760
    glow(ctx, ax, 1100, 800, (0.6, 0.0, 0.06), 0.55)
    andhakaar(ctx, ax, ag, 0.52, t)
    # the king on his throne, trembling
    ky = 1130
    ctx.set_source_rgb(0.25, 0.16, 0.06)
    ctx.rectangle(860, ky - 60, 140, 200)
    ctx.fill()
    ctx.move_to(850, ky - 60)
    ctx.line_to(930, ky - 150)
    ctx.line_to(1010, ky - 60)
    ctx.fill()
    shake_k = 4 * math.sin(t * 50)
    ctx.set_source_rgb(0.04, 0.02, 0.03)
    ctx.arc(930 + shake_k, ky - 10, 30, 0, TAU)
    ctx.fill()
    ctx.rectangle(900 + shake_k, ky + 20, 60, 90)
    ctx.fill()
    ctx.set_source_rgb(*hexc("#e8b04a"))
    ctx.move_to(905 + shake_k, ky - 35)
    for k in range(5):
        ctx.line_to(905 + shake_k + k * 12.5, ky - 60 if k % 2 == 0 else ky - 42)
    ctx.line_to(955 + shake_k, ky - 35)
    ctx.close_path()
    ctx.fill()
    # soldiers: each bar another one is seized
    for k in range(6):
        side = -1 if k % 2 else 1
        sx = W / 2 + side * (300 + 70 * (k // 2))
        sy = 1700 - 40 * (k // 2)
        seized = hits[k] if k < len(hits) else 1e9
        if t < seized:
            p1.draw_soldier(ctx, sx, sy, 150, t * 2, k)
        elif t < seized + 1.0:
            q = prog(t, seized, seized + 1.0)
            tendril(ctx, ax + side * 120, 1200, sx, sy - 120, t, k, 22)
            ctx.push_group()
            p1.draw_soldier(ctx, sx, sy - 60 * q, 150, t * 2, k)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(1 - q)
            glow(ctx, sx, sy - 120, 160 * q, (0.1, 0.0, 0.1), 0.8)
    flash(ctx, t, hits, a=0.3)
    if t >= T_DROP1 and t < T_DROP1 + 1.2:
        p = ease_out(prog(t, T_DROP1, T_DROP1 + 0.15))
        text(ctx, "ANDHAKAAR", W / 2, 520, 120 * lerp(1.6, 1.0, p), RED, p * (1 - prog(t, T_DROP1 + 0.9, T_DROP1 + 1.2)),
             FONT_BLACK, 10, glow_col=hexc("#ff0020"))
    narr(ctx, t, [(T_DROP1 + 1.3, T_DROP1 + 6.6, ["Pain made him", "STRONG..."], False),
                  (T_DROP1 + 7.0, T_BRK - 0.2, ["...rage made him", "CRUEL."], RED)])


def village_night(ctx, t, lit):
    v2.sky(ctx, "night", t)
    v2.hills(ctx, "night")
    for k, (x, y) in enumerate(WINDOWS):
        v2.hut(ctx, x, 1440, 120, 130, "night", lit[k] if k < len(lit) else 1.0)
    v2.ground_strip(ctx, "night", 1440)


def scene_village(ctx, t):
    """Glitch break: each stutter rips a light from a home and pulls it to him."""
    stabs = [T_BRK + b * BAR + B for b in range(4)]
    lit = []
    for k in range(len(WINDOWS)):
        tk = stabs[min(3, k // 3)] + (k % 3) * 0.18
        lit.append(1 - ease_in(prog(t, tk, tk + 0.25)))
    village_night(ctx, t, lit)
    ax, ay = W / 2, 760
    glow(ctx, ax, ay, 600, (0.6, 0.0, 0.06), 0.5)
    andhakaar(ctx, ax, 1300, 0.36, t)
    for k, (x, y) in enumerate(WINDOWS):
        tk = stabs[min(3, k // 3)] + (k % 3) * 0.18
        light_orb(ctx, x, 1400, ax, 1300 - 900 * 0.36, prog(t, tk, tk + 0.9), hexc("#ffb050"), 12)
    flash(ctx, t, stabs, a=0.25)
    narr(ctx, t, [(T_BRK + 0.3, T_DROP2 - 0.2, ["Then he came for the village", "that shut its doors."], RED)], y0=330)


def scene_devour(ctx, t):
    """Drop 2: every light in the land streams into him; then he reaches for the stars."""
    s = t - T_DROP2
    sky_dark = ease_io(prog(t, T_DROP2 + 6.0, T_BREAK))
    v2.sky(ctx, "night", t)
    for k, (sx, sy, r, ph) in enumerate(STARS):
        gone = T_DROP2 + 6.0 + (k / len(STARS)) * 7.0
        if t < gone:
            ctx.set_source_rgba(1, 1, 0.95, 0.5 + 0.4 * math.sin(t * 2 + ph))
            ctx.arc(sx, sy, r, 0, TAU)
            ctx.fill()
        else:
            light_orb(ctx, sx, sy, W / 2, 900, prog(t, gone, gone + 1.2), (1, 1, 0.9), 6)
    ctx.set_source_rgba(0, 0, 0.02, 0.7 * sky_dark)
    ctx.paint()
    # the land below: villages scattering their lamps upward
    ctx.set_source_rgb(*hexc("#120c1c"))
    ctx.rectangle(0, 1560, W, 400)
    ctx.fill()
    r = random.Random(8)
    for k in range(40):
        x0, y0 = r.uniform(0, W), r.uniform(1580, 1880)
        t0 = T_DROP2 + r.uniform(0, 5.5)
        if t < t0:
            glow(ctx, x0, y0, 16, hexc("#ffb050"), 0.8)
        light_orb(ctx, x0, y0, W / 2, 1050, prog(t, t0, t0 + 1.3), hexc("#ffb050"), 10)
    grow = ease_io(prog(t, T_DROP2, T_BREAK))
    glow(ctx, W / 2, 1000, 900, (0.7, 0.0, 0.06), 0.4 + 0.3 * grow)
    andhakaar(ctx, W / 2, 1640, lerp(0.55, 0.68, grow), t, cracks=1.0)
    glow(ctx, W / 2, 1640 - 900 * lerp(0.55, 0.68, grow), 220 + 120 * grow, (1, 0.6, 0.3), 0.3 + 0.3 * grow)
    flash(ctx, t, bar_hits(T_DROP2, T_BREAK), a=0.25)
    narr(ctx, t, [(T_DROP2 + 0.4, T_DROP2 + 6.0, ["He swallowed", "every light..."], False),
                  (T_DROP2 + 6.4, T_BREAK - 0.2, ["...even the", "STARS."], RED)])


def scene_alone(ctx, t):
    """Breakdown: alone in the dark, he still holds Amma's broken lamp. A memory flickers."""
    ctx.set_source_rgb(0.02, 0.0, 0.02)
    ctx.paint()
    glow(ctx, W / 2, 1250, 600, (0.35, 0.0, 0.05), 0.5)
    andhakaar(ctx, W / 2, 2450, 0.75, t, cracks=0.5, aura=0.3)
    # the clawed hand holding the broken diya
    hx, hy = W / 2 + 40, 1560
    ctx.set_source_rgb(0.06, 0.02, 0.05)
    ctx.arc(hx, hy + 30, 90, 0, math.pi)
    ctx.fill()
    for k in range(4):
        ctx.move_to(hx - 80 + k * 50, hy + 30)
        ctx.line_to(hx - 70 + k * 50, hy - 40)
        ctx.line_to(hx - 55 + k * 50, hy + 30)
        ctx.fill()
    ctx.set_source_rgb(*hexc("#8a4a24"))
    for side, rot in ((-1, -0.35), (1, 0.35)):
        ctx.save()
        ctx.translate(hx + side * 30, hy)
        ctx.rotate(rot)
        ctx.move_to(-28, 0)
        ctx.curve_to(-24, 24, 24, 24, 28, 0)
        ctx.close_path()
        ctx.restore()
        ctx.fill()
    mem = ease_io(prog(t, T_BREAK + 2.0, T_BREAK + 3.0)) * (1 - ease_io(prog(t, T_FINAL - 1.6, T_FINAL - 0.9)))
    if mem > 0:
        ctx.push_group()
        glow(ctx, W / 2, 760, 380, hexc("#ffb050"), 0.6)
        soft2.draw_head(ctx, W / 2, 740, 260, "amma", "loving", t)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(0.55 * mem)
    ember = 0.4 + 0.2 * math.sin(t * 3)
    glow(ctx, hx, hy - 10, 50 * mem, hexc("#ff8a30"), ember * mem)
    narr(ctx, t, [(T_BREAK + 0.4, T_FINAL - 0.6, ["But in the dark...", "he still held", "her broken lamp."], GOLD)],
         y0=250)


def scene_final(ctx, t):
    """He crushes the lamp. The sky goes black. Nothing is left but his red eyes."""
    s = t - T_FINAL
    ctx.set_source_rgb(0.01, 0.0, 0.01)
    ctx.paint()
    if s < 1.2:
        q = ease_out(prog(t, T_FINAL, T_FINAL + 0.3))
        hx, hy = W / 2 + 40, 1350
        for k in range(14):
            a = k * TAU / 14
            d = 260 * q
            ctx.set_source_rgba(*hexc("#8a4a24"), 1 - prog(t, T_FINAL, T_FINAL + 1.2))
            ctx.arc(hx + math.cos(a) * d, hy + math.sin(a) * d, 10, 0, TAU)
            ctx.fill()
        glow(ctx, hx, hy, 400 * q, (1, 0.2, 0.15), 1 - q)
    grow = ease_io(prog(t, T_FINAL + 0.5, T_END))
    eclipse = ease_io(prog(t, T_FINAL + 4.0, T_FINAL + 9.0))
    if eclipse > 0:
        glow(ctx, W / 2, 420, 460, (1, 0.15, 0.12), 0.8 * eclipse)
        ctx.set_source_rgb(0, 0, 0)
        ctx.arc(W / 2, 420, 170, 0, TAU)
        ctx.fill()
    glow(ctx, W / 2, 1100, 1000, (0.7, 0.0, 0.06), 0.35 + 0.35 * grow)
    andhakaar(ctx, W / 2, 1900, lerp(0.6, 0.8, grow), t)
    flash(ctx, t, bar_hits(T_FINAL, T_END), a=0.3)
    narr(ctx, t, [(T_FINAL + 1.3, T_FINAL + 8.2, ["He swore no one would", "ever have light again."], RED),
                  (T_FINAL + 8.6, T_END - 0.3, ["The world became", "DARKNESS."], RED)], y0=330)


def scene_end(ctx, t):
    """Sparse brutal hits: title, then total darkness, then five tiny sparks of hope."""
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    big = END_HITS[-1]
    eyes = 1.0 if t < big else 1.0
    if t < big:
        k = sum(1 for h in END_HITS if t >= h)
        glow(ctx, W / 2, 1000, 700, (0.6, 0.0, 0.06), 0.25 + 0.06 * k)
        andhakaar(ctx, W / 2, 1900, 0.8, t, aura=0.4 + 0.07 * k)
        flash(ctx, t, END_HITS, a=0.45)
        if t >= END_HITS[0]:
            p = ease_out(prog(t, END_HITS[0], END_HITS[0] + 0.15))
            text(ctx, "ANDHAKAAR", W / 2, 1600, 130 * lerp(1.5, 1, p), RED, p, FONT_BLACK, 12, glow_col=hexc("#ff0020"))
        if t >= END_HITS[1]:
            p = ease_out(prog(t, END_HITS[1], END_HITS[1] + 0.15))
            text(ctx, "THE DEVOURER", W / 2, 1720, 64, (1, 0.9, 0.9), p, FONT_BLACK, 10)
    else:
        s = t - big
        for side in (-1, 1):                                          # only the red eyes remain
            glow(ctx, W / 2 + side * 60, 700, 120, (1, 0.05, 0.1), 0.9 * (1 - prog(s, 4, 6)))
        flash(ctx, t, [big], a=0.6)
        cols = [h["col"] for h in kit.HEROES] + [GOLD]
        for k, c in enumerate(cols):                                  # five sparks of hope
            on = ease_out(prog(s, 2.0 + k * 0.35, 2.4 + k * 0.35))
            x = W / 2 + (k - 2) * 130
            glow(ctx, x, 1500, 60 * on, c, 0.9)
            ctx.set_source_rgba(*c, on)
            ctx.arc(x, 1500, 10 * on, 0, TAU)
            ctx.fill()
        a = ease_io(prog(s, 4.2, 4.8))
        text(ctx, "But five lights", W / 2, 1300, 60, (1, 1, 1), ease_io(prog(s, 2.0, 2.5)), FONT, 2)
        text(ctx, "were still burning...", W / 2, 1385, 60, (1, 1, 1), ease_io(prog(s, 2.4, 2.9)), FONT, 2)
        text(ctx, "NEXT:  PART 3", W / 2, 1680, 40, (1, 0.9, 0.8), a, FONT, 8)
        text(ctx, "DHARMA vs ADHARMA", W / 2, 1780, 76, GOLD, a, FONT_BLACK, 4, glow_col=hexc("#ffb000"))


def draw_frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    dx, dy = shake(t)
    ctx.translate(dx, dy)
    ctx.translate(W / 2, H / 2)
    ctx.scale(1.04, 1.04)
    ctx.translate(-W / 2, -H / 2)
    if t < T_BUILD:
        scene_intro(ctx, t)
    elif t < T_DROP1:
        scene_palace(ctx, t)
    elif t < T_BRK:
        scene_rage(ctx, t)
    elif t < T_DROP2:
        scene_village(ctx, t)
    elif t < T_BREAK:
        scene_devour(ctx, t)
    elif t < T_FINAL:
        scene_alone(ctx, t)
    elif t < T_END:
        scene_final(ctx, t)
    else:
        scene_end(ctx, t)
    ctx.identity_matrix()
    v = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    ctx.set_source(v)
    ctx.paint()
    if t > DUR - 0.6:
        ctx.set_source_rgba(0, 0, 0, prog(t, DUR - 0.6, DUR))
        ctx.paint()
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    rgb = finish(arr[..., [2, 1, 0]].copy(), bloom=0.35, streak=0.3, grade=0.7)
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb[..., 2], rgb[..., 1], rgb[..., 0]
    surf.mark_dirty()
    kit.post(surf, t, 0)
    surf.mark_dirty()
    surf.write_to_png(os.path.join(FRAMES, f"f{i:04d}.png"))


if __name__ == "__main__":
    if not os.path.exists(MUSIC):
        subprocess.run([sys.executable, "rudra_rage.py"], cwd=os.path.dirname(MUSIC), check=True)
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(os.cpu_count()) as p:
        p.map(draw_frame, range(NFRAMES), chunksize=6)
    mp4 = os.path.join(HERE, "andhakaar_part2_devourer.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FRAMES, "f%04d.png"), "-i", MUSIC,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-tune", "grain",
                    "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4],
                   check=True)
    print("wrote", mp4)
