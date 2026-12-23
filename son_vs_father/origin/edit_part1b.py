"""THE HIDDEN PRINCE - ORIGIN PART 1B: THE KING'S PROMISE (vertical 1080x1920, ~3:30).
Uses the Part 1A editor engine with the clips' ORIGINAL COLOURS (no grade, no vignette, no bloom) and a new
sample-based cinematic score (music/part1b_score.py: real piano, violin, cello, strings, choir, horns).
Raw clips: origin/part1b_raw/up1..up27.mp4 (up7 is an exact duplicate of up6, unused). Shot n of the script is
up<n> for n<=6 and up<n+1> after that. Subtitle times come from offline speech alignment of each clip.
Usage: python edit_part1b.py -> origin/origin_part1b.mp4
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edit_part1a as E  # noqa: E402

SH = E.SH
RAW = os.path.join(HERE, "part1b_raw")
SH.SRC.update({f"up{i}": os.path.join(RAW, f"up{i}.mp4") for i in range(1, 28)})
E.OUT = os.path.join(HERE, "origin_part1b.mp4")
E.TMP = os.path.join(HERE, "_p1b")
E.SCORE = "part1b_score"

_grade = SH.grade
SH.grade = lambda img, kind: img if kind == "none" else _grade(img, kind)       # keep the clips' own colours


def S(clip, a, b, **k):
    k.setdefault("grade", "none")
    k.setdefault("z", (1.0, 1.04))
    k.setdefault("gain", 0.3)
    return E.S(clip, a, b, **k)


CARD = E.CARD
W = 0.75          # fight shots keep more of their own water / wind sound

E.SHOTS = [
    CARD("p1bopen", 3.0, cue="open"),
    # ---- the promise, the fall
    S("up1", 1.0, 7.2, tin="fadein", vox=[(2.9, 6.3)], cue="promise"),
    S("up2", 0.0, 9.8, vox=[(3.4, 4.4)], gain=0.45, cue="fall", sfx=[(1.9, "boom", 0.7)], shake=0.0),
    S("up3", 2.6, 8.0, tin="fade", vox=[(3.4, 7.1)], cue="smile"),
    S("up4", 2.4, 6.4, vox=[(3.3, 4.4)], cue="ipromise"),
    S("up5", 0.0, 9.8, tin="fade", cue="still", tout="fadeout"),
    S("up6", 0.2, 9.6, tin="fadein", cue="crown", sfx=[(5.6, "boom", 0.5)]),
    # ---- the love days
    S("up8", 0.0, 9.6, tin="fadein", gain=0.35, cue="wedding"),
    S("up9", 0.0, 8.0, tin="fade", vox=[(5.9, 7.7)], cue="thread"),
    S("up10", 2.2, 6.0, vox=[(3.3, 5.1)], cue="wait"),
    S("up11", 0.3, 8.3, tin="fade", gain=0.25, cue="swing"),
    S("up12", 0.0, 9.5, tin="fade", vox=[(0.0, 9.5)], cue="lullaby", tout="fadeout"),
    # ---- the river: Tara's fight
    S("up13", 0.0, 9.0, tin="fadein", gain=0.45, cue="river"),
    S("up14", 0.0, 8.0, vox=[(4.2, 7.2)], gain=0.5, cue="raiders", sfx=[(0.3, "whoosh", 0.6)]),
    S("up15", 2.6, 9.5, vox=[(3.6, 5.0)], gain=0.5, cue="saving", z=(1.0, 1.08)),
    S("up16", 0.3, 9.5, gain=W, cue="rise", shake=1.5, sfx=[(1.6, "whoosh", 0.8), (2.0, "boom", 0.8)],
      fx=dict(hits=[(2.0, (0.5, 0.35), False)])),
    S("up17", 0.0, 9.5, gain=W, cue="shield", sfx=[(2.9, "boom", 0.7)], fx=dict(hits=[(3.0, (0.5, 0.5), False)])),
    S("up18", 0.3, 9.0, gain=W, cue="ribbons", sfx=[(1.5, "whoosh", 0.7), (3.5, "whoosh", 0.7), (5.5, "whoosh", 0.6)]),
    S("up19", 0.0, 9.0, gain=W, cue="light", shake=1.0, sfx=[(4.1, "boom", 0.9)],
      fx=dict(hits=[(4.2, (0.45, 0.45), False)])),
    S("up20", 0.3, 9.0, gain=0.5, cue="run"),
    S("up21", 2.6, 6.4, tin="fade", vox=[(3.4, 5.4)], cue="mother"),
    # ---- the shadow
    S("up22", 0.0, 9.5, tin="fadein", gain=0.4, cue="watch"),
    S("up23", 1.0, 9.0, vox=[(3.8, 7.9)], gain=0.4, cue="decree", sfx=[(2.8, "boom", 0.6)]),
    S("up24", 0.0, 9.5, tin="fade", cue="law"),
    S("up25", 2.6, 7.2, vox=[(3.8, 6.7)], cue="why"),
    S("up26", 1.6, 7.4, vox=[(2.8, 6.5)], cue="stronger"),
    S("up27", 2.0, 9.5, tin="fadein", vox=[(3.8, 7.8)], cue="throne", z=(1.0, 1.1), tout="fadeout"),
    CARD("p1bend", 4.5, cue="end"),
]

E.LINES = [      # word times from offline speech alignment (pocketsphinx) of each clip's own audio
    ("up1", 3.0, 6.2, "Her", "As I promised... my daughter's hand is yours."),
    ("up2", 3.5, 4.3, "Tara", "Appa!"),
    ("up3", 3.5, 7.0, "Her", "Devansh... keep her smiling. Promise me."),
    ("up4", 3.45, 4.25, "Dev", "I promise."),
    ("up9", 6.0, 7.6, "Dev", "I will always come back to you."),
    ("up10", 3.4, 5.0, "Tara", "Then I will always wait."),
    ("up14", 4.3, 7.1, "Cap", "No commander to save you tonight, princess."),
    ("up15", 3.7, 4.95, "Tara", "I don't need saving."),
    ("up21", 3.45, 5.3, "Her", "You carry your mother's light."),
    ("up23", 3.9, 7.8, "Cap", "From today... Shakti is forbidden in Rudrapura."),
    ("up25", 3.9, 6.6, "Dev", "You stopped yourself. Why?"),
    ("up26", 2.9, 6.4, "Tara", "Because a promise is stronger than Shakti."),
    ("up27", 3.9, 5.2, "Cap", "Her Shakti... his storm..."),
    ("up27", 5.8, 7.7, "Cap", "...together they could take my throne."),
]

_card = E.card_frame


def card_frame(kind, t, dur, rng):
    if kind not in ("p1bopen", "p1bend"):
        return _card(kind, t, dur, rng)
    black = np.zeros((E.H, E.W, 3), np.uint8)
    fin, fout = np.clip(t / 0.8, 0, 1), np.clip((dur - t) / 0.7, 0, 1)
    if kind == "p1bopen":
        L = E.cached("p1bopen", lambda: (E.text_layer([("THE KING'S PROMISE", 92, E.GOLD, "Bold", 860)]),
                                         E.text_layer([("SEVEN DAYS LATER...", 52, E.CREAM, "Regular", 1000)],
                                                      blur=8)))
        f = E.over(black, L[0], fin * fout)
        f = E.over(f, L[1], np.clip((t - 1.0) / 0.7, 0, 1) * fout)
        return E.sweep(f, L[0], np.clip((t - 0.4) / 2.4, 0, 1))
    L = E.cached("p1bend", lambda: (E.text_layer([("PART 2", 64, E.CREAM, "Regular", 760),
                                                  ("THE NIGHT OF ASHES", 100, E.GOLD, "Bold", 860)]),
                                    E.text_layer([("NEXT WEDNESDAY  ·  6:30 PM", 46, E.CREAM, "Regular", 1040)],
                                                 blur=8)))
    f = E.over(black, L[0], fin * fout)
    f = E.over(f, L[1], np.clip((t - 1.2) / 0.7, 0, 1) * fout)
    return E.sweep(f, L[0], np.clip((t - 0.6) / 3.0, 0, 1))


E.card_frame = card_frame

if __name__ == "__main__":
    E.main()
