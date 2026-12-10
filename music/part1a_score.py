"""Origin Part 1A score (original, real instruments via FluidR3_GM). Lined up to the cut by P1A_CUES (from edit_part1a.py).
 open    a temple bell and a low drone
 stand   tension: low strings, heartbeat timpani, rising tremolo into the fight
 dome    THE SHAKTI BATTLE - 132 BPM, D minor: taiko + toms + hand drums, string ostinato, brass stabs, sitar riff, choir
 golem   the drop: low brass menace, timpani roll, snare build
 strike  hit, cymbal, braam - then the silence of 'all down' (one held high string)
 title   heroic fanfare (D major), the herald's festive drums, DEVANSH lands; RAKTAASUR: the music dies, his low motif
 throne  the love theme (the same theme as the teaser): piano, bansuri flute, strings, harp
 ride..  the forest: sitar + harp arpeggios, bansuri melody, soft hand drums; thins under the dialogue
 water   playful: pizzicato, flute runs, celesta sparkles, quick hand drums; the chase - full and joyful, resolves
 endcard warm chord, then a quiet low hint of what is coming
Usage: P1A_CUES='{...}' python part1a_score.py -> part1a_score.wav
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
PROG = {"piano": 0, "strings": 48, "slowstr": 49, "trem": 44, "pizz": 45, "violin": 40, "cello": 42, "flute": 73,
        "pan": 75, "sitar": 104, "harp": 46, "celesta": 8, "choir": 52, "voice": 53, "brass": 61, "horn": 60,
        "trombone": 57, "timp": 47, "taiko": 116, "pad": 89, "hit": 55, "bell": 14}
ev = {}


MUTE = []        # (start, end): nothing sounds here (filled in below)


def note(inst, t, n, d, v):
    if t < 0 or t >= DUR:
        return
    for m0, m1 in MUTE:
        if m0 <= t < m1:
            return
        if t < m0 < t + d:
            d = m0 - t
    d = min(d, DUR - t)
    ev.setdefault(inst, []).append((int(t * TPS), "note_on", n, max(1, min(127, int(v)))))
    ev[inst].append((int((t + d) * TPS), "note_off", n, 0))


def chord(inst, t, ns, d, v):
    for n in ns:
        note(inst, t, n, d, v)


# ---------------------------------------------------------------- open + the standoff
note("bell", C["open"] + 0.3, 62, 4.0, 62)
note("pad", C["open"] + 0.2, 38, C["dome"] - C["open"], 60)
note("strings", C["stand"], 26, C["dome"] - C["stand"], 70)
t, gap = C["stand"] + 0.6, 1.1
while t < C["dome"] - 0.2:                                        # heartbeat, faster toward the fight
    note("timp", t, 38, 0.3, 80)
    note("timp", t + 0.18, 38, 0.3, 60)
    t += gap
    gap = max(0.45, gap * 0.95)
chord("trombone", C["capt"], [38, 45], C["devl"] - C["capt"], 70)
for k, n in enumerate([50, 51, 53, 55, 56, 57, 60, 62]):          # rising tremolo after his line
    t = C["devl"] + 3.4 + k * ((C["dome"] - C["devl"] - 3.4) / 8)
    note("trem", t, n, 0.9, 60 + k * 7)
note("choir", C["devl"] + 4.0, 62, C["dome"] - C["devl"] - 4.0, 70)

# ---------------------------------------------------------------- THE BATTLE (132 BPM, D minor)
B = 60 / 132
end = C["golem"]
OST = [38, 38, 41, 38, 43, 38, 41, 40]
CH = [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 49, 52]]   # Dm Bb C A
RIFF = [(0, 62, 1), (1, 65, 1), (2, 67, 1), (3, 69, 2), (5, 72, 1), (6, 69, 1), (7, 67, 1), (8, 65, 2), (10, 64, 2),
        (12, 62, 3), (15, 61, 1)]
bar = 0
t = C["dome"]
while t < end - 0.05:
    ch = CH[bar % 4]
    for k in range(8):                                            # string ostinato in 8ths
        note("strings", t + k * B / 2, OST[k] + (5 if bar % 4 == 1 else 0) - (2 if bar % 4 == 3 else 0), B / 2 * 0.9,
             96 if k % 2 == 0 else 80)
    note("taiko", t, 36, 0.5, 120)
    note("taiko", t + 2 * B, 36, 0.5, 112)
    note("timp", t, 38, 0.6, 105)
    for k in range(16):                                           # hand drums (tabla-like) in 16ths
        note("drum", t + k * B / 4, 60 if k % 4 in (0, 3) else 61, 0.1, 70 if k % 4 == 0 else 48)
    for k in (1, 3):
        note("drum", t + k * B, 38, 0.1, 95)                      # snare backbeat
    note("drum", t + 3.5 * B, 47, 0.1, 90)
    note("drum", t + 3.75 * B, 45, 0.1, 95)
    if bar % 2 == 0:
        chord("brass", t, ch, B * 1.5, 105)
        chord("brass", t + 2.5 * B, ch, B * 0.5, 95)
        note("drum", t, 49, 1.0, 90)
    chord("choir", t, [ch[0], ch[2]], 4 * B, 72)
    if bar >= 2:                                                  # the sitar riff joins
        for b0, n, d in RIFF:
            if b0 // 4 == bar % 4:
                pass
        for b0, n, d in RIFF:
            if (bar % 4) * 4 <= b0 < (bar % 4) * 4 + 4:
                note("sitar", t + (b0 - (bar % 4) * 4) * B, n, d * B * 0.95, 100)
                note("violin", t + (b0 - (bar % 4) * 4) * B, n + 12, d * B * 0.95, 70)
    t += 4 * B
    bar += 1

# ---------------------------------------------------------------- the golem, the charge, the strike
g0, g1 = C["golem"], C["charge"]
chord("trombone", g0, [26, 38], g1 - g0, 115)
chord("brass", g0, [38, 39], 1.4, 110)
note("hit", g0 + 0.05, 38, 1.0, 120)
for k, n in enumerate([38, 39, 38, 41, 39]):
    note("trombone", g0 + 1.5 + k * 1.3, n + 12, 1.2, 105)
chord("choir", g0 + 1.5, [50, 51], g1 - g0 - 1.5, 90)
for k in range(int((g1 - g0) / 0.12)):
    note("timp", g0 + 4.0 + k * 0.12, 38, 0.12, min(120, 55 + k))
s0, s1 = C["charge"], C["strike"]
for k, ch in enumerate([[50, 53, 57], [51, 55, 58], [53, 57, 60], [55, 58, 62], [57, 61, 64]]):
    chord("brass", s0 + k * (s1 - s0) / 5, ch, (s1 - s0) / 5, 100 + k * 5)
for k in range(int((s1 - s0 + 0.9) / 0.06)):
    note("drum", s0 + k * 0.06, 38, 0.05, min(127, 60 + k * 2))
hit = C["strike"] + 0.95
note("hit", hit, 50, 1.2, 127)
chord("brass", hit, [26, 38, 45], 2.5, 125)
chord("trombone", hit, [26, 38], 3.0, 127)
note("timp", hit, 26, 2.0, 127)
note("taiko", hit, 36, 1.0, 127)
note("drum", hit, 49, 3.0, 120)
note("drum", hit, 57, 3.0, 110)
chord("choir", hit, [50, 57, 62], C["down"] + 3.0 - hit, 95)
note("violin", C["down"] + 1.0, 86, C["title"] - C["down"] - 1.2, 42)          # the silence: one held high note
note("slowstr", C["gohome"], 50, C["title"] - C["gohome"], 48)
note("slowstr", C["gohome"], 57, C["title"] - C["gohome"], 44)

# ---------------------------------------------------------------- title: heroic fanfare (D major)
T0 = C["title"] + 0.6
note("hit", T0, 50, 1.0, 120)
note("timp", T0, 38, 1.0, 125)
FAN = [(0, 62, 0.45), (0.45, 66, 0.25), (0.7, 69, 1.0), (1.7, 71, 0.5), (2.2, 69, 0.5), (2.7, 74, 1.6)]
for tt, n, d in FAN:
    note("horn", T0 + tt, n, d, 112)
    note("brass", T0 + tt, n - 12, d, 105)
chord("choir", T0, [50, 57, 62, 66], C["herald"] - T0, 95)
chord("strings", T0, [38, 50], C["herald"] - T0, 95)
for k in range(4):
    note("timp", T0 + 2.7 + k * 0.22, 38, 0.2, 90 + k * 8)

# ---------------------------------------------------------------- the herald: festive drums and brass
h0 = C["herald"]
nm, rk = C["throne"] + 6.3, C["throne"] + 9.0
MUTE.append((rk + 0.02, C["ride"]))                                # his future breaks through: the music dies
B2 = 60 / 104
t = h0 + 0.5
while t < C["throne"] - 0.3:
    for k, (n, v) in enumerate([(45, 100), (50, 70), (45, 80), (48, 95), (50, 70), (45, 85), (48, 70), (50, 80)]):
        note("drum", t + k * B2 / 2, n, 0.1, v)                   # dhol-like toms
    chord("brass", t, [50, 54, 57], B2 * 1.5, 80)
    t += 4 * B2
for k, n in enumerate([62, 66, 69, 71, 69, 66, 64, 62]):
    note("flute", h0 + 0.6 + k * 0.55, n + 12, 0.5, 80)

# ---------------------------------------------------------------- the love theme (as in the teaser)
Dm, A, Bm, G = [50, 57, 62, 66], [45, 52, 57, 61], [47, 54, 59, 62], [43, 50, 55, 59]
PROGR = [Dm, A, Bm, G]
MEL = [(1.2, 74, 0.6), (1.8, 76, 0.6), (2.4, 78, 1.2), (3.6, 76, 0.6), (4.2, 73, 0.6), (4.8, 74, 1.2),
       (6.0, 78, 0.6), (6.6, 81, 0.6), (7.2, 79, 1.0), (8.2, 78, 1.2)]
th = C["throne"] + 0.2
for i, ch in enumerate(PROGR):
    t0 = th + i * 2.4
    pat = [ch[0], ch[1], ch[2], ch[3], ch[2] + 12, ch[3]]
    for k in range(8):
        note("piano", t0 + k * 0.3, pat[k % 6] + 12, 1.0, 58 if k % 6 else 70)
    note("piano", t0, ch[0] - 12, 2.4, 64)
    if i:
        chord("slowstr", t0, [n + 12 for n in ch[1:]], 2.6, 58 + i * 6)
        note("cello", t0, ch[0], 2.6, 64)
for tt, n, d in MEL:
    note("flute", th + tt, n, d * 0.97, 76)
for k, n in enumerate([62, 66, 69, 74, 78, 81, 86]):
    note("harp", th + 5.75 + k * 0.04, n, 1.5, 66)

# DEVANSH lands on his smile: a warm heroic swell; then RAKTAASUR: silence and his motif
note("hit", nm, 50, 1.0, 110)
note("timp", nm, 38, 1.4, 115)
chord("horn", nm, [62, 66, 69], rk - nm, 100)
chord("choir", nm, [62, 66, 69, 74], rk - nm, 95)
MUTE.remove((rk + 0.02, C["ride"]))
MOTIF = [(0.0, 38, 0.5), (0.5, 41, 0.2), (0.7, 40, 0.2), (0.9, 38, 0.4)]
for tt, n, d in MOTIF:
    note("trombone", rk + tt, n - 12, d, 100)
    note("trombone", rk + tt, n, d, 90)

# ---------------------------------------------------------------- the forest (D major, chords every 2.4 s)
f0, f1 = C["ride"], C["water"]
quiet = [(C["tline"] + 0.4, C["dline"] + 6.0), (C["bline"] + 0.8, C["bline"] + 4.4)]


def thin(t):
    return any(a <= t < b for a, b in quiet)


FMEL = [(0.0, 78, 0.6), (0.6, 76, 0.6), (1.2, 74, 1.2), (2.4, 73, 0.6), (3.0, 74, 0.6), (3.6, 76, 1.2),
        (4.8, 78, 0.6), (5.4, 81, 0.6), (6.0, 83, 0.9), (6.9, 81, 0.3), (7.2, 78, 1.2), (8.4, 76, 0.6), (9.0, 74, 0.6)]
i = 0
t = f0 + 0.3
while t < f1 - 0.3:
    ch = PROGR[i % 4]
    tn = thin(t)
    for k in range(8):                                            # sitar + harp arpeggio
        nn = [ch[0], ch[1], ch[2], ch[3], ch[2] + 12, ch[3]][k % 6] + 12
        note("harp", t + k * 0.3, nn, 0.9, 52 if tn else 64)
        if not tn and k % 2 == 0:
            note("sitar", t + k * 0.3, nn + 12, 0.28, 52)
    chord("slowstr", t, [n + 12 for n in ch[1:]], 2.5, 48 if tn else 60)
    note("cello", t, ch[0], 2.5, 50 if tn else 62)
    if not tn:
        for k, (n, v) in enumerate([(60, 55), (61, 35), (61, 40), (60, 45), (63, 40), (61, 35)]):
            note("drum", t + k * 0.4, n, 0.1, v)                  # soft hand drums
    t += 2.4
    i += 1
for start in (f0 + 1.5, C["climb"] + 0.8, C["pick"] + 0.6):        # bansuri melody (not under the voices)
    for tt, n, d in FMEL:
        if not thin(start + tt) and start + tt < f1 - 0.5:
            note("flute", start + tt, n, d * 0.97, 78)
for k, n in enumerate([62, 66, 69, 74, 78, 81, 86, 90]):           # 'For you... I climb': a harp sigh
    note("harp", C["dline"] + 5.7 + k * 0.05, n, 1.6, 70)
tk = C["tuck"]                                                     # the flower behind her ear: strings swell + voice
chord("slowstr", tk + 2.5, [62, 66, 69, 74], 6.5, 72)
for tt, n, d in [(3.0, 74, 1.4), (4.4, 78, 1.0), (5.4, 76, 2.4)]:
    note("voice", tk + tt, n, d, 64)
for k, n in enumerate([74, 78, 81, 86]):
    note("celesta", tk + 4.4 + k * 0.08, n, 1.0, 60)

# ---------------------------------------------------------------- water magic + the chase (playful, 120 BPM)
B3 = 0.5
w0, w1 = C["water"], C["endcard"]
i = 0
t = w0 + 0.2
while t < w1 - 1.2:
    ch = PROGR[i % 4]
    for k in range(8):
        note("pizz", t + k * B3 / 2, [ch[0], ch[2], ch[1] + 12, ch[2]][k % 4], 0.2, 80)
    full = t >= C["chase"]
    for k in range(8):
        note("drum", t + k * B3 / 2, 60 if k % 2 == 0 else 61, 0.1, (75 if full else 55) - (0 if k % 2 == 0 else 15))
    if full:
        chord("slowstr", t, [n + 12 for n in ch[1:]], 4 * B3, 70)
        note("cello", t, ch[0] - 12, 4 * B3, 70)
    t += 4 * B3
    i += 1
for k, n in enumerate([74, 76, 78, 81, 83, 86, 88, 90, 93]):         # water rises: celesta + flute run
    note("celesta", w0 + 3.4 + k * 0.09, n, 0.6, 72)
    note("flute", w0 + 3.6 + k * 0.09, n - 12, 0.1, 70)
for k, n in enumerate([86, 83, 81, 78, 74]):                       # the splash
    note("celesta", w0 + 6.9 + k * 0.06, n, 0.8, 80)
c0 = C["chase"] + 0.3
for start in (c0, c0 + 4.8):
    for tt, n, d in FMEL[:9]:
        if start + tt < w1 - 1.0:
            note("flute", start + tt * 0.8, n, d * 0.75, 88)
            note("violin", start + tt * 0.8, n, d * 0.75, 60)
chord("slowstr", w1 - 1.6, [62, 66, 69, 74], 3.0, 80)               # resolve as the picture fades

# ---------------------------------------------------------------- end card
e0 = C["endcard"]
chord("slowstr", e0 + 0.3, [50, 57, 62, 66], DUR - e0 - 0.3, 66)
note("harp", e0 + 0.4, 74, 2.0, 60)
note("bell", e0 + 0.4, 62, 3.0, 50)
for tt, n, d in MOTIF:                                             # a quiet hint of what is coming
    note("trombone", e0 + 2.6 + tt * 1.6, n - 12, d * 1.6, 72)
note("timp", e0 + 2.6, 26, 1.5, 70)

# 16 MIDI channels are not enough: render two groups and mix them
insts = sorted(k for k in ev if k != "drum")
groups = [insts[:15] + ["drum"], insts[15:]]
parts = []
for gi, grp in enumerate(groups):
    if not grp:
        continue
    mid = mido.MidiFile(ticks_per_beat=TPS)
    tr0 = mido.MidiTrack()
    tr0.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    mid.tracks.append(tr0)
    ch = 0
    for inst in grp:
        if inst not in ev:
            continue
        if inst == "drum":
            c = 9
        else:
            c = ch + (1 if ch >= 9 else 0)
            ch += 1
        tr = mido.MidiTrack()
        if inst != "drum":
            tr.append(mido.Message("program_change", channel=c, program=PROG[inst], time=0))
        tr.append(mido.Message("control_change", channel=c, control=91, value=85, time=0))
        es = sorted(ev[inst], key=lambda e: (e[0], e[1] == "note_on"))
        last = 0
        for tk_, typ, n, v in es:
            tr.append(mido.Message(typ, channel=c, note=n, velocity=v, time=tk_ - last))
            last = tk_
        mid.tracks.append(tr)
    midp = os.path.join(HERE, f"part1a_score_{gi}.mid")
    mid.save(midp)
    raw = os.path.join(HERE, f"_p1a_raw{gi}.wav")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-F", raw, SF2, midp], check=True,
                   capture_output=True)
    parts.append(raw)
wav = os.path.join(HERE, "part1a_score.wav")
ins = sum([["-i", p] for p in parts], [])
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
                f"amix=inputs={len(parts)}:normalize=0,atrim=0:{DUR},afade=t=out:st={DUR - 1.2}:d=1.2", wav], check=True)
for p in parts:
    os.remove(p)
print("wrote part1a_score.wav")
