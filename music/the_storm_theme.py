"""THE STORM - Son vs Father, Chapter 1 score (original, 53 s, D minor).

Cue map (seconds) locked to son_vs_father/ch01_the_storm/render.py:
 0  rain + thunder + heartbeat, low cello drone          | 5  title hit (taiko + braam)
 9  Nila's theme: santoor + violin + female aalaap        | 17 lamps die: tremolo cellos + riser
22  he arrives: braam, timpani march, low brass, choir    | 30 eyes: heartbeat, dissonant violin, hit at 32
35  TAKEN: taiko roll, choir cluster, brass, cymbal       | 40 silence, rain, lone piano
44  the Guru: tanpura, male hum, bells, organ             | 50 final braam + bell
Usage: python the_storm_theme.py  -> the_storm_theme.wav / .mp3
"""
import os
import subprocess
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR = m.SR
DUR = 53.0
BPM = 90
B = 60 / BPM
mx = m.Mix(DUR + 1.5)
THUNDER = [0.8, 2.2, 5.0, 22.0, 35.0]


def thunder(d=3.5, crack=True):
    tt = m.tl(d)
    rum = m.lowpass(m.noise(d), 140, 2) * (np.minimum(1, tt / 0.15) * np.exp(-tt * 1.1)) * 6
    rum *= 1 + 0.5 * np.sin(2 * np.pi * 3.1 * tt) * np.exp(-tt)
    if crack:
        rum += m.highpass(m.noise(d), 1200) * np.exp(-tt * 9) * 0.9
    return np.tanh(rum)


def rain(d):
    n = m.noise(d)
    return m.bandpass(m.highpass(n, 900), 3500, 0.6) * 0.5 + m.lowpass(n, 400) * 0.15


# ------------------------------------------------------------------ ambience
r = rain(DUR + 1)
env = np.ones(len(r))
t = np.arange(len(r)) / SR
env *= np.where((t > 9) & (t < 17), 0.35, 1.0)                  # palace: quieter rain
mx.add(r * env, 0, 0.22, 0, verb=0.1)
for tt in THUNDER:
    mx.add(thunder(), tt - 0.05, 0.9 if tt != 35 else 1.2, 0.0, verb=0.4)

# ------------------------------------------------------------------ 0-9 hook + title
mx.add(m.bowed([(26, 9.0)], "cello", attack=1.5), 0, 0.5, -0.2, 0.4)
mx.add(m.bowed([(33, 9.0)], "cello", attack=2.0), 0, 0.3, 0.2, 0.4)
for k in range(5):
    mx.add(m.heartbeat(), 0.2 + k * 0.95, 0.9, 0, 0.1)
mx.add(m.cymbal_swell(1.5), 3.5, 0.6, 0, 0.3)
mx.add(m.taiko(0.8, 2.5), 5.0, 1.0, 0, 0.5)
mx.add(m.braam([38, 41, 45], 4.0), 5.0, 0.9, 0, 0.5)
mx.add(m.choir([50, 53, 57], 4.0, "ah", attack=0.1), 5.0, 0.5, 0, 0.6)
mx.add(m.timpani(38, 2.0), 7.6, 0.6, 0, 0.4)

# ------------------------------------------------------------------ 9-17 Nila's theme (light, but in minor)
mx.add(m.tanpura(50, 8.5), 9.0, 0.35, 0, 0.3)
mel = [74, 72, 74, 77, 76, 74, 72, 69]
for k, n in enumerate(mel):
    mx.add(m.santoor(n, 2.0, 0.7), 9.2 + k * B, 0.55, 0.3 if k % 2 else -0.3, 0.5)
mx.add(m.bowed([(69, 1.3), (72, 0.7), (74, 2.0), (77, 1.0), (76, 1.0), (74, 2.0)], "violin", vib=0.009),
       11.5, 0.45, 0.15, 0.6)
mx.add(m.voice([(74, 1.2), (76, 0.6), (77, 1.6), (76, 0.8), (74, 1.8)], "ah"), 12.3, 0.4, -0.1, 0.7)
mx.add(m.piano(50, 4.0, 0.6), 9.0, 0.5, 0, 0.4)
mx.add(m.piano(46, 4.0, 0.6), 13.0, 0.5, 0, 0.4)

# ------------------------------------------------------------------ 17-22 lamps die, dread grows
mx.add(m.tremolo_strings([38, 39], 5.2), 17.0, 0.7, 0, 0.4)
mx.add(m.bowed([(75, 5.0)], "violin", vib=0.004, attack=1.5), 17.0, 0.25, 0.4, 0.6)
mx.add(m.riser(5.0, 120, 3000), 17.0, 0.5, 0, 0.3)
for k in range(5):
    mx.add(m.heartbeat(), 17.4 + k * 0.9 * (1 - k * 0.08), 0.8, 0, 0.1)

# ------------------------------------------------------------------ 22-30 he arrives
mx.add(m.braam([26, 29, 33], 5.0), 22.0, 1.0, 0, 0.5)
mx.add(m.taiko(0.7, 2.5), 22.0, 1.0, 0, 0.5)
mx.add(m.cymbal(3.0), 22.0, 0.5, 0, 0.4)
for k in range(12):
    tb = 23.0 + k * B * 0.5 * 1.33
    if tb < 30:
        mx.add(m.timpani(38 if k % 4 else 33, 1.0), tb, 0.55, 0, 0.3)
mx.add(m.brass(38, 2.5), 23.3, 0.5, -0.2, 0.4)
mx.add(m.brass(39, 2.3), 26.0, 0.55, 0.2, 0.4)
mx.add(m.choir([38, 45, 50], 7.0, "oo", voices=4, attack=1.5), 23.0, 0.6, 0, 0.6)
mx.add(m.braam([38, 41, 44], 4.0), 25.4, 0.9, 0, 0.5)          # name reveal
mx.add(m.choir([62, 65, 68], 3.0, "ah", attack=0.05), 25.4, 0.5, 0, 0.6)

# ------------------------------------------------------------------ 30-35 his eyes
for k in range(5):
    mx.add(m.heartbeat(), 30.0 + k * 0.85, 1.0, 0, 0.1)
mx.add(m.bowed([(81, 5.0)], "violin", vib=0.002, attack=0.8), 30.0, 0.3, -0.3, 0.6)
mx.add(m.bowed([(82, 5.0)], "violin", vib=0.002, attack=0.8), 30.0, 0.25, 0.3, 0.6)
mx.add(m.braam([26, 27], 3.0), 32.0, 1.0, 0, 0.5)
mx.add(m.riser(2.8, 150, 4000), 32.2, 0.7, 0, 0.3)

# ------------------------------------------------------------------ 35-40 TAKEN
mx.add(m.taiko(0.6, 3.0), 35.0, 1.2, 0, 0.6)
mx.add(m.braam([26, 29, 32, 35], 5.0), 35.0, 1.1, 0, 0.6)
mx.add(m.choir([62, 63, 66, 69], 4.5, "ah", voices=4, attack=0.05), 35.0, 0.8, 0, 0.8)
mx.add(m.brass(50, 3.0, 1.4), 35.0, 0.6, 0, 0.5)
mx.add(m.cymbal(4.0), 35.0, 0.7, 0, 0.5)
for k in range(10):
    mx.add(m.taiko(1.0 + k * 0.04, 0.6), 36.2 + k * 0.28, 0.4 + 0.05 * k, (k % 2) * 0.6 - 0.3, 0.3)
mx.add(m.taiko(0.6, 2.5), 39.0, 1.0, 0, 0.6)

# ------------------------------------------------------------------ 40-44 what remained
for k, n in enumerate((74, 69, 65, 62)):
    mx.add(m.piano(n, 3.5, 0.55), 40.6 + k * 0.9, 0.6, 0, 0.7)

# ------------------------------------------------------------------ 44-53 the one who knows
mx.add(m.tanpura(38, 9.0), 44.0, 0.45, 0, 0.3)
mx.add(m.voice([(50, 2.0), (52, 1.0), (53, 2.0), (50, 3.0)], "mm", male=True), 44.5, 0.6, 0, 0.6)
mx.add(m.organ([38, 45, 50], 6.0), 44.0, 0.35, 0, 0.5)
mx.add(m.bell(587.3, 4.0), 44.0, 0.35, -0.3, 0.7)
mx.add(m.bell(440.0, 4.0), 47.2, 0.35, 0.3, 0.7)
mx.add(m.braam([26, 33, 38], 4.0), 50.0, 1.0, 0, 0.6)
mx.add(m.taiko(0.7, 2.5), 50.0, 1.0, 0, 0.6)
mx.add(m.bell(293.7, 4.0), 50.0, 0.5, 0, 0.8)

out = mx.render(tail=3.0, drive=1.3, fade_out=1.2)[:, : int(DUR * SR)]
wav = os.path.join(HERE, "the_storm_theme.wav")
with wave.open(wav, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k",
                os.path.join(HERE, "the_storm_theme.mp3")], check=True)
print("wrote", wav)
