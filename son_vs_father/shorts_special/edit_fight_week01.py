"""WEEKLY FIGHT #1 - DEVANSH vs THE MOUNTAIN BEAST (vertical 1080x1920, ~15 s).
Uses the Part 1A editor engine (edit_part1a.py) plus extra VFX for this Short: chromatic split, radial zoom blur,
lightning flicker, glitch-in, and a hit-stop freeze on the punch. Original score: music/fight_week01_score.py.
Raw clips (shorts_special/raw_fw1):
  a.mp4  cliff, lightning charge, then he flies the WRONG way round the beast -> only its first second is used
  b.mp4  cliff (left, facing right) -> launch -> flight to the right -> spin over the arm -> fist charge
  c.mp4  the punch (left to right) -> the beast blasted back -> Devansh hovering
Usage: python edit_fight_week01.py -> shorts_special/fight_week01.mp4
"""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "origin"))
import edit_part1a as E  # noqa: E402

SH = E.SH
RAW = os.path.join(HERE, "raw_fw1")
SH.SRC.update({k: os.path.join(RAW, f"{k}.mp4") for k in "abcd"})
E.OUT = os.path.join(HERE, "fight_week01.mp4")
E.TMP = os.path.join(HERE, "_fw1")
E.SCORE = "fight_week01_score"
S, CARD = E.S, E.CARD
PUNCH = (0.63, 0.48)

SH.SRC["bf"] = os.path.join(RAW, "bf.mp4")   # clip b with the flip (b 4.45-5.45) played 2x with motion blur (tmix)
SW = (0.6, 0.4)

# The full three clips in order (about 30 s), only polished - nothing cut except the hit-stop freeze added on the punch.
E.SHOTS = [
    # ---- clip d (the opening): the cliff, his line, the mountain beast rises and roars. Clip a (he flies the
    #      wrong way round the beast) is no longer used.
    S("d", 0.0, 1.5, z=(1.0, 1.06), c=(0.45, 0.5), gain=0.6, cue="open",
      sfx=[(0.0, "thunder", 0.8), (0.0, "boom", 0.9), (0.3, "crack", 0.6)],
      fx=dict(war=1, glow=1, chroma=[(0.0, 0.8)], glitchin=0.18),
      ovl=[(0.0, 1.5, "big", "HE PUNCHED|A MOUNTAIN.")]),
    S("d", 1.5, 4.0, z=(1.02, 1.08), c=(0.5, 0.4), tin="punch", gain=0.6, vox=[(2.0, 3.3)],
      sfx=[(0.0, "crack", 0.7)], fx=dict(war=1, glow=1)),
    S("d", 4.0, 10.0, z=(1.0, 1.06), c=(0.5, 0.45), gain=0.8,
      sfx=[(0.0, "thunder", 0.9), (0.4, "rocks", 0.8), (1.0, "boom", 0.8), (2.7, "boom", 1.0), (2.75, "rocks", 0.7)],
      fx=dict(war=1, hits=[(2.95, (0.5, 0.28), False)])),
    # ---- clip b (flip corrected): the cliff, the launch, the flight, the slash, the fast spin, the fist charge
    S("bf", 0.0, 1.0, z=(1.0, 1.04), c=(0.42, 0.5), tin="flash", gain=0.6, cue="charge",
      sfx=[(0.2, "riser", 0.8)], fx=dict(war=1, glow=1)),
    S("bf", 1.0, 4.45, z=(1.04, 1.08), c=(0.42, 0.5), gain=0.6, cue="launch",
      sfx=[(0.05, "crack", 1.0), (0.1, "boom", 1.0), (0.2, "rocks", 0.7), (1.2, "whoosh", 0.9), (3.38, "crack", 0.9),
           (3.42, "hit", 0.9)],
      fx=dict(war=1, glow=1, hits=[(0.1, (0.35, 0.72), True), (3.42, SW, False)], chroma=[(0.1, 0.9), (3.42, 0.7)],
              zoomblur=[(0.1, (0.35, 0.72))])),
    S("bf", 4.45, 4.95, z=(1.06, 1.1), c=(0.5, 0.45), shake=2, gain=0.6, cue="spin",
      sfx=[(0.0, "whoosh", 1.0), (0.3, "rocks", 0.6)], fx=dict(war=1, glow=1, speedlines=1, chroma=[(0.0, 0.6)])),
    S("bf", 4.95, 6.9, z=(1.0, 1.05), c=(0.5, 0.45), gain=0.6, sfx=[(0.4, "whoosh", 0.6)], fx=dict(war=1, glow=1)),
    S("bf", 6.9, 9.5, z=(1.06, 1.16), c=(0.4, 0.45), shake=1.2, gain=0.5, cue="fist",
      sfx=[(0.0, "crack", 0.8), (0.6, "riser", 1.0)], fx=dict(war=1, glow=1, flicker=1, bars=(0.0, 99))),
    # ---- clip c: the punch, the hit-stop, the shockwave, the beast blasted back, the hover
    S("c", 0.0, 1.18, z=(1.04, 1.14), c=PUNCH, gain=0.4, tin="flash",
      sfx=[(0.6, "rwhoosh", 1.0)], fx=dict(war=1, glow=1, speedlines=1, bars=(-1, 99))),
    S("c", 1.18, 1.48, freeze=1.18, z=(1.18, 1.22), c=PUNCH, gain=0.0, cue="punch",
      sfx=[(0.0, "hit", 1.0), (0.0, "drop", 1.0)],
      fx=dict(glow=1, hits=[(0.0, PUNCH, True)], chroma=[(0.0, 1.4)], zoomblur=[(0.0, PUNCH)], bars=(-1, 99))),
    S("c", 1.18, 4.5, z=(1.12, 1.0), c=(0.55, 0.5), shake=6, gain=0.8, cue="blast",
      sfx=[(0.0, "boom", 1.0), (0.0, "thunder", 1.0), (0.05, "crack", 0.9), (0.9, "rocks", 1.0), (1.6, "boom", 0.8),
           (2.0, "rocks", 0.8)],
      fx=dict(war=1, glow=1, hits=[(0.0, PUNCH, False)], chroma=[(0.0, 1.0)], zoomblur=[(0.0, PUNCH)],
              bars=(-1, 0.9))),
    S("c", 4.5, 10.0, z=(1.0, 1.08), c=(0.3, 0.45), gain=0.6, cue="hover",
      sfx=[(0.3, "crack", 0.4)], fx=dict(war=1, glow=1),
      ovl=[(2.6, 5.5, "low", "DEVANSH|THE STORM OF RUDRAPURA")]),
    CARD("fw1end", 1.2, cue="end"),
]
E.LINES = [("d", 2.05, 3.24, "Dev", "You picked the wrong kingdom.")]   # pocketsphinx-aligned


# ------------------------------------------------------------------ extra VFX for the fight
def chroma(img, k):
    """Colour split: red and blue pulled apart, strongest at the edges."""
    d = int(round(16 * k))
    if d < 1:
        return img
    out = img.copy()
    out[..., 0] = np.roll(img[..., 0], d, axis=1)
    out[..., 2] = np.roll(img[..., 2], -d, axis=1)
    return out


def zoomblur(img, k, c):
    """Radial zoom blur out from the impact point."""
    if k <= 0.02:
        return img
    cx, cy = c[0] * E.W, c[1] * E.H
    acc = img.astype(np.float32)
    n = 6
    for i in range(1, n):
        s = 1 + 0.035 * i * k
        M = cv2.getRotationMatrix2D((cx, cy), 0, s)
        acc += cv2.warpAffine(img, M, (E.W, E.H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return np.clip(acc / n, 0, 255).astype(np.uint8)


_apply = E.apply_fx


def apply_fx(img, s, lt, rng, parts):
    fx = s["fx"]
    if fx.get("flicker"):                                    # lightning flicker in the light
        img = np.clip(img.astype(np.float32) * rng.uniform(0.92, 1.22), 0, 255).astype(np.uint8)
    for th, c in fx.get("zoomblur", []):
        img = zoomblur(img, np.clip(1 - (lt - th) / 0.3, 0, 1) if lt >= th else 0, c)
    img = _apply(img, s, lt, rng, parts)
    for th, k in fx.get("chroma", []):
        if lt >= th:
            img = chroma(img, k * np.clip(1 - (lt - th) / 0.35, 0, 1))
    if fx.get("glitchin") and lt < fx["glitchin"]:
        img = SH.glitch(img, 0.8 * (1 - lt / fx["glitchin"]), rng)
    return img


E.apply_fx = apply_fx


# ------------------------------------------------------------------ captions and end card
_ovl = E.overlay


def overlay(img, kind, txt, lt, d, rng):
    if kind not in ("big", "low"):
        return _ovl(img, kind, txt, lt, d, rng)
    rows = txt.split("|")
    y0 = 1150 if kind == "big" else 1240                    # below his face, above the YouTube buttons
    big = kind == "big"
    L = E.cached(kind + ":" + txt, lambda: E.text_layer(
        [(r, (112 if big else 104) if i == 0 else (112 if big else 50),
          E.GOLD if (i == len(rows) - 1) == big else E.CREAM,
          "Black" if (big or i == 0) else "Regular", y0 + i * (128 if big else 120)) for i, r in enumerate(rows)],
        blur=14))
    a = min(np.clip(lt / 0.12, 0, 1), np.clip((d - lt) / 0.25, 0, 1))
    ys = np.arange(E.H)
    band = np.clip(1 - np.abs(ys - (y0 + 70)) / 320, 0, 1)
    img = (img.astype(np.float32) * (1 - band[:, None, None] * 0.5 * a)).astype(np.uint8)
    if big and lt < 0.12:                                    # the hook slams in
        img = chroma(img, 1.2 * (1 - lt / 0.12))
    return E.sweep(E.over(img, L, a), L, np.clip(lt / max(d, 0.1), 0, 1))


E.overlay = overlay
_card = E.card_frame


def card_frame(kind, t, dur, rng):
    if kind != "fw1end":
        return _card(kind, t, dur, rng)
    black = np.zeros((E.H, E.W, 3), np.uint8)
    fin = np.clip(t / 0.25, 0, 1)
    L = E.cached("fw1end", lambda: (E.text_layer([("WEEKLY FIGHT #1", 58, E.CREAM, "Regular", 760),
                                                   ("DEVANSH", 150, E.GOLD, "Black", 880),
                                                   ("vs THE MOUNTAIN BEAST", 64, E.CREAM, "Bold", 1040)]),
                                    E.text_layer([("NEXT WEEK  ·  FIGHT #2", 48, E.GOLD, "Regular", 1200)], blur=8)))
    f = E.over(black, L[0], fin)
    f = E.over(f, L[1], np.clip((t - 0.4) / 0.3, 0, 1))
    if t < 0.15:
        f = SH.glitch(f, 0.8 * (1 - t / 0.15), rng)
    return E.sweep(f, L[0], np.clip(t / dur, 0, 1))


E.card_frame = card_frame

if __name__ == "__main__":
    E.main()
