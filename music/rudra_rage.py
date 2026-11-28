"""RUDRA - Andhakaar's rage theme (original, ~90 s, 140 bpm, D Phrygian dominant).

Feel learned from the references (Salaar 'Deva' sparse brutal hits, WKKB relentless D minor,
Baahubali royal power, KGF emotional break) - no melody copied. Unique elements: shankh (conch)
war-call, raga-Bhairav-like Phrygian-dominant riff, nagara + dhol + distorted 808, 'HA!' chants,
glitch-stutter break, and a semitone key lift for the final drop.
Usage: python rudra_rage.py
"""
import os
import subprocess
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR, TAU = m.SR, m.TAU
BPM = 140
B = 60 / BPM
BAR = 4 * B
S16 = B / 4
INTRO, BUILD, DROP1, BRK, DROP2, BREAKDOWN, FINAL, ENDING = 4, 8, 8, 4, 8, 4, 10, 4
T = {}
acc = 0.0
for name, bars in (("intro", INTRO), ("build", BUILD), ("drop1", DROP1), ("brk", BRK), ("drop2", DROP2),
                   ("breakdown", BREAKDOWN), ("final", FINAL), ("ending", ENDING)):
    T[name] = acc
    acc += bars * BAR
DUR = acc + 5.0
mx = m.Mix(DUR)


# ---------------------------------------------------------------- new instruments
def shankh(d=2.6, f0=233.0):
    """Conch-shell war call: bends up into the note, breathy, slow vibrato, long swell."""
    tt = m.tl(d)
    bend = 2 ** ((-1.2 * np.exp(-tt * 6)) / 12)
    f = f0 * bend * (1 + 0.006 * np.sin(TAU * 4.5 * tt) * np.clip(tt - 0.4, 0, 1))
    body = m.lowpass(m.saw(f, tt), 2200)
    breath = m.bandpass(m.noise(d), 1300, 2.0) * 0.35
    env = np.minimum(1, tt / 0.35) ** 1.5 * np.clip((d - tt) / 0.8, 0, 1)
    return np.tanh((body + breath) * env * 1.8) * 0.7


def nagara(pitch=1.0, d=1.6):
    tt = m.tl(d)
    f = (46 + 70 * np.exp(-tt * 9)) * pitch
    body = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt * 2.8)
    ring = 0.25 * np.sin(TAU * f * 2.4 * tt) * np.exp(-tt * 5)
    slap = m.lowpass(m.noise(d), 1500) * np.exp(-tt * 35) * 0.8
    return np.tanh((body + ring + slap) * 2.0)


def dist808(n, d, glide_to=None):
    s = m.sub808(n, d, glide_to)
    return m.lowpass(np.tanh(s * 4.0), 3500) * 0.6 + s * 0.4


def ha(pitch=43, voices=8):
    return m.chant_hey(pitch, voices)


def stutter(sig, slice_s, repeats, gap_shrink=0.85):
    """Glitch: repeat the first slice of a sound with shrinking gaps."""
    sl = sig[: int(slice_s * SR)] * np.hanning(int(slice_s * SR)) ** 0.2
    out = np.zeros(int(slice_s * SR * repeats * 1.2) + len(sig))
    pos, gap = 0, slice_s
    for _ in range(repeats):
        i = int(pos * SR)
        out[i:i + len(sl)] += sl
        pos += gap
        gap *= gap_shrink
    i = int(pos * SR)
    out[i:i + len(sig)] += sig[: len(out) - i]
    return out


# ---------------------------------------------------------------- material
RIFF_A = [38, 38, 39, 38, 42, 38, 43, 42]
RIFF_B = [38, 38, 39, 38, 45, 43, 42, 39]
RAGE = [(62, 1), (63, 0.5), (66, 0.5), (67, 1), (69, 1), (70, 1.5), (69, 0.5), (67, 1), (66, 1),
        (62, 1), (66, 1), (69, 1), (74, 1), (72, 1.5), (70, 0.5), (69, 2)]


def war_bar(t0, shift, big=False):
    """One bar of the rage groove (half-time weight with war rhythm)."""
    root = 38 + shift
    riff = RIFF_A if int(round((t0 - T["drop1"]) / BAR)) % 2 == 0 else RIFF_B
    for k, n in enumerate(riff):                                   # riff on brass stabs + distorted 808
        tb = t0 + k * B / 2
        mx.add(m.brass(n + shift + 12, B / 2 * 0.8, 1.2), tb, 0.32, 0.15, 0.2)
        mx.add(m.brass(n + shift, B / 2 * 0.8, 0.8), tb, 0.22, -0.15, 0.2)
    mx.add(dist808(root - 12, BAR * 0.62), t0, 0.55, 0, 0.0)
    mx.add(dist808(root - 12, BAR * 0.38, glide_to=root - 13), t0 + BAR * 0.62, 0.5, 0, 0.0)
    for bt in (0, 0.75, 1.5, 2, 2.5, 3, 3.5):                       # war rhythm
        mx.add(m.kick() if bt in (0, 1.5, 2.5) else m.taiko(1.2), t0 + bt * B, 0.7 if bt in (0, 2) else 0.45,
               0.2 * (1 if bt % 1 else -1), 0.1)
    mx.add(nagara(1.0), t0, 0.7, 0, 0.2)
    mx.add(m.clap(), t0 + 2 * B, 0.6, 0, 0.3)
    mx.add(ha(43 + shift), t0 + 1 * B, 0.45, -0.2, 0.4)
    mx.add(ha(43 + shift), t0 + 3 * B, 0.55, 0.2, 0.4)
    for e in range(16 if big else 8):
        step = S16 if big else B / 2
        mx.add(m.dhol_slap(), t0 + e * step, 0.12 + 0.08 * (e % 4 == 0), 0.35 * (1 if e % 2 else -1), 0.05)
    mx.add(m.choir([root + 12, root + 19, root + 24], BAR + 0.2, "ah", 4, 0.05), t0, 0.35 + 0.1 * big)
    if big:
        for k in range(16):                                         # 16th string ostinato
            n = [root + 24, root + 24, root + 25, root + 24, root + 28, root + 24, root + 31, root + 28][k % 8]
            mx.add(m.strings_stacc(n, 0.09), t0 + k * S16, 0.16, 0.3 * (1 if k % 2 else -1), 0.2)


def rage_melody(t0, shift, octave=0, gain=0.45):
    tm = t0
    for n, d in RAGE:
        mx.add(m.brass(n + shift + octave, d * B * 0.95, 1.3), tm, gain, 0.05, 0.35)
        mx.add(m.brass(n + shift + octave - 12, d * B * 0.95, 0.9), tm, gain * 0.6, -0.05, 0.35)
        tm += d * B


# ---------------------------------------------------------------- A: intro - the war call
tt = m.tl(T["build"] + BAR)
mx.add(m.lowpass(m.saw(36.7, tt) + m.saw(36.95, tt), 200) * np.minimum(1, tt / 1.0), 0, 0.5, 0, 0.2)
mx.add(shankh(2.8), 0.2, 0.45, -0.1, 0.6)
mx.add(shankh(3.2, 233.0 * 2 ** (1 / 12)), 3.4, 0.45, 0.1, 0.6)
mx.add(m.heartbeat(), 2.6, 0.8, 0, 0.1)
mx.add(m.heartbeat(), 5.6, 0.8, 0, 0.1)
mx.add(nagara(0.8), 3.4, 0.6)

# ---------------------------------------------------------------- B: build
t, step = T["build"], 2 * B
while t < T["drop1"] - 0.1:                                         # accelerating nagara
    mx.add(nagara(1.0 + 0.2 * (t - T["build"]) / (BUILD * BAR)), t, 0.35 + 0.35 * (t - T["build"]) / (BUILD * BAR))
    t += step
    if t > T["build"] + 4 * BAR:
        step = B
    if t > T["build"] + 6 * BAR:
        step = B / 2
    if t > T["build"] + 7 * BAR:
        step = B / 4
mx.add(m.tremolo_strings([38, 45, 50], BUILD * BAR, "cello", 18), T["build"], 0.4, 0, 0.3)
mx.add(m.choir([38, 45, 50, 51], BUILD * BAR, "oh", 4, 3.0), T["build"], 0.35)
tm = T["build"] + 2 * BAR
for n, d in RAGE[:9]:                                              # the theme first appears, slow and low
    mx.add(m.brass(n - 12, d * B * 2 * 0.95, 0.7), tm, 0.35, 0, 0.4)
    tm += d * B * 2
mx.add(m.riser(3 * BAR, 120, 3800), T["drop1"] - 3 * BAR, 0.5)
mx.add(shankh(2.0), T["drop1"] - 2.2, 0.55, 0, 0.6)
for k in range(8):
    mx.add(m.clap(), T["drop1"] - BAR + k * B / 2, 0.12 + 0.06 * k, 0, 0.3)

# ---------------------------------------------------------------- C: drop 1
for impact in ("drop1", "drop2", "final"):
    shift = 1 if impact == "final" else 0
    mx.add(m.braam([26 + shift, 33 + shift, 38 + shift, 39 + shift], 3.5), T[impact], 1.2)
    mx.add(nagara(0.7), T[impact], 1.1)
    mx.add(m.cymbal(4), T[impact], 0.6)
    mx.add(ha(40 + shift, 10), T[impact], 0.8, 0, 0.5)
for b in range(DROP1):
    war_bar(T["drop1"] + b * BAR, 0, False)

# ---------------------------------------------------------------- D: glitch break (half-time, stutters)
for b in range(BRK):
    t0 = T["brk"] + b * BAR
    mx.add(dist808(26, BAR * 0.95), t0, 0.6, 0, 0.0)
    mx.add(m.taiko(0.6), t0, 0.9)
    mx.add(nagara(0.9), t0 + 2 * B, 0.7)
    stab = m.brass(62 + [0, 1, 4, 5][b], B * 1.5, 1.3) + m.brass(50 + [0, 1, 4, 5][b], B * 1.5, 1.0)
    mx.add(stutter(stab, S16 / 2, 6 + 2 * b, 0.8), t0 + B, 0.45, 0.2 * (b % 2 * 2 - 1), 0.3)
    mx.add(ha(43, 6), t0 + 3 * B, 0.5, 0, 0.4)
mx.add(m.riser(2 * BAR, 200, 4000), T["drop2"] - 2 * BAR, 0.45)

# ---------------------------------------------------------------- E: drop 2 (bigger) + rage melody
for b in range(DROP2):
    war_bar(T["drop2"] + b * BAR, 0, True)
rage_melody(T["drop2"], 0, 0, 0.42)
mx.add(shankh(2.2), T["drop2"] + 4 * BAR - 0.1, 0.5, 0, 0.6)

# ---------------------------------------------------------------- F: the emotional breakdown, then silence
tb = T["breakdown"]
mx.add(m.choir([50, 57, 62, 66], BREAKDOWN * BAR - 0.6, "oo", 4, 1.0), tb, 0.45)
mx.add(m.tremolo_strings([38, 45], BREAKDOWN * BAR - 0.6, "cello", 8), tb, 0.3)
mx.add(m.bowed([(74, 1.2), (73, 0.4), (70, 0.8), (69, 1.4), (66, 0.8), (67, 0.6), (62, 1.6)], "cello",
               vib=0.012, attack=0.4), tb + 0.2, 0.55, 0.1, 0.5)
mx.add(m.voice([(74, 1.6), (70, 0.8), (69, 2.4)], "ah", glide=0.18, vib=0.02), tb + 2.5, 0.35, 0, 0.6)
mx.add(m.riser(1.4, 300, 4500), T["final"] - 1.9, 0.5)
mx.add(m.heartbeat(), T["final"] - 1.2, 0.9, 0, 0.1)

# ---------------------------------------------------------------- G: final drop - a semitone higher
for b in range(FINAL):
    war_bar(T["final"] + b * BAR, 1, True)
rage_melody(T["final"], 1, 0, 0.42)
rage_melody(T["final"] + 4 * BAR, 1, 12, 0.36)
mx.add(m.voice([(n + 1 + 12, d * B) for n, d in RAGE[:9]], "ah", glide=0.06, vib=0.02),
       T["final"] + 4 * BAR, 0.3, 0, 0.6)
mx.add(shankh(2.4, 233.0 * 2 ** (1 / 12)), T["final"] + 8 * BAR - 0.2, 0.55, 0, 0.6)

# ---------------------------------------------------------------- H: ending - sparse brutal hits ('Deva' restraint)
te = T["ending"]
for bt in (0, 3, 6, 7, 8.5, 9, 9.5, 10):
    t0 = te + bt * B
    mx.add(nagara(0.7), t0, 1.0)
    mx.add(m.braam([27, 34, 39], 1.4), t0, 0.7)
    mx.add(ha(40, 8), t0, 0.55, 0, 0.4)
mx.add(m.braam([27, 34, 39, 40, 46], 4.5), te + 12 * B, 1.4)
mx.add(m.timpani(27, 3.5, 0.6), te + 12 * B, 1.0)
mx.add(m.cymbal(4.5), te + 12 * B, 0.6)
mx.add(shankh(4.0, 233.0 * 2 ** (1 / 12)), te + 12 * B + 0.3, 0.6, 0, 0.7)
mx.add(dist808(15, 3.5, glide_to=3), te + 12 * B, 0.7, 0, 0.0)

out = mx.render(tail=2.6, drive=1.55, fade_out=3.0)
wav = os.path.join(HERE, "rudra_rage.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "256k",
                os.path.join(HERE, "rudra_rage.mp3")], check=True)
print(" | ".join(f"{k} {v:.1f}s" for k, v in T.items()), f"| end {DUR:.1f}s")
