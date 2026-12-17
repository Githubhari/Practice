"""Origin Part 1A: THE COMMANDER AND THE PRINCESS (vertical 1080x1920, ~3:20).
Built frame by frame: the Shakti battle (speed ramps, punch-ins, whips, shake, a VFX sky-lightning strike on the golem),
the name reveal, the throne, the forest romance (warm bloom), the end card. Original score: music/part1a_score.py.
Raw clips: origin/part1a_raw/upNN.mp4 (Nani's Gemini clips; the 40 s ones are Extend chains: only their new part is used).
Usage: python edit_part1a.py  ->  origin/origin_part1a.mp4
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "ep03_raktaasur"))
import shorts as SH  # noqa: E402  (view, grade, ease, sfx, glitch: the same look as Episode 3)

RAW = os.path.join(HERE, "part1a_raw")
TMP = os.path.join(HERE, "_p1a")
OUT = os.path.join(HERE, "origin_part1a.mp4")
FONTS = os.path.join(ROOT, "shared", "fonts")
CINZEL = os.path.join(FONTS, "Cinzel.ttf")
MUSIC = os.path.join(ROOT, "music")
SCORE = "part1a_score"          # music/<SCORE>.py writes music/<SCORE>.wav (other editors can swap it)
W, H, FPS, SR = 1080, 1920, 24, 48000
GOLD, CREAM, RED = (255, 205, 96), (245, 238, 225), (235, 30, 40)
SH.SRC.update({f"up{i}": os.path.join(RAW, f"up{i}.mp4") for i in range(1, 21)})
SH.SRC["gfx"] = os.path.join(RAW, "golem_combo.mp4")       # made by golem_combo.py (silent)


def S(clip, a, b, speed=1.0, z=(1.0, 1.06), c=(0.5, 0.5), grade="dark", tin=None, shake=0.0, gain=0.35, vox=(),
      sfx=(), ovl=(), cue=None, bloom=0.0, vfx=None, tout=None, fx=None, freeze=None):
    """One shot. gain: clip sound outside the voice windows; vox: (src a, src b) windows played at full level.
    ovl: (t0, t1, kind, text) overlays. cue: a name the score lines up to (the shot's start)."""
    return dict(clip=clip, a=a, b=b, speed=speed, z=z, c=c, grade=grade, tin=tin, shake=shake, gain=gain, vox=list(vox),
                sfx=list(sfx), ovl=list(ovl), cue=cue, bloom=bloom, vfx=vfx, tout=tout, fx=dict(fx or {}), freeze=freeze,
                dur=(b - a) / speed)


def CARD(kind, dur, cue=None, sfx=()):
    return dict(clip=None, card=kind, a=0, b=dur, speed=1, dur=dur, cue=cue, sfx=list(sfx), ovl=[], tin=None, tout=None,
                fx={})


# fx keys: war (teal-orange grade), glow (lightning glow), embers, speedlines, bars (t_in, t_out),
#          hits [(t, (cx, cy), big)] -> shockwave ripple (+ anime impact frames if big) + a reverse whoosh into it,
#          petals, leaks (light leaks + glint), dream (t0, t1), sparkle (t0, t1), ghost [t] (1 red frame of the future),
#          whiteout (the last 0.2 s burn to white)
WAR = dict(war=1, glow=1)
LOVE = dict(petals=1, leaks=1)
SHOTS = [
    CARD("open", 4.2, cue="open"),
    # ---- the battle
    S("up1", 0.3, 9.9, z=(1.0, 1.1), tin="fadein", cue="stand", sfx=[(5.0, "riser", 0.4)], fx=dict(war=1)),
    S("up2", 0.0, 6.2, z=(1.04, 1.12), c=(0.5, 0.45), tin="punch", vox=[(0.3, 6.0)], cue="capt", sfx=[(0, "hit", 0.5)],
      fx=dict(war=1)),
    S("up2", 10.2, 12.5, z=(1.0, 1.06), c=(0.5, 0.42), tin="whip", cue="devl",
      sfx=[(0, "whoosh", 0.8), (1.6, "crack", 0.8)], fx=WAR),
    # the hero freeze: time stops on the raised sword
    S("up2", 12.5, 14.3, z=(1.06, 1.14), c=(0.5, 0.42), gain=0.0, freeze=12.5, cue="hero",
      ovl=[(0.15, 1.8, "hero", "")], sfx=[(0.0, "hit", 0.9), (0.0, "drop", 0.6)], fx=dict(war=1, glow=1)),
    S("up2", 12.5, 17.4, z=(1.06, 1.12), c=(0.5, 0.42), tin="flash", vox=[(13.3, 16.2)],
      sfx=[(0.0, "crack", 0.7)], fx=WAR),
    S("up3", 20.2, 30.0, speed=1.1, z=(1.0, 1.05), shake=3, gain=0.8, cue="dome",
      sfx=[(1.6, "boom", 1.0), (2.5, "crack", 0.9), (4.2, "hit", 0.7), (5.4, "hit", 0.7)],
      fx=dict(WAR, hits=[(1.6, (0.5, 0.62), 1), (4.2, (0.45, 0.6), 0), (5.4, (0.55, 0.6), 0)])),
    S("up3", 30.0, 32.0, z=(1.05, 1.1), gain=0.8, cue="slash", sfx=[(0.3, "whoosh", 1.0)], fx=WAR),
    S("up3", 32.0, 34.0, speed=0.6, z=(1.1, 1.2), gain=0.6, shake=4, sfx=[(0.2, "boom", 1.0), (0.2, "whoosh", 1.2)],
      fx=dict(WAR, speedlines=1, hits=[(0.2, (0.45, 0.6), 1)])),
    S("up3", 34.0, 38.6, speed=1.2, z=(1.05, 1.0), gain=0.8, shake=2, sfx=[(0.2, "hit", 0.8), (1.0, "hit", 0.6)],
      fx=dict(WAR, hits=[(0.2, (0.5, 0.62), 0), (1.0, (0.5, 0.65), 0)])),
    S("up4", 31.15, 33.5, z=(1.0, 1.06), tin="whip", gain=0.8, cue="torn", sfx=[(0, "whoosh", 1.0)], fx=WAR),
    S("up4", 33.5, 37.5, speed=0.75, z=(1.0, 1.12), gain=0.7, shake=5, sfx=[(0.1, "boom", 1.1), (1.5, "crack", 0.8)],
      fx=dict(WAR, speedlines=1, hits=[(0.1, (0.5, 0.6), 1)])),
    S("up4", 37.5, 41.0, z=(1.08, 1.0), gain=0.8, shake=2, sfx=[(1.2, "crack", 0.7)], fx=WAR),
    S("up6", 31.15, 40.0, z=(1.0, 1.1), c=(0.5, 0.45), tin="flash", gain=0.8, shake=2, cue="golem",
      sfx=[(1.6, "boom", 1.2), (4.0, "boom", 0.9), (6.5, "riser", 0.7)],
      fx=dict(war=1, bars=(1.2, 99), hits=[(1.6, (0.5, 0.75), 1), (4.0, (0.5, 0.6), 0)])),
    S("up5", 33.3, 36.0, speed=0.8, z=(1.0, 1.1), tin="whip", gain=0.7, cue="charge",
      sfx=[(0, "whoosh", 0.9), (0.7, "crack", 1.2), (0.7, "boom", 0.9)],
      fx=dict(WAR, bars=(-1, 99), speedlines=1, hits=[(0.7, (0.5, 0.55), 1)])),
    # ---- the combo (VFX on the golem): slash, slash ...
    S("gfx", 0.0, 2.0, z=(1.04, 1.1), c=(0.5, 0.45), tin="whip", gain=0.0, cue="combo", shake=3,
      sfx=[(0.3, "whoosh", 1.1), (0.35, "crack", 1.0), (0.35, "hit", 1.0), (1.1, "whoosh", 1.1), (1.15, "crack", 1.0),
           (1.15, "boom", 0.9)],
      fx=dict(war=1, bars=(-1, 99), hits=[(0.38, (0.5, 0.45), 1), (1.18, (0.5, 0.45), 1)])),
    # ... he gathers the storm ...
    S("up5", 36.0, 38.4, z=(1.05, 1.0), gain=0.8, shake=5, sfx=[(0.6, "boom", 1.0), (0.6, "hit", 0.8)],
      fx=dict(WAR, bars=(-1, 99), hits=[(0.6, (0.5, 0.8), 1)])),
    # ... the X-slash, the cracks spread ...
    S("gfx", 2.0, 4.1, z=(1.08, 1.16), c=(0.5, 0.42), tin="punch", gain=0.0, shake=4,
      sfx=[(0.3, "whoosh", 1.2), (0.35, "crack", 1.1), (0.35, "boom", 1.0), (0.55, "crack", 1.1), (0.55, "hit", 1.0),
           (0.8, "riser", 0.8)],
      fx=dict(war=1, bars=(-1, 99), speedlines=1, hits=[(0.38, (0.5, 0.42), 1), (0.58, (0.5, 0.42), 1)])),
    # ... the sky bolt, and the golem shatters
    S("gfx", 4.1, 7.6, z=(1.06, 1.0), c=(0.5, 0.45), gain=0.0, cue="strike", shake=2,
      sfx=[(0.0, "crack", 1.3), (0.5, "thunder", 1.5), (0.5, "boom", 1.3), (0.5, "drop", 1.2), (0.6, "rocks", 1.2)],
      fx=dict(war=1, bars=(-1, 0.9), hits=[(0.5, (0.5, 0.37), 1)])),
    S("up7", 31.4, 36.2, z=(1.0, 1.06), tin="fade", gain=0.5, cue="down", fx=dict(war=1)),
    S("up8", 31.3, 38.6, z=(1.0, 1.08), c=(0.5, 0.42), gain=0.4, vox=[(34.3, 37.2)], cue="gohome",
      fx=dict(war=1)),
    CARD("title", 5.0, cue="title", sfx=[(0.6, "boom", 0.9)]),
    # ---- Rudrapura: the name
    S("up9", 31.15, 39.6, z=(1.0, 1.08), c=(0.5, 0.45), tin="fadein", gain=0.7, vox=[(34.4, 37.0)], cue="herald",
      fx=dict(leaks=1)),
    # the name lands on HIS smile (not on the herald), then his future breaks through - and burns into the morning
    S("up10", 0.0, 10.0, z=(1.0, 1.05), grade="warm", tin="fade", gain=0.0, cue="throne", bloom=0.25,
      ovl=[(6.3, 9.0, "name", "DEVANSH"), (9.0, 10.0, "rakt", "RAKTAASUR")],
      sfx=[(6.3, "boom", 0.9), (9.0, "glitch", 0.8), (9.0, "boom", 0.6)], fx=dict(leaks=1, whiteout=1)),
    # ---- the next morning
    S("up11", 0.4, 7.6, z=(1.0, 1.06), grade="warm", tin="whitein", gain=0.25, cue="ride", bloom=0.35,
      ovl=[(0.4, 3.6, "caption", "THE NEXT MORNING...")], fx=LOVE),
    S("up12", 0.0, 8.8, z=(1.0, 1.06), grade="warm", gain=0.3, cue="flower", bloom=0.35, sfx=[(1.4, "chime", 0.6)],
      fx=LOVE),
    S("up13", 32.75, 41.0, z=(1.0, 1.04), grade="warm", tin="fade", gain=0.35, cue="climb", bloom=0.3, fx=LOVE),
    S("up14", 2.6, 8.0, z=(1.25, 1.32), c=(0.5, 0.35), grade="warm", gain=0.35, vox=[(2.9, 7.4)], cue="tline", bloom=0.3,
      fx=LOVE),
    S("up15", 2.2, 8.6, z=(1.0, 1.06), c=(0.5, 0.4), grade="warm", gain=0.35, vox=[(3.1, 7.8)], cue="dline", bloom=0.3,
      fx=dict(LOVE)),
    S("up16", 0.0, 8.2, z=(1.0, 1.05), grade="warm", gain=0.35, cue="pick", bloom=0.3, fx=LOVE),
    # the flower behind her ear: time slows, the edges go dreamy
    S("up17", 0.0, 3.0, z=(1.0, 1.03), c=(0.5, 0.42), grade="warm", gain=0.25, cue="tuck", bloom=0.35, fx=LOVE),
    S("up17", 3.0, 6.0, speed=0.75, z=(1.03, 1.1), c=(0.5, 0.42), grade="warm", gain=0.2, bloom=0.4,
      sfx=[(1.8, "chime", 0.5)], fx=dict(LOVE, dream=(0, 4.0))),
    S("up17", 6.0, 9.6, z=(1.1, 1.14), c=(0.5, 0.42), grade="warm", gain=0.25, bloom=0.35,
      fx=dict(LOVE, dream=(0, 1.0))),
    S("up18", 2.0, 7.4, z=(1.02, 1.1), c=(0.5, 0.4), grade="warm", gain=0.35, vox=[(3.1, 6.1)], cue="bline", bloom=0.3,
      fx=LOVE),
    S("up19", 0.0, 10.0, z=(1.0, 1.05), grade="warm", gain=0.6, cue="water", bloom=0.3,
      sfx=[(3.6, "chime", 0.7), (6.8, "whoosh", 0.6)], fx=LOVE),
    S("up20", 31.15, 40.6, z=(1.0, 1.08), grade="warm", gain=0.5, cue="chase", bloom=0.35, tout="fadeout",
      fx=LOVE),
    CARD("end", 5.2, cue="endcard", sfx=[(0.4, "boom", 0.7)]),
]

# dialogue subtitles (clip, src a, src b, style, text)
LINES = [
    ("up2", 0.3, 5.9, "Cap", "Surrender, Commander. You are alone."),
    ("up2", 13.4, 16.1, "Dev", "Then you should have brought more."),
    ("up8", 34.4, 35.3, "Dev", "Go home."),
    ("up8", 35.8, 37.2, "Dev", "This war is over."),
    ("up9", 34.5, 36.9, "Her", "Commander Devansh has returned!"),
    ("up14", 3.0, 7.3, "Tara", "Commander... you could just use your Shakti."),
    ("up15", 3.2, 7.7, "Dev", "Shakti is for war. For you... I climb."),
    ("up18", 3.2, 6.0, "Dev", "You look even more beautiful when you blush."),
]


# ------------------------------------------------------------------ text layers (Cinzel, golden glow)
def cfont(size, weight="Black"):
    f = ImageFont.truetype(CINZEL, int(size))
    f.set_variation_by_name(weight)
    return f


def text_layer(lines, glow=(150, 100, 30), blur=14):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for txt, size, col, wt, y in lines:
        f = cfont(size, wt)
        while d.textlength(txt, font=f) > W - 110:
            size -= 2
            f = cfont(size, wt)
        d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col + (255,), stroke_width=2,
               stroke_fill=(0, 0, 0, 255))
    lay = np.asarray(im).astype(np.float32) / 255
    g = np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
    out = np.zeros_like(lay)
    ga = g[..., 3:] * 0.9
    out[..., :3] = np.array(glow, np.float32) / 255
    out[..., 3:] = ga
    a = lay[..., 3:]
    out[..., :3] = lay[..., :3] * a + out[..., :3] * (1 - a)
    out[..., 3:] = np.maximum(a, ga)
    return out


def over(frame, layer, alpha=1.0):
    if alpha <= 0:
        return frame
    y0, y1 = bbox(layer)
    a = layer[y0:y1, :, 3:] * alpha
    out = frame.copy()
    out[y0:y1] = (frame[y0:y1].astype(np.float32) * (1 - a) + layer[y0:y1, :, :3] * 255 * a).astype(np.uint8)
    return out


XS = (np.arange(W)[None, :] + 0.35 * np.arange(H)[:, None]).astype(np.float32)


def bbox(layer):
    k = id(layer)
    if k not in _BB:
        ys, xs = np.nonzero(layer[..., 3] > 0.01)
        _BB[k] = (max(ys.min() - 4, 0), min(ys.max() + 5, H))
    return _BB[k]


_BB = {}


def sweep(frame, layer, p):
    """A slow golden light sweeping across the letters (p 0..1)."""
    if p <= 0 or p >= 1:
        return frame
    y0, y1 = bbox(layer)
    band = np.exp(-((XS[y0:y1] - (-300 + p * (W + 900))) / 90) ** 2)[..., None] * layer[y0:y1, :, 3:]
    out = frame.copy()
    out[y0:y1] = np.clip(frame[y0:y1].astype(np.float32) + band * np.array([255, 230, 170], np.float32) * 0.8,
                         0, 255).astype(np.uint8)
    return out


LAYERS = {}


def cached(key, make):
    if key not in LAYERS:
        LAYERS[key] = make()
    return LAYERS[key]


def card_frame(kind, t, dur, rng):
    black = np.zeros((H, W, 3), np.uint8)
    fin = np.clip(t / 0.8, 0, 1)
    fout = np.clip((dur - t) / 0.6, 0, 1)
    if kind == "open":
        L = cached("open", lambda: (text_layer([("LONG BEFORE", 70, CREAM, "Regular", 760),
                                                   ("THE DEMON KING...", 96, GOLD, "Bold", 850)]),
                                       text_layer([("THERE WAS A COMMANDER.", 70, CREAM, "Regular", 1040)])))
        f = over(black, L[0], np.clip((t - 0.3) / 1.0, 0, 1) * fout)
        f = over(f, L[1], np.clip((t - 1.9) / 0.9, 0, 1) * fout)
        return sweep(f, L[0], np.clip((t - 1.0) / 2.8, 0, 1))
    if kind == "title":
        L = cached("title", lambda: text_layer([("THE HIDDEN PRINCE  ·  ORIGIN", 44, CREAM, "Regular", 690),
                                                   ("THE COMMANDER", 108, GOLD, "Black", 790),
                                                   ("& THE PRINCESS", 92, GOLD, "Bold", 930),
                                                   ("PART 1A", 52, CREAM, "Regular", 1090)]))
        f = over(black, L, fin * fout)
        return sweep(f, L, np.clip((t - 0.7) / 3.2, 0, 1))
    if kind == "end":
        L = cached("end", lambda: (text_layer([("NEXT WEDNESDAY", 54, CREAM, "Regular", 700),
                                                  ("PART 1B", 70, CREAM, "Bold", 800),
                                                  ("THE KING'S PROMISE", 100, GOLD, "Black", 900)]),
                                      text_layer([("A promise is stronger than magic...", 46, CREAM, "Regular", 1120),
                                                  ("6:30 PM IST  ·  SUBSCRIBE", 40, GOLD, "Regular", 1240)], blur=8)))
        f = over(black, L[0], fin * fout)
        f = over(f, L[1], np.clip((t - 1.4) / 0.8, 0, 1) * fout)
        return sweep(f, L[0], np.clip((t - 0.8) / 3.0, 0, 1))
    raise ValueError(kind)


def overlay(img, kind, txt, lt, d, rng):
    if kind == "caption":
        L = cached("cap:" + txt, lambda: text_layer([(txt, 52, CREAM, "Regular", 250)], blur=10))
        return over(img, L, min(np.clip(lt / 0.6, 0, 1), np.clip((d - lt) / 0.6, 0, 1)))
    if kind == "name":                                     # the name slams in, then breathes
        L = cached("name", lambda: text_layer([(txt, 150, GOLD, "Black", 1180),
                                                  ("COMMANDER OF RUDRAPURA", 46, CREAM, "Regular", 1360)]))
        a = min(np.clip(lt / 0.12, 0, 1), np.clip((d - lt) / 0.25, 0, 1))
        sc = 1 + 0.35 * (1 - SH.ease(lt / 0.25)) if lt < 0.25 else 1 + 0.03 * lt / d
        lay = L if abs(sc - 1) < 1e-3 else cv2.warpAffine(
            L, np.float32([[sc, 0, (1 - sc) * W / 2], [0, sc, (1 - sc) * 1250]]), (W, H))
        f = (img.astype(np.float32) * (1 - 0.35 * a)).astype(np.uint8)   # darken behind the name
        f = over(f, lay, a) if lay is L else (f * (1 - lay[..., 3:] * a) + lay[..., :3] * 255 * lay[..., 3:] * a).astype(np.uint8)
        if lt < 0.1:
            f = cv2.addWeighted(f, 0.5, np.full_like(f, 255), 0.5, 0)
        return sweep(f, L, np.clip((lt - 0.3) / 2.2, 0, 1))
    if kind == "hero":                                     # the hero freeze card (no name: the name comes later)
        L = cached("hero", lambda: text_layer([("THE COMMANDER", 92, GOLD, "Black", 1330),
                                               ("OF RUDRAPURA", 60, CREAM, "Bold", 1445),
                                               ("SHAKTI  ·  STORM & LIGHTNING", 40, (170, 205, 255), "Regular", 1545)]))
        a = min(np.clip(lt / 0.2, 0, 1), np.clip((d - lt) / 0.2, 0, 1))
        g = img.astype(np.float32)
        m = g.mean(axis=2, keepdims=True)
        f = (m + (g - m) * 0.45) * np.array([0.85, 0.92, 1.08], np.float32)       # time stops: cold, half-colour
        f = np.clip(img * (1 - a) + f * a, 0, 255).astype(np.uint8)
        f = over(f, L, a)
        return sweep(f, L, np.clip(lt / d, 0, 1))
    if kind == "rakt":                                     # the future breaks through: RAKTAASUR in red glitch
        L = cached("rakt", lambda: text_layer([(txt, 140, RED, "Black", 1180)], glow=(120, 0, 0)))
        f = (img.astype(np.float32) * 0.35).astype(np.uint8)
        f = over(f, L, 1.0)
        return SH.glitch(f, 0.85 if lt < 0.35 or lt > d - 0.3 else 0.45, rng)
    raise ValueError(kind)


# ------------------------------------------------------------------ VFX
def lightning(rng, p0, p1, depth=6, spread=0.22):
    pts = [np.array(p0, float), np.array(p1, float)]
    off = spread * np.linalg.norm(pts[1] - pts[0])
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            m = (a + b) / 2
            n = np.array([-(b - a)[1], (b - a)[0]])
            n /= np.linalg.norm(n) + 1e-9
            new += [m + n * rng.normal(0, off), b]
        pts, off = new, off * 0.55
    return np.array(pts, np.int32)


def bolt_frame(img, lt, d, rng):
    """The sky splits: a giant bolt strikes the golem; flicker, flash, then everything burns white."""
    hit = 0.95
    out = img.astype(np.float32)
    if 0.2 <= lt < 1.6 and rng.random() < (0.85 if lt > 0.5 else 0.6):
        can = np.zeros((H, W), np.float32)
        tgt = (W * 0.5 + rng.normal(0, 8), H * 0.46)
        main = lightning(rng, (W * 0.5 + rng.normal(0, 60), -20), tgt)
        cv2.polylines(can, [main], False, 1.0, 9 if lt > hit else 5, cv2.LINE_AA)
        for _ in range(4):                                  # branches
            k = int(rng.integers(len(main) // 5, len(main) - 3))
            br = lightning(rng, main[k], main[k] + rng.normal(0, 1, 2) * [260, 0] + [0, 200], depth=4)
            cv2.polylines(can, [br], False, 0.7, 3, cv2.LINE_AA)
        glow = cv2.GaussianBlur(can, (0, 0), 28) * 3.0 + cv2.GaussianBlur(can, (0, 0), 8) * 1.5
        col = np.array([170, 210, 255], np.float32)
        out = out + glow[..., None] * col + can[..., None] * 255
        out *= 0.75 if lt < hit else 1.0                     # the sky darkens just before the strike
    if lt >= hit:                                            # impact: flash and burn to white
        w = np.clip((lt - hit) / (d - hit), 0, 1)
        flash = 0.9 if lt - hit < 0.08 else 0.25 + 0.75 * w
        out = out * (1 - flash) + 255 * flash
    return np.clip(out, 0, 255).astype(np.uint8)


def bloom(img, k):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    g = cv2.GaussianBlur(np.clip(small - 150, 0, 255), (0, 0), 5.5)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(img, 1.0, np.clip(g * k * 1.4, 0, 255).astype(np.uint8), 1.0, 0)


# ------------------------------------------------------------------ VFX pass (all original, 2D on top of the clips)
QW, QH = W // 4, H // 4
_qy, _qx = np.mgrid[0:QH, 0:QW].astype(np.float32)
EDGE = np.clip((((_qx - QW / 2) / (QW * 0.5)) ** 2 + ((_qy - QH / 2) / (QH * 0.5)) ** 2 - 0.35) / 0.65, 0, 1)
EDGE_FULL = cv2.resize(EDGE, (W, H))[..., None]
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)


def up(q):
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)


def add(img, layer, k=1.0):
    return np.clip(img.astype(np.float32) + layer * k, 0, 255).astype(np.uint8)


def war_grade(img):
    f = img.astype(np.float32)
    L = f.mean(axis=2, keepdims=True) / 255 - 0.5
    f += L * np.array([34, 4, -30], np.float32) + (-np.minimum(L, 0)) * np.array([-14, 6, 16], np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)


def lightning_glow(img):
    q = cv2.resize(img, (QW, QH), interpolation=cv2.INTER_AREA).astype(np.int16)
    r, g, b = q[..., 0], q[..., 1], q[..., 2]
    m = ((b > 190) & (b > r + 8) & (g > 160)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 6) * 2.2
    return add(img, up(m)[..., None] * np.array([90, 150, 255], np.float32), 0.8)


def shockwave(img, dt, c):
    """A ring of bent air racing out from the hit."""
    if dt < 0 or dt > 0.55:
        return img
    cx, cy = c[0] * W, c[1] * H
    dx, dy = GX - cx, GY - cy
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    R = 60 + dt * 2600
    amp = 34 * (1 - dt / 0.55)
    k = amp * np.exp(-((r - R) / 70) ** 2)
    mx = (GX - dx / r * k).astype(np.float32)
    my = (GY - dy / r * k).astype(np.float32)
    out = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ring = (np.exp(-((r - R) / 26) ** 2) * (1 - dt / 0.55) * 70)[..., None]
    return add(out, ring * np.array([0.8, 0.9, 1.0], np.float32))


def impact_frame(img, k):
    """Anime impact frames: one negative, one hard black-and-white."""
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    if k == 0:
        g = 255 - cv2.equalizeHist(g)
        return np.dstack([np.clip(g * 1.0, 0, 255), np.clip(g * 0.95, 0, 255), g]).astype(np.uint8)
    _, bw = cv2.threshold(g, 110, 255, cv2.THRESH_BINARY)
    return np.dstack([bw, bw, np.clip(bw.astype(np.int16) + 30, 0, 255)]).astype(np.uint8)


class Particles:
    """Embers (war) or petals (love) drifting in front of the camera; positions are analytic in time."""

    def __init__(self, kind, seed):
        r = np.random.default_rng(seed)
        n = 70 if kind == "embers" else 22
        self.kind = kind
        self.x0, self.y0 = r.random(n), r.random(n)
        if kind == "embers":
            self.vx, self.vy = r.normal(0.02, 0.03, n), -r.uniform(0.05, 0.16, n)
            self.size = r.uniform(0.6, 2.2, n)
            self.col = np.where(r.random(n) < 0.7, 0, 1)
        else:
            self.vx, self.vy = r.normal(0.03, 0.03, n), r.uniform(0.05, 0.12, n)
            self.size = r.uniform(3, 9, n)
            self.col = np.zeros(n, int)
        self.ph = r.random(n) * 6.28
        self.rot = r.uniform(-2, 2, n)

    def draw(self, img, t):
        can = np.zeros((QH, QW, 3), np.float32)
        x = (self.x0 + self.vx * t + 0.02 * np.sin(t * 1.3 + self.ph)) % 1.0 * QW
        y = (self.y0 + self.vy * t) % 1.0 * QH
        if self.kind == "embers":
            for i in range(len(x)):
                fl = 0.6 + 0.4 * np.sin(t * 7 + self.ph[i])
                col = (255, 140, 50) if self.col[i] == 0 else (140, 190, 255)
                cv2.circle(can, (int(x[i]), int(y[i])), max(1, int(self.size[i])), [c * fl for c in col], -1,
                           cv2.LINE_AA)
            g = cv2.GaussianBlur(can, (0, 0), 1.6) * 1.6 + can
            return add(img, up(g), 0.9)
        for i in range(len(x)):
            ang = (t * self.rot[i] * 40 + self.ph[i] * 57) % 180
            sz = self.size[i]
            cv2.ellipse(can, (int(x[i]), int(y[i])), (int(sz), max(1, int(sz * 0.55))), ang, 0, 360,
                        (255, 182, 200), -1, cv2.LINE_AA)
        a = cv2.GaussianBlur(can, (0, 0), 1.2)
        A = up(a.max(axis=2) / 255.0)[..., None] * 0.85
        return (img * (1 - A) + up(a) * A).astype(np.uint8)


def speed_lines(img, rng):
    can = np.zeros((QH, QW), np.float32)
    for _ in range(46):
        ang = rng.uniform(0, 6.283)
        r0 = rng.uniform(0.55, 0.75) * QH
        r1 = r0 + rng.uniform(0.25, 0.6) * QH
        p0 = (int(QW / 2 + np.cos(ang) * r0), int(QH / 2 + np.sin(ang) * r0))
        p1 = (int(QW / 2 + np.cos(ang) * r1), int(QH / 2 + np.sin(ang) * r1))
        cv2.line(can, p0, p1, 1.0, 1, cv2.LINE_AA)
    return add(img, up(can * EDGE)[..., None] * np.array([235, 240, 255], np.float32), 0.75)


def letterbox(img, k):
    h = int(190 * k)
    if h <= 0:
        return img
    out = img.copy()
    out[:h] = 0
    out[H - h:] = 0
    return out


def leaks(img, t, seed):
    r = np.random.default_rng(seed)
    can = np.zeros((QH, QW), np.float32)
    for i in range(2):
        cx = (0.1 + 0.8 * r.random() + 0.08 * np.sin(t * 0.4 + i * 2)) * QW
        cy = (0.15 + 0.7 * r.random() + 0.06 * np.cos(t * 0.3 + i)) * QH
        can += np.exp(-(((_qx - cx) / (QW * 0.35)) ** 2 + ((_qy - cy) / (QH * 0.25)) ** 2)) * (0.6 + 0.4 * np.sin(t * 0.7 + i))
    out = add(img, up(can)[..., None] * np.array([255, 150, 60], np.float32), 0.22)
    # a lens glint on the brightest point
    q = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(img, (QW, QH)), cv2.COLOR_RGB2GRAY), (0, 0), 3)
    _, mx, _, loc = cv2.minMaxLoc(q)
    if mx > 200:
        g = np.zeros((QH, QW), np.float32)
        pulse = 0.5 + 0.5 * np.sin(t * 2.2)
        for ang in (0, 90, 45, 135):
            L = 26 if ang in (0, 90) else 12
            dx, dy = np.cos(np.radians(ang)) * L, np.sin(np.radians(ang)) * L
            cv2.line(g, (int(loc[0] - dx), int(loc[1] - dy)), (int(loc[0] + dx), int(loc[1] + dy)), 1.0, 1, cv2.LINE_AA)
        g = cv2.GaussianBlur(g, (0, 0), 0.8) * pulse
        out = add(out, up(g)[..., None] * np.array([255, 240, 210], np.float32), 0.8)
    return out


def dream(img, k):
    soft = up(cv2.GaussianBlur(cv2.resize(img, (QW, QH), interpolation=cv2.INTER_AREA), (0, 0), 4).astype(np.float32))
    soft = np.clip(soft * 1.12 + 12, 0, 255)
    m = EDGE_FULL * k
    return (img * (1 - m) + soft * m).astype(np.uint8)


def sparkle(img, t, rng):
    can = np.zeros((QH, QW), np.float32)
    for _ in range(26):
        x, y = int(rng.uniform(0.15, 0.85) * QW), int(rng.uniform(0.3, 0.8) * QH)
        L = int(rng.integers(2, 6))
        cv2.line(can, (x - L, y), (x + L, y), 1.0, 1, cv2.LINE_AA)
        cv2.line(can, (x, y - L), (x, y + L), 1.0, 1, cv2.LINE_AA)
    g = cv2.GaussianBlur(can, (0, 0), 0.7) * 1.4
    return add(img, up(g)[..., None] * np.array([200, 235, 255], np.float32), 0.9)


def ghost(img, rng):
    """One frame of the future: Raktaasur's red breaks through the happy moment."""
    f = img.astype(np.float32)
    g = f.mean(axis=2, keepdims=True)
    red = np.concatenate([g * 1.25, g * 0.2, g * 0.22], axis=2)
    return SH.glitch(np.clip(red, 0, 255).astype(np.uint8), 0.7, rng)


def apply_fx(img, s, lt, rng, parts):
    fx = s["fx"]
    if not fx:
        return img
    if fx.get("war"):
        img = war_grade(img)
    if fx.get("glow"):
        img = lightning_glow(img)
    for th, c, big in fx.get("hits", []):
        img = shockwave(img, lt - th, c)
    if fx.get("embers"):
        img = parts.setdefault("embers", Particles("embers", 3)).draw(img, lt + s["a"])
    if fx.get("speedlines"):
        img = speed_lines(img, rng)
    if fx.get("leaks"):
        img = leaks(img, lt + s["a"], 7)
    if fx.get("petals"):
        img = parts.setdefault("petals", Particles("petals", 4)).draw(img, lt + s["a"])
    if "dream" in fx:
        d0, d1 = fx["dream"]
        k = min(np.clip((lt - d0) / 0.6, 0, 1), np.clip((d1 - lt) / 0.6, 0, 1))
        if k > 0:
            img = dream(img, k * 0.85)
    if "sparkle" in fx and fx["sparkle"][0] <= lt < fx["sparkle"][1]:
        img = sparkle(img, lt, rng)
    for th, c, big in fx.get("hits", []):
        k = int(round((lt - th) * FPS))
        if big and k in (0, 1):
            img = impact_frame(img, k)
    if "bars" in fx:
        b0, b1 = fx["bars"]
        k = min(np.clip((lt - b0) / 0.4, 0, 1) if b0 >= 0 else 1.0, np.clip((b1 - lt) / 0.3, 0, 1))
        img = letterbox(img, k)
    for tg in fx.get("ghost", []):
        if 0 <= lt - tg < 1.5 / FPS:
            img = ghost(img, rng)
    if fx.get("whiteout") and s["dur"] - lt < 0.25:
        a = 1 - (s["dur"] - lt) / 0.25
        img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    return img


# ------------------------------------------------------------------ extra sound effects
def sfx(name, rng):
    if name == "crack":                                      # electric crackle / lightning snap
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        s = SH.sosfilt(SH.sos("highpass", 1800), rng.normal(0, 1, n)) * np.exp(-t * 9)
        clicks = (rng.random(n) < 0.004) * rng.normal(0, 3, n)
        return (s * 0.9 + SH.sosfilt(SH.sos("highpass", 600), clicks) * np.exp(-t * 4)) * 0.8
    if name == "thunder":
        n = int(3.2 * SR)
        t = np.arange(n) / SR
        r = SH.sosfilt(SH.sos("lowpass", 180), rng.normal(0, 1, n)) * 3.0
        r *= np.exp(-t * 1.1) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * t)))
        return r + SH.sosfilt(SH.sos("highpass", 2000), rng.normal(0, 1, n)) * np.exp(-t * 14) * 0.7
    if name == "chime":                                      # a soft magic sparkle
        n = int(1.8 * SR)
        t = np.arange(n) / SR
        s = np.zeros(n)
        for k, f in enumerate([1568, 1976, 2349, 3136]):
            m = (t >= k * 0.07)
            s += np.sin(2 * np.pi * f * (t - k * 0.07)) * np.exp(-(t - k * 0.07) * 3) * m
        return s * 0.18
    if name == "rwhoosh":                                    # a reversed whoosh that sucks into the hit
        n = int(0.6 * SR)
        k = np.linspace(0, 1, n)
        x = SH.sosfilt(SH.sos("bandpass", [400, 5000]), rng.normal(0, 1, n))
        return x * k ** 3 * 0.9
    if name == "rocks":                                      # rocks crashing down: many hard clicks over a rumble
        n = int(2.8 * SR)
        t = np.arange(n) / SR
        s = SH.sosfilt(SH.sos("lowpass", 220), rng.normal(0, 1, n)) * np.exp(-t * 1.2) * 2.0
        for _ in range(70):
            k = int(rng.uniform(0, 2.4) ** 1.6 / 2.4 ** 0.6 * SR)
            ln = int(rng.uniform(0.02, 0.08) * SR)
            if k + ln < n:
                s[k:k + ln] += SH.sosfilt(SH.sos("bandpass", [300, 3000]), rng.normal(0, 1, ln)) * np.exp(
                    -np.arange(ln) / SR * 60) * rng.uniform(0.4, 1.2)
        return s * 0.8
    if name == "drop":                                       # a deep bass drop
        n = int(2.2 * SR)
        t = np.arange(n) / SR
        f = 70 * np.exp(-t * 1.4) + 26
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3) * 1.1
    return SH.sfx(name, rng)


def clip_audio(clip, a, b, speed, extra=0.35):
    """The clip's own sound plus an L-cut tail (extra s) that bleeds under the next shot."""
    au = SH.clip_audio(clip, a, b + extra * speed, speed)
    return au


# ------------------------------------------------------------------ render
def ts(x):
    return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"


def main():
    os.makedirs(TMP, exist_ok=True)
    rng = np.random.default_rng(11)
    starts, t = [], 0.0
    for s in SHOTS:
        starts.append(t)
        t += round(s["dur"] * FPS) / FPS
    total = t
    cues = {s["cue"]: round(starts[i], 2) for i, s in enumerate(SHOTS) if s.get("cue")}
    cues["DUR"] = round(total, 2)
    vid = os.path.join(TMP, "p1a_v.mkv")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                            "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    dia = np.zeros(int((total + 2) * SR))
    key = np.zeros_like(dia)
    last = np.zeros((H, W, 3), np.uint8)
    for si, s in enumerate(SHOTS):
        t0 = starts[si]
        n = int(round(s["dur"] * FPS))
        print(f"shot {si:2d} {s.get('clip') or s.get('card'):6s} {t0:6.1f}s", flush=True)
        # ---- sound: the clip (quiet), its voice windows (full), an L-cut tail, the effects
        if s["clip"] and s["clip"] != "gfx":                  # the combo clip is silent
            au = clip_audio(s["clip"], s["a"], s["b"], s["speed"])
            tt = s["a"] + np.arange(len(au)) / SR * s["speed"]
            g = np.full(len(au), s["gain"])
            vm = np.zeros(len(au))
            for va, vb in s["vox"]:
                vm = np.maximum(vm, np.clip(np.minimum(tt - va + 0.15, vb + 0.15 - tt) / 0.15, 0, 1))
            g = np.maximum(g, vm * 1.0)
            body = int(s["dur"] * SR)
            fade = np.ones(len(au))
            fade[:240] = np.linspace(0, 1, 240)
            if len(au) > body:
                fade[body:] = np.linspace(1, 0, len(au) - body)
            if s.get("tout") == "fadeout" or (si + 1 < len(SHOTS) and SHOTS[si + 1]["clip"] is None):
                fade[body:] = 0
            k = int(t0 * SR)
            m = min(len(au), len(dia) - k)
            dia[k:k + m] += (au * g * fade)[:m]
            key[k:k + m] += (au * vm * fade)[:m]
        for th, c, big in s.get("fx", {}).get("hits", []):   # a reversed whoosh sucks into every hit
            s["sfx"].append((max(0.0, th - 0.6), "rwhoosh", 0.8 if big else 0.5))
        for tt_, nm, gg in s["sfx"]:
            x = sfx(nm, rng) * gg * 0.5
            k = int((t0 + tt_) * SR)
            dia[k:k + len(x)] += x[:len(dia) - k]
        # ---- pictures
        frames = base = None
        parts = {}
        if s["clip"]:
            frames, base = SH.decode(s["clip"], s["a"], s["b"])
        for j in range(n):
            lt = j / FPS
            if s["clip"] is None:
                img = card_frame(s["card"], lt, s["dur"], rng)
            else:
                fi = ((s["freeze"] if s.get("freeze") is not None else s["a"] + lt * s["speed"]) - base) * FPS
                i0 = int(np.clip(np.floor(fi), 0, len(frames) - 1))
                i1 = min(i0 + 1, len(frames) - 1)
                w1 = fi - np.floor(fi)
                fr = frames[i0] if w1 < 0.05 or s["speed"] >= 0.99 else cv2.addWeighted(frames[i0], 1 - w1, frames[i1], w1, 0)
                z = s["z"][0] + (s["z"][1] - s["z"][0]) * SH.ease(lt / max(s["dur"], 1e-3))
                if s["tin"] == "punch" and lt < 0.25:
                    z *= 1 + 0.16 * (1 - SH.ease(lt / 0.25))
                amp = s["shake"] * (1.6 if lt < 0.3 else 1.0)
                if s.get("vfx") == "bolt" and lt > 0.9:
                    amp = 14
                dx, dy = (rng.normal(0, amp), rng.normal(0, amp)) if amp else (0, 0)
                if s["tin"] == "whip" and lt < 0.2:
                    dx += (1 - SH.ease(lt / 0.2)) * 240
                img = SH.grade(SH.view(fr, z, s["c"], dx, dy), s["grade"])
                if s["bloom"]:
                    img = bloom(img, s["bloom"])
                if s["tin"] == "whip" and lt < 0.2:
                    img = cv2.blur(img, (int(3 + 60 * (1 - lt / 0.2)) | 1, 1))
                if s.get("vfx") == "bolt":
                    img = bolt_frame(img, lt, s["dur"], rng)
                img = apply_fx(img, s, lt, rng, parts)
                if s["tin"] == "flash" and lt < 0.25:
                    a = 1 - lt / 0.25
                    img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
                if s["tin"] == "whitein" and lt < 0.9:
                    a = 1 - SH.ease(lt / 0.9)
                    img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
                if s["tin"] == "fadein" and lt < 0.7:
                    img = (img * SH.ease(lt / 0.7)).astype(np.uint8)
                if s["tin"] == "fade" and lt < 0.5:
                    img = cv2.addWeighted(img, lt / 0.5, last, 1 - lt / 0.5, 0)
                if s.get("tout") == "fadeout" and s["dur"] - lt < 1.0:
                    img = (img * ((s["dur"] - lt) / 1.0)).astype(np.uint8)
                for o0, o1, kind, txt in s["ovl"]:
                    if o0 <= lt < o1:
                        img = overlay(img, kind, txt, lt - o0, o1 - o0, rng)
            enc.stdin.write(np.ascontiguousarray(img).tobytes())
            last = img
    enc.stdin.close()
    enc.wait()
    n = int(total * SR)
    dw, kw = os.path.join(TMP, "dia.wav"), os.path.join(TMP, "key.wav")
    for arr, path in ((dia, dw), (key, kw)):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                       input=np.tanh(arr[:n] * 1.1).tobytes(), check=True)
    # ---- the score, lined up to the cut
    env = dict(os.environ, P1A_CUES=json.dumps(cues))
    subprocess.run(["python3", SCORE + ".py"], cwd=MUSIC, env=env, check=True)
    score = os.path.join(MUSIC, SCORE + ".wav")
    # ---- subtitles
    ass = os.path.join(TMP, "p1a.ass")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Dev,Bangers,96,&H0060CDFF,&H0060CDFF,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,7,3,2,50,50,360,1
Style: Tara,Bangers,96,&H00FFE6B4,&H00FFE6B4,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,7,3,2,50,50,360,1
Style: Cap,Bangers,94,&H00C8B4FF,&H00C8B4FF,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,7,3,2,50,50,360,1
Style: Her,Bangers,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,7,3,2,50,50,360,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for clip, a, b, st, txt in LINES:
        for i, s in enumerate(SHOTS):
            if s["clip"] == clip and s["a"] - 0.05 <= a and b <= s["b"] + 0.4:
                ta = starts[i] + (a - s["a"]) / s["speed"]
                tb = min(starts[i] + (b - s["a"]) / s["speed"], starts[i] + s["dur"] - 0.05)
                ev.append(f"Dialogue: 0,{ts(ta)},{ts(tb)},{st},,0,0,0,,{{\\fad(80,120)}}{txt}")
                break
    with open(ass, "w") as fh:
        fh.write(head + "\n".join(ev) + "\n")
    # ---- final mix: the clips' sound + effects, the score ducked under the voices
    fc = (f"[0:v]ass={ass}:fontsdir={FONTS}[vout];"
          f"[1:a]highpass=f=40,acompressor=threshold=0.1:ratio=3:attack=10:release=200:makeup=2,"
          f"aformat=channel_layouts=stereo[d];"
          f"[2:a]aformat=channel_layouts=stereo[k];"
          f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.2f},volume=0.6[m];"
          f"[m][k]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=400[duck];"
          f"[d][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=11,"
          f"afade=t=out:st={total - 0.8:.2f}:d=0.8[aout]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", dw, "-i", kw, "-i", score, "-filter_complex", fc,
                    "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    OUT], check=True)
    json.dump({"starts": [round(x, 2) for x in starts], "cues": cues, "total": round(total, 2)},
              open(os.path.join(TMP, "timeline.json"), "w"), indent=1)
    print(f"wrote {OUT} ({total:.1f} s)")


if __name__ == "__main__":
    main()
