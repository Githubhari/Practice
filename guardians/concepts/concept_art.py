"""Concept stills for an upgraded 'advanced' look: layered depth of field, atmospheric haze,
god rays, lit silhouettes (rim + bounce + shading), painterly texture, cinematic finish.
Usage: python concept_art.py
"""
import importlib.util
import math
import os
import random
import sys

import cairo
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from cinematic import finish  # noqa: E402

_spec = importlib.util.spec_from_file_location("part1", os.path.join(HERE, "..", "villain_part1_prakash", "render.py"))
p1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p1)
kit, agni_ep = p1.kit, p1.agni_ep
glow, hexc, TAU = kit.glow, kit.hexc, kit.TAU
W, H = 1080, 1920
RNG = np.random.default_rng(3)


# ------------------------------------------------------------------ layer helpers
def layer(draw_fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_fn(ctx)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).astype(np.float32) / 255.0
    rgb = a[..., [2, 1, 0]]            # BGRA (premultiplied) -> RGB
    return rgb, a[..., 3]


def blur(lay, sigma):
    if sigma <= 0:
        return lay
    rgb, al = lay
    return (ndimage.gaussian_filter(rgb, (sigma, sigma, 0)), ndimage.gaussian_filter(al, sigma))


def over(base, lay, opacity=1.0):
    rgb, al = lay
    return base * (1 - al[..., None] * opacity) + rgb * opacity


def add(base, lay, amount=1.0):
    return base + lay[0] * amount


def light_silhouette(lay, light_dir=(1.0, -0.6), rim_col=(1, 0.7, 0.35), rim=1.0, bounce_col=(0.35, 0.18, 0.08),
                     bounce=0.35, shade_col=(0.12, 0.06, 0.03)):
    """Turn flat dark shapes into lit forms: a soft rim on the lit edge, warm bounce inside, shading."""
    rgb, al = lay
    dx, dy = light_dir
    shifted = ndimage.shift(al, (dy * 7, dx * 7), order=1, mode="constant")
    edge = np.clip(al - shifted, 0, 1)
    edge = ndimage.gaussian_filter(edge, 1.2) * 1.6
    inner = ndimage.gaussian_filter(al, 18) * al
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grad = np.clip(0.5 + 0.5 * ((xx / W - 0.5) * dx - (yy / H - 0.5) * dy), 0, 1)
    shade = (np.array(shade_col) * al[..., None] + np.array(bounce_col) * (inner * grad * bounce)[..., None])
    rgb = rgb * 0.35 + shade
    rgb = rgb + np.array(rim_col) * (edge * rim)[..., None]
    return rgb, al


def paint_texture(img, amount=0.06):
    n = RNG.standard_normal((H // 8, W // 8))
    n = ndimage.zoom(n, 8, order=3)[:H, :W]
    n2 = ndimage.gaussian_filter(RNG.standard_normal((H, W)), 1.0)
    tex = 0.7 * n / (np.abs(n).max() + 1e-6) + 0.3 * n2 / (np.abs(n2).max() + 1e-6)
    return img * (1 + amount * tex[..., None])


def to_png(img, path):
    img = np.clip(img, 0, 1)
    out = finish((img * 255).astype(np.uint8), bloom=0.6, streak=0.4)
    Image.fromarray(out).save(path)


def god_rays(cx, cy, col, n=20, spread=1.2, length=2600, alpha=0.06, sigma=10, seed=1):
    r = random.Random(seed)

    def fn(ctx):
        for k in range(n):
            a = -math.pi / 2 + (k / (n - 1) - 0.5) * spread + r.uniform(-0.03, 0.03) + math.pi
            w = r.uniform(0.01, 0.035)
            ctx.move_to(cx, cy)
            ctx.line_to(cx + math.cos(a - w) * length, cy + math.sin(a - w) * length)
            ctx.line_to(cx + math.cos(a + w) * length, cy + math.sin(a + w) * length)
            ctx.close_path()
            g = cairo.RadialGradient(cx, cy, 0, cx, cy, length)
            g.add_color_stop_rgba(0, *col, alpha * 3)
            g.add_color_stop_rgba(1, *col, 0)
            ctx.set_source(g)
            ctx.fill()
    return blur(layer(fn), sigma)


# ------------------------------------------------------------------ concept 1: Amma's lamps
def concept_amma(path):
    t = 3.0
    sky = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array(hexc("#3a1a4a")), np.array(hexc("#d9653a")), np.array(hexc("#ffcf7a"))
    sky[:] = np.where(yy[..., None] < 0.55, top + (mid - top) * (yy[..., None] / 0.55),
                      mid + (bot - mid) * ((yy[..., None] - 0.55) / 0.45))
    img = sky
    sun = layer(lambda c: (glow(c, 760, 1180, 900, hexc("#ffe2a0"), 0.9),
                           c.set_source_rgb(1, 0.95, 0.8), c.arc(760, 1180, 95, 0, TAU), c.fill()))
    img = add(img, sun, 0.9)

    def hills(c, base, amp, col, ph):
        c.set_source_rgb(*hexc(col))
        c.move_to(-50, H)
        for x in range(-50, W + 60, 15):
            c.line_to(x, base - amp * math.sin(x * 0.005 + ph) - amp * 0.4 * math.sin(x * 0.013 + ph))
        c.line_to(W + 60, H)
        c.close_path()
        c.fill()
    img = over(img, blur(layer(lambda c: hills(c, 1250, 70, "#b4604a", 1.0)), 4), 0.85)
    img = over(img, blur(layer(lambda c: hills(c, 1340, 50, "#7a3a34", 3.0)), 2.5), 0.95)
    img = add(img, god_rays(760, 1180, hexc("#ffd590"), n=22, spread=2.4, alpha=0.05), 0.9)

    def village(c):
        for x, w, h in ((40, 150, 150), (230, 120, 120), (900, 170, 160), (1050, 120, 110)):
            p1.hut(c, x, 1440, w, h, 1.0, 0.8)
    img = over(img, blur(layer(village), 2.0))
    # main hut + characters (lit silhouettes)
    hut_l = layer(lambda c: p1.hut(c, 540, 1560, 520, 430, 1.0, 0.9))
    img = over(img, hut_l)

    def floor(c):
        g = cairo.LinearGradient(0, 1560, 0, H)
        g.add_color_stop_rgb(0, *hexc("#5a2e18"))
        g.add_color_stop_rgb(1, *hexc("#1a0c06"))
        c.set_source(g)
        c.rectangle(0, 1560, W, H)
        c.fill()
    img = over(img, layer(floor))

    def people(c):
        p1.draw_amma(c, 400, 1600, 330, t, True, 0.85, rim_a=0.0)
        kit.draw_hero(c, dict(p1.PRAKASH, pose="boy_sit"), 700, 1600 - p1.pose_bottom("boy_sit") * 205, 205, t, 0.0)
    ppl = light_silhouette(layer(people), (1.0, -0.4), rim_col=(1, 0.75, 0.4), rim=1.4, bounce=0.6)
    img = over(img, ppl)
    # eyes / small lights on top
    img = add(img, layer(lambda c: [glow(c, x, 1595, 60, hexc("#ffb050"), 0.8) for x in range(300, 800, 80)]), 0.8)

    def diyas_mid(c):
        for k in range(7):
            agni_ep.diya(c, 300 + k * 80 - 22, 1640, 0.5, t + k)
    img = over(img, layer(diyas_mid))

    def diyas_front(c):            # out-of-focus lamps right in front of the camera
        for k, (x, y, s) in enumerate(((120, 1830, 3.2), (420, 1880, 3.6), (820, 1840, 3.0), (1010, 1900, 3.4))):
            c.save()
            c.translate(x, y)
            c.scale(s, s)
            c.translate(-x, -y)
            agni_ep.diya(c, x - 22, y, 0.9, t + k * 2)
            c.restore()
    img = over(img, blur(layer(diyas_front), 9))
    img = add(img, blur(layer(diyas_front), 30), 0.6)

    def dust(c):
        r = random.Random(4)
        for _ in range(70):
            glow(c, r.uniform(0, W), r.uniform(500, 1700), r.uniform(6, 26), hexc("#ffd090"), r.uniform(0.2, 0.6))
    img = add(img, layer(dust), 0.7)
    img = paint_texture(img, 0.05)
    to_png(img, path)


# ------------------------------------------------------------------ concept 2: Andhakaar over the burning kingdom
def concept_andhakaar(path):
    t = 2.0
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    img[:] = np.array(hexc("#07020a")) * (1 - yy) + np.array(hexc("#5a0a12")) * yy
    # eclipse with a red corona
    ecl = layer(lambda c: (glow(c, 540, 420, 420, (1, 0.15, 0.12), 0.9), c.set_source_rgb(0.02, 0, 0.02),
                           c.arc(540, 420, 150, 0, TAU), c.fill()))
    img = over(img, ecl)
    img = add(img, god_rays(540, 420, (1, 0.25, 0.2), n=26, spread=6.2, length=1400, alpha=0.04, sigma=6, seed=5), 0.8)

    def lightning_l(c):
        for k, (x0, x1) in enumerate(((150, 260), (930, 820))):
            kit.lightning(c, x0, 200, x1, 1250, 40 + k, (1, 0.35, 0.4), 4, 0.9, 0.3)
    img = add(img, blur(layer(lightning_l), 1.5), 0.8)

    def kingdom(c):            # a burning palace skyline on the horizon
        c.set_source_rgb(*hexc("#16060a"))
        c.move_to(0, 1450)
        r = random.Random(2)
        x = 0
        while x < W:
            w = r.uniform(40, 110)
            h = r.uniform(80, 260)
            if r.random() < 0.35:                     # dome
                c.line_to(x, 1450 - h)
                c.curve_to(x, 1450 - h - w * 0.8, x + w, 1450 - h - w * 0.8, x + w, 1450 - h)
            else:                                     # tower with spire
                c.line_to(x, 1450 - h)
                c.line_to(x + w / 2, 1450 - h - 60)
                c.line_to(x + w, 1450 - h)
            x += w
        c.line_to(W, 1450)
        c.line_to(W, H)
        c.line_to(0, H)
        c.close_path()
        c.fill()
    fire_glow = layer(lambda c: [glow(c, x, 1400, 260, (1, 0.35, 0.1), 0.6) for x in range(0, W + 1, 180)])
    img = add(img, blur(fire_glow, 6), 0.9)
    img = over(img, blur(layer(kingdom), 3))
    fog = ndimage.gaussian_filter(RNG.random((H // 4, W // 4)), 6)
    fog = ndimage.zoom((fog - fog.min()) / (fog.max() - fog.min()), 4, order=1)[:H, :W]
    band = np.exp(-((np.arange(H) - 1430) / 170.0) ** 2)[:, None]
    img = img + (fog * band)[..., None] * np.array([0.55, 0.08, 0.1]) * 0.8

    def cliff(c):
        c.set_source_rgb(*hexc("#0c0306"))
        c.move_to(-50, H)
        c.line_to(-50, 1620)
        c.line_to(200, 1560)
        c.line_to(420, 1500)
        c.line_to(700, 1510)
        c.line_to(920, 1580)
        c.line_to(1130, 1640)
        c.line_to(1130, H)
        c.close_path()
        c.fill()
    img = over(img, layer(cliff))
    vill = light_silhouette(layer(lambda c: p1.draw_andhakaar(c, 560, 1525, 0.46, t)), (0.0, -1.0),
                            rim_col=(1, 0.2, 0.22), rim=1.6, bounce_col=(0.25, 0.02, 0.05), bounce=0.5,
                            shade_col=(0.05, 0.01, 0.02))
    img = over(img, vill)
    img = add(img, layer(lambda c: p1.draw_andhakaar(c, 560, 1525, 0.46, t, form=1.0, crown=0, mask=0, cloak=0,
                                                     cracks=1.0, eyes=1.0, aura=0.0)), 0.5)

    def embers(c):
        r = random.Random(9)
        for _ in range(120):
            x, y = r.uniform(0, W), r.uniform(300, 1900)
            glow(c, x, y, r.uniform(4, 14), (1, 0.45, 0.15), r.uniform(0.3, 0.9))
    img = add(img, layer(embers), 0.8)

    def front_rocks(c):
        c.set_source_rgb(0.01, 0, 0.01)
        for x, y, s in ((-60, 1960, 380), (1150, 1980, 420)):
            p1.kit.glow(c, 0, 0, 0, (0, 0, 0), 0)
            c.save()
            c.translate(x, y)
            c.scale(s, s * 0.7)
            c.arc(0, 0, 1, 0, TAU)
            c.restore()
            c.fill()
    img = over(img, blur(layer(front_rocks), 12))
    img = paint_texture(img, 0.05)
    to_png(img, path)


if __name__ == "__main__":
    concept_amma(os.path.join(HERE, "concept_amma_lamps.png"))
    concept_andhakaar(os.path.join(HERE, "concept_andhakaar_kingdom.png"))
    print("done")
