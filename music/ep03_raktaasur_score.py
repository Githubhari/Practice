"""RAKTAASUR (Episode 3) - original score, ~122 s, G minor. Fusion of epic Indian film scoring (choir, shehnai,
strings, timpani, war drums) with a laid-back West-Coast G-funk groove (swung boom-bap at 88 bpm, sliding sub bass,
high portamento 'whistle' lead) for the king's calm swagger. Real sampled instruments via FluidR3 GM + synth layers.

Cue sheet, locked to the 26-shot script (son_vs_father/episodes/ep03_raktaasur.md); times can be moved in CUE:
 ACT I    0  kingdom (choir, shehnai, drone)     8 gates (war drums, brass)     14 silent hall (drone only)
         18  THE KING: the G-funk groove + whistle enters     22 the spilled drop: SILENCE     24 "Clean it": thin violin + bass
 ACT II  36  the general arrives: war drums      42 kneel: stop      46 his line: drone      50 the finger stops: SILENCE
         54  he rises: heartbeat + groove bass   60 "Two months remain": tremolo   66 "one more chance": faster heartbeat
         70  "You had eighteen": SILENCE         74 the white light: MASSIVE hit   78 "Prepare my bath": cold whistle + soft beat
         82  foreheads to the floor: low choir
 ACT III 86  the bath: piano + cello             92 the scars: music box (his lover)   96 the old thread: music box alone
         99  "Two months": dark chord + steam swell
 ACT IV 104  the forge: warm folk (nylon guitar, flute, light drums)   118 the thread: one music-box note   122 end
Usage: python ep03_raktaasur_score.py -> ep03_raktaasur_score.wav/.mp3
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
DUR = 122.0
CUE = dict(gates=8, hall=14, king=18, drop=22, clean=24, general=36, kneel=42, line=46, finger=50, rise=54, remain=60,
           chance=66, eighteen=70, light=74, bath_line=78, bow=82, bath=86, scars=92, thread=96, two=99, forge=104,
           end_thread=118)
if os.environ.get("EP3_CUES"):                        # the editor passes the real cut times of the finished edit
    import json
    _d = json.loads(os.environ["EP3_CUES"])
    DUR = float(_d.pop("DUR", DUR))
    CUE.update(_d)
r = random.Random(5)
BPM = 88
B = 60 / BPM

# ================================================================ orchestral MIDI
TPS = 960
PROG = {"choir": 52, "strings": 48, "timp": 47, "taiko": 116, "brass": 61, "shanai": 111, "violin": 40,
        "cello": 42, "contra": 43, "piano": 0, "musicbox": 10, "nylon": 24, "flute": 73, "hit": 55, "pizz": 45}
ev, chans = {}, {}


def ch(i):
    if i not in chans:
        c = len(chans) + (1 if len(chans) >= 9 else 0)
        chans[i] = c
        ev[c] = []
    return chans[i]


def note(inst, t, n, d, v):
    c = ch(inst)
    ev[c].append((int(t * TPS), "note_on", n, max(1, min(127, int(v)))))
    ev[c].append((int((t + d) * TPS), "note_off", n, 0))


def drum(t, n, v):
    ev.setdefault(9, []).append((int(t * TPS), "note_on", n, max(1, min(127, int(v)))))
    ev[9].append((int((t + 0.08) * TPS), "note_off", n, 0))


def mel(inst, t0, notes, v, unit=B):
    t = t0
    for n, d in notes:
        if n is not None:
            note(inst, t, n, d * unit * 0.95, v + r.uniform(-5, 5))
        t += d * unit


Gm, Eb, Cm, D7 = [55, 58, 62], [51, 55, 58], [48, 51, 55], [50, 54, 57]

# ---------------- ACT I
for n in (31, 38):
    note("contra", 0, n, CUE["hall"] + 4, 70)
for n in (62, 67, 70):
    note("choir", 0.3, n, 7.5, 60)
# shehnai: a Keeravani-style phrase in G minor (with the raised 7th for an Indian colour)
mel("shanai", 1.0, [(67, 1), (69, 0.5), (70, 1.5), (72, 1), (70, 0.5), (69, 0.5), (67, 2), (66, 0.5), (67, 1.5)], 88)
note("timp", 0.0, 43, 2.5, 110)
note("musicbox", 4.0, 67, 3.0, 60)
# gates: war drums + brass
note("hit", CUE["gates"], 67, 1.0, 105)
for k in range(10):
    note("taiko", CUE["gates"] + 0.3 + k * 0.55, 40 if k % 3 else 43, 0.8, 80 + k * 3)
for n in (43, 50, 55):
    note("brass", CUE["gates"] + 1.5, n, 4.0, 80)
# silent hall: drone only (contra continues) + a breath of choir
note("choir", CUE["hall"], 55, 4.0, 40)
# THE KING (18-22): G-funk groove, pizzicato strings
for k in range(int((CUE["drop"] - CUE["king"]) / (2 * B)) + 1):
    t = CUE["king"] + k * 2 * B
    if t < CUE["drop"]:
        for j, n in enumerate((55, 58, 62, 58)):
            note("pizz", t + j * B / 2, n, 0.25, 62)
# the drop (22): silence. "Clean it" / the sleeve (24-36): thin cold violin + low cello
note("violin", CUE["clean"] + 0.5, 74, 6.0, 45)
note("violin", CUE["clean"] + 6.5, 75, 5.0, 40)
note("cello", CUE["clean"], 31, 12.0, 50)

# ---------------- ACT II
note("hit", CUE["general"], 67, 1.0, 110)
for k in range(11):
    note("taiko", CUE["general"] + k * 0.55, 40 if k % 2 else 43, 0.8, 90 + k * 2)
    drum(CUE["general"] + k * 0.55 + 0.27, 45, 70)                         # low tom answer
for n in (43, 46, 50):
    note("brass", CUE["general"] + 1.0, n, 4.5, 90)
note("timp", CUE["kneel"], 43, 2.5, 120)                                    # the kneel: one hit, then stop
note("contra", CUE["line"], 31, 4.0, 60)                                    # his line: drone
note("choir", CUE["line"], 50, 4.0, 45)
# finger stops (50-54): silence
for k, (n1, n2) in enumerate([(43, 50), (44, 51)]):                         # rise + "two months remain": tremolo
    for n in (n1, n2):
        note("strings", CUE["rise"] + k * 6, n, 6.0, 60 + k * 15)
note("violin", CUE["remain"], 79, 6.0, 55)
note("violin", CUE["remain"], 80, 6.0, 45)
# "You had eighteen" (70-74): silence. THE LIGHT (74): everything.
note("hit", CUE["light"], 67, 1.5, 127)
note("timp", CUE["light"], 43, 3.0, 127)
note("taiko", CUE["light"], 38, 2.5, 127)
for n in (55, 62, 67, 70, 74):
    note("choir", CUE["light"], n, 3.8, 115)
for n in (31, 43, 50, 55):
    note("brass", CUE["light"], n, 3.5, 115)
drum(CUE["light"], 49, 125)
# foreheads to the floor: low choir
for n in (43, 50, 55):
    note("choir", CUE["bow"], n, 4.2, 70)

# ---------------- ACT III: the man behind the monster
for k, n in enumerate((55, 62, 58, 62, 55, 62, 58, 63)):
    note("piano", CUE["bath"] + k * 0.75, n, 1.5, 55)
note("cello", CUE["bath"], 43, 6.0, 60)
note("cello", CUE["scars"], 39, 4.0, 60)
mel("musicbox", CUE["scars"] + 0.5, [(79, 1), (77, 1), (74, 1), (72, 2)], 70, unit=0.6)       # his lover's tune
mel("musicbox", CUE["thread"] + 0.3, [(79, 1), (77, 1), (74, 3)], 75, unit=0.7)              # alone
for n in (43, 46, 50, 51):
    note("strings", CUE["two"], n, 5.0, 70)
note("choir", CUE["two"] + 1.0, 55, 4.0, 60)

# ---------------- ACT IV: far away (warm folk, G major)
G, C, D, Em = [55, 59, 62], [48, 52, 55], [50, 54, 57], [52, 55, 59]
prog = [G, C, D, G, Em, C, D, G]
bar = 4 * (60 / 100)
for k, chd in enumerate(prog):
    t = CUE["forge"] + k * bar
    if t > CUE["end_thread"] - 0.5:
        break
    note("nylon", t, chd[0] - 12, bar, 70)
    for j, idx in enumerate((1, 2, 1, 2, 0, 2, 1, 2)):
        if j:
            note("nylon", t + j * bar / 8, chd[idx], bar / 4, 58)
    for b in range(4):
        drum(t + b * bar / 4, 36 if b % 2 == 0 else 38, 70 if b % 2 == 0 else 55)
        drum(t + b * bar / 4 + bar / 8, 42, 45)
mel("flute", CUE["forge"] + 0.2, [(74, 1), (76, 0.5), (79, 1.5), (78, 1), (76, 2), (74, 2), (71, 1), (74, 1), (76, 2), (74, 2),
                                  (79, 1), (81, 0.5), (83, 1.5), (81, 1), (79, 4)], 80, unit=60 / 100)
note("musicbox", CUE["end_thread"] + 0.3, 79, 3.0, 80)

mid = mido.MidiFile(ticks_per_beat=TPS)
tr0 = mido.MidiTrack()
tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
mid.tracks.append(tr0)
inst_of = {c: i for i, c in chans.items()}
for c, es in sorted(ev.items()):
    tr = mido.MidiTrack()
    if c != 9:
        tr.append(mido.Message("program_change", channel=c, program=PROG[inst_of[c]], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=80, time=0))
        tr.append(mido.Message("control_change", channel=c, control=10, value=r.randint(40, 88), time=0))
    es.sort(key=lambda e: (e[0], e[1] == "note_on"))
    last = 0
    for tk, typ, n, v in es:
        tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk - last))
        last = tk
    mid.tracks.append(tr)
midp = os.path.join(HERE, "ep03_raktaasur_score.mid")
mid.save(midp)
tmp = os.path.join(HERE, "_ep03_orch.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", str(SR), "-F", tmp, SF2, midp], check=True, capture_output=True)
with wave.open(tmp) as f:
    orch = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2).T.astype(np.float32) / 32767
os.remove(tmp)

# ================================================================ synth layer: G-funk groove, whistle, bass, heartbeats
mx = m.Mix(DUR + 1)


def whistle(notes, glide=0.09, vib=0.012):
    """G-funk 'whistle' lead: a pure high sine with portamento and slow vibrato (a nod to West-Coast synth leads)."""
    f, env, total = m._legato_pitch(notes, glide)
    tt = np.arange(len(f)) / SR
    f = f * (1 + vib * np.sin(2 * np.pi * 5.2 * tt) * np.clip((tt - 0.15) / 0.3, 0, 1))
    ph = np.cumsum(f) / SR
    s = np.sin(2 * np.pi * ph) + 0.08 * np.sin(4 * np.pi * ph)
    amp = m.lowpass(env, 20, 1) * np.minimum(1, tt / 0.05) * np.clip((total - tt) / 0.25, 0, 1)
    return s * amp * 0.35


def groove(t0, t1, gain=1.0, whistle_on=True, mel_notes=None):
    """Swung boom-bap at 88 bpm with a sliding sub bass."""
    swing = 0.62
    nbeats = int((t1 - t0) / B)
    for k in range(nbeats):
        tb = t0 + k * B
        if k % 4 in (0,) or (k % 4 == 2 and k % 8 == 6):
            mx.add(m.kick(0.45), tb, 0.85 * gain, 0, 0.05)
        if k % 4 == 2 and k % 8 != 6:
            mx.add(m.kick(0.45), tb + B * swing * 0.5, 0.55 * gain, 0, 0.05)
        if k % 2 == 1:
            mx.add(m.clap(0.35), tb, 0.5 * gain, 0, 0.25)
        for h in (0, swing):
            mx.add(m.highpass(m.noise(0.05), 7000) * np.exp(-m.tl(0.05) * 70) * 0.5, tb + h * B, 0.35 * gain, 0.3, 0.1)
    roots = [43, 43, 39, 41]                                       # G G Eb F (sub bass, slides between)
    for k in range(int((t1 - t0) / (4 * B)) + 1):
        tb = t0 + k * 4 * B
        if tb >= t1:
            break
        n = roots[k % 4]
        nxt = roots[(k + 1) % 4]
        mx.add(m.lowpass(np.tanh(m.sub808(n - 12, min(4 * B, t1 - tb) * 0.97, nxt - 12 if nxt != n else None) * 1.6), 500),
               tb, 0.9 * gain, 0, 0.0)
    if whistle_on and mel_notes:
        mx.add(whistle([(n, d * B) for n, d in mel_notes]), t0, 0.55 * gain, 0.15, 0.6)


WHISTLE = [(79, 1), (77, 0.5), (74, 1.5), (77, 1), (79, 2), (82, 1), (81, 1), (79, 4)]           # the king's swagger line
groove(CUE["king"], CUE["drop"], 1.0, True, WHISTLE[:4])
mx.add(m.lowpass(np.tanh(m.sub808(31, 12.0) * 1.2), 300), CUE["clean"], 0.35, 0, 0.0)      # bass breath under "Clean it"
for k in range(6):                                                                              # rise: heartbeat
    mx.add(m.heartbeat(), CUE["rise"] + k * 1.0, 0.8, 0, 0.1)
for k in range(5):                                                                              # "one more chance": faster
    mx.add(m.heartbeat(), CUE["chance"] + k * 0.75, 0.9, 0, 0.1)
mx.add(m.riser(3.5, 120, 5000), CUE["light"] - 3.6, 0.35, 0, 0.2)
groove(CUE["bath_line"], CUE["bow"], 0.6, True, [(74, 2), (72, 1), (70, 1), (67, 4)])           # cold, slower whistle
mx.add(m.lowpass(m.noise(4.0), 2500) * np.minimum(1, m.tl(4.0) / 3.5) * 0.25, CUE["two"] + 0.5, 0.5, 0, 0.5)  # steam swell
synth = mx.render(tail=2.0, drive=1.0, fade_out=0.01)

# ================================================================ mix + master
n = int(DUR * SR)
orch = np.pad(orch, ((0, 0), (0, max(0, n - orch.shape[1]))))[:, :n]
synth = synth[:, :n]
out = orch / (np.max(np.abs(orch)) + 1e-9) * 0.8 + synth * 0.6
t = np.arange(n) / SR
out *= np.clip((DUR - t) / 2.0, 0, 1)
out = np.tanh(out * 1.25)
out /= np.max(np.abs(out)) * 1.05
wav = os.path.join(HERE, "ep03_raktaasur_score.wav")
with wave.open(wav, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", os.path.join(HERE, "ep03_raktaasur_score.mp3")], check=True)
print("wrote ep03_raktaasur_score")
