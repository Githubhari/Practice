"""ANDHAKAAR - Part 3: DHARMA vs ADHARMA  (1080x1920, 76 s) - cut to Dharma Rising (+ Amma's violin).

Same pain, different choices. Andhakaar was hurt and chose to hurt. The Guardians were hurt and chose
to protect. Adharma takes; Dharma gives. And when Dharma rises, darkness falls.
Usage: python render.py
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
import wave
from multiprocessing import Pool

import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, ".."))
import soft2  # noqa: E402
from cinematic import finish  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


v2 = _load("p1v2", "../villain_part1_v2/render.py")
p2 = _load("p2", "../villain_part2_devourer/render.py")
bep = _load("bindu_ep", "../ep05_bindu_origin/render.py")
p1, kit = v2.p1, v2.kit
glow, hexc, text, prog, ease_io, ease_out, ease_in, lerp, TAU = (
    kit.glow, kit.hexc, kit.text, kit.prog, kit.ease_io, kit.ease_out, kit.ease_in, kit.lerp, kit.TAU)
FONT, FONT_BLACK = kit.FONT, kit.FONT_BLACK
RED, GOLD = p1.RED, p1.GOLD
HEROES = kit.HEROES
W, H, FPS = 1080, 1920, 30
DUR = 76.0
NFRAMES = int(FPS * DUR)
FRAMES = os.path.join(HERE, "frames")
MUSIC = os.path.join(HERE, "..", "..", "music")

BEAT = 60 / 144
BAR = 4 * BEAT
T_SPLIT, T_PAIN, T_CHOICE, T_LINE, T_BREAK, T_DROP2, T_OUTRO = 3.0, 11.67, 28.33, 36.67, 45.0, 53.33, 70.0
PAIN_LEN = (T_CHOICE - T_PAIN) / 4
PAIN = [("agni", "Agni lost every light."), ("vajra", "Vajra was always last."),
        ("varuna", "Varuna was afraid."), ("bhumi", "Bhumi was called useless.")]


def bars(t0, t1):
    return [t0 + k * BAR for k in range(int((t1 - t0) / BAR) + 1)]


SHAKES = [(T_CHOICE, 35), (T_LINE, 25), (T_DROP2, 45), (T_OUTRO, 30)] + [(h, 10) for h in bars(T_CHOICE, T_BREAK)]
SHAKES += [(h, 12) for h in bars(T_DROP2, T_OUTRO)]


def shake(t):
    amp = sum(s * math.exp(-(t - ts) * 6) for ts, s in SHAKES if t >= ts)
    r = random.Random(int(t * FPS))
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def narr(ctx, t, items, y0=360, base=(1, 0.95, 0.9)):
    v2.narr(ctx, t, items, base=base, y0=y0)


def half_clip(ctx, side, fn):
    ctx.save()
    ctx.rectangle(0 if side < 0 else W / 2, 0, W / 2, H)
    ctx.clip()
    fn()
    ctx.restore()


def divider(ctx, t, a=1.0):
    g = cairo.LinearGradient(W / 2 - 30, 0, W / 2 + 30, 0)
    g.add_color_stop_rgba(0, 1, 0.15, 0.2, 0)
    g.add_color_stop_rgba(0.5, 1, 0.95, 0.8, 0.9 * a)
    g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
    ctx.set_source(g)
    ctx.rectangle(W / 2 - 30, 0, 60, H)
    ctx.fill()


# ------------------------------------------------------------------ scenes
def scene_hook(ctx, t):
    """Same pain: Prakash and a young hero crying, side by side."""
    def left():
        ctx.set_source_rgb(*hexc("#2a0610"))
        ctx.paint()
        glow(ctx, W / 4, 900, 500, (0.8, 0.1, 0.15), 0.4)
        soft2.draw_head(ctx, W / 4 + 20, 950, 330, "prakash", "crying", t)

    def right():
        ctx.set_source_rgb(*hexc("#2a1a06"))
        ctx.paint()
        glow(ctx, 3 * W / 4, 900, 500, (1, 0.6, 0.2), 0.4)
        soft2.draw_head(ctx, 3 * W / 4 - 30, 950, 330, "agni", "crying", t)
    half_clip(ctx, -1, left)
    half_clip(ctx, 1, right)
    divider(ctx, t)
    a = ease_io(prog(t, 0.3, 0.7))
    text(ctx, "Two hearts.", W / 2, 1500, 72, (1, 1, 1), a, FONT_BLACK, 2)
    text(ctx, "The SAME pain.", W / 2, 1600, 80, GOLD, ease_io(prog(t, 1.3, 1.7)), FONT_BLACK, 2,
         glow_col=hexc("#ffb000"))


def scene_adharma(ctx, t):
    """His choice: hurt was turned into hurting."""
    ctx.set_source_rgb(0.02, 0.0, 0.02)
    ctx.paint()
    glow(ctx, W / 2, 1000, 900, (0.6, 0.0, 0.06), 0.45)
    p1.draw_andhakaar(ctx, W / 2, 1900, 0.62, t)
    narr(ctx, t, [(T_SPLIT + 0.3, T_SPLIT + 3.8, ["He was hurt...", "and chose to HURT."], RED),
                  (T_SPLIT + 4.1, T_PAIN - 0.2, ["\"No one saved me...", "so NO ONE will be saved.\""], RED)])


def hero_bg(ctx, who, t, s):
    h = {"agni": HEROES[0], "vajra": HEROES[1], "varuna": HEROES[2], "bhumi": HEROES[3]}[who]
    ctx.set_source_rgb(*h["bg"])
    ctx.paint()
    glow(ctx, W / 2, 950, 800, h["col"], 0.25)
    r = random.Random(hash(who) % 1000)
    if who == "agni":                                   # dying embers
        for _ in range(40):
            x, y0 = r.uniform(0, W), r.uniform(0, 1)
            y = 1900 - ((y0 + s * 0.05) % 1.0) * 1900
            glow(ctx, x, y, 8, h["col"], 0.5)
    elif who == "vajra":                                # rain
        for _ in range(90):
            x, y0 = r.uniform(0, W), r.uniform(0, H)
            y = (y0 + s * 900) % H
            ctx.set_source_rgba(0.7, 0.85, 1, 0.35)
            ctx.set_line_width(2)
            ctx.move_to(x, y)
            ctx.line_to(x - 8, y + 30)
            ctx.stroke()
    elif who == "varuna":                               # dark waves
        for k in range(3):
            ctx.set_source_rgba(0.05, 0.25, 0.3, 0.6)
            ctx.move_to(0, H)
            for x in range(0, W + 20, 20):
                ctx.line_to(x, 1550 + k * 90 + 30 * math.sin(x * 0.01 + s * 2 + k))
            ctx.line_to(W, H)
            ctx.fill()
    else:                                               # cracked ground
        ctx.set_source_rgba(0.2, 0.15, 0.08, 1)
        ctx.rectangle(0, 1560, W, 400)
        ctx.fill()
        kit_c = _load  # noqa: F841


def scene_pain(ctx, t):
    k = min(3, int((t - T_PAIN) / PAIN_LEN))
    s = t - (T_PAIN + k * PAIN_LEN)
    who, line = PAIN[k]
    hero_bg(ctx, who, t, s)
    z = 1 + 0.05 * s / PAIN_LEN
    soft2.draw_head(ctx, W / 2 - 40, 950, 420 * z, who, "sad" if s < 1.6 else "crying", t)
    a = ease_io(prog(s, 0.2, 0.6)) * (1 - ease_io(prog(s, PAIN_LEN - 0.4, PAIN_LEN)))
    text(ctx, line, W / 2, 1620, 62, (1, 1, 1), a, FONT_BLACK, 2, glow_col=HEROES[k]["col"])
    b = ease_io(prog(t, T_CHOICE - 1.9, T_CHOICE - 1.5)) * (1 - ease_io(prog(t, T_CHOICE - 0.2, T_CHOICE)))
    text(ctx, "They suffered too...", W / 2, 380, 70, GOLD, b, FONT_BLACK, 2, glow_col=hexc("#ffb000"))


def scene_choice(ctx, t):
    """Drop 1: in a 2x2 grid their faces turn from tears to resolve, one per bar."""
    ctx.set_source_rgb(*hexc("#0c0a14"))
    ctx.paint()
    hits = bars(T_CHOICE, T_LINE)
    for k, (who, _) in enumerate(PAIN):
        cx, cy = (W / 4, 3 * W / 4)[k % 2], (700, 1300)[k // 2]
        h = HEROES[k]
        on = t >= hits[k]
        ctx.save()
        ctx.rectangle(cx - W / 4, cy - 300, W / 2, 600)
        ctx.clip()
        ctx.set_source_rgb(*h["bg"])
        ctx.paint()
        glow(ctx, cx, cy, 380, h["col"], 0.6 if on else 0.15)
        soft2.draw_head(ctx, cx - 15, cy - 20, 230, who, "determined" if on else "sad", t)
        if on:
            q = ease_out(prog(t, hits[k], hits[k] + 0.25))
            ctx.set_source_rgba(*h["col"], 0.3 * (1 - q))
            ctx.paint()
        ctx.restore()
    for hk in hits[:4]:
        if hk <= t < hk + 0.05:
            ctx.set_source_rgba(1, 1, 1, 0.3)
            ctx.paint()
    narr(ctx, t, [(T_CHOICE + 0.2, T_LINE - 0.2, ["But they chose", "differently."], GOLD)], y0=200)
    a = ease_io(prog(t, T_CHOICE + 4.4, T_CHOICE + 4.8)) * (1 - ease_io(prog(t, T_LINE - 0.3, T_LINE)))
    text(ctx, "\"No one saved us...\"", W / 2, 1720, 66, (1, 1, 1), a, FONT_BLACK, 2)


def scene_lineup(ctx, t):
    """The Guardians stand together with Bindu: '...so we will save EVERYONE.'"""
    s = t - T_LINE
    ctx.set_source_rgb(*hexc("#0c0814"))
    ctx.paint()
    g = cairo.RadialGradient(W / 2, 1350, 50, W / 2, 1350, 1300)
    g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.5)
    g.add_color_stop_rgba(1, 0.2, 0.05, 0.2, 0)
    ctx.set_source(g)
    ctx.paint()
    for k in range(20):
        ang = -math.pi / 2 + (k - 9.5) * 0.14 + 0.02 * math.sin(t + k)
        ctx.move_to(W / 2, 1400)
        ctx.line_to(W / 2 + math.cos(ang - 0.025) * 2000, 1400 + math.sin(ang - 0.025) * 2000)
        ctx.line_to(W / 2 + math.cos(ang + 0.025) * 2000, 1400 + math.sin(ang + 0.025) * 2000)
        ctx.close_path()
        ctx.set_source_rgba(1, 0.85, 0.5, 0.06)
        ctx.fill()
    ctx.set_source_rgb(0.02, 0.015, 0.03)
    ctx.rectangle(0, 1460, W, 500)
    ctx.fill()
    for k, (h, hx) in enumerate(zip(HEROES, (160, 350, 730, 920))):
        on = ease_out(prog(s, k * 0.3, k * 0.3 + 0.4))
        u = 190
        bottom = max(l[-1][1] for l in kit.POSES[h["pose"]]["legs"])
        glow(ctx, hx, 1460 - 0.9 * u, 260, h["col"], 0.45 * on)
        hands = kit.draw_hero(ctx, h, hx, 1460 - bottom * u, u, t, on)
        kit.hero_fx_front(ctx, h, t, s + 0.5, hx, 1460 - bottom * u, u, 0.5 * on, hands)
    bep.bindu(ctx, W / 2, 1470, 85, t, 1.0, (0, -0.1), "smile", 1.6, 1.0, 0.6)
    narr(ctx, t, [(T_LINE + 0.3, T_BREAK - 0.2, ["\"...so we will save", "EVERYONE.\""], GOLD)], y0=360)


def scene_compare(ctx, t):
    """Break: Adharma takes (left) vs Dharma gives (right)."""
    s = t - T_BREAK

    def left():
        ctx.set_source_rgb(0.03, 0.0, 0.03)
        ctx.paint()
        glow(ctx, W / 4, 900, 500, (0.6, 0.0, 0.06), 0.5)
        p1.draw_andhakaar(ctx, W / 4, 1500, 0.32, t)
        r = random.Random(5)
        for k in range(14):
            x0, y0 = r.uniform(0, W / 2), r.uniform(1550, 1850)
            t0 = T_BREAK + (k % 7) * 1.0
            p2.light_orb(ctx, x0, y0, W / 4, 1500 - 900 * 0.32, ((s - (t0 - T_BREAK)) % 7.0) / 1.3,
                         hexc("#ffb050"), 9)
        ctx.set_source_rgb(0.02, 0.0, 0.02)
        ctx.rectangle(0, 1520, W / 2, 400)
        ctx.fill()

    def right():
        ctx.set_source_rgb(*hexc("#1a1028"))
        ctx.paint()
        glow(ctx, 3 * W / 4, 1100, 520, (1, 0.8, 0.4), 0.5)
        for k, h in enumerate(HEROES):
            hx = 3 * W / 4 + (k - 1.5) * 105
            u = 85
            bottom = max(l[-1][1] for l in kit.POSES[h["pose"]]["legs"])
            kit.draw_hero(ctx, h, hx, 1300 - bottom * u, u, t, 1.0)
        r = random.Random(6)
        for k in range(14):
            x1, y1 = W / 2 + r.uniform(20, W / 2 - 20), r.uniform(1550, 1850)
            t0 = (k % 7) * 1.0
            p2.light_orb(ctx, 3 * W / 4, 1150, x1, y1, ((s - t0) % 7.0) / 1.3, hexc("#ffd166"), 9)
        ctx.set_source_rgb(*hexc("#2a2238"))
        ctx.rectangle(W / 2, 1520, W / 2, 400)
        ctx.fill()
        for x in range(W // 2 + 40, W, 90):                 # homes lighting up
            lit = ease_out(prog(t, T_BREAK + 1.0 + (x - W / 2) / 200, T_BREAK + 1.4 + (x - W / 2) / 200))
            glow(ctx, x, 1600, 40, hexc("#ffb050"), 0.8 * lit)
    half_clip(ctx, -1, left)
    half_clip(ctx, 1, right)
    divider(ctx, t)
    a = ease_io(prog(t, T_BREAK + 0.5, T_BREAK + 0.9))
    text(ctx, "ADHARMA", W / 4, 360, 64, RED, a, FONT_BLACK, 4, glow_col=hexc("#ff0020"))
    text(ctx, "TAKES.", W / 4, 440, 56, (1, 0.85, 0.85), a, FONT_BLACK, 4)
    b = ease_io(prog(t, T_BREAK + 3.0, T_BREAK + 3.4))
    text(ctx, "DHARMA", 3 * W / 4, 360, 64, GOLD, b, FONT_BLACK, 4, glow_col=hexc("#ffb000"))
    text(ctx, "GIVES.", 3 * W / 4, 440, 56, (1, 0.97, 0.85), b, FONT_BLACK, 4)


def scene_rise(ctx, t):
    """Drop 2: the light wave rises; darkness cracks and falls back."""
    s = t - T_DROP2
    dawn = ease_io(prog(t, T_DROP2, T_OUTRO - 2))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *tuple(lerp(a, b, dawn) for a, b in zip(hexc("#0a0410"), hexc("#3a2a6a"))))
    g.add_color_stop_rgb(0.7, *tuple(lerp(a, b, dawn) for a, b in zip(hexc("#2a0610"), hexc("#ff9a5a"))))
    g.add_color_stop_rgb(1, *tuple(lerp(a, b, dawn) for a, b in zip(hexc("#120206"), hexc("#ffd59a"))))
    ctx.set_source(g)
    ctx.paint()
    # Andhakaar looming above, pushed back and cracking with light
    push = ease_io(prog(t, T_DROP2, T_OUTRO))
    ctx.push_group()
    p1.draw_andhakaar(ctx, W / 2, 900 - 400 * push, 0.5, t)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(1 - 0.7 * push)
    r = random.Random(4)
    for k in range(int(12 * push)):
        x0 = W / 2 + r.uniform(-150, 150)
        y0 = 900 - 400 * push - r.uniform(200, 700) * 0.5
        kit.lightning(ctx, x0, y0, x0 + r.uniform(-80, 80), y0 + r.uniform(-120, 120), k, (1, 0.9, 0.6), 2, 0.8, 0.3)
    # the light wave
    wave = ease_out(prog(t, T_DROP2, T_DROP2 + 1.5))
    glow(ctx, W / 2, 1500, 1600 * wave, (1, 0.9, 0.6), 0.6)
    ctx.set_source_rgb(*tuple(lerp(a, b, dawn) for a, b in zip((0.02, 0.015, 0.03), hexc("#3a2418"))))
    ctx.rectangle(0, 1460, W, 500)
    ctx.fill()
    for k, (h, hx) in enumerate(zip(HEROES, (160, 350, 730, 920))):
        u = 190
        bottom = max(l[-1][1] for l in kit.POSES[h["pose"]]["legs"])
        y = 1460 - bottom * u
        hands = kit.draw_hero(ctx, h, hx, y, u, t, 1.0)
        kit.hero_fx_front(ctx, h, t, s + 0.5, hx, y, u, 0.8, hands)
        hx2 = sum(p[0] for p in hands) / 2
        hy2 = min(p[1] for p in hands)
        pulse = 1 + 0.2 * math.sin(t * 30)
        for wdt, col, al in ((30 * pulse, h["col"], 0.3), (12 * pulse, h["col"], 0.9), (4, (1, 1, 1), 1)):
            ctx.set_source_rgba(*col, al)
            ctx.set_line_width(wdt)
            ctx.move_to(hx2, hy2)
            ctx.line_to(W / 2, 900 - 400 * push)
            ctx.stroke()
    bep.bindu(ctx, W / 2, 1470, 85 * (1 + 0.15 * wave), t, 1.0, (0, -0.4), "open", 2.0 + dawn, 1.0, 0.8)
    for hk in bars(T_DROP2, T_OUTRO):
        if hk <= t < hk + 0.06:
            ctx.set_source_rgba(1, 0.95, 0.8, 0.35)
            ctx.paint()
    narr(ctx, t, [(T_DROP2 + 0.6, T_DROP2 + 7.4, ["And when", "DHARMA rises..."], GOLD),
                  (T_DROP2 + 7.8, T_OUTRO - 0.2, ["...darkness", "FALLS."], GOLD)], y0=1640)


def scene_outro(ctx, t):
    s = t - T_OUTRO
    ctx.set_source_rgb(*hexc("#06040a"))
    ctx.paint()
    g = cairo.RadialGradient(W / 2, 1300, 50, W / 2, 1300, 1300)
    g.add_color_stop_rgba(0, 1, 0.75, 0.3, 0.4)
    g.add_color_stop_rgba(1, 0.3, 0.05, 0.1, 0)
    ctx.set_source(g)
    ctx.paint()
    p = ease_out(prog(s, 0, 0.18))
    gold = cairo.LinearGradient(0, 700, 0, 1000)
    gold.add_color_stop_rgb(0, *hexc("#fff4cf"))
    gold.add_color_stop_rgb(0.45, *hexc("#ffc94a"))
    gold.add_color_stop_rgb(0.55, *hexc("#c07a12"))
    gold.add_color_stop_rgb(1, *hexc("#ffe08a"))
    text(ctx, "GUARDIANS", W / 2, 820, 150 * lerp(1.5, 1.0, p), gold, p, FONT_BLACK, 6, glow_col=hexc("#ff9a00"))
    text(ctx, "OF THE LAST LIGHT", W / 2, 920, 66, hexc("#ffe7b0"), ease_io(prog(s, 0.2, 0.6)), FONT_BLACK, 10)
    cols = [h["col"] for h in HEROES] + [GOLD]
    for k, c in enumerate(cols):
        on = ease_out(prog(s, 0.6 + k * 0.15, 0.8 + k * 0.15))
        x = W / 2 + (k - 2) * 130
        glow(ctx, x, 1080, 60 * on, c, 0.9)
        ctx.set_source_rgba(*c, on)
        ctx.arc(x, 1080, 11 * on, 0, TAU)
        ctx.fill()
    a = ease_io(prog(s, 1.6, 2.1))
    text(ctx, "EPISODE 1", W / 2, 1320, 72, (1, 1, 1), a, FONT_BLACK, 10)
    text(ctx, "THE GUARDIANS UNITE", W / 2, 1410, 58, GOLD, a, FONT_BLACK, 4, glow_col=hexc("#ffb000"))
    text(ctx, "C O M I N G   S O O N", W / 2, 1490, 36, (0.9, 0.9, 0.95), ease_io(prog(s, 2.2, 2.7)), FONT, 4)
    if s < 0.1:
        ctx.set_source_rgba(1, 1, 1, 1 - s / 0.1)
        ctx.paint()


def draw_frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    dx, dy = shake(t)
    ctx.translate(dx, dy)
    ctx.translate(W / 2, H / 2)
    ctx.scale(1.04, 1.04)
    ctx.translate(-W / 2, -H / 2)
    if t < T_SPLIT:
        scene_hook(ctx, t)
    elif t < T_PAIN:
        scene_adharma(ctx, t)
    elif t < T_CHOICE:
        scene_pain(ctx, t)
    elif t < T_LINE:
        scene_choice(ctx, t)
    elif t < T_BREAK:
        scene_lineup(ctx, t)
    elif t < T_DROP2:
        scene_compare(ctx, t)
    elif t < T_OUTRO:
        scene_rise(ctx, t)
    else:
        scene_outro(ctx, t)
    ctx.identity_matrix()
    v = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    ctx.set_source(v)
    ctx.paint()
    if t > DUR - 0.8:
        ctx.set_source_rgba(0, 0, 0, prog(t, DUR - 0.8, DUR))
        ctx.paint()
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    rgb = finish(arr[..., [2, 1, 0]].copy(), bloom=0.18, streak=0.22, grade=0.45)
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb[..., 2], rgb[..., 1], rgb[..., 0]
    surf.mark_dirty()
    kit.post(surf, t, 0)
    surf.mark_dirty()
    surf.write_to_png(os.path.join(FRAMES, f"f{i:04d}.png"))


def make_audio(path):
    def load(p):
        with wave.open(p) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).T / 32768.0
    SR = 44100
    dharma = load(os.path.join(MUSIC, "dharma_rising_fusion.wav"))
    amma = load(os.path.join(MUSIC, "amma_prakash_theme_v2.wav"))
    n = int(DUR * SR)
    out = np.zeros((2, n))
    out[:, :min(n, dharma.shape[1])] += dharma[:, :n]
    seg = amma[:, int(92.4 * SR):int(101.4 * SR)]            # Amma's lonely violin, under 'Adharma takes'
    i0 = int(T_BREAK * SR)
    env = np.minimum(1, np.arange(seg.shape[1]) / (0.8 * SR)) * np.clip((seg.shape[1] - np.arange(seg.shape[1])) / (1.5 * SR), 0, 1)
    out[:, i0:i0 + seg.shape[1]] += seg * env * 0.55
    seg2 = amma[:, int(40.8 * SR):int(46.5 * SR)]             # her crying voice under 'He was hurt'
    i1 = int(T_SPLIT * SR)
    env2 = np.minimum(1, np.arange(seg2.shape[1]) / (0.5 * SR)) * np.clip((seg2.shape[1] - np.arange(seg2.shape[1])) / (1.5 * SR), 0, 1)
    out[:, i1:i1 + seg2.shape[1]] += seg2 * env2 * 0.5
    t = np.arange(n) / SR
    out *= np.clip((DUR - t) / 1.0, 0, 1)
    out /= np.max(np.abs(out)) * 1.05
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out.T * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(os.cpu_count()) as p:
        p.map(draw_frame, range(NFRAMES), chunksize=6)
    wav = os.path.join(HERE, "soundtrack.wav")
    make_audio(wav)
    mp4 = os.path.join(HERE, "andhakaar_part3_dharma.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(FRAMES, "f%04d.png"), "-i", wav,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-tune", "grain",
                    "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4],
                   check=True)
    print("wrote", mp4)
