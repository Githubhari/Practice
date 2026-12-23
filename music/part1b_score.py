"""ORIGIN PART 1B - THE KING'S PROMISE: original cinematic score on real recorded instruments (sampler.py).
Piano-led, warm strings and solo violin (modern Tamil/Telugu film-score feel), lined up to the cut by P1A_CUES.
Keys: F major (love) / D minor (loss, the lullaby, Tara's fight). Tara's hum in the lullaby clip sits on D.
 open      a single piano phrase over a soft string bed
 promise   the LOVE THEME: piano arpeggios, strings, violin (F  C/E  Dm  Bb)
 fall      the music stops on his fall: a low hit, high tremolo strings, then nothing
 smile     solo piano, cello under the king's words (Dm Bb F C)
 still     the ELEGY: solo violin over strings, piano, rising then fading to silence
 crown     dark: basses + cello on D, a low horn semitone (D - Eb), soft timpani
 wedding   bright F major: full strings, harp, flute melody, choir on the petals
 thread    the love theme, intimate: piano + violin
 swing     light piano ostinato, pizzicato, flute counter-line
 lullaby   only a soft D bed (pad + cello + harp) under her humming
 river     mystery: tremolo strings, harp, celesta
 raiders   tension: cello ostinato, taiko pulse, low brass
 saving    the build: strings crescendo, choir
 rise..light TARA'S THEME, epic 96 BPM: taiko + timpani, string ostinato, horns + brass, choir
 run/mother warm resolve: strings + piano, love theme fragment
 watch     the shadow: basses, low piano, the horn semitone
 decree    a low hit, brass + timpani under the decree
 law       sad piano
 why/stronger the love theme, soft and hopeful, swelling on "stronger than Shakti"
 throne    dark drone, timpani roll crescendo
 end       the final hit, low strings, one piano note
"""
import json
import os

from sampler import Score

HERE = os.path.dirname(os.path.abspath(__file__))
C = json.loads(os.environ["P1A_CUES"])
DUR = C["DUR"]
sc = Score(DUR)
N, CH = sc.note, sc.chord
ORDER = ["open", "promise", "fall", "smile", "ipromise", "still", "crown", "wedding", "thread", "wait", "swing",
         "lullaby", "river", "raiders", "saving", "rise", "shield", "ribbons", "light", "run", "mother", "watch",
         "decree", "law", "why", "stronger", "throne", "end"]
T = {k: C[k] for k in ORDER}
NXT = {k: (C[ORDER[i + 1]] if i + 1 < len(ORDER) else DUR) for i, k in enumerate(ORDER)}

Q = 60 / 72          # a quarter note at 72 BPM
E8 = Q / 2

# chords as (bass, [upper voices])
F_, C_E, DM, BB, C_, GM, A_, AM = ((41, [57, 60, 65]), (40, [55, 60, 64]), (38, [57, 62, 65]), (34, [58, 62, 65]),
                                   (36, [55, 60, 64]), (31, [55, 58, 62]), (33, [57, 61, 64]), (33, [57, 60, 64]))
LOVE = [(69, 1), (72, 1), (74, 1), (72, 1), (69, 1), (67, 1), (65, 2),
        (69, 1), (72, 1), (77, 1.5), (76, 0.5), (74, 1), (72, 1), (74, 2)]
ELEGY = [(74, 2), (77, 1), (76, 1), (74, 1.5), (73, 0.5), (74, 2), (69, 2), (70, 1), (69, 1), (67, 1), (65, 1),
         (64, 2), (62, 2)]
LULLABY = [(74, 1), (72, .5), (69, 1.5), (72, 1), (74, 2), (None, 2), (74, 1), (76, .5), (77, 1.5), (76, 1), (74, 3)]


def melody(inst, t0, mel, beat, vel, end=None, octave=0):
    t = t0
    for n, b in mel:
        d = b * beat
        if end is not None and t >= end - 0.2:
            break
        if n is not None:
            N(inst, t, n + 12 * octave, min(d * 0.97, (end or 1e9) - t), vel)
        t += d
    return t


def piano_arp(t0, chords, bar, vel, end):
    """Left-hand octave + right-hand broken chord in eighths, one chord per bar."""
    t = t0
    i = 0
    while t < end - 0.1:
        b, up = chords[i % len(chords)]
        N("piano", t, b, bar, vel)
        N("piano", t, b + 12, bar, vel - 12)
        pat = [b + 12, up[0], up[1], up[2], up[1] + 12, up[2], up[1], up[0]]
        for k, n in enumerate(pat):
            tk = t + k * bar / len(pat)
            if tk < end - 0.05:
                N("piano", tk, n, bar / len(pat) * 2.2, vel - 18 + (8 if k == 4 else 0))
        t += bar
        i += 1


def pad(inst, t0, chords, bar, vel, end, octave=0):
    t, i = t0, 0
    while t < end - 0.1:
        b, up = chords[i % len(chords)]
        d = min(bar, end - t)
        CH(inst, t, [n + 12 * octave for n in up], d + 0.3, vel)
        t += bar
        i += 1


def bass_line(inst, t0, chords, bar, vel, end):
    t, i = t0, 0
    while t < end - 0.1:
        N(inst, t, chords[i % len(chords)][0], min(bar, end - t) + 0.2, vel)
        t += bar
        i += 1


def hit(t, vel=120, low=26):
    N("timp", t, low, 2.0, vel)
    N("bass", t, low, 1.5, vel - 10)
    N("taiko", t, 36, 1.5, vel - 15)


# ---- open: one piano phrase over a soft bed
CH("strings2", T["open"], [50, 57, 62], NXT["open"] - T["open"] + 0.6, 45)
for k, n in enumerate([69, 72, 74, 77]):
    N("piano", T["open"] + 0.5 + k * 0.55, n, 1.5, 62)

# ---- promise: the love theme (warm), up to the fall
t0, t1 = T["promise"], T["fall"] + 1.7
LOVE_CH = [F_, C_E, DM, BB]
piano_arp(t0, LOVE_CH, 2 * Q, 70, t1)
pad("strings", t0, LOVE_CH, 2 * Q, 50, t1)
bass_line("cello", t0, LOVE_CH, 2 * Q, 55, t1)
melody("violin", t0 + 2 * Q, LOVE, Q, 74, end=t1)

# ---- fall: the music stops on his fall -> a low hit, high tremolo, silence
tf = T["fall"] + 1.9
hit(tf, 105, 26)
CH("trem", tf + 0.3, [74, 77, 81], 5.0, 48)
N("bass", tf, 26, 6.0, 55)

# ---- smile + I promise: solo piano, cello melody under the king's last words
t0, t1 = T["smile"], T["still"]
SAD = [DM, BB, F_, C_]
for i in range(int((t1 - t0) / (2 * Q)) + 1):
    tb = t0 + i * 2 * Q
    if tb < t1 - 0.2:
        b, up = SAD[i % 4]
        N("piano", tb, b + 12, 2 * Q + 0.6, 58)
        CH("piano", tb + Q * 0.5, up, 2 * Q, 48, spread=0.12)
CH("strings2", t0, [50, 57, 62], t1 - t0, 40)
melody("cello", t0 + Q, [(62, 2), (65, 1), (64, 1), (62, 3), (57, 1), (58, 2), (57, 2)], Q, 62, end=t1)

# ---- still: the elegy - solo violin over strings, swelling then fading out
t0, t1 = T["still"], T["crown"]
ELE_CH = [DM, BB, GM, A_]
pad("strings", t0, ELE_CH, 2 * Q, 58, t1 - 0.5)
bass_line("bass", t0, ELE_CH, 2 * Q, 50, t1 - 0.5)
melody("violin", t0 + 0.3, ELEGY, Q * 0.8, 84, end=t1 - 0.4)
for i in range(int((t1 - t0) / (2 * Q))):
    N("piano", t0 + i * 2 * Q, ELE_CH[i % 4][0] + 24, 2 * Q, 50)

# ---- crown: dark - basses + cello on D, a low horn semitone, soft timpani
t0, t1 = T["crown"], T["wedding"]
N("bass", t0, 26, t1 - t0, 70)
N("cello", t0, 38, t1 - t0, 58)
for k, (n, d) in enumerate([(50, 2.0), (51, 2.6), (50, 3.0)]):
    N("horn", t0 + 1.0 + k * 2.6, n, d, 70)
for k in range(4):
    N("timp", t0 + 0.5 + k * 2.2, 26, 1.5, 55 + k * 10)
N("piano", t0 + 5.6, 26, 3.0, 80)
N("piano", t0 + 5.6, 38, 3.0, 70)

# ---- wedding: bright F major - strings, harp, flute melody, choir on the petals (~4.5 s in)
t0, t1 = T["wedding"], T["thread"]
WED = [F_, BB, F_, C_]
pad("strings", t0, WED, 2 * Q, 72, t1)
bass_line("cello", t0, WED, 2 * Q, 65, t1)
for i in range(int((t1 - t0) / E8)):
    b, up = WED[int(i * E8 / (2 * Q)) % 4]
    N("harp", t0 + i * E8, [up[0], up[1], up[2], up[1]][i % 4] + 12, 1.0, 62)
melody("flute", t0 + 0.4, LOVE, Q * 0.75, 80, end=t1, octave=0)
for k, n in enumerate([65, 69, 72, 77, 81, 84, 89]):                 # harp glissando as the petals rise
    N("harp", t0 + 4.4 + k * 0.06, n, 1.5, 85)
CH("choir", t0 + 4.5, [65, 69, 72], t1 - t0 - 4.5, 70)
N("glock", t0 + 4.5, 89, 2.0, 60)

# ---- thread + wait: the love theme, intimate (piano + violin)
t0, t1 = T["thread"], T["swing"]
piano_arp(t0, LOVE_CH, 2 * Q, 60, t1)
CH("strings2", t0, [53, 57, 60], t1 - t0, 40)
melody("violin", T["thread"] + 0.5, LOVE[:7], Q, 70, end=T["wait"])
melody("violin", T["wait"] + 0.2, LOVE[7:], Q * 0.8, 76, end=t1)

# ---- swing: light piano ostinato, pizzicato, flute counter-line
t0, t1 = T["swing"], T["lullaby"]
SW = [F_, DM, BB, C_]
piano_arp(t0, SW, 2 * Q * 0.85, 60, t1)
for i in range(int((t1 - t0) / Q)):
    b, up = SW[int(i / 2) % 4]
    N("pizz", t0 + i * Q, b + 12, 0.4, 70)
melody("flute", t0 + 1.0, [(77, 1), (76, 0.5), (74, 0.5), (72, 1), (69, 1), (70, 1), (72, 2), (74, 2)], Q, 64, end=t1)

# ---- lullaby: only a soft D bed under her humming
t0, t1 = T["lullaby"], T["river"]
CH("pad", t0, [50, 57, 62], t1 - t0, 50)
N("cello", t0, 38, t1 - t0, 40)
for k, n in enumerate([62, 69, 74, 77]):
    N("harp", t0 + 0.2 + k * 2.4, n, 2.0, 45)

# ---- river: mystery - tremolo strings, harp, celesta
t0, t1 = T["river"], T["raiders"]
CH("trem", t0, [62, 65, 69], t1 - t0, 40)
N("bass", t0, 26, t1 - t0, 45)
for k in range(int((t1 - t0) / 0.6)):
    N("celesta", t0 + k * 0.6, [74, 77, 81, 76][k % 4], 1.0, 40)
melody("musicbox", t0 + 1.0, LULLABY, 0.55, 45, end=t1)              # the lullaby, far away

# ---- raiders + saving: tension, then the build
t0, t1 = T["raiders"], T["rise"]
for i in range(int((t1 - t0) / E8)):
    tk = t0 + i * E8
    N("cello", tk, [38, 38, 41, 38][i % 4], E8 * 0.9, 72 + min(30, i))
    if i % 4 == 0:
        N("taiko", tk, 36, 1.0, 70 + min(40, i))
N("bass", t0, 26, t1 - t0, 60)
N("trombone", t0 + 1.0, 38, 3.0, 70)
N("trombone", t0 + 4.5, 39, 3.0, 75)
ts = T["saving"]
CH("strings", ts, [62, 65, 69, 74], t1 - ts, 75)
CH("choir", ts + 1.5, [62, 65, 69], t1 - ts - 1.5, 70)
for k in range(10):
    N("timp", t1 - 2.0 + k * 0.2, 26, 0.3, 60 + k * 6)

# ---- rise .. light: TARA'S THEME, epic 96 BPM
t0, t1 = T["rise"], T["run"]
B = 60 / 96
hit(t0, 125, 26)
CH("choir", t0, [62, 65, 69, 74], t1 - t0, 88)
FIGHT = [DM, BB, GM, A_]
i = 0
t = t0
while t < t1 - 0.05:
    for k in range(8):
        tk = t + k * B / 2
        if tk >= t1:
            break
        b, up = FIGHT[i % 4]
        N("strings", tk, up[k % 3] + 12, B * 0.45, 80)                # string ostinato (eighths)
        N("cello", tk, b + 12, B * 0.45, 82)
        if k in (0, 3, 6):
            N("taiko", tk, 36, 1.0, 105)
        if k == 4:
            N("taiko", tk, 41, 0.8, 90)
    N("bass", t, FIGHT[i % 4][0], 4 * B, 85)
    N("timp", t, FIGHT[i % 4][0] if FIGHT[i % 4][0] > 28 else 26, 1.2, 95)
    t += 4 * B
    i += 1
TARA = [(62, 1), (65, 1), (69, 2), (67, 1), (65, 1), (64, 1), (62, 1), (69, 1), (70, 1), (72, 2), (70, 1), (69, 1),
        (67, 2), (69, 4)]
tm = melody("horn", T["shield"], TARA, B, 105, end=T["light"] + 0.5)
melody("brass", T["light"], [(74, 2), (77, 2), (81, 4), (79, 2), (77, 2), (74, 4)], B, 105, end=t1)
hit(T["shield"] + 3.0, 115, 26)
hit(T["light"] + 4.2, 127, 26)
CH("brass", T["light"] + 4.2, [50, 57, 62, 65], 2.0, 110)

# ---- run + mother: warm resolve
t0, t1 = T["run"], T["watch"]
pad("strings", t0, [F_, C_, DM, BB], 2 * Q, 58, t1)
bass_line("cello", t0, [F_, C_, DM, BB], 2 * Q, 52, t1)
piano_arp(T["mother"], LOVE_CH, 2 * Q, 55, t1)
melody("violin", T["mother"] + 0.3, LOVE[:6], Q, 68, end=t1)

# ---- watch: the shadow - basses, low piano, the horn semitone
t0, t1 = T["watch"], T["decree"]
N("bass", t0, 26, t1 - t0 + 0.5, 65)
N("cello", t0, 38, t1 - t0 + 0.5, 50)
N("piano", t0 + 0.3, 26, 4.0, 75)
N("piano", t0 + 0.3, 27, 4.0, 60)                                     # a low cluster
N("horn", t0 + 2.5, 50, 2.5, 66)
N("horn", t0 + 5.0, 51, 3.5, 72)

# ---- decree: a low hit, brass + timpani
t0, t1 = T["decree"], T["law"]
hit(t0 + 2.8, 112, 26)
CH("trombone", t0 + 2.8, [38, 45], t1 - t0 - 2.8, 80)
CH("tuba", t0 + 2.8, [26], t1 - t0 - 2.8, 80)
CH("strings", t0 + 2.8, [50, 53, 56], t1 - t0 - 2.8, 62)              # D F Ab: the forbidden chord

# ---- law: sad piano
t0, t1 = T["law"], T["why"]
for i in range(int((t1 - t0) / (2 * Q)) + 1):
    tb = t0 + i * 2 * Q
    if tb < t1 - 0.3:
        b, up = SAD[i % 4]
        N("piano", tb, b + 12, 2 * Q + 0.5, 55)
        CH("piano", tb + Q * 0.5, up, 2 * Q, 45, spread=0.15)
CH("strings2", t0, [50, 57, 62], t1 - t0, 38)

# ---- why + stronger: the love theme, hopeful, swelling on "stronger than Shakti"
t0, t1 = T["why"], T["throne"]
piano_arp(t0, LOVE_CH, 2 * Q, 58, t1)
pad("strings", t0, LOVE_CH, 2 * Q, 52, t1)
melody("violin", T["stronger"] + 0.6, LOVE[7:], Q * 0.85, 82, end=t1 + 0.3)
CH("choir", T["stronger"] + 2.0, [65, 69, 72], t1 - T["stronger"] - 2.0, 55)

# ---- throne: dark drone, timpani roll crescendo into the end card
t0, t1 = T["throne"], T["end"]
N("bass", t0, 26, t1 - t0 + 0.5, 70)
N("cello", t0, 38, t1 - t0 + 0.5, 60)
CH("trem", t0 + 1.0, [50, 51], t1 - t0 - 1.0, 55)
N("piano", t0 + 0.2, 26, 4.0, 72)
nroll = int((t1 - t0 - 3.0) / 0.12)
for k in range(nroll):
    N("timp", t0 + 3.0 + k * 0.12, 26, 0.25, 40 + int(70 * k / max(nroll, 1)))

# ---- end card: the final hit, low strings, one piano note
t0 = T["end"]
hit(t0, 127, 26)
CH("brass", t0, [38, 45, 50], 2.5, 112)
CH("strings", t0, [38, 45, 50, 53], DUR - t0, 75)
N("piano", t0 + 1.5, 62, 2.5, 60)

sc.render(os.path.join(HERE, "part1b_score.wav"))
print("wrote part1b_score.wav")
