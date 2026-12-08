#!/usr/bin/env python3
"""Voice a timed storytelling narration onto an Eraser War video.

usage: narrate.py narration.json bed.mp4 out.mp4 [--voice bm_george] [--models DIR]

narration.json: {"lines":[{"t":0.0,"end":3.0,"text":"..."}, ...]}
bed.mp4: the "-voice.mp4" render (music already turned down, effects kept).

Text-to-speech is Kokoro (kokoro-onnx, Apache-2.0 weights). Model files
kokoro-v1.0.int8.onnx and voices-v1.0.bin come from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
(tools/get-voice-models.sh downloads them; default folder: ~/.cache/kokoro).

Each line starts at its "t", or just after the previous line if that one ran long.
A line longer than its slot is re-spoken a little faster (at most 1.12x, so it never sounds rushed);
if lines still run late, shorten the text. The bed is ducked about 6 dB under the voice,
and the result is normalised to -14 LUFS.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np

args = sys.argv[1:]
def opt(name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
voice = opt('--voice', 'bm_george')
models = os.path.expanduser(opt('--models', os.environ.get('KOKORO_MODELS', '~/.cache/kokoro')))
nar_path, bed_path, out_path = args

from kokoro_onnx import Kokoro
tts = Kokoro(os.path.join(models, 'kokoro-v1.0.int8.onnx'), os.path.join(models, 'voices-v1.0.bin'))
lang = 'en-gb' if voice.startswith('b') else 'en-us'
SR = 44100

nar = json.load(open(nar_path))
lines = sorted(nar['lines'], key=lambda l: l['t'])

# bed audio
tmp = tempfile.mkdtemp(prefix='nar-')
bed_wav = os.path.join(tmp, 'bed.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', bed_path, '-vn', '-ac', '2', '-ar', str(SR), bed_wav], check=True)
with wave.open(bed_wav) as w:
    bed = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float64) / 32768
DUR = len(bed) / SR


def speak(text, speed):
    s, sr = tts.create(text, voice=voice, speed=speed, lang=lang)
    s = np.asarray(s, dtype=np.float64)
    nz = np.where(np.abs(s) > 0.01)[0]  # trim leading/trailing silence
    if len(nz): s = s[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.08 * sr)]
    x = np.arange(0, len(s), sr / SR)  # resample to 44.1 kHz
    return np.interp(x, np.arange(len(s)), s)


vo = np.zeros(len(bed))
print(f'voice {voice} ({lang})')
MAXSPD = 1.12
prev_end = -1.0
for i, ln in enumerate(lines):
    start = max(ln['t'], prev_end + 0.08)  # never talk over the previous line
    nxt = lines[i + 1]['t'] if i + 1 < len(lines) else DUR
    slot = max(0.4, nxt - start)
    speed = 1.0
    s = speak(ln['text'], speed)
    if len(s) / SR > slot:  # a little faster, but never rushed
        speed = min(MAXSPD, len(s) / SR / slot)
        s = speak(ln['text'], speed)
    a = int(start * SR); cut = ''
    if a + len(s) > len(vo):  # only the very end of the video can cut a line
        s = s[: len(vo) - a].copy(); f = min(len(s), int(0.08 * SR)); s[-f:] *= np.linspace(1, 0, f); cut = '  CUT at video end'
    vo[a:a + len(s)] += s
    prev_end = start + len(s) / SR
    late = f'  (+{start - ln["t"]:.1f}s late)' if start - ln['t'] > 0.05 else ''
    print(f"{start:5.1f}s  {len(s)/SR:4.1f}s  x{speed:.2f}  {ln['text']}{late}{cut}")

# voice level and ducking
pk = np.abs(vo).max() or 1
vo = vo / pk * 0.9
envv = np.convolve(np.abs(vo), np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same')
active = (envv > 0.02).astype(float)
k = int(0.25 * SR); active = np.convolve(active, np.ones(k) / k, 'same')  # smooth 250 ms
duck = 1 - 0.5 * np.clip(active * 1.5, 0, 1)  # about -6 dB under speech
mix = bed * duck[:, None] * 1.0 + vo[:, None] * 0.75
mix = np.tanh(mix * 1.2) / np.tanh(1.2)

mix_wav = os.path.join(tmp, 'mix.wav')
with wave.open(mix_wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', bed_path, '-i', mix_wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=disabled', '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-shortest',
                '-movflags', '+faststart', out_path], check=True)
print('wrote', out_path)
