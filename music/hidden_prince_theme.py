"""THE HIDDEN PRINCE - main theme song (original instrumental, 84 bpm, D minor, ~83 s). Lyrics will be written to the melody.

Structure (bar = 4 beats = 2.857 s):
  Intro      4 bars  Nila's lullaby on santoor + tanpura + piano            Dm  Bb  Gm  A
  Verse      8 bars  bansuri carries the vocal melody, piano, soft dhol      Dm Bb F C | Dm Bb Gm A
  Pre-chorus 4 bars  build: tremolo strings, rising melody, taiko, riser     Bb  C  Dm  A
  Chorus     8 bars  full: violin + 'ah' voice melody, choir, brass, drums   Dm Bb F C | Dm Bb Gm A
  Outro      4 bars  the lullaby returns, final D chord + bell                Dm  Bb  Gm  D
Outputs: hidden_prince_theme.wav/.mp3 (full mix) and hidden_prince_theme_melody_guide.wav/.mp3 (melody + piano, for lyrics).
"""
import os
import subprocess
import wave

import numpy as np

import mass_kit as m

HERE = os.path.dirname(os.path.abspath(__file__))
SR = m.SR
BPM = 84
B = 60 / BPM
BAR = 4 * B

CH = {"Dm": [50, 53, 57], "Bb": [46, 50, 53], "F": [48, 53, 57], "C": [48, 52, 55], "Gm": [50, 55, 58], "A": [49, 52, 57],
      "D": [50, 54, 57]}
ROOT = {"Dm": 38, "Bb": 34, "F": 41, "C": 36, "Gm": 43, "A": 33, "D": 38}
INTRO = ["Dm", "Bb", "Gm", "A"]
VERSE = ["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm", "A"]
PRE = ["Bb", "C", "Dm", "A"]
CHORUS = ["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm", "A"]
OUTRO = ["Dm", "Bb", "Gm", "D"]
T_INTRO, T_VERSE = 0.0, 4 * BAR
T_PRE = T_VERSE + 8 * BAR
T_CHORUS = T_PRE + 4 * BAR
T_OUTRO = T_CHORUS + 8 * BAR
DUR = T_OUTRO + 4 * BAR + 3.0

# melodies as (midi or None, beats)
LULLABY = [(74, 1), (72, .5), (69, 1.5), (72, 1), (74, 2), (None, 2), (74, 1), (76, .5), (77, 1.5), (76, 1), (74, 3), (None, 1)]
VERSE_MEL = [(62, 1), (65, 1), (69, 1.5), (67, .5), (65, 2), (62, 2),
             (60, 1), (65, 1), (69, 1), (72, 1), (70, 1.5), (69, .5), (67, 2),
             (62, 1), (65, 1), (69, 1.5), (70, .5), (72, 2), (69, 2),
             (70, 1), (69, 1), (67, 1), (65, 1), (64, 3), (None, 1)]
PRE_MEL = [(65, 1), (67, 1), (69, 2), (67, 1), (69, 1), (72, 2), (74, 2), (72, 1), (69, 1), (73, 3), (None, 1)]
CHORUS_MEL = [(74, 1.5), (72, .5), (74, 2), (77, 1.5), (76, .5), (74, 2), (72, 1), (74, 1), (76, 1), (77, 1), (76, 3), (None, 1),
              (74, 1.5), (72, .5), (74, 2), (77, 1), (79, 1), (81, 2), (79, 1), (77, 1), (76, 1), (74, 1), (73, 2), (74, 2)]


def secs(mel):
    return [(n, d * B) for n, d in mel]


def flute(mel):
    """bansuri can't take rests: drop trailing rests, hold the previous note through inner ones."""
    out = []
    for n, d in secs(mel):
        if n is None:
            if out:
                out[-1] = (out[-1][0], out[-1][1] + d)
        else:
            out.append((n, d))
    return out


def notes_of(mel, t0):
    """Yield (time, midi, dur) for discrete instruments (santoor, piano)."""
    t = t0
    for n, d in mel:
        if n is not None:
            yield t, n, d * B
        t += d * B


def build(full=True):
    mx = m.Mix(DUR + 1.5)

    def chords(prog, t0, style):
        for k, c in enumerate(prog):
            t = t0 + k * BAR
            if style in ("soft", "verse", "outro"):
                arp = [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][1] + 24]
                for j in range(8):
                    mx.add(m.piano(arp[[0, 1, 2, 3, 2, 1, 2, 1][j]], 2.2, 0.4), t + j * B / 2, 0.3, 0.2 if j % 2 else -0.2, 0.6)
            if not full:
                continue
            mx.add(m.bowed([(ROOT[c], BAR + 0.2)], "cello", attack=0.6 if style != "chorus" else 0.15, release=0.4), t,
                   0.3 if style != "chorus" else 0.5, -0.15, 0.5)
            if style == "pre":
                mx.add(m.tremolo_strings([CH[c][0] + 12, CH[c][2] + 12], BAR), t, 0.35, 0.1, 0.5)
            if style == "chorus":
                mx.add(m.choir([n + 12 for n in CH[c]], BAR + 0.3, "ah", voices=4, attack=0.15), t, 0.42, 0, 0.8)
                for j in range(8):
                    mx.add(m.strings_stacc(CH[c][j % 3] + 12, 0.16), t + j * B / 2, 0.28, 0.3 if j % 2 else -0.3, 0.3)
                if k % 2 == 0:
                    mx.add(m.brass(ROOT[c] + 12, BAR * 0.9, 1.1), t, 0.3, 0, 0.5)

    # ---------------- intro: Nila's lullaby
    if full:
        mx.add(m.tanpura(50, 4 * BAR + 1), T_INTRO, 0.25, 0, 0.3)
    chords(INTRO, T_INTRO, "soft")
    for t, n, d in notes_of(LULLABY, T_INTRO + 0.05):
        mx.add(m.santoor(n, 2.2, 0.6), t, 0.48, 0.15, 0.7)

    # ---------------- verse: bansuri sings the melody
    chords(VERSE, T_VERSE, "verse")
    mx.add(m.bansuri(flute(VERSE_MEL), vib=0.012), T_VERSE, 0.2 if full else 0.3, 0.05, 0.6)
    if full:
        for k in range(8):
            t = T_VERSE + k * BAR
            mx.add(m.dhol_bass(1.0, 0.5), t, 0.25, 0, 0.2)
            mx.add(m.dhol_bass(1.1, 0.4), t + 2.5 * B, 0.18, 0, 0.2)
            mx.add(m.dhol_slap(0.12), t + B, 0.1, 0.3, 0.2)
            mx.add(m.dhol_slap(0.12), t + 3 * B, 0.1, -0.3, 0.2)

    # ---------------- pre-chorus: the build
    chords(PRE, T_PRE, "pre")
    mx.add(m.bowed(secs(PRE_MEL), "violin", vib=0.01, attack=0.2), T_PRE, 0.42 if full else 0.6, 0.1, 0.6)
    if not full:
        mx.add(m.bansuri(flute(PRE_MEL), vib=0.012), T_PRE, 0.22, 0, 0.6)
    if full:
        for k in range(16):
            mx.add(m.taiko(0.9 + 0.02 * k, 0.8), T_PRE + k * B, 0.22 + 0.025 * k, (k % 2) * 0.4 - 0.2, 0.3)
        mx.add(m.riser(4 * BAR * 0.5, 200, 3500), T_PRE + 2 * BAR, 0.35, 0, 0.3)
        mx.add(m.cymbal_swell(2.2), T_CHORUS - 2.2, 0.4, 0, 0.5)

    # ---------------- chorus: the anthem
    chords(CHORUS, T_CHORUS, "chorus")
    mx.add(m.bowed(secs(CHORUS_MEL), "violin", vib=0.012, attack=0.12), T_CHORUS, 0.5 if full else 0.6, 0.1, 0.6)
    mx.add(m.voice(secs(CHORUS_MEL), "ah"), T_CHORUS, 0.35 if full else 0.5, -0.1, 0.7)
    if full:
        mx.add(m.bowed([(n - 12 if n else None, d) for n, d in secs(CHORUS_MEL)], "cello", vib=0.008, attack=0.12),
               T_CHORUS, 0.28, -0.2, 0.5)
        mx.add(m.taiko(0.7, 2.5), T_CHORUS, 0.9, 0, 0.6)
        mx.add(m.cymbal(3.0), T_CHORUS, 0.45, 0, 0.5)
        for k in range(8):
            t = T_CHORUS + k * BAR
            for bt, g in ((0, 0.55), (1.5, 0.35), (2, 0.5), (3.5, 0.3)):
                mx.add(m.taiko(0.85, 1.0), t + bt * B, g, 0, 0.3)
            mx.add(m.dhol_slap(0.15), t + B, 0.22, 0.3, 0.2)
            mx.add(m.dhol_slap(0.15), t + 3 * B, 0.22, -0.3, 0.2)
        mx.add(m.cymbal(2.5), T_CHORUS + 4 * BAR, 0.35, 0, 0.5)

    # ---------------- outro: the lullaby returns, resolve to D major
    chords(OUTRO, T_OUTRO, "outro")
    for t, n, d in notes_of(LULLABY, T_OUTRO + 0.05):
        mx.add(m.santoor(n, 2.4, 0.55), t, 0.45, 0.15, 0.8)
    if full:
        mx.add(m.choir([62, 66, 69], 2 * BAR, "oo", voices=3, attack=1.5), T_OUTRO + 2 * BAR, 0.3, 0, 0.9)
        mx.add(m.bowed([(38, 2 * BAR + 2)], "cello", attack=1.0), T_OUTRO + 3 * BAR, 0.35, 0, 0.7)
        mx.add(m.bell(587.3, 4.0), T_OUTRO + 3 * BAR, 0.35, 0, 0.9)
    return mx.render(tail=3.0, drive=1.15, fade_out=2.5)[:, : int(DUR * SR)]


def save(name, out):
    wav = os.path.join(HERE, name + ".wav")
    with wave.open(wav, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((out.T * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", os.path.join(HERE, name + ".mp3")], check=True)
    print("wrote", name, f"{len(out[0]) / SR:.1f} s")


if __name__ == "__main__":
    save("hidden_prince_theme", build(True))
    save("hidden_prince_theme_melody_guide", build(False))
    print(f"sections: intro 0.0  verse {T_VERSE:.1f}  pre {T_PRE:.1f}  chorus {T_CHORUS:.1f}  outro {T_OUTRO:.1f}")
