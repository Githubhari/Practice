#!/usr/bin/env python3
"""Turn a human narration recording into the finished, narrated Short.

usage: mix-recording.py recording.(m4a|mp3|wav|...) narration.json bed.mp4 out.mp4 [--deeper SEMITONES]

- recording: the user reads every line of the episode's .script.txt in order, with ~2 s of
  silence between lines (one take of the whole script).
- narration.json: the same lines with their start times {"lines":[{"t":..,"text":..}]}.
- bed.mp4: the episode's "-voice.mp4" render (music already lowered, effects kept).

Steps: clean the voice (hum/rumble cut, noise reduction), split it into lines on the
silences (merging the shortest gaps if a "..." pause split a line), give it a deep, warm
storyteller sound (low-end warmth, gentle compression, a small room echo), place each line
at its time (a line that runs long pushes the next one later; it is sped up at most 1.1x,
pitch kept), duck the music under the voice and normalise to -14 LUFS.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np

args = sys.argv[1:]
deeper = 0.0
if '--deeper' in args:
    i = args.index('--deeper'); deeper = float(args[i + 1]); del args[i:i + 2]
rec_path, nar_path, bed_path, out_path = args
SR = 44100
tmp = tempfile.mkdtemp(prefix='rec-')


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


def read_wav(p):
    with wave.open(p) as w:
        ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
    return x.reshape(-1, ch)


def write_wav(p, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    with wave.open(p, 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


lines = sorted(json.load(open(nar_path))['lines'], key=lambda l: l['t'])
N = len(lines)

# 1. clean + storyteller tone, on the whole take
chain = ['highpass=f=75', 'lowpass=f=12000', 'afftdn=nf=-28', 'deesser=i=0.4',
         'acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2',
         'bass=g=3.5:f=130:w=0.8', 'equalizer=f=320:t=q:w=1.2:g=-1.5', 'treble=g=1.5:f=5000']
if deeper:  # optional: lower the pitch slightly, keep the speed
    r = 2 ** (-deeper / 12)
    chain = [f'asetrate={int(SR * r)}', f'aresample={SR}', f'atempo={1 / r:.5f}'] + chain
raw_p = os.path.join(tmp, 'raw.wav')  # lines are found on the raw take: compression lifts the noise in pauses
ff('-i', rec_path, '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=75', raw_p)
raw = read_wav(raw_p)[:, 0]
clean = os.path.join(tmp, 'clean.wav')
ff('-i', raw_p, '-af', ','.join(chain), clean)
v = read_wav(clean)[:, 0]
v = np.pad(v, (0, max(0, len(raw) - len(v))))[: len(raw)]

# 2. split on silences
hop = int(0.02 * SR)
rms = np.sqrt(np.convolve(raw ** 2, np.ones(hop) / hop, 'same'))[::hop]
db = 20 * np.log10(np.maximum(rms, 1e-5))  # digital silence counts as -100 dB, not -inf
floor = np.percentile(db, 15); peak = np.percentile(db, 97)
thr = floor + max(8.0, 0.35 * (peak - floor))
print(f'noise floor {floor:.0f} dB, speech {peak:.0f} dB, split threshold {thr:.0f} dB')
on = db > thr
segs = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        segs.append([i, j]); i = j
    else:
        i += 1
merged = []  # join bits separated by < 0.35 s (breaths inside a phrase)
for s in segs:
    if merged and (s[0] - merged[-1][1]) * 0.02 < 0.35: merged[-1][1] = s[1]
    else: merged.append(s)
segs = [s for s in merged if (s[1] - s[0]) * 0.02 > 0.18]  # drop clicks
while len(segs) > N:  # a long "..." pause split a line: merge the shortest gap
    gaps = [segs[k + 1][0] - segs[k][1] for k in range(len(segs) - 1)]
    k = int(np.argmin(gaps)); segs[k][1] = segs[k + 1][1]; del segs[k + 1]
print(f'found {len(segs)} spoken lines in the recording, script has {N}')
if len(segs) < N:
    sys.exit('Fewer lines than the script: some lines were skipped or read without a pause. '
             'Ask for a re-recording with ~2 s of silence after every line.')

# 3. place lines
bed_wav = os.path.join(tmp, 'bed.wav'); ff('-i', bed_path, '-vn', '-ac', '2', '-ar', str(SR), bed_wav)
bed = read_wav(bed_wav); DUR = len(bed) / SR
vo = np.zeros(len(bed)); prev_end = -1.0
pad = int(0.06 * SR)
for k, (ln, (a, b)) in enumerate(zip(lines, segs)):
    clip = v[max(0, a * hop - pad): min(len(v), b * hop + pad)].copy()
    f = min(len(clip) // 4, int(0.02 * SR)); clip[:f] *= np.linspace(0, 1, f); clip[-f:] *= np.linspace(1, 0, f)
    start = max(ln['t'], prev_end + 0.1)
    nxt = lines[k + 1]['t'] if k + 1 < N else DUR
    slot = max(0.4, nxt - start); speed = 1.0
    if len(clip) / SR > slot:
        speed = min(1.10, len(clip) / SR / slot)
        p1, p2 = os.path.join(tmp, f'l{k}.wav'), os.path.join(tmp, f'l{k}f.wav')
        write_wav(p1, clip); ff('-i', p1, '-af', f'atempo={speed:.4f}', p2); clip = read_wav(p2)[:, 0]
    s = int(start * SR); cut = ''
    if s + len(clip) > len(vo):
        clip = clip[: len(vo) - s]; g = min(len(clip), int(0.1 * SR)); clip[-g:] *= np.linspace(1, 0, g); cut = '  CUT at video end'
    vo[s:s + len(clip)] += clip; prev_end = start + len(clip) / SR
    late = f'  (+{start - ln["t"]:.1f}s late)' if start - ln['t'] > 0.05 else ''
    print(f"{start:5.1f}s  {len(clip)/SR:4.1f}s  x{speed:.2f}  {ln['text']}{late}{cut}")

# 4. small room echo (a touch of space, not a cave), duck, mix, loudness
vo_w = os.path.join(tmp, 'vo.wav'); vo_r = os.path.join(tmp, 'vo_room.wav')
write_wav(vo_w, vo / (np.abs(vo).max() or 1) * 0.9)
ff('-i', vo_w, '-af', 'aecho=0.85:0.5:38|61:0.14|0.09', vo_r)
vo = read_wav(vo_r)[:, 0][: len(bed)]
vo = np.pad(vo, (0, len(bed) - len(vo)))
env = np.convolve(np.abs(vo), np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same')
act = np.convolve((env > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.5 * np.clip(act * 1.5, 0, 1)
mix = bed * duck[:, None] + vo[:, None] * 0.8
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix_w = os.path.join(tmp, 'mix.wav'); write_wav(mix_w, mix)
ff('-i', bed_path, '-i', mix_w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=disabled',
   '-ar', str(SR), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out_path)
print('wrote', out_path)
