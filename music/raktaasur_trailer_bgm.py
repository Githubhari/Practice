"""RAKTAASUR trailer BGM (original, 32.3 s): epic build -> dark aura phonk drop on the king's reveal.

Real sampled instruments (FluidR3 GM via fluidsynth: choir, strings, tremolo strings, timpani, taiko, brass, tubular bells,
orchestra hit, drum kit) + synthesized 808 slides, a tuned phonk cowbell, risers and a heartbeat. C# minor.
Cut points (from son_vs_father/trailer_raktaasur/edit_trailer.py): 0 palace | 5.0 gates | 11.0 hall + moon |
15.5 trembling spear | 19.0 THE KING (drop) | 28.8 end card | 32.3 end.
Usage: python raktaasur_trailer_bgm.py -> raktaasur_trailer_bgm.wav
"""
import os
import random
import subprocess
import wave

import mido
import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
SR = 44100
DUR = 32.3
T_GATES, T_HALL, T_SPEAR, T_KING, T_END = 5.0, 11.0, 15.5, 19.0, 28.8
r = random.Random(3)

# ================================================================ orchestral layer (MIDI -> fluidsynth)
TPS = 960                                # ticks per second (tempo fixed at 60 bpm, ticks_per_beat 960)
PROG = {"choir": 52, "strings": 48, "trem": 44, "timp": 47, "taiko": 116, "brass": 61, "bells": 14, "hit": 55, "contra": 43}
ev, chans = {}, {}


def ch(i):
    if i not in chans:
        c = len(chans) + (1 if len(chans) >= 9 else 0)
        chans[i] = c
        ev[c] = []
    return chans[i]


def note(inst, t, n, d, v):
    c = ch(inst)
    ev[c].append((int(t * TPS), "note_on", n, max(1, min(127, v))))
    ev[c].append((int((t + d) * TPS), "note_off", n, 0))


def drum(t, n, v):
    ev.setdefault(9, []).append((int(t * TPS), "note_on", n, max(1, min(127, v))))
    ev[9].append((int((t + 0.1) * TPS), "note_off", n, 0))


Cs = [49, 52, 56]            # C# minor
A = [45, 49, 52]
E = [52, 56, 59]
Gs = [44, 48, 51]
# 0-5 palace: low choir + contrabass, bell toll
for n in (37, 44):
    note("contra", 0, n, 5.0, 70)
for n in (61, 64, 68):
    note("choir", 0.2, n, 4.9, 52)
note("bells", 2.5, 61, 3.0, 80)
note("timp", 0.0, 37, 2.5, 110)
# 5-11 gates: tremolo strings rising, slow taiko, brass swell
note("hit", T_GATES, 61, 1.0, 100)
for k, (n1, n2) in enumerate([(49, 56), (51, 57), (52, 59)]):
    for n in (n1, n2):
        note("trem", T_GATES + k * 2.0, n, 2.0, 70 + k * 10)
for k in range(5):
    note("taiko", T_GATES + 0.6 + k * 1.1, 40, 1.0, 85 + k * 6)
for n in (49, 56, 61):
    note("brass", T_GATES + 3.0, n, 3.0, 75)
# 11-15.5 hall + moon: choir swell, timpani roll
note("hit", T_HALL, 61, 1.0, 105)
for n in (57, 61, 64, 69):
    note("choir", T_HALL, n, 4.5, 85)
for n in (45, 52):
    note("strings", T_HALL, n, 4.5, 85)
t = T_HALL + 1.5
while t < T_SPEAR - 0.1:
    note("timp", t, 37, 0.25, int(50 + 60 * (t - T_HALL) / 4.5))
    t += 0.11
# 15.5-19 spear: everything drops away (synth heartbeat + riser below)
note("hit", T_SPEAR, 56, 0.8, 90)
# 19-28.8 THE KING: choir stabs + brass + big hits
for k in range(4):
    b0 = T_KING + k * 2.45
    chord = [Cs, A, E, Gs][k]
    for n in chord:
        note("choir", b0, n + 12, 0.6, 100)
        note("brass", b0, n, 0.5, 95)
        note("choir", b0 + 1.225, n + 12, 0.4, 80)
note("hit", T_KING, 61, 1.2, 127)
note("timp", T_KING, 37, 2.0, 127)
note("taiko", T_KING, 40, 1.5, 127)
note("hit", T_END, 61, 2.0, 127)
note("timp", T_END, 37, 3.0, 127)
note("taiko", T_END, 38, 2.0, 127)
for n in (61, 64, 68, 73):
    note("choir", T_END, n, 3.4, 105)
for n in (37, 44, 49):
    note("brass", T_END, n, 3.0, 110)
drum(T_END, 49, 120)
# phonk drums during the king (C# minor, 98 bpm, 4 bars of 2.45 s)
B = 2.45 / 4
for k in range(16):
    tb = T_KING + k * B
    if k % 4 == 0:
        drum(tb, 49 if k == 0 else 42, 110 if k == 0 else 70)
    if k % 2 == 1:
        drum(tb, 39, 100)                      # clap on 2 and 4
    for h in range(2):
        drum(tb + h * B / 2, 42, 55 + (h == 0) * 15)
    if k % 8 in (6,):
        for h in range(4):
            drum(tb + h * B / 4, 42, 60)       # hat roll

mid = mido.MidiFile(ticks_per_beat=TPS)
tr0 = mido.MidiTrack()
tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
mid.tracks.append(tr0)
inst_of = {c: i for i, c in chans.items()}
for c, es in sorted(ev.items()):
    tr = mido.MidiTrack()
    if c != 9:
        tr.append(mido.Message("program_change", channel=c, program=PROG[inst_of[c]], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=85, time=0))
    tr.append(mido.Message("control_change", channel=c, control=7, value=110, time=0))
    es.sort(key=lambda e: (e[0], e[1] == "note_on"))
    last = 0
    for tk, typ, n, v in es:
        tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk - last))
        last = tk
    mid.tracks.append(tr)
midp = os.path.join(HERE, "raktaasur_trailer_bgm.mid")
mid.save(midp)
orch_wav = os.path.join(HERE, "_trailer_orch.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", str(SR), "-F", orch_wav, SF2, midp], check=True, capture_output=True)
with wave.open(orch_wav) as f:
    orch = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2).T.astype(np.float32) / 32767
os.remove(orch_wav)

# ================================================================ synth layer (808, phonk cowbell, riser, heartbeat)
mx = m.Mix(DUR + 1)


def cowbell(n, d=0.25):
    tt = m.tl(d)
    f = float(m.note(n))
    sq = lambda fr: np.sign(np.sin(2 * np.pi * fr * tt))  # noqa: E731
    s = m.bandpass(sq(f) + 0.7 * sq(f * 1.48), f * 1.2, 1.5)
    return np.tanh(s * 2.5) * np.exp(-tt * 9) * 0.45


mx.add(m.lowpass(m.noise(5.2), 300) * np.minimum(1, m.tl(5.2) / 2) * 0.3, 0.0, 0.6, 0, 0.2)       # wind
mx.add(m.heartbeat(), T_SPEAR + 0.3, 1.0, 0, 0.1)
mx.add(m.heartbeat(), T_SPEAR + 1.3, 1.0, 0, 0.1)
mx.add(m.heartbeat(), T_SPEAR + 2.15, 1.1, 0, 0.1)
mx.add(m.riser(3.3, 120, 5000), T_SPEAR + 0.2, 0.55, 0, 0.2)
CB = [73, 76, 80, 78, 76, 73, 71, 73, 76, 73, 80, 81, 80, 76, 78, 76]       # C# minor phonk cowbell
BASS = [(37, 0, 1.0, None), (33, 4, 1.0, None), (40, 8, 1.0, 39), (44, 12, 1.0, 37)]
for bar in range(4):
    for j, n in enumerate(CB):
        mx.add(cowbell(n, 0.22), T_KING + bar * 2.45 + j * B / 4, 0.42, 0.25 if j % 2 else -0.25, 0.15)
for n, step, d, glide in BASS:
    tb = T_KING + step * B
    mx.add(m.lowpass(np.tanh(m.sub808(n, 4 * B * 0.98, glide) * 3.0), 900) * 0.8, tb, 0.85, 0, 0.0)
    for kk in range(4):
        mx.add(m.kick(0.4), tb + [0, 1.5, 2.5, 3.25][kk] * B, 0.7 if kk == 0 else 0.45, 0, 0.0)
mx.add(m.sub808(25, 3.0), T_END, 0.9, 0, 0.0)
synth = mx.render(tail=1.5, drive=1.0, fade_out=0.01)

# ================================================================ mix + master
n = int(DUR * SR)
orch = np.pad(orch, ((0, 0), (0, max(0, n - orch.shape[1]))))[:, :n]
synth = synth[:, :n]
out = orch / (np.max(np.abs(orch)) + 1e-9) * 0.75 + synth * 0.65
t = np.arange(n) / SR
out *= np.clip((DUR - t) / 1.5, 0, 1)
out = np.tanh(out * 1.3)
out /= np.max(np.abs(out)) * 1.05
with wave.open(os.path.join(HERE, "raktaasur_trailer_bgm.wav"), "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
print("wrote raktaasur_trailer_bgm.wav")
