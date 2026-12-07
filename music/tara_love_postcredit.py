"""'Tara' - original love cue for the Episode 3 post-credit (~10.8 s), in the style of French cinematic pop ballads
(Indila-like feeling: piano arpeggios, sweeping strings, wordless female voice, harp; F# minor). Original melody.
Timed to the post-credit: 0 black (piano alone) | 1.2 the quote (strings) | 2.0 the voice | 5.3 the titles (swell) | 10.8 end.
Real sampled instruments via FluidR3 GM.  Usage: python tara_love_postcredit.py -> tara_love_postcredit.wav/.mp3
"""
import os
import subprocess

import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPS = 960
PROG = {"piano": 0, "strings": 49, "voice": 53, "harp": 46, "cello": 42, "timp": 47}
ev = {}
chans = {k: i for i, k in enumerate(PROG)}


def note(inst, t, n, d, v):
    c = chans[inst]
    ev.setdefault(c, []).append((int(t * TPS), "note_on", n, v))
    ev[c].append((int((t + d) * TPS), "note_off", n, 0))


Fm, D, A, E = [42, 49, 54, 57], [38, 45, 50, 54], [45, 52, 57, 61], [40, 47, 52, 56]
bars = [(0.0, 3.0, Fm), (3.0, 3.0, D), (6.0, 1.5, A), (7.5, 1.5, E), (9.0, 1.8, Fm)]
for t0, dur, ch in bars:                                   # piano: rolling arpeggio in eighths
    pat = [ch[0], ch[1], ch[2], ch[3], ch[2] + 12, ch[3]]
    k = 0
    while k * 0.5 < dur - 0.01:
        note("piano", t0 + k * 0.5, pat[k % 6] + 12, 1.2, 62 if k % 6 else 74)
        k += 1
    note("piano", t0, ch[0] - 12, dur, 70)
    if t0 >= 1.2:
        for n in ch[1:]:
            note("strings", t0, n + 12, dur + 0.2, 70 if t0 < 5 else 92)
        note("cello", t0, ch[0], dur + 0.2, 72 if t0 < 5 else 90)
# wordless voice: an original line
MEL = [(2.0, 61, 1.0), (3.0, 61, 1.0), (4.0, 62, 0.5), (4.5, 61, 0.5), (5.0, 57, 1.0), (6.0, 59, 1.0), (7.0, 61, 0.5),
       (7.5, 64, 1.5), (9.0, 66, 1.2), (10.2, 64, 0.6)]
for t, n, d in MEL:
    note("voice", t, n + 12, d * 0.98, 88 if t >= 5 else 76)
for k, n in enumerate([66, 69, 73, 78, 81, 85]):            # harp glissando into the titles
    note("harp", 5.0 + k * 0.05, n, 1.5, 70)
note("timp", 5.3, 42, 2.0, 70)

mid = mido.MidiFile(ticks_per_beat=TPS)
tr0 = mido.MidiTrack()
tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
mid.tracks.append(tr0)
inv = {c: k for k, c in chans.items()}
for c, es in sorted(ev.items()):
    tr = mido.MidiTrack()
    tr.append(mido.Message("program_change", channel=c, program=PROG[inv[c]], time=0))
    tr.append(mido.Message("control_change", channel=c, control=91, value=100, time=0))
    es.sort(key=lambda e: (e[0], e[1] == "note_on"))
    last = 0
    for tk, typ, n, v in es:
        tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk - last))
        last = tk
    mid.tracks.append(tr)
midp = os.path.join(HERE, "tara_love_postcredit.mid")
mid.save(midp)
raw = os.path.join(HERE, "_tara_raw.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "48000", "-F", raw, SF2, midp], check=True, capture_output=True)
wav = os.path.join(HERE, "tara_love_postcredit.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "atrim=0:12,loudnorm=I=-16:TP=-1.5,afade=t=out:st=9.6:d=2.2",
                wav], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "192k", wav.replace(".wav", ".mp3")], check=True)
os.remove(raw)
print("wrote tara_love_postcredit")
