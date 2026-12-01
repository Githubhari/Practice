"""THE HIDDEN PRINCE - Episode 1 score (original, 90 s), cut to son_vs_father/ep01_edit/edit_ep01.py.

Cue sheet (seconds in the final edit):
  0.0  violent opening hit (taiko + braam + choir) under the title       9.96  Nila's theme (santoor, violin, aalaap)
 31.4  lightning + RAKTAASUR enters: braam, dark march, low brass, choir 40.9  fear: heartbeat, dissonant violins, 44.0 thunder hit
 50.9  his close-up, drone; riser into 57.9 RED EYES (braam + choir)       60.9  "you will come with me"; 64.8 SMOKE: taiko roll + brass
 70.1  the tikka: lone piano + soft violin                                79.1  Guru Vishwa: tanpura, male hum, bells at 82 / 85
 86.0  end card hit + bell, fade
Usage: python ep01_score.py -> ep01_score.wav
"""
import os
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR = m.SR
DUR = 90.2
mx = m.Mix(DUR + 1.5)

# ---------------- 0-10: violent hook + tension
mx.add(m.taiko(0.6, 3.0), 0.0, 1.3, 0, 0.6)
mx.add(m.braam([26, 29, 33, 36], 5.0), 0.0, 1.1, 0, 0.6)
mx.add(m.choir([50, 53, 57, 60], 4.5, "ah", voices=4, attack=0.05), 0.0, 0.75, 0, 0.8)
mx.add(m.cymbal(4.0), 0.0, 0.6, 0, 0.5)
for k in range(8):
    mx.add(m.taiko(0.9 + 0.03 * k, 0.8), 1.6 + k * 0.42, 0.35 + 0.05 * k, (k % 2) * 0.6 - 0.3, 0.3)
mx.add(m.tremolo_strings([38, 39], 6.5), 3.5, 0.6, 0, 0.4)
mx.add(m.riser(2.5, 120, 2500), 7.4, 0.4, 0, 0.3)
mx.add(m.timpani(38, 2.0), 9.9, 0.6, 0, 0.4)

# ---------------- 9.96-31.4: Nila's theme (soft, D minor)
mx.add(m.tanpura(50, 21.0), 10.0, 0.3, 0, 0.3)
B = 60 / 84
mel = [74, 72, 74, 77, 76, 74, 72, 69, 70, 72, 69, 67, 69, 72, 74, 74]
for k, n in enumerate(mel):
    mx.add(m.santoor(n, 2.0, 0.6), 10.2 + k * B, 0.45, 0.3 if k % 2 else -0.3, 0.5)
for k, n in enumerate((50, 46, 48, 45, 50, 46)):
    mx.add(m.piano(n, 4.0, 0.5), 10.0 + k * 3.4, 0.45, 0, 0.5)
mx.add(m.bowed([(69, 1.4), (72, 0.8), (74, 2.2), (77, 1.2), (76, 1.0), (74, 2.4), (None, 0.6), (72, 1.2), (70, 1.2), (69, 3.0)],
               "violin", vib=0.009), 15.5, 0.4, 0.15, 0.6)
mx.add(m.voice([(74, 1.4), (76, 0.7), (77, 1.8), (76, 0.9), (74, 2.2)], "ah"), 22.5, 0.32, -0.1, 0.7)
mx.add(m.tremolo_strings([38, 45], 4.0), 27.4, 0.45, 0, 0.4)
mx.add(m.riser(2.6, 150, 3000), 28.8, 0.55, 0, 0.3)

# ---------------- 31.4-40.9: RAKTAASUR enters
mx.add(m.braam([26, 29, 33], 5.0), 31.4, 1.1, 0, 0.5)
mx.add(m.taiko(0.7, 2.5), 31.4, 1.1, 0, 0.5)
mx.add(m.cymbal(3.0), 31.4, 0.55, 0, 0.4)
for k in range(12):
    mx.add(m.timpani(38 if k % 4 else 33, 1.0), 32.4 + k * 0.7, 0.5, 0, 0.3)
mx.add(m.brass(38, 2.6), 32.6, 0.45, -0.2, 0.4)
mx.add(m.brass(39, 2.4), 35.4, 0.5, 0.2, 0.4)
mx.add(m.choir([38, 45, 50], 8.0, "oo", voices=4, attack=1.5), 32.5, 0.5, 0, 0.6)

# ---------------- 40.9-50.9: her fear
for k in range(9):
    mx.add(m.heartbeat(), 40.9 + k * 1.05, 0.85, 0, 0.1)
mx.add(m.bowed([(81, 9.5)], "violin", vib=0.002, attack=1.0), 41.0, 0.26, -0.3, 0.6)
mx.add(m.bowed([(82, 9.5)], "violin", vib=0.002, attack=1.0), 41.0, 0.22, 0.3, 0.6)
mx.add(m.braam([26, 27], 3.0), 44.0, 0.9, 0, 0.5)

# ---------------- 50.9-60.9: his face, the eyes turn red
mx.add(m.bowed([(26, 10.0)], "cello", attack=1.5), 50.9, 0.5, -0.2, 0.4)
mx.add(m.bowed([(33, 10.0)], "cello", attack=2.0), 50.9, 0.35, 0.2, 0.4)
mx.add(m.riser(2.0, 150, 4000), 55.9, 0.6, 0, 0.3)
mx.add(m.braam([26, 29, 32, 35], 4.5), 57.9, 1.15, 0, 0.6)
mx.add(m.choir([62, 63, 66, 69], 3.5, "ah", voices=4, attack=0.05), 57.9, 0.7, 0, 0.8)
mx.add(m.taiko(0.6, 2.5), 57.9, 1.0, 0, 0.6)

# ---------------- 60.9-70.1: "you will come with me" -> SMOKE
mx.add(m.tremolo_strings([38, 39], 4.0), 60.9, 0.5, 0, 0.4)
mx.add(m.riser(2.0, 120, 3500), 62.8, 0.55, 0, 0.3)
mx.add(m.taiko(0.6, 3.0), 64.8, 1.25, 0, 0.6)
mx.add(m.braam([26, 29, 32, 35], 5.0), 64.8, 1.1, 0, 0.6)
mx.add(m.brass(50, 3.0, 1.4), 64.8, 0.55, 0, 0.5)
mx.add(m.cymbal(4.0), 64.8, 0.65, 0, 0.5)
for k in range(12):
    mx.add(m.taiko(1.0 + k * 0.04, 0.6), 65.9 + k * 0.26, 0.38 + 0.04 * k, (k % 2) * 0.6 - 0.3, 0.3)
mx.add(m.taiko(0.6, 2.5), 69.0, 1.0, 0, 0.6)

# ---------------- 70.1-79.1: what remained
for k, n in enumerate((74, 69, 65, 62, 64, 65, 62)):
    mx.add(m.piano(n, 3.5, 0.55), 70.6 + k * 1.1, 0.6, 0, 0.7)
mx.add(m.bowed([(62, 2.0), (65, 1.5), (64, 1.5), (62, 3.0)], "violin", vib=0.01, attack=0.6), 74.5, 0.3, 0.1, 0.7)

# ---------------- 79.1-86: the one who knows
mx.add(m.tanpura(38, 7.5), 79.1, 0.45, 0, 0.3)
mx.add(m.voice([(50, 2.0), (52, 1.0), (53, 2.0), (50, 2.5)], "mm", male=True), 79.4, 0.55, 0, 0.6)
mx.add(m.organ([38, 45, 50], 7.0), 79.1, 0.3, 0, 0.5)
mx.add(m.bell(587.3, 4.0), 82.0, 0.35, -0.3, 0.7)
mx.add(m.bell(440.0, 4.0), 85.0, 0.35, 0.3, 0.7)

# ---------------- 86-90: end card
mx.add(m.braam([26, 33, 38], 4.0), 86.0, 1.0, 0, 0.6)
mx.add(m.taiko(0.7, 2.5), 86.0, 1.0, 0, 0.6)
mx.add(m.bell(293.7, 4.0), 86.0, 0.5, 0, 0.8)

out = mx.render(tail=3.0, drive=1.3, fade_out=1.5)[:, : int(DUR * SR)]
with wave.open(os.path.join(HERE, "ep01_score.wav"), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
print("wrote ep01_score.wav")
