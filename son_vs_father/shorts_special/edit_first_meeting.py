"""Special Short: THE FIRST MEETING (vertical 1080x1920, ~48 s).
Uses the Part 1A editor's engine (edit_part1a.py: speed ramps, shockwaves, impact frames, bars, glow, light leaks,
petals, subtitles, ducked score) with its own shots, lines, end card and score (music/first_meeting_score.py).
Raw clips: shorts_special/raw/in1..in7.mp4 (in5 is a duplicate of in4, unused).
Usage: python edit_first_meeting.py -> shorts_special/first_meeting_short.mp4
"""
import os
import sys

import numpy as np
from scipy.signal import fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "origin"))
import edit_part1a as E  # noqa: E402

SH = E.SH
RAW = os.path.join(HERE, "raw")
SH.SRC.update({f"fm{i}": os.path.join(RAW, f"in{i}.mp4") for i in (1, 2, 3, 4, 6, 7)})
E.OUT = os.path.join(HERE, "first_meeting_short.mp4")
E.TMP = os.path.join(HERE, "_fm")
E.SCORE = "first_meeting_score"
S, CARD = E.S, E.CARD
FEST = dict(leaks=1)
LOVE = dict(petals=1, leaks=1)

E.SHOTS = [
    # ---- the lamps: his family speaks, then their souls dissolve into light, the lamps go out, he stands up alone.
    # The captions sit low (over the steps) so the family's faces stay clear.
    S("fm1", 0.2, 7.0, z=(1.04, 1.1), c=(0.5, 0.45), grade="warm", tin="fadein", vox=[(1.7, 4.0), (4.5, 6.9)],
      cue="open", bloom=0.3, sfx=[(0.0, "boom", 0.5)],
      ovl=[(0.2, 3.3, "low", "HIS FATHER AND MOTHER|LEFT THE WORLD|IN THE GREAT WAR."),
           (3.5, 6.8, "low", "HIS BROTHER AND SISTER|GAVE HIM THEIR LAST FOOD...|AND LEFT TOO.")]),
    S("fm1", 7.0, 10.0, speed=0.7, z=(1.1, 1.18), c=(0.5, 0.45), grade="warm", gain=0.5, bloom=0.35, cue="souls",
      sfx=[(0.0, "ascend", 1.0)], fx=dict(dream=(-1, 1.8)),
      ovl=[(2.1, 4.3, "low", "NOW HE WAS|ALONE.")]),
    # ---- the festival and the princes
    S("fm2", 0.6, 8.2, z=(1.0, 1.08), grade="warm", tin="flash", vox=[(1.5, 3.1), (3.9, 6.7)],
      cue="fest", sfx=[(0.0, "hit", 0.6), (7.1, "riser", 0.5)], fx=FEST),
    # ---- the real fight: duck, block, (slow) sweep, stance
    S("fm3", 0.2, 4.2, z=(1.04, 1.1), grade="warm", tin="punch", shake=2.5, vox=[(0.4, 1.4)], cue="fight",
      sfx=[(0.3, "whoosh", 0.9), (1.8, "crack", 0.5), (1.9, "hit", 0.8), (3.2, "whoosh", 0.7)],
      fx=dict(bars=(-1, 99), hits=[(0.45, (0.45, 0.5), False), (1.9, (0.5, 0.45), True)])),
    S("fm3", 4.2, 5.2, speed=0.5, z=(1.1, 1.2), c=(0.45, 0.6), grade="warm", gain=0.0,
      sfx=[(0.2, "whoosh", 0.9), (0.9, "hit", 1.0), (1.0, "boom", 0.6)],
      fx=dict(bars=(-1, 99), speedlines=1, hits=[(0.9, (0.45, 0.62), True)])),
    S("fm3", 5.4, 7.6, z=(1.0, 1.12), grade="warm", vox=[(6.45, 7.5)], cue="stance",
      sfx=[(0.6, "crack", 0.4)], fx=dict(glow=1, bars=(-1, 0.6))),
    # ---- the fireballs, the wave, Tara
    S("fm4", 1.6, 8.0, z=(1.0, 1.06), grade="warm", tin="whip", vox=[(2.55, 8.0)], cue="wave",
      sfx=[(0.0, "whoosh", 0.8), (0.9, "boom", 0.9), (0.95, "whoosh", 0.6)],
      fx=dict(hits=[(0.9, (0.33, 0.42), True)])),
    # ---- the fireball at her back: slow motion, his lightning, it vanishes
    S("fm6", 0.6, 1.6, speed=0.5, z=(1.04, 1.12), c=(0.45, 0.4), grade="warm", gain=0.0, cue="zap",
      sfx=[(0.0, "whoosh", 0.8), (1.0, "crack", 0.9), (1.15, "hit", 0.8), (1.2, "drop", 0.6)],
      fx=dict(glow=1, speedlines=1, hits=[(1.15, (0.6, 0.28), True)])),
    S("fm6", 2.6, 7.6, z=(1.06, 1.12), c=(0.5, 0.4), grade="warm", vox=[(2.75, 7.6)],
      cue="mango", fx=LOVE),
    # ---- the king: welcome home
    S("fm7", 1.2, 7.4, z=(1.0, 1.08), grade="warm", tin="fade", vox=[(1.4, 3.3), (5.3, 7.3)], cue="king",
      bloom=0.2, fx=LOVE),
    # ---- the match cut: grown up
    S("up2", 12.0, 13.4, z=(1.06, 1.1), c=(0.5, 0.42), tin="whitein", gain=0.0, cue="adult",
      sfx=[(0.0, "boom", 0.8), (0.1, "crack", 0.8)], fx=dict(war=1, glow=1),
      ovl=[(0.1, 1.4, "big", "HE PROTECTED|HER KINGDOM...")]),
    S("up10", 3.2, 4.8, z=(1.04, 1.08), grade="warm", tin="fade", gain=0.0, bloom=0.25, fx=dict(leaks=1),
      ovl=[(0.0, 1.6, "big", "...AND HER|SMILE.")]),
    CARD("fmend", 3.6, cue="end"),
]

E.LINES = [   # word times from offline speech alignment (pocketsphinx) of each clip's own audio
    ("fm1", 1.8, 3.9, "Her", "Eat, kanna. We already ate."),
    ("fm1", 4.6, 6.8, "Dev", "Amma... don't leave me."),
    ("fm2", 1.55, 3.0, "Cap", "Beggars don't belong here."),
    ("fm2", 4.0, 5.0, "Dev", "I only picked it up."),
    ("fm2", 5.0, 6.6, "Cap", "Then let's teach you, beggar!"),
    ("fm3", 0.5, 1.3, "Cap", "Get him!"),
    ("fm3", 6.55, 7.4, "Dev", "Leave me alone."),
    ("fm4", 2.65, 3.35, "Cap", "Who dares?!"),
    ("fm4", 3.35, 5.2, "Tara", "Three against one?"),
    ("fm4", 5.65, 7.05, "Tara", "How brave."),
    ("fm4", 7.08, 7.95, "Cap", "The princess...!"),
    ("fm6", 2.85, 4.0, "Tara", "How did you do that?"),
    ("fm6", 4.45, 5.5, "Dev", "You helped me first."),
    ("fm6", 5.75, 7.5, "Tara", "I'm Tara. You're coming with me."),
    ("fm7", 1.5, 3.2, "Tara", "Appa, he stays with us!"),
    ("fm7", 5.4, 7.1, "Her", "Then welcome home... little warrior."),
]

_card = E.card_frame


def card_frame(kind, t, dur, rng):
    if kind != "fmend":
        return _card(kind, t, dur, rng)
    black = np.zeros((E.H, E.W, 3), np.uint8)
    fin, fout = np.clip(t / 0.6, 0, 1), np.clip((dur - t) / 0.5, 0, 1)
    L = E.cached("fmend", lambda: (E.text_layer([("THEIR LOVE STORY", 60, E.CREAM, "Regular", 720),
                                                  ("THE COMMANDER", 100, E.GOLD, "Black", 820),
                                                  ("& THE PRINCESS", 86, E.GOLD, "Bold", 950)]),
                                   E.text_layer([("ORIGIN PART 1A  ·  ON THE CHANNEL", 46, E.CREAM, "Regular", 1120),
                                                 ("PART 1B  ·  NEXT WEDNESDAY 6:30 PM", 40, E.GOLD, "Regular", 1210)],
                                                blur=8)))
    f = E.over(black, L[0], fin * fout)
    f = E.over(f, L[1], np.clip((t - 0.9) / 0.6, 0, 1) * fout)
    return E.sweep(f, L[0], np.clip((t - 0.5) / 2.6, 0, 1))


E.card_frame = card_frame
_ovl = E.overlay


def overlay(img, kind, txt, lt, d, rng):
    """'big': a 2-3 line caption at the top, large enough to read on a phone."""
    if kind not in ("big", "low"):
        return _ovl(img, kind, txt, lt, d, rng)
    rows = txt.split("|")
    y0 = 210 if kind == "big" else 1120
    L = E.cached(kind + ":" + txt, lambda: E.text_layer(
        [(r, 78 if i == len(rows) - 1 else 64, E.GOLD if i == len(rows) - 1 else E.CREAM, "Bold" if i == len(rows) - 1 else "Regular",
          y0 + i * 96) for i, r in enumerate(rows)], blur=12))
    a = min(np.clip(lt / 0.4, 0, 1), np.clip((d - lt) / 0.4, 0, 1))
    top = img.astype(np.float32)
    ys = np.arange(E.H)
    band = np.clip(1 - ys / 620, 0, 1) if kind == "big" else np.clip(1 - np.abs(ys - (y0 + 150)) / 330, 0, 1)
    shade = band[:, None, None] * 0.55 * a                                           # darken behind the words
    img = (top * (1 - shade)).astype(np.uint8)
    return E.sweep(E.over(img, L, a), L, np.clip(lt / max(d, 0.1), 0, 1))


E.overlay = overlay
_sfx = E.sfx


def sfx(name, rng):
    """'ascend': the souls leaving - a soft breath of air rising, with a shimmering chord of light that swells slowly
    and fades into a long reverb (no bells, no plucks)."""
    if name != "ascend":
        return _sfx(name, rng)
    SR = E.SR
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 1.8, 0, 1) ** 2 * np.exp(-np.clip(t - 2.6, 0, None) * 0.9)
    tone = np.zeros(n)
    for f, g in [(293.7, 1.0), (440.0, 0.8), (587.3, 0.6), (740.0, 0.35), (880.0, 0.3), (1174.7, 0.15)]:
        for det in (-1.2, 1.2):                                           # two slightly detuned voices: shimmer
            vib = 1 + 0.003 * np.sin(2 * np.pi * 4.5 * t + f)
            tone += np.sin(2 * np.pi * (f + det) * np.cumsum(vib) / SR) * g
    tone *= env * 0.05
    sweep = np.zeros(n)                                                   # the breath of air rising
    noise = rng.normal(0, 1, n)
    for k in range(0, n, SR // 10):
        c = 500 + 3500 * min(1, k / (3.0 * SR))
        seg = SH.sosfilt(SH.sos("bandpass", [c * 0.7, c * 1.4]), noise[k:k + SR // 10 + 2000])[:SR // 10]
        sweep[k:k + len(seg)] += seg
    sweep *= np.clip(t / 2.0, 0, 1) * np.exp(-np.clip(t - 3.0, 0, None) * 1.2) * 0.12
    x = tone + sweep
    ir = rng.normal(0, 1, int(2.5 * SR)) * np.exp(-np.arange(int(2.5 * SR)) / SR * 2.2)      # a long soft reverb
    wet = fftconvolve(x, ir)[:n] * 0.02
    return x * 0.7 + wet


E.sfx = sfx

if __name__ == "__main__":
    E.main()
