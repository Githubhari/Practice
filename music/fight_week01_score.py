"""WEEKLY FIGHT #1 - DEVANSH vs THE MOUNTAIN BEAST: original mass-action score, lined up to the cut by P1A_CUES.
 open    a deep drone + taiko heartbeat, low brass stab on the title
 charge  a riser: string tremolo climbing, snare roll
 launch  MASS 160 BPM: kick/snare/toms + taiko, distorted guitar power chords, brass stabs, choir "HA"
 spin    the groove keeps going, shehnai cry over it
 fist    everything drops out to a heartbeat + rising choir (slow motion)
 punch   SILENCE for the hit-stop frame
 blast   the full hit: crash, orchestra hit, timpani, choir, the hero motif in brass + shehnai
 hover   the hero motif settles, horns + strings
 end     a last hit and a held chord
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
PROG = {"strings": 48, "slowstr": 49, "trem": 44, "cello": 42, "shehnai": 111, "dist": 30, "brass": 61,
        "horn": 60, "choir": 52, "timp": 47, "taiko": 116, "hit": 55, "bass": 33, "pad": 89}
ev = {}
DR = {"kick": 36, "snare": 38, "ltom": 41, "htom": 48, "crash": 49, "clap": 39}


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


o, sp, fi, pu, bl, hv, en = (C[k] for k in ("open", "spin", "fist", "punch", "blast", "hover", "end"))
la = C.get("launch", o + 0.95)            # the long cut has no separate launch/charge shots: the beat starts on
ch = C.get("charge", o + 0.35)            # the first lightning strike

# ---- open: drone + taiko heartbeat, a brass stab on the title
note("cello", o, 26, ch - o, 70)
chord("pad", o, [38, 45], ch - o, 60)
for k in range(40):
    tt = o + k * 0.55
    if tt < ch:
        note("taiko", tt, 45, 0.3, 100)
        note("taiko", tt + 0.16, 45, 0.2, 70)
chord("brass", o + 0.05, [26, 38], 0.9, 110)
note("hit", o + 0.05, 38, 0.8, 100)

# ---- charge: a short riser
for k in range(12):
    drum("snare", ch + k * (la - ch) / 12, 60 + k * 5)
chord("trem", ch, [50, 57], la - ch, 80)
note("trem", ch, 62, la - ch, 85)

# ---- launch + spin: MASS 160 BPM
B = 60 / 160
t = la
while t < fi - 0.01:
    for k in range(4):
        tk = t + k * B
        if tk >= fi:
            break
        drum("kick", tk, 120)
        if k % 2 == 1:
            drum("snare", tk, 115)
            drum("clap", tk, 80)
        note("taiko", tk + B * 0.5, 48, 0.15, 90)
        note("bass", tk, 26 if k < 2 else 29, B * 0.9, 110)
    t += 4 * B
drum("crash", la, 125)
note("hit", la, 50, 0.8, 115)
prog_ = [(26, 33, 38), (29, 36, 41), (24, 31, 36), (26, 33, 38)]
for k in range(int((fi - la) / (4 * B)) + 1):
    tt = la + k * 4 * B
    if tt < fi:
        chord("dist", tt, prog_[k % 4], min(4 * B, fi - tt), 112)
        chord("brass", tt, [p + 12 for p in prog_[k % 4][:2]], B * 0.5, 115)
        chord("choir", tt + 2 * B, [50, 57], B * 0.4, 110)
# the shehnai cry over the spin
for tt, n, d in [(0.0, 74, 0.3), (0.3, 77, 0.3), (0.6, 79, 0.5), (1.1, 77, 0.25), (1.35, 74, 0.6)]:
    if sp + tt < fi - 0.1:
        note("shehnai", sp + tt, n, min(d, fi - sp - tt), 100)

# ---- fist: everything drops, heartbeat + rising choir (slow motion)
for k in range(6):
    tt = fi + k * 0.42
    if tt < pu:
        drum("kick", tt, 110)
chord("choir", fi, [50, 57, 62], pu - fi, 85)
for k, n in enumerate([62, 65, 69, 74]):
    note("slowstr", fi + k * (pu - fi) / 4, n, (pu - fi) / 4 + 0.1, 80 + k * 8)
note("timp", fi, 38, pu - fi, 70)

# ---- punch: silence (the hit-stop frame), then the blast
drum("crash", bl, 127)
note("hit", bl, 50, 1.4, 127)
note("timp", bl, 38, 1.5, 127)
chord("dist", bl, [26, 33, 38], 1.6, 120)
chord("choir", bl, [50, 57, 62, 69], hv - bl + 0.5, 110)
for k in range(int((hv - bl) / B)):
    drum("kick", bl + 0.4 + k * B, 115)
    if k % 2:
        drum("snare", bl + 0.4 + k * B, 110)
# the hero motif (Devansh) in brass + shehnai
for tt, n, d in [(0.3, 62, 0.35), (0.65, 69, 0.35), (1.0, 74, 0.8), (1.8, 72, 0.35), (2.15, 74, 0.9)]:
    if bl + tt < en:
        chord("brass", bl + tt, [n - 12, n], d, 118)
        note("shehnai", bl + tt, n + 12, d, 95)

# ---- hover: the motif settles
chord("horn", hv, [50, 57, 62], en - hv + 0.4, 85)
chord("slowstr", hv, [38, 50, 57, 62], en - hv + 0.4, 80)
note("cello", hv, 26, en - hv + 0.4, 80)

# ---- end card
drum("crash", en, 118)
note("hit", en, 50, 1.0, 115)
chord("brass", en, [38, 50], DUR - en, 100)
chord("slowstr", en, [50, 54, 57, 62], DUR - en, 80)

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
    chn = 0
    for inst in grp:
        if inst == "drum":
            c = 9
        else:
            c = chn + (1 if chn >= 9 else 0)
            chn += 1
        tr = mido.MidiTrack()
        if inst != "drum":
            tr.append(mido.Message("program_change", channel=c, program=PROG[inst], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=60, time=0))
        last = 0
        for tk_, typ, n, v in sorted(ev[inst], key=lambda e: (e[0], e[1] == "note_on")):
            tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk_ - last))
            last = tk_
        mid.tracks.append(tr)
    midp = os.path.join(HERE, f"fight_week01_{gi}.mid")
    mid.save(midp)
    raw = os.path.join(HERE, f"_fw1_raw{gi}.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-F", raw, SF2, midp], check=True,
                   capture_output=True)
    parts.append(raw)
ins = sum([["-i", p] for p in parts], [])
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
                f"amix=inputs={len(parts)}:normalize=0,aecho=0.8:0.6:50|110:0.2|0.12,lowpass=f=11000,"
                f"atrim=0:{DUR},afade=t=out:st={DUR - 0.6}:d=0.6", os.path.join(HERE, "fight_week01_score.wav")],
               check=True)
for p in parts:
    os.remove(p)
print("wrote fight_week01_score.wav")
