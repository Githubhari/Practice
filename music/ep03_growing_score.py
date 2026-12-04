"""THE HIDDEN PRINCE - 'Growing Up' short score (original, 42.8 s, B minor -> D major).

Four movements locked to the four ages in son_vs_father/ep03_growing/clips/grow.mp4, 72 bpm (one bar = 10/3 s,
three bars per age), plus the end card:
  0-10   newborn, rain  : piano arpeggios, cello, Nila's lullaby hummed (a callback to Episode 2)    Bm  G  A
 10-20   toddler        : playful santoor, pizzicato bass, light dhol                                 D   A  G
 20-30   boy, lamps     : warm violin melody, temple bells, tanpura, choir pad, riser                 G   D  A
 30-40   teen at forge  : taiko on every real hammer strike, heroic strings, brass, choir              Bm  G  A
 40-42.8 end card       : D major hit, bell, ring out
Usage: python ep03_growing_score.py -> ep03_growing_score.wav
"""
import os
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR = m.SR
DUR = 42.8
BAR = 10 / 3
E = BAR / 8                                   # eighth note
mx = m.Mix(DUR + 2)

CH = {"Bm": [47, 50, 54], "G": [43, 47, 50], "A": [45, 49, 52], "D": [50, 54, 57]}
PROG = ["Bm", "G", "A", "D", "A", "G", "G", "D", "A", "Bm", "G", "A"]
HAMMER = [31.19, 32.29, 33.38, 34.42, 35.39, 36.24, 38.4, 39.68]

# ---------------- harmony bed under all 40 s
for k, c in enumerate(PROG):
    t = k * BAR
    root = CH[c][0] - 12
    sec = k // 3
    mx.add(m.bowed([(root, BAR + 0.3)], "cello", attack=0.8 if sec < 3 else 0.3, release=0.6), t, 0.32 if sec < 3 else 0.45, -0.2, 0.5)
    if sec in (0, 2):                         # soft piano arpeggio
        notes = [n + 12 for n in CH[c]] + [CH[c][0] + 24]
        for j in range(8):
            mx.add(m.piano(notes[[0, 1, 2, 3, 2, 1, 2, 3][j]], 2.0, 0.42), t + j * E, 0.32, 0.25 if j % 2 else -0.25, 0.6)
    if sec == 1:                              # playful pizzicato bass
        for j in range(4):
            n = CH[c][0] if j % 2 == 0 else CH[c][2]
            mx.add(m.strings_stacc(n, 0.2), t + j * 2 * E, 0.55, 0, 0.3)

# ---------------- 0-10 newborn: Nila's lullaby, hummed
mx.add(m.voice([(74, 0.8), (73, 0.4), (71, 1.2), (73, 0.6), (74, 1.6), (76, 0.8), (74, 0.8), (73, 1.8)], "mm"), 1.2, 0.33, 0.05, 0.8)
mx.add(m.bowed([(66, 3.3), (67, 3.3), (69, 3.4)], "violin", vib=0.006, attack=1.5), 0.2, 0.12, 0.3, 0.8)

# ---------------- 10-20 toddler: playful santoor + light dhol
mel = [74, 76, 78, 81, 78, 76, 74, 76, 73, 76, 78, 76, 73, 71, 73, 76, 74, 71, 74, 79, 78, 76, 74, 71]
for j, n in enumerate(mel):
    mx.add(m.santoor(n, 1.6, 0.55), 10.0 + j * E * 1.25, 0.38, 0.35 if j % 2 else -0.35, 0.5)
for j in range(12):
    tt = 10.0 + j * 2 * E
    mx.add(m.dhol_slap(0.12), tt + E, 0.12, 0.3, 0.2)
    if j % 2 == 0:
        mx.add(m.dhol_bass(1.1, 0.4), tt, 0.25, 0, 0.2)

# ---------------- 20-30 boy at Diwali: violin melody, bells, tanpura
mx.add(m.tanpura(50, 10.2), 20.0, 0.22, 0, 0.3)
mx.add(m.choir([62, 66, 69], 10.0, "oo", voices=3, attack=2.0), 20.0, 0.22, 0, 0.8)
mx.add(m.bowed([(71, 0.9), (74, 0.5), (76, 1.3), (78, 0.9), (76, 0.7), (74, 1.4), (71, 0.7), (73, 0.7), (74, 1.2), (76, 1.4)],
               "violin", vib=0.009, attack=0.3), 20.3, 0.36, 0.15, 0.6)
for tt, f in ((20.3, 1174.7), (23.4, 880.0), (26.7, 987.8)):
    mx.add(m.bell(f, 3.0), tt, 0.16, 0.4, 0.9)
mx.add(m.riser(2.6, 200, 3000), 27.4, 0.22, 0, 0.3)
mx.add(m.cymbal_swell(1.8), 28.2, 0.22, 0, 0.5)

# ---------------- 30-40 teen at the forge: drums on every hammer strike, heroic strings
mx.add(m.taiko(0.75, 2.0), 30.0, 0.7, 0, 0.5)
for tt in HAMMER:
    mx.add(m.taiko(0.9, 1.2), tt - 0.01, 0.55, 0, 0.35)
    mx.add(m.dhol_bass(0.9, 0.5), tt, 0.35, 0, 0.2)
for k in range(3):                             # driving eighth-note strings
    c = PROG[9 + k]
    for j in range(8):
        mx.add(m.strings_stacc(CH[c][0] + 12 if j % 2 == 0 else CH[c][2] + 12, 0.16), 30.0 + k * BAR + j * E, 0.32, 0, 0.3)
mx.add(m.bowed([(74, 1.6), (76, 0.8), (78, 1.6), (81, 1.6), (79, 0.8), (78, 1.6), (76, 0.9), (78, 1.1)], "violin", vib=0.01,
               attack=0.15), 30.2, 0.42, 0.1, 0.6)
mx.add(m.bowed([(62, 1.6), (64, 0.8), (66, 1.6), (69, 1.6), (67, 0.8), (66, 1.6), (64, 0.9), (66, 1.1)], "cello", vib=0.008,
               attack=0.15), 30.2, 0.35, -0.1, 0.6)
mx.add(m.brass(43, 3.2, 1.1), 33.33, 0.32, -0.2, 0.5)
mx.add(m.brass(45, 3.2, 1.2), 36.67, 0.36, 0.2, 0.5)
mx.add(m.choir([57, 61, 64, 69], 3.4, "ah", voices=4, attack=0.8), 36.67, 0.38, 0, 0.8)
mx.add(m.riser(2.0, 250, 4000), 38.1, 0.3, 0, 0.3)
mx.add(m.cymbal_swell(1.6), 38.5, 0.3, 0, 0.5)

# ---------------- 40: D major arrival on the end card
mx.add(m.taiko(0.7, 2.5), 40.0, 0.85, 0, 0.6)
mx.add(m.cymbal(3.0), 40.0, 0.45, 0, 0.5)
mx.add(m.brass(50, 2.8, 1.3), 40.0, 0.45, 0, 0.6)
mx.add(m.choir([62, 66, 69, 74], 2.8, "ah", voices=4, attack=0.05), 40.0, 0.55, 0, 0.9)
mx.add(m.bowed([(38, 2.8)], "cello", attack=0.05), 40.0, 0.5, 0, 0.6)
mx.add(m.bell(587.3, 3.0), 40.05, 0.35, 0, 0.9)

out = mx.render(tail=2.6, drive=1.15, fade_out=1.4)[:, : int(DUR * SR)]
with wave.open(os.path.join(HERE, "ep03_growing_score.wav"), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
print("wrote ep03_growing_score.wav")
