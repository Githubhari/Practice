"""THE HIDDEN PRINCE - Episode 2 'The Last Lullaby' score (original, 147.7 s), cut to ep02_edit/edit_ep02.py.

  0.0  violent opening hit (demon world)          13   crowning: dark royal brass        21   Raktaasur: cello + timpani
 29.4  the light: santoor shimmer, rising choir    39.5 pregnant: Nila's love theme       49.4 dream: tanpura, male hum, bells
 59.1  vision: dissonant hits, 64.0 white flash    64.5 horror: heartbeat                 69.0 escape: running drums
 78.5  forest: drums + pleading violin, softens    87.95 the door: swell, 92.5 shout      97.15 UNIVERSE: D major, huge choir, bells
106.35 earth: bansuri + temple bells               115.75 birth: build -> 121.2 first cry  125.15 lullaby: voice + piano, 131 death
133.95 'Find them': drone, heartbeat, 142 eyes flare: braam + taiko       143.15 end card hit, fade
Usage: python ep02_score.py -> ep02_score.wav
"""
import os
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR = m.SR
DUR = 147.65
mx = m.Mix(DUR + 2)


def hit(t, big=1.0):
    mx.add(m.taiko(0.6, 3.0), t, 1.2 * big, 0, 0.6)
    mx.add(m.braam([26, 29, 33, 36], 5.0), t, 1.05 * big, 0, 0.6)
    mx.add(m.cymbal(3.5), t, 0.5 * big, 0, 0.5)


# ---------------- 0-29.4 demon world
hit(0.0, 1.1)
mx.add(m.choir([50, 53, 57, 60], 4.5, "ah", voices=4, attack=0.05), 0.0, 0.7, 0, 0.8)
mx.add(m.tanpura(38, 29.0), 0.5, 0.25, 0, 0.3)
mx.add(m.bowed([(26, 13.0)], "cello", attack=2.0), 2.0, 0.45, -0.2, 0.4)
mx.add(m.bowed([(33, 13.0)], "cello", attack=2.5), 2.0, 0.3, 0.2, 0.4)
for k in range(10):                                               # slow dark march
    mx.add(m.timpani(38 if k % 4 else 33, 1.2), 3.0 + k * 1.0, 0.35, 0, 0.3)
mx.add(m.brass(38, 2.6), 13.0, 0.5, -0.2, 0.4)                    # crowning
mx.add(m.brass(41, 2.4), 15.6, 0.5, 0.2, 0.4)
mx.add(m.brass(45, 3.5), 18.0, 0.45, 0, 0.4)
mx.add(m.choir([38, 45, 50], 9.0, "oo", voices=4, attack=1.5), 12.5, 0.45, 0, 0.6)
mx.add(m.bowed([(26, 8.5)], "cello", attack=1.0), 21.0, 0.5, 0, 0.4)  # Raktaasur
mx.add(m.braam([26, 29], 3.0), 21.0, 0.7, 0, 0.5)
mx.add(m.riser(3.0, 150, 2500), 26.5, 0.35, 0, 0.3)

# ---------------- 29.4-39.5 the light
for k, n in enumerate([62, 65, 69, 74, 77, 81, 74, 69, 65, 69, 74, 77, 81, 86]):
    mx.add(m.santoor(n, 2.0, 0.55), 30.0 + k * 0.42, 0.4, 0.4 if k % 2 else -0.4, 0.6)
mx.add(m.choir([62, 69, 74], 8.0, "oo", voices=4, attack=2.5), 30.0, 0.55, 0, 0.8)
mx.add(m.bell(1174.7, 4.0), 33.0, 0.3, 0.3, 0.8)
mx.add(m.cymbal_swell(2.5), 31.0, 0.4, 0, 0.5)

# ---------------- 39.5-49.4 pregnant: Nila's love theme
mx.add(m.tanpura(50, 10.0), 39.5, 0.3, 0, 0.3)
mel = [74, 72, 74, 77, 76, 74, 72, 69, 70, 72, 74]
for k, n in enumerate(mel):
    mx.add(m.santoor(n, 2.0, 0.55), 39.8 + k * 0.7, 0.4, 0.3 if k % 2 else -0.3, 0.5)
for k, n in enumerate((50, 46, 48)):
    mx.add(m.piano(n, 4.0, 0.5), 39.6 + k * 3.3, 0.45, 0, 0.5)
mx.add(m.bowed([(69, 1.4), (72, 0.8), (74, 2.2), (77, 1.2), (76, 1.0), (74, 2.6)], "violin", vib=0.009), 41.5, 0.38, 0.15, 0.6)

# ---------------- 49.4-59.1 Guru's dream
mx.add(m.tanpura(38, 9.8), 49.4, 0.45, 0, 0.3)
mx.add(m.voice([(50, 2.0), (52, 1.0), (53, 2.0), (50, 3.0)], "mm", male=True), 49.8, 0.55, 0, 0.6)
mx.add(m.organ([38, 45, 50, 57], 9.5), 49.4, 0.3, 0, 0.5)
for k, f in enumerate((587.3, 880.0, 740.0, 587.3)):
    mx.add(m.bell(f, 4.0), 50.0 + k * 2.2, 0.3, (k % 2) * 0.6 - 0.3, 0.8)
mx.add(m.riser(2.0, 200, 4000), 57.2, 0.5, 0, 0.3)

# ---------------- 59.1-69.0 vision + horror
hit(59.1, 1.0)
mx.add(m.choir([62, 63, 66, 69], 4.5, "ah", voices=4, attack=0.05), 59.1, 0.7, 0, 0.8)
mx.add(m.bowed([(81, 5.0)], "violin", vib=0.002, attack=0.3), 59.2, 0.3, -0.3, 0.6)
mx.add(m.bowed([(82, 5.0)], "violin", vib=0.002, attack=0.3), 59.2, 0.25, 0.3, 0.6)
mx.add(m.taiko(0.8, 1.5), 61.0, 0.8, -0.3, 0.4)
mx.add(m.taiko(0.7, 1.5), 62.4, 0.9, 0.3, 0.4)
mx.add(m.braam([26, 27, 33], 3.5), 64.0, 1.1, 0, 0.6)             # white flash
for k in range(5):
    mx.add(m.heartbeat(), 64.6 + k * 0.85, 0.9, 0, 0.1)

# ---------------- 69.0-88 escape + forest: running drums
for k in range(64):
    t = 69.0 + k * 0.3
    if t > 86.5:
        break
    mx.add(m.taiko(1.1 if k % 2 else 0.9, 0.6), t, 0.35 + 0.25 * (k % 4 == 0), (k % 2) * 0.5 - 0.25, 0.3)
    if k % 2:
        mx.add(m.dhol_slap(), t + 0.15, 0.25, 0.3, 0.2)
mx.add(m.tremolo_strings([38, 41], 9.0), 69.0, 0.5, 0, 0.4)
mx.add(m.tremolo_strings([36, 40], 9.5), 78.5, 0.5, 0, 0.4)
mx.add(m.bowed([(74, 1.5), (72, 1.0), (70, 2.0), (69, 3.0), (72, 1.5), (74, 3.5)], "violin", vib=0.01), 79.0, 0.38, 0.1, 0.6)
mx.add(m.choir([50, 57, 62], 5.0, "oo", voices=3, attack=2.0), 83.5, 0.4, 0, 0.7)   # she sees the light

# ---------------- 87.95-97.15 the door
mx.add(m.bowed([(38, 9.0)], "cello", attack=1.5), 88.0, 0.45, 0, 0.4)
mx.add(m.riser(3.5, 150, 2500), 89.0, 0.4, 0, 0.3)
mx.add(m.timpani(38, 2.0), 92.5, 0.6, 0, 0.4)
mx.add(m.piano(62, 4.0, 0.5), 94.0, 0.4, 0, 0.6)
mx.add(m.piano(57, 4.0, 0.5), 95.2, 0.4, 0, 0.6)

# ---------------- 97.15-106.35 THE UNIVERSE (D major lift)
mx.add(m.cymbal_swell(2.0), 95.2, 0.5, 0, 0.5)
mx.add(m.choir([50, 54, 57, 62, 66], 9.5, "ah", voices=5, attack=1.2), 97.2, 0.85, 0, 0.9)
mx.add(m.organ([38, 45, 50, 54], 9.5), 97.2, 0.35, 0, 0.6)
for k in range(20):
    n = [74, 78, 81, 86][k % 4] + (12 if k > 14 else 0)
    mx.add(m.santoor(n, 2.0, 0.5), 97.6 + k * 0.42, 0.35, 0.5 if k % 2 else -0.5, 0.7)
for k, f in enumerate((587.3, 740.0, 880.0, 1174.7)):
    mx.add(m.bell(f, 4.5), 98.5 + k * 1.8, 0.35, (k % 2) * 0.6 - 0.3, 0.9)
mx.add(m.brass(50, 4.0, 1.2), 102.0, 0.45, 0, 0.5)

# ---------------- 106.35-115.75 the earth celebrates
mx.add(m.tanpura(50, 9.5), 106.4, 0.35, 0, 0.3)
mx.add(m.bansuri([(74, 0.8), (76, 0.4), (78, 1.2), (81, 0.8), (78, 0.6), (76, 0.6), (74, 1.6), (71, 0.8), (74, 2.2)], vib=0.014),
       106.8, 0.45, 0.1, 0.6)
for k in range(8):
    mx.add(m.bell(880.0 if k % 2 else 1174.7, 2.5), 107.5 + k * 0.9, 0.18, (k % 2) * 0.8 - 0.4, 0.7)
mx.add(m.choir([50, 54, 57], 9.0, "oo", voices=3, attack=2.0), 106.4, 0.4, 0, 0.7)

# ---------------- 115.75-125.15 the birth
mx.add(m.tremolo_strings([50, 54], 5.5), 115.8, 0.45, 0, 0.4)
mx.add(m.riser(5.0, 120, 3000), 116.2, 0.45, 0, 0.3)
mx.add(m.choir([50, 54, 57, 62, 66], 6.0, "ah", voices=5, attack=0.08), 121.2, 0.9, 0, 0.9)   # first cry
mx.add(m.brass(50, 4.0, 1.4), 121.2, 0.55, 0, 0.5)
mx.add(m.timpani(38, 2.5), 121.2, 0.7, 0, 0.5)
mx.add(m.bell(1174.7, 4.0), 121.4, 0.4, 0, 0.9)

# ---------------- 125.15-133.95 the last lullaby -> death
for k, n in enumerate((62, 66, 69, 66, 62, 66, 69, 74)):
    mx.add(m.piano(n, 3.0, 0.4), 125.3 + k * 0.75, 0.4, 0, 0.6)
mx.add(m.voice([(74, 1.0), (72, 0.6), (69, 1.4), (72, 0.8), (74, 1.8)], "mm"), 126.0, 0.3, 0, 0.7)   # lullaby hum
mx.add(m.bowed([(69, 2.0), (67, 1.2), (65, 1.6), (62, 3.5)], "violin", vib=0.012, attack=0.8), 130.5, 0.45, 0, 0.7)
mx.add(m.piano(50, 5.0, 0.45), 131.5, 0.45, 0, 0.7)

# ---------------- 133.95-143.15 'Find them.'
mx.add(m.bowed([(26, 9.0)], "cello", attack=2.0), 134.2, 0.55, -0.2, 0.4)
mx.add(m.bowed([(27, 9.0)], "cello", attack=2.5), 134.2, 0.35, 0.2, 0.4)
for k in range(6):
    mx.add(m.heartbeat(), 136.5 + k * 0.85 * (1 - k * 0.05), 0.85, 0, 0.1)
mx.add(m.riser(2.6, 150, 4500), 139.6, 0.65, 0, 0.3)
hit(142.2, 1.2)
mx.add(m.choir([62, 63, 66, 69], 3.0, "ah", voices=4, attack=0.05), 142.2, 0.75, 0, 0.8)

# ---------------- 143.15 end card
mx.add(m.taiko(0.7, 2.5), 143.6, 0.9, 0, 0.6)
mx.add(m.bell(293.7, 4.0), 143.6, 0.5, 0, 0.8)

out = mx.render(tail=3.0, drive=1.3, fade_out=1.5)[:, : int(DUR * SR)]
with wave.open(os.path.join(HERE, "ep02_score.wav"), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
print("wrote ep02_score.wav")
