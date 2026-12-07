"""Origin teaser score (~25.3 s): title card -> pure love -> silence -> the Raktaasur doom (original, real instruments).
 the first PRE = 4.8 s are the opening title card: silence and one soft temple bell. Times below are after the card.
 0.0 - 9.6   'Devansh & Tara' - pure love in D major: piano, strings, bansuri-like flute, soft voice, harp
 9.6 - 10.5  silence
10.5 - 15.96 the ashes: heartbeat, low drone, rising strings, the ash burst braam (at 13.25) - glitched later by the editor
15.96 - 20.5 RAKTAASUR: clean - choir, brass, timpani, taiko, his low brass motif; 18.1 the title lands
Usage: python origin_teaser_score.py -> origin_teaser_score.wav (dry, clean; the editor adds the glitch)
"""
import os
import subprocess

import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPS = 960
PRE = 4.8
B0, REVEAL, BURST, DUR = 10.5, 15.96, 13.25, 20.5
TITLE = B0 + 7.6
PROG = {"piano": 0, "strings": 49, "flute": 73, "voice": 53, "harp": 46, "cello": 42, "pad": 89, "lowstr": 48,
        "brass": 61, "bell": 14, "trombone": 57, "choir": 52, "timp": 47, "taiko": 116, "hit": 55}
ev = {}
chans = {}
for k in PROG:                                   # channel 9 is the drum kit
    chans[k] = len(chans) + (1 if len(chans) >= 9 else 0)
DRUM = 9


def note(inst, t, n, d, v):
    c = DRUM if inst == "drum" else chans[inst]
    t += PRE
    ev.setdefault(c, []).append((int(t * TPS), "note_on", n, v))
    ev[c].append((int((t + d) * TPS), "note_off", n, 0))


# ---- pure love (D major): D - A - Bm - G, 2.4 s each
Dm, A, Bm, G = [50, 57, 62, 66], [45, 52, 57, 61], [47, 54, 59, 62], [43, 50, 55, 59]
for i, ch in enumerate([Dm, A, Bm, G]):
    t0 = i * 2.4
    pat = [ch[0], ch[1], ch[2], ch[3], ch[2] + 12, ch[3]]
    for k in range(8):
        note("piano", t0 + k * 0.3, pat[k % 6] + 12, 1.0, 58 if k % 6 else 70)
    note("piano", t0, ch[0] - 12, 2.4, 64)
    if t0 >= 2.4:
        for n in ch[1:]:
            note("strings", t0, n + 12, 2.6, 58 + i * 6)
        note("cello", t0, ch[0], 2.6, 64)
MEL = [(1.2, 74, 0.6), (1.8, 76, 0.6), (2.4, 78, 1.2), (3.6, 76, 0.6), (4.2, 73, 0.6), (4.8, 74, 1.2),
       (6.0, 78, 0.6), (6.6, 81, 0.6), (7.2, 79, 1.0), (8.2, 78, 1.2)]
for t, n, d in MEL:
    note("flute", t, n, d * 0.97, 74)
for t, n, d in [(3.0, 66, 1.8), (4.8, 69, 1.2), (7.2, 71, 2.0)]:   # Tara's close-up: a soft voice
    note("voice", t, n, d, 60)
for k, n in enumerate([62, 66, 69, 74, 78, 81, 86]):               # harp into Devansh's smile
    note("harp", 5.75 + k * 0.04, n, 1.5, 66)

# ---- the ashes (glitched by the editor)
for k in range(9):                                                  # heartbeat, faster as it builds
    t = B0 + 0.15 + sum(0.75 - 0.05 * j for j in range(k))
    if t > REVEAL - 0.3:
        break
    note("drum", t, 36, 0.2, 110)
    note("drum", t + 0.16, 36, 0.2, 80)
note("pad", B0, 38, REVEAL - B0, 70)
note("lowstr", B0 + 0.5, 26, REVEAL - B0 - 0.5, 80)
for k, n in enumerate([50, 51, 53, 54, 56, 57, 59, 60]):           # rising strings toward the scream
    note("strings", B0 + 1.4 + k * 0.5, n, 0.55, 60 + k * 6)
for n in [26, 38, 39, 45]:                                          # the ash burst: braam
    note("brass", BURST, n + 12, 1.6, 115)
    note("trombone", BURST, n, 1.8, 120)
note("timp", BURST, 38, 1.5, 125)
note("hit", BURST, 50, 0.8, 110)
for k in range(14):                                                 # timpani roll into the reveal
    note("timp", BURST + 1.0 + k * 0.12, 38, 0.15, 70 + k * 4)

# ---- RAKTAASUR: clean
note("hit", REVEAL, 50, 1.0, 127)
for n in [38, 41, 45, 50]:
    note("choir", REVEAL, n + 12, DUR - REVEAL, 100)
    note("lowstr", REVEAL, n - 12, DUR - REVEAL, 100)
note("lowstr", REVEAL, 26, DUR - REVEAL, 110)
for t in [REVEAL, REVEAL + 1.2, REVEAL + 2.4, REVEAL + 3.0, REVEAL + 3.6]:
    note("taiko", t, 38, 0.6, 120)
    note("timp", t, 38, 0.8, 115)
MOTIF = [(0.0, 38, 0.9), (0.9, 41, 0.3), (1.2, 40, 0.3), (1.5, 38, 0.9), (2.4, 46, 0.6), (3.0, 45, 0.6), (3.6, 38, 0.9)]
for t, n, d in MOTIF:                                               # his motif, low brass in octaves
    note("trombone", REVEAL + t, n, d, 118)
    note("brass", REVEAL + t, n + 12, d, 110)

note("bell", -4.3, 62, 4.0, 58)                                     # the title card: one soft temple bell
note("hit", TITLE, 38, 1.0, 120)                                    # "THE BIRTH OF RAKTAASUR" lands
note("timp", TITLE, 26, 1.6, 127)
note("drum", TITLE, 49, 1.5, 110)

mid = mido.MidiFile(ticks_per_beat=TPS)
tr0 = mido.MidiTrack()
tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
mid.tracks.append(tr0)
inv = {c: k for k, c in chans.items()}
for c, es in sorted(ev.items()):
    tr = mido.MidiTrack()
    if c != DRUM:
        tr.append(mido.Message("program_change", channel=c, program=PROG[inv[c]], time=0))
    tr.append(mido.Message("control_change", channel=c, control=91, value=90, time=0))
    es.sort(key=lambda e: (e[0], e[1] == "note_on"))
    last = 0
    for tk, typ, n, v in es:
        tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk - last))
        last = tk
    mid.tracks.append(tr)
midp = os.path.join(HERE, "origin_teaser_score.mid")
mid.save(midp)
raw = os.path.join(HERE, "_teaser_raw.wav")
subprocess.run(["fluidsynth", "-ni", "-g", "0.7", "-r", "48000", "-F", raw, SF2, midp], check=True, capture_output=True)
wav = os.path.join(HERE, "origin_teaser_score.wav")
# love fades out before the silence; the silence is cut to true zero; the doom part is louder
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                f"atrim=0:{PRE + DUR},volume='if(lt(t,{PRE}),0.8,if(lt(t,{PRE + B0}),"
                f"if(gt(t,{PRE + 8.8}),max(0,({PRE + 9.6}-t)/0.8),1)*0.8,1.0))':eval=frame,"
                f"afade=t=out:st={PRE + DUR - 0.8}:d=0.8", wav], check=True)
os.remove(raw)
print("wrote origin_teaser_score.wav")
