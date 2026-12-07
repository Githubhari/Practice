"""Origin teaser: 'Devansh & Tara' (pure love) -> silence -> the ashes (GLITCH) -> RAKTAASUR (clean).
clips/gA.mp4: the throne room, Tara's smile, Devansh's smile.  clips/gB.mp4: the ashes, the scream, the rise, Raktaasur.
The glitch (RGB split, tearing slices, blocks, scan lines, stutters, flashes of Tara's smile) starts with the ashes and
ends on the exact frame Raktaasur appears (gB 5.5 s) - from there he is shown clean. Score: music/origin_teaser_score.py.
Usage: python edit_teaser.py -> origin_teaser.mp4 (1080x1920)
"""
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(HERE, "clips")
TMP = os.path.join(HERE, "_parts")
SCORE = os.path.join(HERE, "..", "..", "music", "origin_teaser_score.wav")
OUT = os.path.join(HERE, "origin_teaser.mp4")
W, H, FPS = 720, 1280, 24
A_END, GAP = 9.6, 0.9                 # love part length, silence
B0 = A_END + GAP                      # 10.5: the ashes
G_START, REVEAL = 0.2, 5.5            # glitch window in gB time; Raktaasur appears clean at 5.5
BURST = 2.75                          # the ash bursts in his hands
TARA_FLASH = [3.5, 4.4, 5.0]          # one-frame flashes of Tara's smile inside the glitch
SR = 48000


def frames(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def intensity(t):
    """0..1: soft at the ashes, rising with the scream, maximum just before the reveal."""
    if t < G_START or t >= REVEAL:
        return 0.0
    if t < BURST:
        return 0.15 + 0.25 * (t - G_START) / (BURST - G_START)
    return min(1.0, 0.55 + 0.45 * (t - BURST) / (REVEAL - 0.4 - BURST))


def glitch(f, e, rng, tara):
    o = f.astype(np.int16)
    dx = int(4 + e * 26 * rng.random())                       # RGB split
    o[..., 0] = np.roll(o[..., 0], dx, axis=1)
    o[..., 2] = np.roll(o[..., 2], -dx, axis=1)
    if rng.random() < 0.35 + 0.6 * e:                         # tearing slices
        for _ in range(int(2 + 8 * e)):
            y = rng.integers(0, H - 20)
            h = int(rng.integers(6, 30 + int(90 * e)))
            o[y:y + h] = np.roll(o[y:y + h], int(rng.normal(0, 30 + 110 * e)), axis=1)
    if rng.random() < 0.6 * e:                                # broken blocks
        for _ in range(int(1 + 4 * e)):
            bw, bh = int(rng.integers(60, 260)), int(rng.integers(20, 120))
            x, y = int(rng.integers(0, W - bw)), int(rng.integers(0, H - bh))
            blk = o[y:y + bh, x:x + bw]
            small = blk[::16, ::16]
            o[y:y + bh, x:x + bw] = np.repeat(np.repeat(small, 16, 0), 16, 1)[:bh, :bw]
    o[::3] = (o[::3] * (1 - 0.35 * e)).astype(np.int16)       # scan lines
    if e > 0.5 and rng.random() < 0.15:                       # red fever
        o[..., 1:] = (o[..., 1:] * 0.45).astype(np.int16)
        o[..., 0] = np.minimum(255, o[..., 0] * 1.3).astype(np.int16)
    o += rng.normal(0, 6 + 18 * e, (H, W, 1)).astype(np.int16)  # noise
    if tara is not None:                                      # a memory of her smile breaks through
        t = tara.astype(np.int16)
        t[..., 0] = np.roll(t[..., 0], 12, axis=1)
        o = (0.35 * o + 0.65 * t).astype(np.int16)
        o[::2] = (o[::2] * 0.7).astype(np.int16)
    return np.clip(o, 0, 255).astype(np.uint8)


def build_glitch():
    """gB with the glitch; returns per-frame events for the audio: (t, kind)."""
    fa, fb = frames(os.path.join(CL, "gA.mp4")), frames(os.path.join(CL, "gB.mp4"))
    tara = fa[int(4.0 * FPS)]
    rng = np.random.default_rng(7)
    out, events, prev = [], [], None
    flashes = {int(t * FPS) for t in TARA_FLASH}
    for i, f in enumerate(fb):
        t = i / FPS
        e = intensity(t)
        if e == 0:
            out.append(f)
            prev = None
            continue
        if i == int(BURST * FPS):                             # white flash on the burst
            out.append(np.full_like(f, 255))
            events.append((t, "flash"))
            continue
        if prev is not None and rng.random() < 0.08 + 0.25 * e:  # stutter: the frame freezes
            out.append(prev)
            events.append((t, "stutter"))
            continue
        g = glitch(f, e, rng, tara if i in flashes else None)
        events.append((t, "tara" if i in flashes else "glitch"))
        out.append(g)
        prev = g
    p = os.path.join(TMP, "gB_glitch.mkv")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                    "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", p],
                   input=np.stack(out).tobytes(), check=True)
    return p, events


def audio(events):
    """Score + gB's own sound (the scream), then the same glitch on the sound: crush, stutter, drop-outs."""
    def pcm(path):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
        return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    mus = pcm(SCORE)
    n = int((B0 + 10.0) * SR)
    mix = np.zeros((n, 2), np.float32)
    mix[:min(n, len(mus))] += mus[:n]
    vb = pcm(os.path.join(CL, "gB.mp4"))
    s = int(B0 * SR)
    m = min(len(vb), n - s)
    mix[s:s + m] += 0.75 * vb[:m]
    rng = np.random.default_rng(11)
    step = SR // FPS
    for t, kind in events:
        a = s + int(t * SR)
        seg = mix[a:a + step]
        e = intensity(t)
        if kind == "stutter":                                 # repeat the sound of the frame before
            mix[a:a + step] = mix[a - step:a]
        elif kind == "flash":
            mix[a:a + step] *= 1.4
        elif kind == "tara":                                  # her moment: the sound drops away
            mix[a:a + step] *= 0.15
        elif rng.random() < 0.5 * e + 0.2:                    # bit-crush + sample-and-hold
            bits = 2 ** int(3 + 5 * (1 - e))
            hold = int(2 + 10 * e)
            c = np.round(seg * bits) / bits
            c = np.repeat(c[::hold], hold, 0)[:len(seg)]
            mix[a:a + len(seg)] = c
        elif rng.random() < 0.15 * e:
            mix[a:a + step] *= 0.05
    mix[int(A_END * SR):s] = 0                               # true silence between the two worlds
    p = os.path.join(TMP, "teaser_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "alimiter=limit=0.9", p], input=np.clip(mix, -1, 1).tobytes(), check=True)
    return p


def main():
    os.makedirs(TMP, exist_ok=True)
    gb, events = build_glitch()
    au = audio(events)
    sc = "scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p"
    f = [f"[0:v]trim=0:{A_END},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.6,fade=t=out:st={A_END - 0.8}:d=0.8,{sc}[a]",
         f"color=c=black:s=1080x1920:r={FPS}:d={GAP},format=yuv420p,setsar=1[k]",
         f"[1:v]setpts=PTS-STARTPTS,fade=t=out:st=9.3:d=0.7,{sc}[b]",
         "[a][k][b]concat=n=3:v=1:a=0[v]"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(CL, "gA.mp4"), "-i", gb, "-i", au,
                    "-filter_complex", ";".join(f), "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({B0 + 10:.1f} s); glitch frames {len(events)}")


if __name__ == "__main__":
    main()
