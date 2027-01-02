#!/usr/bin/env python3
"""Original background music + sound effects for The Eraser War.

usage: make-bgm.py cues.json out.wav [--seed N] [--music-gain G]

cues.json (written by render-video.js):
  {"dur":40, "marks":{"titleEnd":3.2,"endStart":37.1},
   "events":[{"t":7.9,"type":"fx","txt":"POW!","red":true},
             {"t":13.3,"type":"eraser"}, {"t":14.4,"type":"scrub","dur":1.6},
             {"t":3.9,"type":"pencil","dur":2.2}, ...]}

Everything is synthesised here with numpy: no samples, no outside audio.
Structure: bell intro over the title card -> playful section A ->
tense minor section B from the first eraser appearance -> triumphant A2 ->
bell outro over the end card.
"""
import json, sys, wave
import numpy as np

SR = 44100
args = sys.argv[1:]
seed = 1; music_gain = 1.0
if '--music-gain' in args:
    i = args.index('--music-gain'); music_gain = float(args[i + 1]); del args[i:i + 2]
if '--seed' in args:
    i = args.index('--seed'); seed = int(args[i + 1]); del args[i:i + 2]
cues_path, out_path = args
cues = json.load(open(cues_path))
DUR = float(cues['dur'])
T_TITLE = float(cues['marks']['titleEnd'])
T_END = float(cues['marks']['endStart'])
LOOP = bool(cues['marks'].get('loop'))
EV = cues['events']
rng = np.random.default_rng(seed)

N = int(DUR * SR) + 3 * SR
bus = {'music': [np.zeros(N), np.zeros(N)], 'sfx': [np.zeros(N), np.zeros(N)]}
mixL, mixR = bus['music']


def use(name):
    global mixL, mixR
    mixL, mixR = bus[name]


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0:
        return
    s = sig[: max(0, N - i)] * gain
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    mixL[i:i + len(s)] += s * l * 1.414
    mixR[i:i + len(s)] += s * r * 1.414


def tt(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, k):
    k = max(1, int(k))
    c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return (c[k:] - c[:-k]) / k


def env(t, a=0.005, d=0.3):
    return np.minimum(1, t / a) * np.exp(-t / d)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ---------- instruments ----------
def pluck(m, d=0.45, bright=1.0):
    t = tt(d); f = hz(m); s = np.zeros_like(t)
    for k in range(1, 9):
        if f * k > 9000: break
        s += np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (3 + k * 2.2 / bright))
    return s * np.minimum(1, t / 0.003) * 0.5


def marimba(m, d=0.6):
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 18)
    return s * env(t, 0.002, 0.22) * 0.6


def bell(m, d=1.6):
    t = tt(d); f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
         + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6))
    return s * env(t, 0.002, 0.55) * 0.45


def bass(m, d=0.42):
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)
    return s * np.minimum(1, t / 0.004) * np.exp(-t * 4.5) * 0.8


def pad(ms, d):
    t = tt(d); s = np.zeros_like(t)
    for m in ms:
        for det in (-0.08, 0.08):
            s += np.sin(2 * np.pi * hz(m + det) * t)
    a = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4)
    return s * a * 0.06


def kick():
    t = tt(0.32); f = 45 + 95 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * 0.9


def snare():
    t = tt(0.22); n = rng.standard_normal(len(t)); n = n - lowpass(n, 6)
    return (n * 0.5 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 22) * 0.55


def hat(open_=False):
    t = tt(0.12 if not open_ else 0.3); n = rng.standard_normal(len(t)); n = n - lowpass(n, 2)
    return n * np.exp(-t * (60 if not open_ else 14)) * 0.16


def swoosh(d=0.9):
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    a = (t / d) ** 2 * np.minimum(1, (d - t) / 0.05)
    return n * a * 0.25


# ---------- sound effects ----------
def sfx_hit():
    t = tt(0.25); f = 60 + 140 * np.exp(-t * 35)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    n = lowpass(rng.standard_normal(len(t)), 8) * np.exp(-t * 30) * 2.5
    return (body + n) * 0.8


def sfx_clang():
    t = tt(0.8); s = np.zeros_like(t)
    for f, a in ((523, 1), (1307, .7), (2103, .5), (3011, .35), (4180, .2)):
        s += a * np.sin(2 * np.pi * f * t) * np.exp(-t * (4 + f / 900))
    return s * np.minimum(1, t / 0.001) * 0.35


def sfx_shing():
    t = tt(0.6); f = 1800 + 2600 * t / 0.6
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.3
    n = rng.standard_normal(len(t)); n = (n - lowpass(n, 2)) * np.exp(-t * 9) * 0.15
    return s + n


def sfx_pop():
    t = tt(0.12); f = 1000 * np.exp(-t * 12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.4


def sfx_scrub(d):
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 14)
    rub = np.abs(np.sin(2 * np.pi * 6.0 * t)) ** 1.5
    a = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12)
    return n * rub * a * 1.6


def sfx_pencil(d):
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    n = lowpass(n, 4)  # take the hiss off the top: a soft graphite scratch, not white noise
    strokes = np.clip(np.sin(2 * np.pi * 3.3 * t + np.sin(2 * np.pi * .7 * t) * 2), 0, 1) ** 2
    a = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)
    return n * strokes * a * 0.12


# ---------- comedy sound effects (named "sfx" cues) ----------
def glide(f0, f1, d, shape='sin', curve=1.0):
    t = tt(d); f = f0 + (f1 - f0) * (t / d) ** curve; ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == 'saw': return sum(np.sin(k * ph) / k for k in range(1, 7))
    return np.sin(ph)


def c_heaven():  # choir-like swell: stacked soft tones + shimmer
    d = 1.6; t = tt(d); s = np.zeros_like(t)
    for m in (72, 76, 79, 84):
        for det in (-0.12, 0.12): s += np.sin(2 * np.pi * hz(m + det) * t) * (1 + 0.3 * np.sin(2 * np.pi * 5 * t))
    a = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.6)
    out = s * a * 0.07
    for m in (84, 88, 91):
        b = bell(m, 1.4)[:len(t)]; out[:len(b)] += b * 0.25
    return out


def c_dundun():  # dramatic low brass hits: dun dun DUNNN
    out = np.zeros(int(1.6 * SR))
    for i, (m, d) in enumerate(((38, .22), (38, .22), (37, 1.0))):
        t = tt(d); f = hz(m); s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 8))
        s *= np.minimum(1, t / 0.01) * np.exp(-t * (6 if d < .5 else 1.6)) * 0.45
        a = int((0, 0.3, 0.6)[i] * SR); out[a:a + len(s)] += s
    return out


def c_whoosh(d=0.45):
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 2 + int(10 * 0))
    return lowpass(n, 3) * np.sin(np.pi * t / d) ** 2 * 0.5


def c_slowmo(d=2.0):  # deep slowing-down rumble + air
    t = tt(d); s = glide(180, 50, d) * 0.4 * np.minimum(1, t / .2) * np.exp(-t * 0.8)
    n = lowpass(rng.standard_normal(len(t)), 30) * np.sin(np.pi * t / d) * 1.2
    return s + n


def c_screech():
    d = 0.6; t = tt(d); f = 2400 - 900 * t / d + 120 * np.sin(2 * np.pi * 28 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) * 0.18


def c_squish():  # wet paint squelch
    d = 0.5; t = tt(d); n = lowpass(rng.standard_normal(len(t)), 25) * 3
    g = glide(420, 90, d) * 0.35
    return (n + g) * np.minimum(1, t / 0.01) * np.exp(-t * 7)


def c_cricket(d=1.6):
    t = tt(d); s = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 30 * t) > 0.2)
    gate = (np.floor(t / 0.42) % 1 == 0) & ((t % 0.42) < 0.16)
    return s * gate * 0.12


def c_whistle():  # slide whistle up then down
    d = 0.9; t = tt(d); f = np.where(t < d / 2, 700 + 1100 * (t / (d / 2)), 1800 - 1300 * ((t - d / 2) / (d / 2)))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05) * 0.22


def c_ding():
    return np.concatenate([bell(88, 0.35)[:int(.3 * SR)], bell(84, 1.2)]) * 0.9


def c_boing():
    d = 0.45; t = tt(d); f = 300 * np.exp(-t * 3) + 60 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4) + 90
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 0.5


def c_wah():  # sad trombone
    out = []
    for m, d in ((58, .35), (57, .35), (56, .35), (55, 1.1)):
        t = tt(d); f = hz(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * t) if d > 1 else 0))
        ph = 2 * np.pi * np.cumsum(f * np.ones_like(t)) / SR
        s = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 8)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06)
        out.append(s * 0.25)
    return np.concatenate(out)


def c_splat():
    d = 0.4; t = tt(d); n = lowpass(rng.standard_normal(len(t)), 10) * 2.5 * np.exp(-t * 10)
    return n + glide(150, 55, d) * np.exp(-t * 9) * 0.6


def c_tick():
    t = tt(0.05); return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) * 0.4


def c_clink():  # coin into slot
    t = tt(0.35); s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((2637, 1, 14), (3951, .6, 18), (5274, .3, 24)))
    return s * 0.22


def c_beep():
    t = tt(0.12); return np.sin(2 * np.pi * 1320 * t) * np.minimum(1, t / .005) * np.minimum(1, (0.12 - t) / .01) * 0.18


def c_rattle(d=1.4):  # shaking a metal box full of stuff
    t = tt(d); out = np.zeros_like(t)
    for i in range(int(d * 14)):
        a = int((i / 14 + rng.uniform(0, .02)) * SR); h = sfx_hit()[:int(.12 * SR)] * .35 + sfx_clang()[:int(.12 * SR)] * .25
        out[a:a + len(h)] += h[:len(out) - a]
    n = lowpass(rng.standard_normal(len(t)), 6) * 0.25 * np.abs(np.sin(2 * np.pi * 7 * t))
    return (out + n) * np.minimum(1, (d - t) / .1)


def c_creak(d=1.0):
    t = tt(d); f = 140 + 60 * np.sin(2 * np.pi * 1.3 * t) + 30 * t
    ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 10))
    s *= (0.6 + 0.4 * (np.sin(2 * np.pi * 23 * t) > 0)) * np.sin(np.pi * t / d)
    return s * 0.12


def c_crash():  # heavy machine slams the floor
    d = 1.2; t = tt(d); f = 40 + 120 * np.exp(-t * 18)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 1.0
    n = lowpass(rng.standard_normal(len(t)), 5) * np.exp(-t * 7) * 2.0
    c = np.zeros_like(t); g = sfx_clang(); c[:len(g)] += g * 1.4
    return (boom + n + c) * 0.7


def c_jackpot():  # snacks cascading out + bright arpeggio
    d = 1.8; out = np.zeros(int(d * SR))
    for i in range(22):
        a = int((i * 0.065 + rng.uniform(0, .02)) * SR); h = sfx_pop() * rng.uniform(.5, 1)
        out[a:a + len(h)] += h[:len(out) - a]
    for i, m in enumerate((76, 79, 84, 88, 91)):
        b = bell(m, 0.8) * 0.3; a = int(i * 0.09 * SR); out[a:a + len(b)] += b[:len(out) - a]
    return out


def c_tweet():  # dizzy birds
    d = 1.0; t = tt(d); f = 2800 + 700 * np.sin(2 * np.pi * 9 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * ((t % 0.25) < 0.12) * 0.1


def c_smack():  # face slapping into glass
    d = 0.35; t = tt(d); n = rng.standard_normal(len(t)); n = (n - lowpass(n, 2)) * np.exp(-t * 45) * 0.9
    h = sfx_hit(); n[:len(h)] += h * 0.6
    return n + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 30) * 0.15


def c_squeak(d=0.9):  # skin sliding down glass
    t = tt(d); f = 1250 - 350 * t / d + 140 * np.sin(2 * np.pi * 7 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * t))
    return s * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .08) * 0.13


def c_coo():  # pigeon: hoo-hroo
    out = []
    for f0, d in ((430, .22), (380, .42)):
        t = tt(d); f = f0 * (1 - 0.12 * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
        s = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (0.7 + 0.3 * np.sin(2 * np.pi * 22 * t)) * np.sin(np.pi * t / d)
        out += [s * 0.2, np.zeros(int(.04 * SR))]
    return np.concatenate(out)


def c_clang():  # metal door frame slamming
    a = sfx_clang() * 1.3; b = sfx_hit(); out = a.copy(); out[:len(b)] += b * 0.8
    return out


def c_ring(d=1.0):  # alarm clock bells hammering
    t = tt(d); gate = (np.sin(2 * np.pi * 17 * t) > 0).astype(float)
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2350, 1), (3100, .6), (5150, .3)))
    return s * (0.35 + 0.65 * gate) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05) * 0.16


def c_purr(d=1.2):
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 40) * 3
    return n * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) * np.sin(np.pi * t / d) * 0.5


def c_snore(d=1.0):
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 18) * 2.5
    return n * np.sin(np.pi * t / d) ** 2 * (1 + 0.7 * np.sin(2 * np.pi * 32 * t)) * 0.3


def c_rustle(d=0.7):  # leaves shaking
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    return n * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.sin(np.pi * t / d) * 0.22


def c_crack():  # a branch snapping
    d = 0.4; t = tt(d); n = rng.standard_normal(len(t)); n = (n - lowpass(n, 2)) * np.exp(-t * 18) * 1.1
    h = sfx_hit()[:len(t)]; n[:len(h)] += h * 0.5
    for k in (0.03, 0.07): a = int(k * SR); n[a:a + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 60) * 0.8
    return n


def c_rain(d=1.6):  # rain on pavement
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 6)
    drops = np.zeros(len(t))
    for _ in range(int(d * 40)):
        a = int(rng.random() * (len(t) - 400)); drops[a:a + 400] += rng.standard_normal(400) * np.exp(-np.arange(400) / 50) * (0.3 + 0.4 * rng.random())
    env = np.minimum(1, np.minimum(t / 0.08, (d - t) / 0.15))
    return (n * 0.12 + drops * 0.35) * env


def c_thunder():  # distant rumble
    d = 1.3; t = tt(d); n = rng.standard_normal(len(t))
    for _ in range(3): n = lowpass(n, 40)
    n = n / (np.abs(n).max() + 1e-9)
    return n * np.exp(-t * 2.2) * np.minimum(1, t / 0.1) * 0.9


def c_zap():  # lightning strike
    d = 0.9; t = tt(d); n = rng.standard_normal(len(t)); hi = (n - lowpass(n, 2)) * np.exp(-t * 14)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * np.exp(-t * 6) * 0.25
    lo = c_thunder()[:len(t)] * 0.8
    return hi * 0.9 + buzz + lo


def c_burp():  # a big dog burp
    d = 0.6; t = tt(d); f = 70 + 25 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR; v = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2) * 0.3
    n = rng.standard_normal(len(t)); v = lowpass(v + n * 0.3, 6)
    return v / (np.abs(v).max() + 1e-9) * np.sin(np.pi * t / d) ** 0.5 * 0.7


def c_chomp():  # teeth snapping shut
    d = 0.18; t = tt(d); n = rng.standard_normal(len(t)); n = (n - lowpass(n, 2)) * np.exp(-t * 40)
    return n * 0.8 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60) * 0.4


def c_stretch(d=1.0):  # rubbery cheese stretch: rising squeak
    t = tt(d); f = 300 + 500 * (t / d) ** 1.5 + 20 * np.sin(2 * np.pi * 11 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * 0.5 + np.sin(ph * 2.01) * 0.2) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05) * 0.35


def c_shutter():  # phone camera shutter
    d = 0.22; t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    env = np.exp(-((t - 0.01) / 0.012) ** 2) + 0.8 * np.exp(-((t - 0.09) / 0.015) ** 2)
    return n * env * 0.7


def c_squawk():  # seagull
    d = 0.5; t = tt(d); f = 900 - 500 * t / d + 120 * np.sin(2 * np.pi * 18 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR; v = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2) * 0.3
    v = lowpass(v, 3); env = np.sin(np.pi * t / d) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    return v * env * 0.5


def c_splash():  # something drops into water
    d = 0.8; t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 4)
    plop = np.sin(2 * np.pi * (500 - 300 * t / d) * t) * np.exp(-t * 25) * 0.5
    return n * np.exp(-t * 5) * np.minimum(1, t / 0.01) * 0.5 + plop


def c_squirt():  # wet ketchup spurt
    d = 0.35; t = tt(d); n = rng.standard_normal(len(t)); n = lowpass(n, 2)
    f = 180 + 300 * np.exp(-t * 12); ph = 2 * np.pi * np.cumsum(f) / SR
    return (n * 0.6 + np.sin(ph) * 0.35) * np.exp(-t * 7) * np.minimum(1, t / 0.005) * 0.8


def c_slurp():  # liquid sucked back in
    d = 0.5; t = tt(d); f = 700 - 500 * t / d; ph = 2 * np.pi * np.cumsum(f) / SR
    n = rng.standard_normal(len(t)); n = lowpass(n, 3)
    return (np.sin(ph) * 0.4 + n * 0.3) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * t))) * np.sin(np.pi * t / d) * 0.6


def c_pfft():  # empty bottle wheeze
    d = 0.45; t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 5)
    f = 90 + 40 * np.sin(2 * np.pi * 30 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return (n * 0.35 + np.sign(np.sin(ph)) * 0.15) * np.sin(np.pi * t / d) * 0.6


def c_clank():  # weight plates knocking together
    d = 0.4; t = tt(d); v = np.zeros(len(t))
    for f, a in ((420, .5), (1130, .3), (2270, .15)):
        v += a * np.sin(2 * np.pi * f * t) * np.exp(-t * 14)
    n = rng.standard_normal(len(t)) * np.exp(-t * 60) * 0.4
    return (v + n) * 0.8


def c_honk():  # bus horn
    d = 0.45; t = tt(d); v = np.zeros(len(t))
    for f in (233, 294, 349):
        ph = 2 * np.pi * f * t; v += np.sign(np.sin(ph)) * 0.2 + np.sin(ph * 2) * 0.1
    v = lowpass(v, 4); env = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return v * env * 0.7


def c_ding():  # bus door bell
    d = 0.6; t = tt(d); v = np.sin(2 * np.pi * 1320 * t) * 0.5 + np.sin(2 * np.pi * 2640 * t) * 0.15
    v = v * np.exp(-t * 6); t2 = t - 0.18; v2 = np.where(t2 > 0, np.sin(2 * np.pi * 1047 * t2) * 0.5 * np.exp(-np.maximum(t2, 0) * 6), 0)
    return (v * (t < 0.18) + v2) * 0.6


def c_plop():  # soft wet scoop landing
    d = 0.3; t = tt(d); f = 420 * np.exp(-t * 18) + 90
    v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.6
    return v + lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 30) * 0.5


def c_crunch():  # waffle cone crumbling
    d = 0.45; t = tt(d); n = rng.standard_normal(len(t))
    env = np.zeros(len(t))
    for k in range(9):
        s0 = int((0.02 + k * 0.045 + rng.random() * 0.02) * SR); e = np.exp(-tt(0.05) * 80)
        env[s0:s0 + len(e)] += e[:max(0, len(t) - s0)] * (1 - k / 12)
    return n * env * 0.5


def c_swish():  # paper ball through the bin, no rim
    d = 0.35; t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 4)
    return n * np.sin(np.pi * t / d) ** 2 * 0.35


def c_tin():  # paper ball off a metal bin rim
    d = 0.4; t = tt(d); v = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1900, .5), (2770, .3), (4100, .2)))
    return v * np.exp(-t * 14) * 0.5


def c_spray(d=1.0):  # hose jet hiss
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    env = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.15)
    return n * env * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t)) * 0.3


def c_squelch():  # wet mud slap
    d = 0.4; t = tt(d); n = lowpass(rng.standard_normal(len(t)), 14) * 3
    f = 260 * np.exp(-t * 9) + 70
    return (n * np.exp(-t * 12) + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * 0.5) * 0.7


def c_spark():  # small electric crackle
    d = 0.35; t = tt(d); n = rng.standard_normal(len(t)); hi = n - lowpass(n, 2)
    gate = (rng.random(len(t)) < 0.02).astype(float); gate = lowpass(gate, 30) * 30
    return hi * np.clip(gate, 0, 1) * np.exp(-t * 6) * 0.7 + np.sign(np.sin(2 * np.pi * 100 * t)) * np.exp(-t * 12) * 0.12


def c_powerdown():  # everything switches off
    d = 0.9; t = tt(d); f = 220 * np.exp(-t * 3) + 30
    hum = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 3) * 0.25
    clk = np.sin(2 * np.pi * 900 * t) * np.exp(-t * 60) * 0.5
    return hum + clk


def c_rip():  # paper tearing
    d = 0.5; t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 2)
    am = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * (40 + 60 * t) * t))
    return n * am * np.minimum(1, t / 0.02) * np.exp(-t * 4) * 0.45


def c_tape():  # sticky tape pulled off the roll
    d = 0.45; t = tt(d); n = rng.standard_normal(len(t))
    cr = (rng.random(len(t)) < 0.05) * n * 1.5
    return (lowpass(cr, 2) + np.sin(2 * np.pi * (600 + 400 * t) * t) * 0.08) * np.sin(np.pi * t / d) * 0.6


def c_roll(d=1.2):  # snowball rolling through snow
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 20) * 3
    return n * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2) * 0.5


def c_poof():  # snow collapsing
    d = 0.6; t = tt(d); n = lowpass(rng.standard_normal(len(t)), 8) * 2
    return n * np.exp(-t * 7) * 0.7 + glide(120, 50, d) * np.exp(-t * 8) * 0.4


def c_bang():  # christmas cracker snap
    d = 0.6; t = tt(d); n = rng.standard_normal(len(t))
    return n * np.exp(-t * 25) * 1.0 + lowpass(n, 10) * np.exp(-t * 6) * 0.8 + glide(180, 40, d) * np.exp(-t * 7) * 0.5


def c_saw(d=0.9):  # knife sawing back and forth
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 3)
    return n * np.abs(np.sin(2 * np.pi * 3.5 * t)) * 0.4


def c_crinkle(d=0.8):  # stiff plastic packaging bending
    t = tt(d); n = rng.standard_normal(len(t)); hi = n - lowpass(n, 2)
    gate = lowpass((rng.random(len(t)) < 0.01).astype(float), 40) * 40
    return hi * np.clip(gate, 0, 1) * 0.5 * np.minimum(1, (d - t) / 0.1)


def c_servo():  # toy robot whirr
    d = 0.7; t = tt(d); f = 500 + 300 * np.sin(2 * np.pi * 2 * t)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12 * np.sin(np.pi * t / d)


def c_fizz(d=1.2):  # firework fuse hissing
    t = tt(d); n = rng.standard_normal(len(t)); hi = n - lowpass(n, 2)
    pops = (rng.random(len(t)) < 0.004) * rng.standard_normal(len(t)) * 4
    return (hi * 0.25 + lowpass(pops, 2)) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)


def c_boom():  # firework burst: deep thump then crackle
    d = 1.6; t = tt(d); n = rng.standard_normal(len(t))
    thump = lowpass(n, 6) * np.exp(-t * 5) * 1.4 + glide(90, 35, d) * np.exp(-t * 4) * 0.6
    cr = (rng.random(len(t)) < 0.006) * n * 3 * np.clip((t - 0.25) * 4, 0, 1) * np.exp(-t * 1.8)
    return thump + (cr - lowpass(cr, 2))


def c_bark():  # small dog woof-woof
    d = 0.5; t = tt(d); out = np.zeros(len(t))
    for st in (0.0, 0.22):
        m = (t >= st) & (t < st + 0.16); u = t[m] - st
        f = 520 - 900 * u
        out[m] += (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + rng.standard_normal(m.sum()) * 0.25) * np.sin(np.pi * u / 0.16)
    return lowpass(out, 3) * 0.9


def c_growl(d=0.9):  # low rumbling growl
    t = tt(d); n = lowpass(rng.standard_normal(len(t)), 12) * 3
    return (np.sign(np.sin(2 * np.pi * 95 * t)) * 0.3 + n) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15) * 0.5


def c_chunk():  # toaster lever clicking down
    d = 0.25; t = tt(d); n = rng.standard_normal(len(t))
    return (n - lowpass(n, 2)) * np.exp(-t * 60) * 0.8 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.5 + np.sin(2 * np.pi * 1400 * t) * np.exp(-((t - 0.08) * 90) ** 2) * 0.3


def c_sproing():  # toaster spring popping up
    d = 0.5; t = tt(d); f = 300 + 500 * np.exp(-t * 8) * (1 + 0.3 * np.sin(2 * np.pi * 28 * t))
    out = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.5; ch = c_chunk(); out[:len(ch)] += ch * 0.6
    return out


def c_engine(d=1.2):  # bus pulling away
    t = tt(d); f = 45 + 35 * (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    v = np.sign(np.sin(ph)) * 0.3 + rng.standard_normal(len(t)) * 0.15; v = lowpass(v, 8)
    return v / (np.abs(v).max() + 1e-9) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.3) * 0.55


SFX = {'HEAVEN': c_heaven, 'DUNDUN': c_dundun, 'WHOOSH': c_whoosh, 'SLOWMO': c_slowmo, 'THUD': sfx_hit,
       'SCREECH': c_screech, 'SQUISH': c_squish, 'CRICKET': c_cricket, 'WHISTLE': c_whistle, 'DING': c_ding,
       'BOING': c_boing, 'WAH': c_wah, 'SPLAT': c_splat, 'POP': sfx_pop, 'TICK': c_tick,
       'CLINK': c_clink, 'BEEP': c_beep, 'RATTLE': c_rattle, 'CREAK': c_creak, 'CRASH': c_crash,
       'JACKPOT': c_jackpot, 'TWEET': c_tweet,
       'SMACK': c_smack, 'SQUEAK': c_squeak, 'COO': c_coo, 'CLANG': c_clang,
       'RING': c_ring, 'PURR': c_purr, 'SNORE': c_snore,
       'RUSTLE': c_rustle, 'CRACK': c_crack,
       'RAIN': c_rain, 'THUNDER': c_thunder, 'ZAP': c_zap,
       'BURP': c_burp, 'CHOMP': c_chomp, 'STRETCH': c_stretch,
       'SHUTTER': c_shutter, 'SQUAWK': c_squawk, 'SPLASH': c_splash,
       'SQUIRT': c_squirt, 'SLURP': c_slurp, 'PFFT': c_pfft,
       'CLANK': c_clank, 'HONK': c_honk, 'DING': c_ding, 'ENGINE': c_engine, 'PLOP': c_plop, 'CRUNCH': c_crunch, 'SWISH': c_swish, 'TIN': c_tin, 'SPRAY': c_spray, 'SQUELCH': c_squelch, 'SPARK': c_spark, 'POWERDOWN': c_powerdown, 'RIP': c_rip, 'TAPE': c_tape, 'ROLL': c_roll, 'POOF': c_poof, 'BANG': c_bang, 'SAW': c_saw, 'CRINKLE': c_crinkle, 'SERVO': c_servo, 'FIZZ': c_fizz, 'BOOM': c_boom, 'BARK': c_bark, 'GROWL': c_growl, 'CHUNK': c_chunk, 'SPROING': c_sproing}


# ---------- composition ----------
BPM = 124
if LOOP:  # whole bars across the loop, so the beat lines up at the seam
    BPM = round(DUR / (240 / BPM)) * 240 / DUR
BEAT = 60 / BPM; BAR = BEAT * 4
C = {'C': [48, 52, 55], 'Am': [45, 48, 52], 'F': [41, 45, 48], 'G': [43, 47, 50],
     'Dm': [38, 41, 45], 'E': [40, 44, 47], 'Em': [40, 43, 47]}
PROG = {'A': ['C', 'Am', 'F', 'G'], 'B': ['Am', 'F', 'Dm', 'E'], 'A2': ['F', 'G', 'Em', 'Am', 'F', 'G', 'C', 'C']}
SCALE = [0, 2, 4, 7, 9]  # major pentatonic on C
RHYTHMS = [[0, 1, 2, 3, 4, 6], [0, 2, 3, 4, 6, 7], [0, 1.5, 3, 4, 5, 6], [0, 2, 4, 5, 6], [0, 1, 2, 4, 6, 7]]


def make_motif(prog, bars, low=72):
    """A short melody, a list of (beat offset in eighths, midi, length in eighths) per bar."""
    out = []; cur = low + 4
    for b in range(bars):
        ch = C[prog[b % len(prog)]]
        r = RHYTHMS[rng.integers(len(RHYTHMS))]
        notes = []
        for j, pos in enumerate(r):
            pool = [low - 12 + o + 12 * k for k in range(3) for o in SCALE]
            if j == 0:  # land on a chord tone at the start of a bar
                pool = [m + 24 for m in ch] + [m + 36 for m in ch]
            pool = [m for m in pool if abs(m - cur) <= 5] or pool
            cur = int(rng.choice(pool))
            nxt = r[j + 1] if j + 1 < len(r) else 8
            notes.append((pos, cur, nxt - pos))
        out.append(notes)
    return out


sections = []
eraser_ts = [e['t'] for e in EV if e['type'] == 'eraser']
tB = eraser_ts[0] if eraser_ts and T_TITLE + 2.5 < eraser_ts[0] < T_END - 6 else T_TITLE + (T_END - T_TITLE) * 0.38
triumph = [e['t'] for e in EV if e['type'] == 'fx' and any(w in e['txt'].upper() for w in ('SHING', 'YES', 'WIN'))]
tA2 = next((x for x in triumph if x > tB + 3), min(tB + 9, T_END - 4))
sections = [('A', T_TITLE, tB), ('B', tB, tA2), ('A2', tA2, T_END)]

motifs = {k: make_motif(PROG[k], len(PROG[k]), 72 if k != 'B' else 69) for k in PROG}

# intro: bell arpeggio over the title card (none in a loop: it opens mid-fight)
if T_TITLE > 0.5:
    for i, m in enumerate([72, 76, 79, 84, 79, 88]):
        add(bell(m), 0.25 + i * min(0.42, (T_TITLE - 0.8) / 6), 0.55, 0.3 - i * 0.1)
    add(pad([60, 64, 67], T_TITLE + 0.2), 0, 1.0)

for name, t0, t1 in sections:
    prog = PROG[name]; mot = motifs[name]
    if t0 > 0.5: add(swoosh(min(0.9, BEAT * 2)), t0 - min(0.9, BEAT * 2), 0.8 if name == 'B' else 0.4)
    if LOOP:  # snap section starts to the bar grid so the loop stays in time
        t0 = round(t0 / BAR) * BAR; t1 = DUR if t1 >= T_END else round(t1 / BAR) * BAR
    nb = int(np.ceil((t1 - t0) / BAR - 1e-6))
    for b in range(nb):
        bt = t0 + b * BAR
        ch = C[prog[b % len(prog)]]
        add(pad([m + 12 for m in ch], BAR + 0.05), bt, 1.0 if name != 'B' else 1.3)
        for e8 in range(8):
            t = bt + e8 * BEAT / 2
            if t >= t1: break
            if name == 'B':  # driving minor pulse
                add(bass(ch[0] - 12 + (12 if e8 % 2 else 0), BEAT / 2 * 0.9), t, 0.7)
                if e8 % 2 == 0: add(kick(), t, 0.75)
                if e8 in (2, 6): add(snare(), t, 0.7)
                add(hat(), t, 0.9, -0.5 if e8 % 2 else 0.5)
            else:
                if e8 in (0, 3, 4, 7): add(bass(ch[0] - 12 if e8 < 4 else ch[2] - 12), t, 0.8)
                if e8 in (0, 5): add(kick(), t, 0.7)
                if e8 in (2, 6): add(snare(), t, 0.5)
                add(hat(e8 == 7), t, 0.6, -0.5 if e8 % 2 else 0.5)
        for pos, m, ln in mot[b % len(mot)]:
            t = bt + pos * BEAT / 2
            if t >= t1 - 0.05: continue
            if name == 'B':
                add(pluck(m, 0.35, 0.7), t, 0.55, 0.25)
            else:
                add(marimba(m), t, 0.75, 0.2)
                add(pluck(m - 12, 0.4), t, 0.25, -0.2)
                if name == 'A2': add(bell(m + 12, 0.9), t, 0.18, 0.4)

# outro: bells over the end card, landing on C (a loop has no end card)
if not LOOP:
  add(swoosh(0.6), T_END - 0.6, 0.3)
  oi = [84, 79, 76, 72, 76, 79, 84]
  for i, m in enumerate(oi):
      add(bell(m, 1.8), T_END + 0.1 + i * 0.3, 0.5, -0.3 + i * 0.1)
  add(pad([48, 55, 60, 64], DUR - T_END + 0.5), T_END, 1.6)
  add(bass(36, 1.5), T_END + 0.1, 0.8)

# ---------- sound effects from the cue list ----------
use('sfx')
for e in EV:
    t = e['t']
    if e['type'] == 'fx':
        w = e['txt'].upper()
        if any(k in w for k in ('KLANG', 'TINK', 'KRAK', 'CLANG')): add(sfx_clang(), t, 0.9, rng.uniform(-.2, .2))
        elif any(k in w for k in ('SHING', 'SNIKT', 'SWISH')): add(sfx_shing(), t, 0.9)
        elif e.get('red'): add(sfx_hit(), t, 1.0, rng.uniform(-.3, .3))
        else: add(sfx_pop(), t, 0.6)
    elif e['type'] == 'scrub':
        add(sfx_scrub(e['dur']), t, 0.9)
    elif e['type'] == 'pencil':
        add(sfx_pencil(e['dur']), t, 0.9, 0.15)
    elif e['type'] == 'sfx' and e['txt'].upper() in SFX:
        add(SFX[e['txt'].upper()](), t, float(e.get('gain', 1.0)), float(e.get('pan', 0.0)))

# music drops out completely during "hush" cues (awkward silences)
hush = np.ones(N)
for e in EV:
    if e['type'] == 'hush':
        a = int(e['t'] * SR); b = int((e['t'] + e['dur']) * SR); r = int(0.05 * SR)
        hush[a:b] = 0
        hush[max(0, a - r):a] = np.minimum(hush[max(0, a - r):a], np.linspace(1, 0, a - max(0, a - r)))
        hush[b:b + r] = np.minimum(hush[b:b + r], np.linspace(0, 1, len(hush[b:b + r])))
bus['music'][0] *= hush; bus['music'][1] *= hush

# ---------- master ----------
ND = int(DUR * SR)
L = bus['music'][0] * music_gain + bus['sfx'][0]; R = bus['music'][1] * music_gain + bus['sfx'][1]
if LOOP:  # wrap ringing tails past the end back onto the start: a seamless audio loop
    tail = N - ND; L[:tail] += L[ND:]; R[:tail] += R[ND:]
L = L[:ND].copy(); R = R[:ND].copy()
if not LOOP:
    fade = np.ones(ND); nf = int(1.2 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 1.5
    fade[: int(0.02 * SR)] = np.linspace(0, 1, int(0.02 * SR))
    L *= fade; R *= fade
pk = max(np.abs(L).max(), np.abs(R).max()) or 1
L = np.tanh(L / pk * 1.4) / np.tanh(1.4) * 0.89; R = np.tanh(R / pk * 1.4) / np.tanh(1.4) * 0.89
data = (np.stack([L, R], 1) * 32767).astype('<i2')
with wave.open(out_path, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
print(f'wrote {out_path}: {DUR:.1f}s, {BPM:.1f} bpm, loop={LOOP}, music x{music_gain}, sections ' + ', '.join(f'{n}@{a:.1f}s' for n, a, _ in sections))
