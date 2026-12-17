"""THE FIRST MEETING - Telugu/Tamil mass-film style score (original). Lined up to the cut by P1A_CUES.
 open   sad violin over a tanpura-like drone (D, Bhairavi colours)
 souls  the same airy rise as the main version: ooh voices, space choir, high strings, cello (no plucks)
 fest   shehnai festive tune + dhol/bongo/conga groove, 100 BPM -> tension under the princes
 fight  MASS: 150 BPM kick/snare/toms + taiko, distorted guitar power chords, brass stabs, staccato choir "HA"
 wave   heroine entry: crash, choir, shehnai fanfare over a string run
 zap    a cut to silence, one hit
 mango  love: flute + strings + soft guitar
 king   warm strings + shehnai
 adult  the hero theme at full mass: drums, guitar, brass, choir
 end    the final hit and a held chord
"""
import json
import os
import subprocess

import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPS = 960
C = json.loads(os.environ["P1A_CUES"])
DUR = C["DUR"]
PROG = {"violin": 40, "strings": 48, "slowstr": 49, "cello": 42, "flute": 73, "shehnai": 111, "sitar": 104,
        "dist": 30, "brass": 61, "horn": 60, "choir": 52, "voice": 53, "spacepad": 91, "timp": 47, "taiko": 116,
        "hit": 55, "nylon": 24, "bass": 33}
ev = {}
DR = {"kick": 36, "snare": 38, "ltom": 41, "htom": 48, "crash": 49, "hbongo": 60, "lbongo": 61, "conga": 64, "clap": 39}


def note(inst, t, n, d, v):
    if t < 0 or t >= DUR:
        return
    d = min(d, DUR - t)
    ev.setdefault(inst, []).append((int(t * TPS), "note_on", n, max(1, min(127, int(v)))))
    ev[inst].append((int((t + d) * TPS), "note_off", n, 0))


def chord(inst, t, ns, d, v):
    for n in ns:
        note(inst, t, n, d, v)


def drum(name, t, v):
    note("drum", t, DR[name], 0.1, v)


o, sl, fe, fi, st, wv, zp, mg, kg, ad, en = (C[k] for k in
                                             ("open", "souls", "fest", "fight", "stance", "wave", "zap", "mango",
                                              "king", "adult", "end"))

# ---- open: sad violin over a drone
chord("slowstr", o, [38, 45, 50], sl - o, 50)
note("cello", o, 26, sl - o, 55)
for tt, n, d in [(0.4, 69, 1.0), (1.4, 70, 0.5), (1.9, 69, 0.5), (2.4, 67, 1.2), (3.6, 66, 0.6), (4.2, 67, 0.5),
                 (4.7, 66, 0.5), (5.2, 62, 1.5)]:
    note("violin", o + tt, n, d, 82)

# ---- souls: the airy rise (as approved)
note("cello", sl, 38, fe - sl - 0.3, 58)
chord("voice", sl + 0.2, [62, 66, 69], fe - sl - 0.6, 70)
chord("spacepad", sl, [50, 57, 62, 69], fe - sl - 0.3, 66)
for k, n in enumerate([74, 78, 81]):
    note("slowstr", sl + 0.6 + k * 0.7, n, fe - sl - 1.4 - k * 0.7, 52 + k * 6)
note("violin", sl + 3.2, 69, fe - sl - 3.6, 55)

# ---- the festival: shehnai + dhol groove (100 BPM), then tension
B = 60 / 100
t = fe
tense = fe + 4.6
while t < tense:
    drum("lbongo", t, 100)
    drum("hbongo", t + B * 0.5, 80)
    drum("conga", t + B * 0.75, 85)
    t += B
for k, (tt, n, d) in enumerate([(0, 74, 0.3), (0.3, 76, 0.3), (0.6, 78, 0.6), (1.2, 76, 0.3), (1.5, 74, 0.3),
                                (1.8, 73, 0.6), (2.4, 74, 0.3), (2.7, 76, 0.3), (3.0, 78, 0.3), (3.3, 81, 0.9)]):
    note("shehnai", fe + 0.2 + tt, n, d, 88)
chord("strings", tense, [38, 44], fi - tense, 72)                   # D + Ab: danger
for k in range(10):
    drum("ltom", tense + k * (fi - tense) / 10 * (1 - k * 0.04), 70 + k * 5)
note("dist", fi - 0.6, 38, 0.6, 70)

# ---- the fight: MASS (150 BPM)
B = 60 / 150
t = fi
end = wv
bar = 0
PC = [[38, 45, 50], [38, 45, 50], [41, 48, 53], [36, 43, 48]]       # D5 D5 F5 C5 power chords
while t < end - 0.05:
    for k in range(4):
        tk = t + k * B
        if tk >= end:
            break
        drum("kick", tk, 120)
        if k in (1, 3):
            drum("snare", tk, 115)
        drum("clap", tk + B / 2, 60)
        note("taiko", tk, 48, 0.2, 100 if k == 0 else 80)
        note("bass", tk, 26 + (3 if bar % 4 == 2 else (-2 if bar % 4 == 3 else 0)), B * 0.9, 100)
    chord("dist", t, PC[bar % 4], 2 * B, 105)
    chord("dist", t + 2.5 * B, PC[bar % 4], 1.5 * B, 100)
    if bar % 2 == 1 and t + 3 * B < end:
        chord("brass", t + 3 * B, [62, 65, 69], B * 0.6, 110)
        chord("choir", t + 3 * B, [62, 69], B * 0.3, 120)                # the "HA!"
    t += 4 * B
    bar += 1
drum("crash", st, 110)
note("hit", st, 50, 1.0, 110)

# ---- heroine entry (wave)
drum("crash", wv + 0.9, 120)
note("hit", wv + 0.9, 62, 1.4, 120)
for k, n in enumerate(range(62, 86, 3)):                             # a fast string run up into the wave
    note("strings", wv + 0.3 + k * 0.07, n, 0.25, 80)
chord("choir", wv + 0.9, [62, 66, 69, 74], 3.6, 92)
for tt, n, d in [(1.0, 74, 0.5), (1.5, 78, 0.5), (2.0, 81, 1.2), (3.3, 79, 0.4), (3.7, 78, 0.4), (4.1, 76, 1.4)]:
    note("shehnai", wv + tt, n, d, 95)
B = 60 / 120
for k in range(10):
    drum("lbongo", wv + 1.0 + k * B, 95)
    drum("kick", wv + 1.0 + k * B, 90)

# ---- zap: silence, one hit
note("hit", zp + 1.15, 57, 1.0, 115)
drum("crash", zp + 1.15, 110)
note("timp", zp + 1.15, 38, 1.2, 115)

# ---- love (mango)
for k, ch in enumerate([[50, 54, 57], [47, 50, 54], [43, 47, 50], [45, 49, 52]]):
    chord("slowstr", mg + 0.3 + k * 1.25, ch, 1.25, 55)
    for j, n in enumerate(ch + [ch[0] + 12]):
        note("nylon", mg + 0.3 + k * 1.25 + j * 0.3, n, 0.6, 50)
for tt, n, d in [(0.0, 66, 0.8), (0.8, 69, 0.8), (1.6, 71, 1.2), (2.8, 69, 0.6), (3.4, 66, 0.8), (4.2, 64, 1.0)]:
    note("flute", mg + tt + 0.3, n, d, 72)

# ---- the king: warm
chord("slowstr", kg, [50, 54, 57, 62], ad - kg, 62)
note("shehnai", kg + 1.6, 66, 1.4, 70)
note("shehnai", kg + 3.1, 69, 2.6, 75)

# ---- the grown-ups: full mass hero theme
B = 60 / 150
t = ad
while t < en + 1.2:
    for k in range(4):
        drum("kick", t + k * B, 120)
        if k in (1, 3):
            drum("snare", t + k * B, 118)
        note("taiko", t + k * B, 48, 0.2, 105)
    t += 4 * B
drum("crash", ad, 127)
note("hit", ad, 50, 1.2, 120)
chord("dist", ad, [38, 45, 50], 3.0, 110)
chord("choir", ad, [50, 57, 62], en - ad + 1.0, 100)
for tt, n, d in [(0.0, 62, 0.4), (0.4, 69, 0.4), (0.8, 74, 1.0), (1.8, 73, 0.4), (2.2, 74, 0.8)]:
    chord("brass", ad + tt, [n - 12, n], d, 115)
    note("shehnai", ad + tt, n + 12, d, 90)

# ---- end card
drum("crash", en + 1.2, 110)
chord("slowstr", en + 1.2, [50, 54, 57, 62], DUR - en - 1.2, 75)
chord("horn", en + 1.2, [62, 69], DUR - en - 1.2, 70)

# ---- render (15 melodic channels + drums per MIDI file)
insts = sorted(k for k in ev if k != "drum")
parts = []
for gi, grp in enumerate([insts[:15] + ["drum"], insts[15:]]):
    grp = [g for g in grp if g in ev]
    if not grp:
        continue
    mid = mido.MidiFile(ticks_per_beat=TPS)
    tr0 = mido.MidiTrack()
    tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    mid.tracks.append(tr0)
    ch = 0
    for inst in grp:
        if inst == "drum":
            c = 9
        else:
            c = ch + (1 if ch >= 9 else 0)
            ch += 1
        tr = mido.MidiTrack()
        if inst != "drum":
            tr.append(mido.Message("program_change", channel=c, program=PROG[inst], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=70, time=0))
        last = 0
        for tk_, typ, n, v in sorted(ev[inst], key=lambda e: (e[0], e[1] == "note_on")):
            tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk_ - last))
            last = tk_
        mid.tracks.append(tr)
    midp = os.path.join(HERE, f"first_meeting_mass_{gi}.mid")
    mid.save(midp)
    raw = os.path.join(HERE, f"_fmm_raw{gi}.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-F", raw, SF2, midp], check=True,
                   capture_output=True)
    parts.append(raw)
ins = sum([["-i", p] for p in parts], [])
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
                f"amix=inputs={len(parts)}:normalize=0,aecho=0.8:0.7:60|120:0.25|0.15,"
                f"atrim=0:{DUR},afade=t=out:st={DUR - 1.0}:d=1.0", os.path.join(HERE, "first_meeting_mass.wav")],
               check=True)
for p in parts:
    os.remove(p)
print("wrote first_meeting_mass.wav")
