"""Continuity fix for clip C: in the wide shot (10-18 s) Nila's lamp is burning, but it already went out at the
end of the previous shot. Find the small flame next to her hands in every frame and inpaint it away.
Usage: python fix_lamp.py clips/c.mp4 clips/c_fixed.mp4
"""
import subprocess
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
W, H, FPS = 720, 1280, 24
T0, T1 = 10.05, 18.5
BOX = (440, 560, 560, 680)                      # x0, y0, x1, y1 search box around the lamp

dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
n, fixed = 0, 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    t = n / FPS
    if T0 <= t <= T1:
        x0, y0, x1, y1 = BOX
        roi = f[y0:y1, x0:x1].astype(int)
        r, g, b = roi[..., 0], roi[..., 1], roi[..., 2]
        flame = (r > 205) & (g > 150) & (r + g + b > 560) & (r >= b + 20)
        if flame.sum() > 6:
            m = np.zeros((H, W), np.uint8)
            m[y0:y1, x0:x1][flame] = 255
            core = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=3)
            # warm halo around the flame (above the bowl only, so hands and bowl are kept)
            ys, xs = np.where(m > 0)
            cx, cy = int(xs.mean()), int(ys.mean())
            yy, xx = np.mgrid[0:H, 0:W]
            near = ((xx - cx) ** 2 + (yy - cy) ** 2 < 30 ** 2) & (yy < cy + 10)
            fi = f.astype(int)
            warm = (fi[..., 0] - fi[..., 2] > 25) & (fi[..., 0] > 90) & near
            m = np.maximum(core, warm.astype(np.uint8) * 255)
            # background colour: median of the cool, non-warm pixels in a ring around the flame
            ring = ((xx - cx) ** 2 + (yy - cy) ** 2 < 55 ** 2) & ((xx - cx) ** 2 + (yy - cy) ** 2 > 32 ** 2) & (yy < cy) & \
                   (fi[..., 0] - fi[..., 2] < 10)
            bg = np.median(f[ring], axis=0) if ring.sum() > 20 else np.array([45, 58, 60])
            base = cv2.inpaint(f, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
            fill = base * 0.35 + bg[None, None, :] * 0.65
            fill = cv2.GaussianBlur(fill, (0, 0), 3)
            a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 4)[..., None]
            f = (f.astype(np.float32) * (1 - a) + fill * a).clip(0, 255).astype(np.uint8)
            fixed += 1
    enc.stdin.write(f.tobytes())
    n += 1
enc.stdin.close()
enc.wait()
print(f"frames {n}, flame removed in {fixed}")
