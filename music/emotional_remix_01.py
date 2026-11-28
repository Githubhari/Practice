"""EMOTIONAL REMIX #01 - "slowed + reverb" medley of OUR OWN tracks (no new composition).

Sources (all original, from this repo):
  amma_prakash_theme_v2.wav  - memories, the break, mourning, afterglow
  ep05_bindu_origin soundtrack - Bindu's music-box theme
  dharma_rising_fusion.wav   - bansuri break + final drop
Effects only: slow-down (pitch + tempo), long reverb, warm low-pass, filter sweep, vinyl crackle, crossfades.
Usage: python emotional_remix_01.py
"""
import os
import subprocess
import wave

import numpy as np
from scipy import signal

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
rng = np.random.default_rng(1)


def load(path):
    if not os.path.exists(path):
        raise SystemExit(f"missing {path} - re-render it first")
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).T / 32768.0
    return x if x.shape[0] == 2 else np.vstack([x, x])


def seg(x, a, b):
    return x[:, int(a * SR):int(b * SR)].copy()


def slowed(x, rate):
    n = x.shape[1]
    m = int(n / rate)
    src = np.linspace(0, n - 1, m)
    return np.vstack([np.interp(src, np.arange(n), ch) for ch in x])


def lowpass(x, fc):
    b, a = signal.butter(2, fc / (SR / 2), "low")
    return signal.lfilter(b, a, x, axis=1)


def sweep(x, f0, f1, block=2048):
    """Low-pass filter whose cutoff glides from f0 to f1 (log scale)."""
    out = np.zeros_like(x)
    n = x.shape[1]
    zi = None
    for i in range(0, n, block):
        k = i / max(1, n - 1)
        fc = f0 * (f1 / f0) ** k
        b, a = signal.butter(2, min(fc, SR * 0.45) / (SR / 2), "low")
        if zi is None:
            zi = np.zeros((2, max(len(a), len(b)) - 1))
        out[:, i:i + block], zi = signal.lfilter(b, a, x[:, i:i + block], axis=1, zi=zi)
    return out


def reverb(x, tail=3.5, wet=0.35):
    n = int(tail * SR)
    t = np.arange(n) / SR
    out = x.copy()
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 2.0)
        ir = signal.lfilter(*signal.butter(1, 5000 / (SR / 2), "low"), ir)
        ir[: int(0.02 * SR)] = 0
        L = 1 << int(np.ceil(np.log2(x.shape[1] + n)))
        w = np.fft.irfft(np.fft.rfft(x[ch], L) * np.fft.rfft(ir, L), L)[: x.shape[1]]
        out[ch] = x[ch] + wet * w / (np.max(np.abs(w)) + 1e-9) * np.max(np.abs(x[ch]))
    return out


def fade(x, fin=0.5, fout=0.5):
    n = x.shape[1]
    env = np.ones(n)
    a, b = int(fin * SR), int(fout * SR)
    if a:
        env[:a] = np.linspace(0, 1, a) ** 1.5
    if b:
        env[n - b:] = np.linspace(1, 0, b) ** 1.5
    return x * env


def norm(x, peak=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def chain(parts):
    """parts: list of (audio, overlap_seconds_with_previous)."""
    total = sum(p.shape[1] for p, _ in parts) - sum(int(o * SR) for _, o in parts)
    out = np.zeros((2, total))
    pos = 0
    for k, (p, ov) in enumerate(parts):
        if k:
            pos -= int(ov * SR)
        out[:, pos:pos + p.shape[1]] += p
        pos += p.shape[1]
    return out[:, :pos]


amma = load(os.path.join(HERE, "amma_prakash_theme_v2.wav"))
dharma = load(os.path.join(HERE, "dharma_rising_fusion.wav"))
bindu = load(os.path.join(ROOT, "guardians", "ep05_bindu_origin", "soundtrack.wav"))

SLOW = 0.88
memories = norm(fade(reverb(lowpass(slowed(seg(amma, 0.0, 38.57), SLOW), 7000), 3.8, 0.4), 1.5, 0.05), 0.75)
silence = np.zeros((2, int(1.6 * SR)))
mourning = norm(fade(reverb(slowed(seg(amma, 40.6, 47.0), SLOW), 4.5, 0.5), 0.3, 2.0), 0.7)
hope = norm(fade(reverb(slowed(seg(bindu, 11.4, 15.0), 0.9), 4.0, 0.45), 0.8, 1.5), 0.55)
dharma_break = norm(fade(reverb(seg(dharma, 45.0, 53.3), 3.0, 0.35), 1.2, 0.05), 0.7)
dharma_drop = seg(dharma, 53.3, 70.0)
dharma_drop = norm(fade(reverb(sweep(dharma_drop, 500, 16000), 2.5, 0.25), 0.02, 1.5), 0.92)
after = norm(fade(reverb(slowed(seg(amma, 92.4, 101.4), SLOW), 5.0, 0.55), 0.6, 3.5), 0.65)

mix = chain([(memories, 0), (silence, 0), (mourning, 0), (hope, 1.0), (dharma_break, 1.2),
             (dharma_drop, 0.0), (after, 1.0)])
# vinyl crackle + warm hiss over the whole remix
n = mix.shape[1]
crackle = np.zeros(n)
idx = rng.integers(0, n, n // 3000)
crackle[idx] = rng.uniform(-1, 1, len(idx))
crackle = signal.lfilter(*signal.butter(1, 2500 / (SR / 2), "high"), crackle) * 0.35
hiss = signal.lfilter(*signal.butter(1, 3000 / (SR / 2), "low"), rng.standard_normal(n)) * 0.004
mix += np.vstack([crackle + hiss, np.roll(crackle, 37) + hiss])
mix = np.tanh(norm(mix, 0.95) * 1.1)
mix = norm(mix, 0.95)

wav = os.path.join(HERE, "emotional_remix_01.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "256k",
                os.path.join(HERE, "emotional_remix_01.mp3")], check=True)
marks = np.cumsum([0, memories.shape[1], silence.shape[1], mourning.shape[1], hope.shape[1] - SR,
                   dharma_break.shape[1] - int(1.2 * SR), dharma_drop.shape[1], after.shape[1] - SR]) / SR
names = ["memories", "silence", "mourning", "hope (Bindu)", "Dharma break", "Dharma drop", "afterglow", "end"]
print(" | ".join(f"{a} {b:.1f}s" for a, b in zip(names, marks)))
