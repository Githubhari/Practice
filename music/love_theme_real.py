"""RAKTAASUR & HIS LOVER - love theme v2 with REAL sampled instruments (FluidR3 GM soundfont via fluidsynth).

A kind man and a magician. F major, 88 bpm. Completely new sound palette (no synthesized mass_kit instruments):
  nylon guitar fingerpicking (him), kalimba + glockenspiel + music box (her magic), pan flute melody,
  real string section, cello, soft choir, sitar fills, harp glissandos, light shaker.
  Intro 4 bars | Verse 8 | Chorus 8 | Magic bridge 4 | Final chorus 4 | Outro 2   (bar = 2.727 s, ~82 s)
Usage: python love_theme_real.py -> love_theme_real.wav/.mp3
"""
import os
import random
import subprocess

import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM, TPB = 88, 480
BAR = 4 * TPB
r = random.Random(7)

PROG = {"nylon": 24, "kalimba": 108, "glock": 9, "musicbox": 10, "panflute": 75, "strings": 48, "slowstr": 49,
        "cello": 42, "choir": 52, "sitar": 104, "harp": 46, "violin": 40}
CH = {"F": [53, 57, 60], "C": [52, 55, 60], "Dm": [50, 53, 57], "Bb": [50, 53, 58], "Am": [52, 57, 60], "Gm": [50, 55, 58]}
ROOT = {"F": 41, "C": 36, "Dm": 38, "Bb": 34, "Am": 45, "Gm": 43}
VERSE = ["F", "C", "Dm", "Bb", "F", "C", "Bb", "C"]
CHORUS = ["Bb", "C", "Am", "Dm", "Bb", "C", "F", "F"]
INTRO = ["F", "Bb", "F", "C"]
BRIDGE = ["Dm", "Bb", "Gm", "C"]
OUTRO = ["Bb", "F"]

events = {}            # channel -> list of (tick, msg_type, note, velocity)
CHANNELS = {}


def ch(inst):
    if inst not in CHANNELS:
        c = len(CHANNELS)
        if c >= 9:
            c += 1                                    # skip the drum channel
        CHANNELS[inst] = c
        events[c] = []
    return CHANNELS[inst]


def note(inst, t, n, dur, vel):
    c = ch(inst)
    v = max(1, min(127, int(vel + r.uniform(-6, 6))))
    t = max(0, int(t + r.uniform(-8, 8)))
    events[c].append((t, "note_on", n, v))
    events[c].append((t + max(30, int(dur)), "note_off", n, 0))


def drum(t, n, vel):
    events.setdefault(9, []).append((int(t), "note_on", n, vel))
    events[9].append((int(t) + 60, "note_off", n, 0))


def melody(inst, t0, mel, vel, octave=0):
    t = t0
    for n, beats in mel:
        if n is not None:
            note(inst, t, n + octave, beats * TPB * 0.95, vel)
        t += beats * TPB


def fingerpick(t0, prog, vel=62):
    pat = [0, 2, 1, 2, 0, 2, 1, 2]                     # bass - high - mid - high...
    for k, c in enumerate(prog):
        t = t0 + k * BAR
        note("nylon", t, ROOT[c] + 12, TPB * 2, vel + 8)
        for j, p in enumerate(pat):
            if j:
                note("nylon", t + j * TPB // 2, CH[c][p] + 12, TPB * 1.2, vel)


def kalimba(t0, prog, vel=55):
    for k, c in enumerate(prog):
        t = t0 + k * BAR
        tones = [CH[c][0] + 24, CH[c][1] + 24, CH[c][2] + 24, CH[c][1] + 24]
        for j in range(16):
            if j % 4 == 3 and r.random() < 0.5:
                continue
            note("kalimba", t + j * TPB // 4, tones[j % 4], TPB // 2, vel - 10 + (j % 4 == 0) * 10)


def pad(inst, t0, prog, vel, top=False):
    for k, c in enumerate(prog):
        t = t0 + k * BAR
        for n in CH[c]:
            note(inst, t, n + (12 if top else 0), BAR * 0.98, vel)


def harp_gliss(t, up=True, vel=60):
    scale = [53, 55, 57, 58, 60, 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 79, 81]
    seq = scale if up else scale[::-1]
    for i, n in enumerate(seq):
        note("harp", t + i * 40, n, TPB * 2, vel)


# melodies (F major), beats
VERSE_MEL = [(72, 1), (74, .5), (76, 1.5), (77, 1), (79, 2), (77, 1), (76, 1), (74, 1.5), (72, .5), (74, 2), (None, 2),
             (72, 1), (74, .5), (76, 1.5), (77, 1), (81, 2), (79, 1), (77, 1), (76, 1), (74, 1), (72, 2), (None, 2)]
CHORUS_MEL = [(77, 1.5), (76, .5), (77, 1), (79, 1), (81, 2), (79, 2), (76, 1.5), (74, .5), (76, 1), (77, 1), (74, 3), (None, 1),
              (77, 1.5), (76, .5), (77, 1), (79, 1), (84, 2), (81, 2), (79, 1), (77, 1), (76, 1), (79, 1), (77, 4)]
MAGIC_MEL = [(84, .5), (81, .5), (79, .5), (77, .5), (79, 1), (81, 1), (82, .5), (81, .5), (79, .5), (77, .5), (76, 2),
             (77, .5), (79, .5), (81, .5), (82, .5), (84, 1), (86, 1), (84, 4)]

t = 0
# ---------------- intro: her magic (music box + kalimba), harp glissando
kalimba(t, INTRO, 50)
melody("musicbox", t + TPB // 2, [(84, 1), (81, 1), (79, 1), (77, 1), (79, 2), (None, 2), (84, 1), (86, 1), (84, 1), (81, 1), (79, 4)], 70)
harp_gliss(t, True, 55)
harp_gliss(t + 3 * BAR + 2 * TPB, False, 50)
t += 4 * BAR
# ---------------- verse: him (nylon guitar + pan flute), her glockenspiel answers
fingerpick(t, VERSE, 60)
melody("panflute", t, VERSE_MEL, 78)
for k, c in enumerate(VERSE):
    note("cello", t + k * BAR, ROOT[c] + 12, BAR * 0.98, 48)
for k in (1, 3, 5, 7):
    melody("glock", t + k * BAR + 2 * TPB, [(84, .5), (81, .5), (79, 1)], 52)
t += 8 * BAR
# ---------------- chorus: together (strings + choir carry the melody)
harp_gliss(t - TPB, True, 62)
fingerpick(t, CHORUS, 66)
melody("strings", t, CHORUS_MEL, 84)
melody("panflute", t, CHORUS_MEL, 62, octave=0)
pad("choir", t, CHORUS, 46)
for k, c in enumerate(CHORUS):
    note("cello", t + k * BAR, ROOT[c] + 12, BAR * 0.98, 60)
    for b in range(8):
        drum(t + k * BAR + b * TPB // 2, 82, 38 + (b % 2) * 14)          # light shaker
kalimba(t, CHORUS, 42)
t += 8 * BAR
# ---------------- magic bridge: her spell (glockenspiel + kalimba + sitar shimmer)
kalimba(t, BRIDGE, 58)
melody("glock", t, MAGIC_MEL, 70)
pad("slowstr", t, BRIDGE, 52, top=True)
for k, c in enumerate(BRIDGE):
    note("sitar", t + k * BAR + TPB * 3, CH[c][2] + 12, TPB, 58)
harp_gliss(t + 2 * BAR, True, 60)
harp_gliss(t + 4 * BAR - TPB, True, 70)
t += 4 * BAR
# ---------------- final chorus (first half, fuller)
fingerpick(t, CHORUS[:4], 70)
melody("strings", t, CHORUS_MEL[:12], 92)
melody("violin", t, CHORUS_MEL[:12], 70, octave=12)
pad("choir", t, CHORUS[:4], 56)
for k, c in enumerate(CHORUS[:4]):
    note("cello", t + k * BAR, ROOT[c] + 12, BAR * 0.98, 66)
    for b in range(8):
        drum(t + k * BAR + b * TPB // 2, 82, 42 + (b % 2) * 14)
t += 4 * BAR
# ---------------- outro: music box alone, last harp
for k, c in enumerate(OUTRO):
    note("nylon", t + k * BAR, ROOT[c] + 12, BAR, 50)
melody("musicbox", t, [(84, 1), (81, 1), (79, 1), (77, 1), (77, 4)], 64)
harp_gliss(t + BAR + TPB, True, 45)
t += 2 * BAR + 3 * TPB

# ---------------- write MIDI
mid = mido.MidiFile(ticks_per_beat=TPB)
tempo = mido.MidiTrack()
tempo.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
mid.tracks.append(tempo)
inst_of = {c: i for i, c in CHANNELS.items()}
for c, evs in sorted(events.items()):
    tr = mido.MidiTrack()
    if c != 9:
        tr.append(mido.Message("program_change", channel=c, program=PROG[inst_of[c]], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=70, time=0))     # reverb send
        tr.append(mido.Message("control_change", channel=c, control=10, value=r.randint(34, 94), time=0))  # pan
    evs.sort(key=lambda e: (e[0], e[1] == "note_on"))
    last = 0
    for tk, typ, n, v in evs:
        tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk - last))
        last = tk
    mid.tracks.append(tr)
midp = os.path.join(HERE, "love_theme_real.mid")
mid.save(midp)
raw = os.path.join(HERE, "love_theme_real_raw.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-F", raw, SF2, midp], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                "aecho=0.8:0.6:60|110:0.18|0.12,loudnorm=I=-15:TP=-1.5,afade=t=out:st=" + str(t / TPB * 60 / BPM - 2.5) + ":d=2.5",
                "-ar", "44100", os.path.join(HERE, "love_theme_real.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "love_theme_real.wav"), "-b:a", "192k",
                os.path.join(HERE, "love_theme_real.mp3")], check=True)
os.remove(raw)
print(f"wrote love_theme_real ({t / TPB * 60 / BPM:.1f} s)")
