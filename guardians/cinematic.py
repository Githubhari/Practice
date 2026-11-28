"""Cinematic finishing pass for rendered frames (numpy + scipy).

bloom (soft glow around bright light), anamorphic streaks (horizontal lens flare on the
brightest points), split-tone colour grade, gentle chromatic aberration toward the edges,
and a light highlight roll-off. Works on RGB uint8 arrays of shape (H, W, 3).
"""
import numpy as np
from scipy import ndimage


def _luma(x):
    return 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]


def finish(rgb, bloom=0.55, streak=0.35, grade=1.0, aberration=1.0, warm=(1.0, 0.55, 0.25), cool=(0.1, 0.25, 0.45)):
    img = rgb.astype(np.float32) / 255.0
    h, w, _ = img.shape
    # --- bloom: blur the bright parts at three scales on a half-resolution copy
    small = img[::2, ::2]
    lum = _luma(small)
    bright = small * np.clip((lum - 0.45) / 0.55, 0, 1)[..., None]
    glow = np.zeros_like(bright)
    for sigma, wgt in ((4, 0.5), (12, 0.35), (30, 0.25)):
        glow += wgt * ndimage.gaussian_filter(bright, sigma=(sigma, sigma, 0))
    # --- anamorphic streaks: very wide horizontal blur of only the hottest points
    mx, mn = small.max(axis=2), small.min(axis=2)
    sat = np.clip(((mx - mn) / (mx + 1e-4) - 0.35) / 0.4, 0, 1)      # only coloured lights, not white text
    hot = small * (np.clip((lum - 0.6) / 0.3, 0, 1) * sat)[..., None]
    st = ndimage.gaussian_filter(hot, sigma=(1.5, 60, 0)) * np.array([0.6, 0.8, 1.0])
    add = np.repeat(np.repeat(glow * bloom + st * streak * 6, 2, 0), 2, 1)[:h, :w]
    img = img + add
    # --- split-tone grade: warm highlights, cool shadows, gentle S-curve
    if grade > 0:
        lum = _luma(img)[..., None]
        shadows = np.clip(1 - lum * 2, 0, 1)
        highs = np.clip(lum * 2 - 1, 0, 1)
        img = img + grade * (0.06 * shadows * (np.array(cool) - 0.2) + 0.05 * highs * (np.array(warm) - 0.5))
        img = np.clip(img, 0, None)
        img = img / (1 + 0.25 * img)              # soft highlight roll-off
        img = img * 1.25
        img = 0.5 + (img - 0.5) * 1.06            # slight contrast
    # --- chromatic aberration: push red out / blue in, stronger toward the edges
    if aberration > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w / 2, h / 2
        dx, dy = (xx - cx) / cx, (yy - cy) / cy
        k = 2.2 * aberration
        r = ndimage.map_coordinates(img[..., 0], [yy - dy * k, xx - dx * k], order=1, mode="nearest")
        b = ndimage.map_coordinates(img[..., 2], [yy + dy * k, xx + dx * k], order=1, mode="nearest")
        img = np.stack([r, img[..., 1], b], axis=-1)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
