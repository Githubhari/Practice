"""RAKTAASUR & HIS LOVER - love theme (original, ~78 s). Before the darkness: a kind man and a magician.

Deliberately unlike every other track: E MAJOR, a 3/4 WALTZ at 76 bpm, and new instruments - harp (him),
music box + celesta chimes + magic sparkle swirls (her), soft flute, warm strings. No war drums, no conch, no braam.
  Intro   4 bars  music box plays her little tune, sparkles                       E   A   E   B
  A       8 bars  HIM: harp waltz + warm flute melody                               E C#m A B E C#m F#m B
  B       8 bars  HER: celesta answers, playful, magic swirls between phrases       A B G#m C#m F#m B E E
  C       8 bars  TOGETHER: strings sing her melody, flute holds his harmony,       A B G#m C#m F#m B E E
                  harp + pizzicato waltz, magic shimmer rising
  Outro   4 bars  music box alone, one last sparkle                                 E   A   B   E
Usage: python raktaasur_love_theme.py -> raktaasur_love_theme.wav/.mp3
"""
import os
import subprocess
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR, TAU = m.SR, m.TAU
BPM = 76
B = 60 / BPM
BAR = 3 * B
rng = np.random.default_rng(11)


# ---------------------------------------------------------------- new instruments
def harp(n, d=2.5, vel=0.8):
    """Karplus-Strong plucked string: warm, round harp tone."""
    f = float(m.note(n))
    N = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, N) * vel
    out = np.zeros(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]
        buf[i % N] = 0.5 * (buf[i % N] + buf[(i + 1) % N]) * 0.996
    out = m.lowpass(out, 3500)
    return out * np.minimum(1, np.arange(len(out)) / (0.003 * SR)) * 0.6


def music_box(n, d=2.0, vel=0.7):
    """Tiny metal tine: bright, pure, fast-fading upper partials."""
    tt = m.tl(d)
    f = float(m.note(n))
    s = (np.sin(TAU * f * tt) * np.exp(-tt * 2.2) + 0.35 * np.sin(TAU * f * 3.0 * tt) * np.exp(-tt * 6)
         + 0.15 * np.sin(TAU * f * 5.4 * tt) * np.exp(-tt * 11))
    click = m.highpass(m.noise(0.01), 5000) * np.exp(-m.tl(0.01) * 400) * 0.2
    s[:len(click)] += click
    return s * vel * 0.4


def celesta(n, d=2.2, vel=0.7):
    tt = m.tl(d)
    f = float(m.note(n))
    s = sum(a * np.sin(TAU * f * r * tt) * np.exp(-tt * dc) for r, a, dc in ((1, 1, 2.0), (2, 0.4, 3.5), (4, 0.15, 6)))
    return s * vel * np.minimum(1, tt / 0.003) * 0.35


def sparkle(d=1.6, up=True):
    """A swirl of tiny chimes climbing (or falling) - her magic."""
    out = np.zeros(int((d + 1.2) * SR))
    k = 14
    for i in range(k):
        t = i / k * d
        n = (84 + i * 1.6) if up else (100 - i * 1.6)
        n = int(round(n))
        s = celesta(n, 1.0, 0.3 + 0.4 * (i / k if up else 1 - i / k))
        j = int(t * SR)
        out[j:j + len(s)] += s[: len(out) - j]
    shimmer = m.highpass(m.noise(d + 1.2), 6000) * np.clip(m.tl(d + 1.2) / d, 0, 1) ** (2 if up else 0.5) * 0.04
    return out + shimmer * np.clip((d + 1.2 - m.tl(d + 1.2)) / 0.8, 0, 1)


# ---------------------------------------------------------------- harmony
CH = {"E": [52, 56, 59], "A": [52, 57, 61], "B": [51, 54, 59], "C#m": [49, 52, 56], "F#m": [49, 54, 57], "G#m": [51, 56, 59]}
ROOT = {"E": 40, "A": 45, "B": 35, "C#m": 37, "F#m": 42, "G#m": 44}
INTRO = ["E", "A", "E", "B"]
SEC_A = ["E", "C#m", "A", "B", "E", "C#m", "F#m", "B"]
SEC_B = ["A", "B", "G#m", "C#m", "F#m", "B", "E", "E"]
OUTRO = ["E", "A", "B", "E"]
T_A = 4 * BAR
T_B = T_A + 8 * BAR
T_C = T_B + 8 * BAR
T_O = T_C + 8 * BAR
DUR = T_O + 4 * BAR + 3.5
mx = m.Mix(DUR + 1)

HIM = [(68, 1), (71, 1), (73, 1), (76, 2), (75, 1), (73, 1), (71, 1), (69, 1), (71, 3),
       (68, 1), (71, 1), (73, 1), (76, 1.5), (78, .5), (80, 1), (78, 1), (76, 1), (73, 1), (75, 3)]
HER = [(81, .5), (80, .5), (78, 1), (76, 1), (78, 2), (80, 1), (76, .5), (75, .5), (73, 1), (71, 1), (73, 3),
       (81, .5), (83, .5), (85, 1), (83, 1), (81, 1), (80, 1), (78, 1), (76, 2), (75, 1), (76, 3)]
LITTLE = [(80, 1), (83, 1), (85, 1), (88, 2), (85, 1), (83, 1), (80, 1), (78, 1), (80, 3)]          # her music-box tune


def secs(mel):
    return [(n, d * B) for n, d in mel]


def hits(mel, t0):
    t = t0
    for n, d in mel:
        yield t, n, d * B
        t += d * B


def waltz(prog, t0, harp_gain=0.42, pizz=True, strings=False):
    for k, c in enumerate(prog):
        t = t0 + k * BAR
        mx.add(harp(ROOT[c], 2.6, 0.9), t, harp_gain * 1.1, -0.1, 0.5)                      # beat 1: low root
        for b in (1, 2):                                                                       # beats 2-3: chord
            for j, n in enumerate(CH[c]):
                mx.add(harp(n + 12, 1.8, 0.6), t + b * B + j * 0.025, harp_gain * 0.5, 0.2 * (j - 1), 0.5)
        if pizz:
            mx.add(m.strings_stacc(ROOT[c] + 12, 0.18), t, 0.32, 0, 0.3)
        if strings:
            mx.add(m.bowed([(CH[c][0], BAR + 0.15)], "cello", attack=0.4, release=0.4), t, 0.22, -0.2, 0.6)
            mx.add(m.bowed([(CH[c][2] + 12, BAR + 0.15)], "violin", attack=0.5, release=0.4), t, 0.12, 0.25, 0.7)


# ---------------- intro: her music box
for k, c in enumerate(INTRO):
    mx.add(harp(ROOT[c] + 12, 2.5, 0.5), k * BAR, 0.25, 0, 0.6)
for t, n, d in hits(LITTLE, 0.2):
    mx.add(music_box(n, 2.0), t, 0.55, 0.2, 0.7)
mx.add(sparkle(1.4, True), 0.1, 0.5, 0.4, 0.8)
mx.add(sparkle(1.6, False), T_A - 2.0, 0.45, -0.4, 0.8)

# ---------------- A: him (harp waltz + flute)
waltz(SEC_A, T_A)
mx.add(m.bansuri(secs(HIM), vib=0.01), T_A, 0.22, 0.05, 0.6)
mx.add(m.choir([64, 68, 71], 8 * BAR, "oo", voices=3, attack=3.0), T_A, 0.12, 0, 0.9)

# ---------------- B: her (celesta answers, magic between phrases)
waltz(SEC_B, T_B, harp_gain=0.4)
mx.add(m.choir([64, 68, 71], 8 * BAR, "oo", voices=3, attack=3.0), T_B, 0.12, 0, 0.9)
for t, n, d in hits(HER, T_B):
    mx.add(celesta(n, 2.0, 0.8), t, 0.95, 0.2, 0.7)
    mx.add(music_box(n + 12, 1.2, 0.4), t, 0.32, -0.3, 0.8)
mx.add(sparkle(1.5, True), T_B + 3.6 * BAR, 0.45, -0.4, 0.8)
mx.add(sparkle(1.5, False), T_B + 7.3 * BAR, 0.4, 0.4, 0.8)

# ---------------- C: together
waltz(SEC_B, T_C, harp_gain=0.4, strings=True)
mx.add(m.bowed(secs(HER), "violin", vib=0.012, attack=0.25), T_C, 0.38, 0.15, 0.7)
mx.add(m.bowed([(n - 12, d) for n, d in secs(HER)], "cello", vib=0.009, attack=0.25), T_C, 0.2, -0.15, 0.6)
HARM = [(69, 3), (71, 3), (71, 3), (68, 3), (69, 3), (71, 3), (68, 3), (68, 3)]                 # his flute holds the harmony
mx.add(m.bansuri(secs(HARM), vib=0.01), T_C, 0.16, -0.1, 0.7)
for k in range(8):
    mx.add(celesta(88 + (k % 3) * 2, 1.5, 0.4), T_C + k * BAR + 2 * B, 0.25, 0.4 if k % 2 else -0.4, 0.8)
mx.add(m.choir([64, 68, 71, 76], 8 * BAR, "oo", voices=4, attack=4.0), T_C, 0.18, 0, 0.9)
mx.add(sparkle(2.2, True), T_C + 6.5 * BAR, 0.55, 0, 0.9)
mx.add(m.cymbal_swell(2.0), T_O - 2.0, 0.18, 0, 0.6)

# ---------------- outro: music box alone
for k, c in enumerate(OUTRO):
    mx.add(harp(ROOT[c] + 12, 3.0, 0.45), T_O + k * BAR, 0.22, 0, 0.7)
for t, n, d in hits(LITTLE, T_O + 0.2):
    mx.add(music_box(n, 2.4, 0.6), t, 0.5, 0.15, 0.8)
mx.add(celesta(88, 4.0, 0.5), T_O + 4 * BAR, 0.4, 0, 0.9)
mx.add(sparkle(1.8, True), T_O + 4 * BAR - 0.5, 0.4, 0, 0.9)

out = np.nan_to_num(mx.render(tail=3.2, drive=1.05, fade_out=2.5)[:, : int(DUR * SR)])
wav = os.path.join(HERE, "raktaasur_love_theme.wav")
with wave.open(wav, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", os.path.join(HERE, "raktaasur_love_theme.mp3")], check=True)
print(f"wrote raktaasur_love_theme ({DUR:.1f} s)  A {T_A:.1f}  B {T_B:.1f}  C {T_C:.1f}  outro {T_O:.1f}")
