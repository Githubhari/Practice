"""RAKTAASUR - villain theme (original, ~92 s). His love, his loss to human cruelty, his rage, his war.

The same melody tells the whole story: first as his lover's tender song (D minor), then broken on a low cello
when humans take her from him, then twisted into a war riff in D Phrygian dominant.
   0-10   Before: drone, wind, her voice humming far away
  10-30   Love (72 bpm): piano + violin + her voice, warm                       Dm Bb F C Dm A
  30-40   The loss: a brutal hit, heartbeat, her melody broken on a low cello, dissonant strings
  40-52   Rage: shankh (conch) war call, tremolo strings, accelerating taiko, riser
  52-79   War (140 bpm, 16 bars): nagara + taiko + distorted 808 riff, 'HA!' chants, brass + choir play her
          melody in the dark mode - warrior and cruel
  79-92   After: silence, her humming alone, one last taiko + low braam: his heart goes cold
Usage: python raktaasur_theme.py -> raktaasur_theme.wav/.mp3
"""
import os
import subprocess
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR, TAU = m.SR, m.TAU
DUR = 92.0
mx = m.Mix(DUR + 1.5)


# ---------------------------------------------------------------- war instruments
def shankh(d=2.6, f0=146.8):
    tt = m.tl(d)
    bend = 2 ** ((-1.2 * np.exp(-tt * 6)) / 12)
    f = f0 * bend * (1 + 0.006 * np.sin(TAU * 4.5 * tt) * np.clip(tt - 0.4, 0, 1))
    body = m.lowpass(m.saw(f, tt), 2200)
    breath = m.bandpass(m.noise(d), 1300, 2.0) * 0.35
    env = np.minimum(1, tt / 0.35) ** 1.5 * np.clip((d - tt) / 0.8, 0, 1)
    return np.tanh((body + breath) * env * 1.8) * 0.7


def nagara(pitch=1.0, d=1.4):
    tt = m.tl(d)
    f = (46 + 70 * np.exp(-tt * 9)) * pitch
    body = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt * 2.8)
    slap = m.lowpass(m.noise(d), 1500) * np.exp(-tt * 35) * 0.8
    return np.tanh((body + slap) * 2.0)


def dist808(n, d):
    s = m.sub808(n, d)
    return m.lowpass(np.tanh(s * 4.0), 3500) * 0.6 + s * 0.4


# ---------------------------------------------------------------- her melody (beats)
HER = [(69, 1), (72, 1), (74, 1.5), (77, .5), (76, 1), (74, 1), (72, 1), (74, 1),
       (69, 1.5), (67, .5), (65, 1), (64, 1), (65, 1.5), (67, .5), (69, 2)]          # 16 beats


def secs(mel, b):
    return [(n, d * b) for n, d in mel]


# ---------------- 0-10 before
mx.add(m.tanpura(38, 10.5), 0.0, 0.3, 0, 0.3)
mx.add(m.bowed([(26, 10.5)], "cello", attack=3.0), 0.0, 0.35, 0, 0.5)
mx.add(m.lowpass(m.noise(10.5), 500) * np.minimum(1, m.tl(10.5) / 3) * 0.25, 0.0, 0.5, 0, 0.2)       # wind
mx.add(m.voice(secs(HER[:8], 0.62), "oo"), 2.0, 0.28, 0.3, 1.0)                                           # far away

# ---------------- 10-30 love (72 bpm)
B1 = 60 / 72
BAR1 = 4 * B1
CH = {"Dm": [50, 53, 57], "Bb": [46, 50, 53], "F": [48, 53, 57], "C": [48, 52, 55], "A": [49, 52, 57]}
for k, c in enumerate(["Dm", "Bb", "F", "C", "Dm", "A"]):
    t = 10.0 + k * BAR1
    arp = [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][1] + 24]
    for j in range(8):
        mx.add(m.piano(arp[[0, 1, 2, 3, 2, 1, 2, 1][j]], 2.4, 0.42), t + j * B1 / 2, 0.32, 0.2 if j % 2 else -0.2, 0.6)
    mx.add(m.bowed([(CH[c][0] - 12, BAR1 + 0.2)], "cello", attack=0.8), t, 0.3, -0.15, 0.5)
mx.add(m.bowed(secs(HER, B1), "violin", vib=0.011, attack=0.4), 10.2, 0.42, 0.15, 0.7)
mx.add(m.voice(secs(HER[8:], B1), "ah"), 10.2 + 8 * B1, 0.3, -0.15, 0.8)
mx.add(m.santoor(81, 2.0, 0.5), 10.2, 0.25, 0.4, 0.7)
mx.add(m.santoor(86, 2.0, 0.5), 23.5, 0.22, -0.4, 0.7)

# ---------------- 30-40 the loss
mx.add(m.taiko(0.55, 3.0), 30.0, 1.25, 0, 0.6)
mx.add(m.braam([26, 27, 30, 33], 5.0), 30.0, 1.1, 0, 0.6)
mx.add(m.choir([62, 63, 66, 69], 3.0, "ah", voices=5, attack=0.03), 30.0, 0.75, 0, 0.9)       # a cry
mx.add(m.cymbal(3.5), 30.0, 0.5, 0, 0.5)
for k in range(7):
    mx.add(m.heartbeat(), 31.5 + k * (0.95 + 0.08 * k), 0.85, 0, 0.1)                              # slowing heartbeat
mx.add(m.bowed([(n - 24 if n else None, d) for n, d in secs(HER[:6], 1.15)], "cello", vib=0.014, attack=0.6), 32.5, 0.5, 0, 0.6)
mx.add(m.bowed([(81, 7.0)], "violin", vib=0.002, attack=1.5), 33.0, 0.18, -0.3, 0.7)
mx.add(m.bowed([(82, 7.0)], "violin", vib=0.002, attack=1.5), 33.0, 0.16, 0.3, 0.7)

# ---------------- 40-52 rage rising
mx.add(shankh(2.8), 40.0, 0.75, 0, 0.6)
mx.add(shankh(3.2, 155.6), 44.6, 0.75, 0, 0.6)
mx.add(m.tremolo_strings([38, 39], 12.0), 40.0, 0.42, 0, 0.4)
t, gap = 41.0, 0.9
while t < 51.6:
    mx.add(m.taiko(1.0, 0.8), t, 0.25 + 0.5 * (t - 41) / 10.6, (int(t * 7) % 2) * 0.4 - 0.2, 0.3)
    t += gap
    gap = max(0.21, gap * 0.9)
mx.add(m.riser(3.4, 150, 4500), 48.6, 0.5, 0, 0.3)
mx.add(m.chant_hey(43, 8), 51.55, 0.8, 0, 0.4)

# ---------------- 52-79.4 war (140 bpm, 16 bars, D Phrygian dominant)
B2 = 60 / 140
BAR2 = 4 * B2
T_WAR = 52.0
RIFF = [38, 38, 39, 38, 42, 43, 42, 39]
mx.add(m.taiko(0.6, 3.0), T_WAR, 1.2, 0, 0.6)
mx.add(m.braam([26, 33, 38], 4.0), T_WAR, 1.0, 0, 0.6)
mx.add(m.cymbal(3.0), T_WAR, 0.5, 0, 0.5)
for bar in range(16):
    t0 = T_WAR + bar * BAR2
    for j, n in enumerate(RIFF):                                      # the riff in eighths
        tt = t0 + j * B2 / 2
        mx.add(dist808(n, B2 / 2 * 0.95), tt, 0.45, 0, 0.1)
        mx.add(m.strings_stacc(n + 12, 0.15), tt, 0.3, 0.25 if j % 2 else -0.25, 0.3)
    mx.add(nagara(1.0), t0, 0.85, 0, 0.3)
    mx.add(nagara(1.15), t0 + 2 * B2, 0.7, 0, 0.3)
    mx.add(m.taiko(0.85, 1.0), t0 + 1.5 * B2, 0.5, -0.2, 0.3)
    mx.add(m.taiko(0.9, 1.0), t0 + 3.5 * B2, 0.5, 0.2, 0.3)
    for b in (1, 3):
        mx.add(m.dhol_slap(0.15), t0 + b * B2, 0.3, 0.3 if b == 1 else -0.3, 0.2)
    if bar % 4 == 3:
        mx.add(m.chant_hey(43, 8), t0 + 3 * B2, 0.75, 0, 0.4)
        mx.add(m.chant_hey(45, 8), t0 + 3.5 * B2, 0.7, 0, 0.4)
    if bar in (0, 8):
        mx.add(m.cymbal(2.5), t0, 0.4, 0, 0.5)
# her melody, twisted into the dark mode, on brass + choir (bars 4-11), then higher for the climax (12-15)
DARK = [(74, 1), (75, 1), (78, 1.5), (79, .5), (78, 1), (75, 1), (74, 1), (75, 1),
        (74, 1.5), (72, .5), (70, 1), (69, 1), (70, 1.5), (72, .5), (74, 2)]
t_mel = T_WAR + 4 * BAR2
for n, d in DARK:
    if n:
        mx.add(m.brass(n - 12, d * B2 * 0.95, 1.3), t_mel, 0.55, -0.15, 0.5)
        mx.add(m.brass(n - 24, d * B2 * 0.95, 1.0), t_mel, 0.42, 0.15, 0.5)
    t_mel += d * B2
mx.add(m.choir([62, 66, 69], 8 * BAR2, "ah", voices=5, attack=0.3), T_WAR + 4 * BAR2, 0.45, 0, 0.8)
mx.add(m.bowed(secs(DARK, B2), "violin", vib=0.01, attack=0.1), T_WAR + 12 * BAR2, 0.45, 0.1, 0.6)
mx.add(m.choir([62, 66, 69, 74], 4 * BAR2, "ah", voices=5, attack=0.1), T_WAR + 12 * BAR2, 0.55, 0, 0.8)
mx.add(m.riser(2.5, 200, 5000), T_WAR + 16 * BAR2 - 2.5, 0.4, 0, 0.3)

# ---------------- 79.4-92 after: only her voice remains
T_END = T_WAR + 16 * BAR2 + 0.5
mx.add(m.tanpura(38, 12.0), T_END, 0.22, 0, 0.3)
mx.add(m.voice(secs(HER[:8], 0.7), "oo"), T_END + 0.4, 0.35, 0.2, 1.0)
mx.add(m.taiko(0.5, 3.0), 89.0, 1.0, 0, 0.6)
mx.add(m.braam([26, 27], 3.0), 89.0, 0.9, 0, 0.6)

out = mx.render(tail=3.0, drive=1.25, fade_out=2.0)[:, : int(DUR * SR)]
out = np.nan_to_num(out)
wav = os.path.join(HERE, "raktaasur_theme.wav")
with wave.open(wav, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", os.path.join(HERE, "raktaasur_theme.mp3")], check=True)
print(f"wrote raktaasur_theme ({DUR} s); war ends at {T_WAR + 16 * BAR2:.1f}")
