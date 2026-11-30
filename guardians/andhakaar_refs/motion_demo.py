"""Motion-comic demo on a Gemini still: ANDHAKAAR close-up (8 s, 1080x1920).
Push-in + breathing, drifting smoke, heartbeat eye glow, embers, final eye flare + title, Rudra rage music.
Usage: python motion_demo.py
"""
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 8.0
FR = os.path.join(HERE, "frames")
MUSIC = os.path.join(HERE, "..", "..", "music", "rudra_rage.mp3")

src = Image.open(os.path.join(HERE, "andhakaar_sheet.webp")).convert("RGB")
crop = src.crop((1395, 150, 1755, 790))
_c = np.asarray(crop).astype(np.float32)                         # paint out the label arrows past the face edge
_bg = _c[300:340, 345:360].reshape(-1, 3).mean(0)
_row = np.arange(_c.shape[1])[None, :]
_m = np.clip((_row - 336) / 8.0, 0, 1)[..., None] * (np.arange(_c.shape[0])[:, None, None] > 330)
_c = _c * (1 - _m) + _bg * _m
crop = Image.fromarray(_c.astype(np.uint8))
import cv2  # noqa: E402  inpaint any remaining cream label arrows (warm, bright, low-saturation-red pixels)
_a = np.asarray(crop)
_r, _g, _b = [_a[..., k].astype(int) for k in range(3)]
_mask = ((_r > 150) & (_g > 140) & (_b > 110) & (_r - _b > 18)).astype(np.uint8) * 255
_mask[:300] = 0                                                    # only below the eyes (face skin above is grey, not cream)
_mask = cv2.dilate(_mask, np.ones((5, 5), np.uint8), iterations=2)
crop = Image.fromarray(cv2.inpaint(_a, _mask, 6, cv2.INPAINT_TELEA))
BASE = crop.resize((W * 2 // 2 * 1, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
BASE = np.asarray(BASE).astype(np.float32) / 255
EYES = [(405, 1095), (825, 1095)]                                  # eye centres in the 1080x1920 base

rng = np.random.default_rng(3)


def fbm(h, w, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for o, amp in ((64, 0.55), (24, 0.3), (9, 0.15)):
        out += ndimage.zoom(r.random((h // o + 2, w // o + 2)).astype(np.float32), o, order=3)[:h, :w] * amp
    return (out - out.min()) / (out.max() - out.min())


SMOKE = fbm(H * 2, W, 7)                                           # tall so it can scroll upward
EMB = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 120), rng.uniform(1.5, 4), rng.uniform(0, 6.28)) for _ in range(70)]
FONT = ImageFont.truetype(os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf"), 170)


def frame(i):
    t = i / FPS
    z = 1.0 + 0.14 * (t / DUR) ** 1.2 + 0.004 * math.sin(t * 2.2)  # push-in + breathing
    cx, cy = W / 2 + 10 * math.sin(t * 0.4), 1095 - 60 * (t / DUR)
    # zoom about the eyes via affine sampling
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = (xx - W / 2) / z + cx
    sy = (yy - H / 2) / z + cy
    img = np.dstack([ndimage.map_coordinates(BASE[..., k], [sy, sx], order=1, mode="nearest") for k in range(3)])
    # drifting smoke (darkens, wisps rise)
    off = int((t * 90) % H)
    sm = SMOKE[H - off:2 * H - off] if off else SMOKE[H:]
    edge = np.clip(np.hypot((xx - W / 2) / (W * 0.55), (yy - H * 0.55) / (H * 0.5)), 0, 1.4)
    a = np.clip((sm - 0.45) * 2.2, 0, 1) * np.clip(edge - 0.35, 0, 1) * 0.85
    img = img * (1 - a[..., None]) + np.array([0.06, 0.05, 0.07]) * a[..., None]
    # heartbeat eye glow + final flare
    beat = max(math.exp(-((t % 1.1) / 0.12) ** 2), 0.7 * math.exp(-(((t % 1.1) - 0.28) / 0.1) ** 2))
    flare = max(0.0, (t - 6.2) / 0.5) if t < 6.7 else max(0.0, 1 - (t - 6.7) / 1.0)
    g = np.zeros((H, W), np.float32)
    for ex, ey in EYES:
        px, py = (ex - cx) * z + W / 2, (ey - cy) * z + H / 2
        r2 = ((xx - px) ** 2 + (yy - py) ** 2)
        g += np.exp(-r2 / (2 * (38 * z) ** 2)) * (0.55 + 0.6 * beat + 1.6 * flare)
        g += np.exp(-r2 / (2 * (150 * z) ** 2)) * (0.18 + 0.25 * beat + 0.9 * flare)
        g += np.exp(-((yy - py) ** 2) / (2 * 10 ** 2)) * np.exp(-((xx - px) ** 2) / (2 * (380 * flare + 1) ** 2)) * flare * 1.2
    img = img + g[..., None] * np.array([1.0, 0.12, 0.1])
    # embers rising
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(out, "RGBA")
    for x0, y0, sp, r, ph in EMB:
        y = (y0 - t * sp * 3) % H
        x = x0 + 18 * math.sin(t * 1.3 + ph)
        al = int(200 * (0.5 + 0.5 * math.sin(t * 6 + ph)))
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 90 + int(60 * math.sin(ph)), 40, al))
    out = out.filter(ImageFilter.GaussianBlur(0.4))
    # title at the end
    if t > 6.4:
        ta = min(1.0, (t - 6.4) / 0.5)
        layer = Image.new("RGBA", (W, H))
        ld = ImageDraw.Draw(layer)
        txt = "ANDHAKAAR"
        tw = ld.textlength(txt, font=FONT)
        ld.text(((W - tw) / 2, 1600), txt, font=FONT, fill=(255, 40, 50, int(255 * ta)))
        glow = layer.filter(ImageFilter.GaussianBlur(14))
        out = Image.alpha_composite(Image.alpha_composite(out.convert("RGBA"), glow), layer).convert("RGB")
    # vignette + fade in
    v = 1 - 0.55 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.5 - 0.3, 0, 1)
    arr = np.asarray(out).astype(np.float32) * v[..., None] * min(1.0, t / 0.6)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(FR, f"f{i:04d}.png"))


if __name__ == "__main__":
    from multiprocessing import Pool
    os.makedirs(FR, exist_ok=True)
    with Pool(4) as p:
        p.map(frame, range(int(DUR * FPS)), chunksize=8)
    mp4 = os.path.join(HERE, "andhakaar_motion_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FR, "f%04d.png"), "-i", MUSIC,
                    "-af", f"afade=t=out:st={DUR - 1}:d=1", "-t", str(DUR), "-c:v", "libx264", "-crf", "20", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4)
