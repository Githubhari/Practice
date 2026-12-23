"""A small sample-based orchestra for the scores: real recorded notes (MusyngKite sample set, one file per note,
fetched once into music/_samples/), looped sustain for long notes, release fades, stereo placement and a
convolution hall reverb. Replaces the General-MIDI synth sound.

    from sampler import Score
    sc = Score(duration)
    sc.note("piano", t, 60, 1.5, 90)          # time (s), MIDI note, length (s), velocity
    sc.render("out.wav")
"""
import os
import subprocess
import urllib.request

import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_samples")
BASE = "https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/MusyngKite"
SR = 48000
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# name: (library instrument, sustained?, release s, pan -1..1, reverb send, mix gain)
INST = {
    "piano":    ("acoustic_grand_piano", False, 0.9, -0.15, 0.30, 1.6),
    "violin":   ("violin", True, 0.6, -0.35, 0.40, 0.9),
    "viola":    ("viola", True, 0.6, 0.1, 0.40, 0.8),
    "cello":    ("cello", True, 0.7, 0.35, 0.35, 1.0),
    "bass":     ("contrabass", True, 0.7, 0.4, 0.30, 0.9),
    "strings":  ("string_ensemble_1", True, 1.0, 0.0, 0.45, 0.75),
    "strings2": ("string_ensemble_2", True, 1.2, 0.0, 0.50, 0.7),
    "trem":     ("tremolo_strings", True, 0.6, 0.15, 0.45, 0.7),
    "pizz":     ("pizzicato_strings", False, 0.4, 0.2, 0.30, 0.9),
    "choir":    ("choir_aahs", True, 1.2, 0.0, 0.55, 0.7),
    "oohs":     ("voice_oohs", True, 1.2, -0.1, 0.55, 0.7),
    "horn":     ("french_horn", True, 0.8, 0.25, 0.45, 0.8),
    "brass":    ("brass_section", True, 0.6, 0.0, 0.40, 0.7),
    "trombone": ("trombone", True, 0.6, 0.3, 0.40, 0.8),
    "tuba":     ("tuba", True, 0.6, 0.3, 0.35, 0.8),
    "flute":    ("flute", True, 0.6, -0.3, 0.45, 0.7),
    "oboe":     ("oboe", True, 0.5, -0.2, 0.40, 0.7),
    "harp":     ("orchestral_harp", False, 1.2, -0.4, 0.45, 1.1),
    "celesta":  ("celesta", False, 1.0, 0.3, 0.55, 0.6),
    "musicbox": ("music_box", False, 1.2, 0.0, 0.50, 0.6),
    "glock":    ("glockenspiel", False, 1.0, 0.3, 0.50, 0.5),
    "pad":      ("pad_2_warm", True, 1.5, 0.0, 0.40, 0.45),
    "timp":     ("timpani", False, 1.5, 0.0, 0.35, 1.2),
    "taiko":    ("taiko_drum", False, 1.0, 0.0, 0.30, 1.3),
    "sitar":    ("sitar", False, 1.2, -0.3, 0.40, 0.7),
}


def _fetch(lib, note):
    name = NAMES[note % 12] + str(note // 12 - 1)
    d = os.path.join(CACHE, lib)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".mp3")
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        urllib.request.urlretrieve(f"{BASE}/{lib}-mp3/{name}.mp3", p)
    return p


_cache = {}


def load(inst, note):
    key = (inst, note)
    if key not in _cache:
        p = _fetch(INST[inst][0], note)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
        pk = np.abs(a).max()
        _cache[key] = a / pk if pk > 0 else a
    return _cache[key]


def _extend(a, n):
    """Loop the steady middle of a sustained sample (1.0-3.0 s) with equal-power crossfades to length n."""
    if len(a) >= n:
        return a[:n]
    s0, s1, xf = int(1.0 * SR), min(len(a), int(3.0 * SR)), int(0.35 * SR)
    seg = a[s0:s1]
    out = a[:s1].copy()
    fade = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    while len(out) < n:
        tail, head = out[-xf:], seg[:xf]
        out = np.concatenate([out[:-xf], tail * fade[::-1] + head * fade, seg[xf:]])
    return out[:n]


def hall_ir(sec=3.4, seed=3):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    ir = r.normal(0, 1, (n, 2)) * np.exp(-t * 6.9 / sec)[:, None]
    ir = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), ir, axis=0)
    ir = sosfilt(butter(1, 180, "high", fs=SR, output="sos"), ir, axis=0)
    for k, (dt, g) in enumerate([(0.011, 0.5), (0.019, 0.4), (0.027, 0.35), (0.041, 0.3), (0.057, 0.25)]):
        ir[int(dt * SR), k % 2] += g * 6
    ir[: int(0.008 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum())


class Score:
    def __init__(self, dur):
        self.dur = dur
        self.n = int((dur + 4) * SR)
        self.dry = np.zeros((self.n, 2))
        self.wet = np.zeros((self.n, 2))

    def note(self, inst, t, note, d, vel, pan=None):
        if t < 0 or t >= self.dur or d <= 0:
            return
        lib, sus, rel, pn, send, g = INST[inst]
        a = load(inst, int(note))
        n_body = int(d * SR)
        n_rel = int(rel * SR)
        if sus:
            x = _extend(a, n_body + n_rel).copy()
            x[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
        else:
            x = a[: n_body + n_rel].copy() if len(a) > n_body + n_rel else a.copy()
        if len(x) > n_body:
            m = len(x) - n_body
            x[n_body:] *= np.cos(np.linspace(0, np.pi / 2, m))[:, None] ** 2
        amp = g * (vel / 127.0) ** 1.7
        p = pn if pan is None else pan
        lr = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.41
        k = int(t * SR)
        m = min(len(x), self.n - k)
        y = x[:m] * amp * lr
        self.dry[k:k + m] += y
        self.wet[k:k + m] += y * send

    def chord(self, inst, t, notes, d, vel, spread=0.0):
        for i, nt in enumerate(notes):
            self.note(inst, t + i * spread, nt, d, vel)

    def render(self, path, gain_db=0.0):
        rev = np.stack([fftconvolve(self.wet[:, c], hall_ir()[:, c])[: self.n] for c in range(2)], axis=1)
        mix = self.dry + rev * 1.4
        mix = mix[: int(self.dur * SR)]
        pk = np.abs(mix).max() or 1.0
        mix = mix / pk * 0.9 * 10 ** (gain_db / 20)
        mix = np.tanh(mix * 1.15) / np.tanh(1.15)                       # gentle glue
        f = int(1.0 * SR)
        mix[-f:] *= np.linspace(1, 0, f)[:, None]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                       input=np.ascontiguousarray(mix).tobytes(), check=True)
