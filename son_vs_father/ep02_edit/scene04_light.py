"""Episode 2 - Scene 4 'The light within', built WITHOUT Gemini from Episode 1 frames.

Shot A (0-5.6 s): Ep1 wide shot - Raktaasur's hand moving out toward Nila (real motion 11.0-11.85 s), then held
  on that frame with a slow push-in. Re-graded to the red demon world. A golden-red orb of light gathers in his palm,
  floats to Nila and merges into her: her whole figure glows with a warm aura, then it fades. Drawn rain keeps it alive.
Shot B (5.6-9.0 s): Ep1 close-up of Nila (real motion), red grade, the last of the golden glow + sparks fading on her.
Usage: python scene04_light.py -> scene04_light.mp4 (silent picture + soft hum; voice line added in the final edit)
"""
import math
import os
import subprocess

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep01_edit", "clips")
W0, H0 = 720, 1280
W, H, FPS = 1080, 1920, 24
PALM = np.array([430.0, 605.0])          # in the 720x1280 source
HEART = np.array([585.0, 575.0])
NILA_BOX = (470, 330, 720, 1280)         # x0, y0, x1, y1 of her figure (for the aura mask)


def read(src, t0, t1):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t0), "-to", str(t1), "-i", src, "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-r", str(FPS), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H0, W0, 3)


def grade_red(img):
    """Blue night -> blood-red demon world: darker, warmer shadows, crimson sky."""
    f = img.astype(np.float32) / 255
    lum = f.mean(axis=2, keepdims=True)
    tint = np.array([1.0, 0.42, 0.40])
    f = f * 0.55 + lum * tint * 0.55
    f[..., 0] *= 1.08
    return np.clip(f * 0.92, 0, 1)


def zoom(img, k, cx, cy):
    """Crop-zoom about (cx, cy) in source pixels and resample to W x H."""
    h, w = img.shape[:2]
    cw, ch = w / k, h / k
    x0 = np.clip(cx - cw / 2, 0, w - cw)
    y0 = np.clip(cy - ch / 2, 0, h - ch)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx, sy = x0 + xx / W * cw, y0 + yy / H * ch
    out = np.dstack([ndimage.map_coordinates(img[..., c], [sy, sx], order=1) for c in range(3)])
    return out, (x0, y0, cw, ch)


def to_screen(p, view):
    x0, y0, cw, ch = view
    return np.array([(p[0] - x0) / cw * W, (p[1] - y0) / ch * H])


def glow(out, p, r, col, a):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = (xx - p[0]) ** 2 + (yy - p[1]) ** 2
    g = np.exp(-d2 / (2 * r * r)) * a
    out += g[..., None] * np.array(col)


rng = np.random.default_rng(4)
RAIN = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1400, 2200), rng.uniform(30, 70)) for _ in range(160)]
SPARKS = [(rng.uniform(0, 6.28), rng.uniform(20, 140), rng.uniform(0.5, 1.5)) for _ in range(60)]


def rain(out, t):
    from PIL import Image, ImageDraw
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    for x0, y0, sp, ln in RAIN:
        y = (y0 + t * sp) % (H + 100) - 50
        x = x0 + 0.18 * y
        d.line([(x % W, y), (x % W + 0.18 * ln, y + ln)], fill=(255, 210, 210, 70), width=2)
    return np.asarray(im).astype(np.float32) / 255


def aura_mask(view):
    yy, xx = np.mgrid[0:H0, 0:W0].astype(np.float32)
    head = ((xx - 590) / 48) ** 2 + ((yy - 455) / 62) ** 2 < 1          # her head
    body = ((xx - 600) / (95 + 0.06 * (yy - 520))) ** 2 + ((yy - 830) / 330) ** 2 < 1   # torso + saree, widening down
    m = ndimage.gaussian_filter((head | body).astype(np.float32), 18)
    out, _ = zoom(np.dstack([m * 255] * 3).astype(np.uint8), view[4], view[5], view[6])
    return out[..., 0].astype(np.float32) / 255


def shot_a(frames_out):
    move = read(os.path.join(EP1, "c_fixed.mp4"), 11.0, 11.85)
    hold = move[-1]
    n_move, n_hold = len(move), int(4.8 * FPS)
    cx, cy = 520.0, 640.0
    for i in range(n_move + n_hold):
        t = i / FPS
        src = move[i] if i < n_move else hold
        k = 1.25 + 0.35 * max(0.0, (i - n_move) / n_hold)          # push-in during the hold
        img, view = zoom(src, k, cx, cy)
        out = grade_red(img)
        th = (i - n_move) / FPS                                      # time since the hold began
        palm, heart = to_screen(PALM, view), to_screen(HEART, view)
        if th > 0:
            # 1) light gathers in the palm (0-1.2 s)
            g = min(1.0, th / 1.2)
            glow(out, palm, 26 + 20 * g, (1.0, 0.75, 0.35), 0.9 * g)
            # 2) orb travels to her heart (1.4-2.9 s), sparks trail behind
            tr = np.clip((th - 1.4) / 1.5, 0, 1)
            e = tr * tr * (3 - 2 * tr)
            if 0 < tr < 1:
                p = palm + (heart - palm) * e + np.array([0, -60 * math.sin(math.pi * e)])
                glow(out, p, 40, (1.0, 0.8, 0.45), 1.3)
                glow(out, p, 120, (1.0, 0.35, 0.2), 0.45)
                for a, rr, sp in SPARKS[:30]:
                    q = p - (heart - palm) * 0.08 * sp + np.array([math.cos(a) * rr * 0.25, math.sin(a) * rr * 0.25])
                    glow(out, q, 4, (1.0, 0.9, 0.6), 0.8)
            elif tr >= 1:
                # 3) merge: warm aura over her whole figure, then it fades (2.9-4.8 s)
                ta = th - 2.9
                pulse = math.exp(-ta * 1.4) * (1 + 0.25 * math.sin(ta * 9))
                am = aura_mask((0, 0, 0, 0, k, cx, cy))
                out = out + am[..., None] * np.array([1.0, 0.62, 0.3]) * 0.55 * pulse
                glow(out, heart, 70 + 160 * ta, (1.0, 0.8, 0.5), 1.1 * math.exp(-ta * 2.2))
        out = rain(out, t)
        vign = 1 - 0.45 * np.clip(np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))) - 0.45, 0, 1)
        frames_out.append((np.clip(out * vign[..., None], 0, 1) * 255).astype(np.uint8))


def shot_b(frames_out):
    clip = read(os.path.join(EP1, "a.mp4"), 37.5, 40.9)
    for i, src in enumerate(clip):
        t = i / FPS
        img, view = zoom(src, 1.0 + 0.04 * t, 360, 600)
        out = grade_red(img)
        fade = math.exp(-t * 0.9)
        out = out + np.array([1.0, 0.62, 0.3]) * 0.22 * fade
        glow(out, np.array([W * 0.5, H * 0.62]), 420, (1.0, 0.7, 0.4), 0.35 * fade)
        for a, rr, sp in SPARKS:
            y = H * 0.75 - (t * 160 * sp + rr * 3) % (H * 0.7)
            x = W * 0.5 + math.cos(a) * rr * 2.4 + 30 * math.sin(t * sp + a)
            glow(out, np.array([x, y]), 5, (1.0, 0.85, 0.5), 0.9 * fade)
        out = rain(out, t + 6)
        frames_out.append((np.clip(out, 0, 1) * 255).astype(np.uint8))


def hum(dur):
    sr = 48000
    t = np.arange(int(dur * sr)) / sr
    env = np.clip((t - 0.9) / 0.6, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((146.8, 0.5), (220.0, 0.35), (293.7, 0.25), (440.0, 0.1)))
    shimmer = np.sin(2 * np.pi * 1760 * t) * 0.04 * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t))
    x = (s * (1 + 0.1 * np.sin(2 * np.pi * 0.7 * t)) + shimmer) * env * 0.3
    return np.stack([x, x], 1)


if __name__ == "__main__":
    frames = []
    shot_a(frames)
    shot_b(frames)
    dur = len(frames) / FPS
    wav = os.path.join(HERE, "scene04_hum.wav")
    import wave
    with wave.open(wav, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(48000)
        f.writeframes((hum(dur) * 32767).astype(np.int16).tobytes())
    out = os.path.join(HERE, "scene04_light.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fr in frames:
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"wrote {out} ({dur:.1f} s)")
