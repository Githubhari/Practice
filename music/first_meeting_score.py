"""Score for the Short THE FIRST MEETING (original, FluidR3_GM). Lined up to the cut by P1A_CUES.
 open   the lamps: a lone bansuri over soft strings, D minor
 fest   the festival: hand drums, sitar, bright (D major) -> tension under the princes
 fight  140 BPM: taiko, low string ostinato, brass stabs; a drop for the slow-motion sweep
 wave   Tara: choir + orchestra hit + harp glissando, a heroic lift
 zap    the music cuts out; one hit when the fireball vanishes
 mango  the love theme: piano + flute (D major), soft
 king   warm strings and horn swell
 adult  the hero motif in brass + choir + timpani (the match cut to the grown-ups)
 end    a warm resolving chord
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
PROG = {"piano": 0, "strings": 48, "slowstr": 49, "trem": 44, "pizz": 45, "cello": 42, "flute": 73, "sitar": 104,
        "harp": 46, "voice": 53, "spacepad": 91, "choir": 52, "brass": 61, "horn": 60, "timp": 47, "taiko": 116, "hit": 55, "pad": 89}
ev = {}


def note(inst, t, n, d, v):
    if t < 0 or t >= DUR:
        return
    d = min(d, DUR - t)
    ev.setdefault(inst, []).append((int(t * TPS), "note_on", n, max(1, min(127, int(v)))))
    ev[inst].append((int((t + d) * TPS), "note_off", n, 0))


def chord(inst, t, ns, d, v):
    for n in ns:
        note(inst, t, n, d, v)


# ---- the lamps (D minor, slow)
o, f = C["open"], C["fest"]
chord("slowstr", o + 0.2, [50, 53, 57], f - o - 0.3, 55)
note("cello", o + 0.2, 38, f - o - 0.3, 60)
mel = [(0.6, 69, 1.2), (1.8, 67, 0.6), (2.4, 65, 1.6), (4.2, 64, 0.8), (5.0, 62, 1.6)]
for tt, n, d in mel:
    note("flute", o + tt, n, d, 78)

# ---- the souls rise: no plucks. A slow swell of "ooh" voices, a choir pad and high strings that lift into the light
# and hang there, over a low D drone; one long lonely flute note as he walks away.
sl = C["souls"]
note("cello", sl, 38, f - sl - 0.3, 58)
chord("voice", sl + 0.2, [62, 66, 69], f - sl - 0.6, 70)            # D major: the light, not the grief
chord("spacepad", sl, [50, 57, 62, 69], f - sl - 0.3, 66)
for k, n in enumerate([74, 78, 81]):                                    # high strings enter one by one as they rise
    note("slowstr", sl + 0.6 + k * 0.7, n, f - sl - 1.4 - k * 0.7, 52 + k * 6)
note("flute", sl + 3.2, 69, f - sl - 3.6, 58)

# ---- the festival (D major, bright) then tension
B = 60 / 112
t = f
while t < f + 5.0:
    note("taiko", t, 60, 0.2, 70)
    note("taiko", t + B / 2, 64, 0.15, 55)
    t += B
for k, n in enumerate([62, 66, 69, 71, 69, 66, 64, 62, 66, 69]):
    note("sitar", f + 0.2 + k * B / 2, n, B / 2, 80)
chord("strings", f + 5.0, [38, 45], C["fight"] - f - 5.0, 70)
for k in range(8):
    note("trem", f + 5.0 + k * (C["fight"] - f - 5.0) / 8, 50 + k, 0.6, 60 + k * 6)

# ---- the fight (140 BPM)
B = 60 / 140
t = C["fight"]
end = C["wave"]
OST = [38, 38, 41, 38, 43, 38, 41, 40]
while t < end - 0.05:
    for k in range(8):
        if t + k * B / 2 < end:
            note("strings", t + k * B / 2, OST[k], B / 2 * 0.9, 85)
    for k in (0, 1.5, 3):
        if t + k * B < end:
            note("taiko", t + k * B, 48, 0.3, 110)
    if t + 2 * B < end:
        chord("brass", t + 2 * B, [50, 53, 57], B * 0.8, 95)
    t += 4 * B
note("timp", C["stance"] - 0.1, 38, 1.0, 100)
chord("choir", C["stance"], [50, 57], C["wave"] - C["stance"], 60)

# ---- Tara's wave: the heroic lift
w = C["wave"]
note("hit", w + 0.9, 62, 1.2, 120)
for k, n in enumerate(range(62, 86, 2)):
    note("harp", w + 0.9 + k * 0.04, n, 0.8, 75)
chord("choir", w + 0.9, [62, 66, 69], 3.0, 85)
chord("brass", w + 1.0, [50, 54, 57], 2.0, 90)
for k in range(6):
    note("taiko", w + 1.2 + k * 0.45, 60, 0.2, 90)

# ---- the zap: silence, then one hit
z = C["zap"]
note("hit", z + 1.15, 57, 1.0, 110)
note("timp", z + 1.15, 38, 1.2, 110)

# ---- the love theme (mango) and the king
m, kg, ad = C["mango"], C["king"], C["adult"]
LOVE = [(0.0, 66, 0.8), (0.8, 69, 0.8), (1.6, 71, 1.2), (2.8, 69, 0.6), (3.4, 66, 0.8), (4.2, 64, 1.6)]
for tt, n, d in LOVE:
    note("flute", m + tt + 0.3, n, d, 70)
for k, ch in enumerate([[50, 54, 57], [47, 50, 54], [43, 47, 50], [45, 49, 52]]):
    chord("piano", m + 0.3 + k * 1.25, ch, 1.2, 55)
chord("slowstr", kg, [50, 54, 57, 62], ad - kg, 60)
note("horn", kg + 1.0, 66, 2.0, 70)
note("horn", kg + 3.0, 69, 2.6, 75)

# ---- the grown-ups: hero motif
note("timp", ad, 38, 1.2, 120)
chord("choir", ad, [50, 57, 62], C["end"] - ad + 1.0, 90)
for tt, n, d in [(0.0, 50, 0.4), (0.4, 57, 0.4), (0.8, 62, 1.0), (1.8, 61, 0.4), (2.2, 62, 1.2)]:
    note("brass", ad + tt, n, d, 105)
chord("strings", ad, [38, 50], C["end"] - ad, 85)

# ---- end card
chord("slowstr", C["end"], [50, 54, 57, 62], DUR - C["end"], 70)
note("harp", C["end"] + 0.3, 74, 2.0, 60)

insts = sorted(ev)
parts = []
for gi, grp in enumerate([insts[:15], insts[15:]]):      # 15 melodic channels per MIDI file: split into two and mix
    if not grp:
        continue
    mid = mido.MidiFile(ticks_per_beat=TPS)
    tr0 = mido.MidiTrack()
    tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    mid.tracks.append(tr0)
    for ch, inst in enumerate(grp):
        c = ch + (1 if ch >= 9 else 0)
        tr = mido.MidiTrack()
        tr.append(mido.Message("program_change", channel=c, program=PROG[inst], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=85, time=0))
        last = 0
        for tk_, typ, n, v in sorted(ev[inst], key=lambda e: (e[0], e[1] == "note_on")):
            tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk_ - last))
            last = tk_
        mid.tracks.append(tr)
    midp = os.path.join(HERE, f"first_meeting_score_{gi}.mid")
    mid.save(midp)
    raw = os.path.join(HERE, f"_fm_raw{gi}.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-F", raw, SF2, midp], check=True,
                   capture_output=True)
    parts.append(raw)
ins = sum([["-i", p] for p in parts], [])
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
                f"amix=inputs={len(parts)}:normalize=0,aecho=0.8:0.75:70|140|230:0.32|0.22|0.14,lowpass=f=9000,"
                f"atrim=0:{DUR},afade=t=out:st={DUR - 1.0}:d=1.0", os.path.join(HERE, "first_meeting_score.wav")],
               check=True)
for p in parts:
    os.remove(p)
print("wrote first_meeting_score.wav")
