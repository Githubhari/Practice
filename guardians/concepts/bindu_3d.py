"""A true 3D render of Bindu (signed-distance-field ray marching in numpy).

Real 3D geometry (body, eyes, feet, sprout, clay diyas), a warm key light with soft shadows,
ambient occlusion, glossy specular, flame point lights, depth of field and the cinematic finish.
Usage: python bindu_3d.py  -> bindu_3d.png (1080x1350)
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from cinematic import finish  # noqa: E402

RW, RH = 720, 900                  # render size (upscaled to 1080x1350)
OUT_W, OUT_H = 1080, 1350


def norm(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def sd_sphere(p, c, r):
    return np.linalg.norm(p - c, axis=-1) - r


def sd_ellipsoid(p, c, r):
    q = (p - c) / r
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / r, axis=-1)
    return k0 * (k0 - 1.0) / (k1 + 1e-9)


def sd_capsule(p, a, b, r):
    pa, ba = p - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


DIYAS = [np.array([-1.55, 0.13, 1.1]), np.array([1.6, 0.13, 0.85]), np.array([0.55, 0.13, 2.1]),
         np.array([-0.75, 0.13, 2.4])]
FLAMES = [d + np.array([0.18, 0.2, 0.0]) for d in DIYAS]
MAT_GROUND, MAT_BODY, MAT_EYE, MAT_PUPIL, MAT_FOOT, MAT_LEAF, MAT_CLAY, MAT_FLAME = range(8)


def scene(p):
    ds = []
    ds.append((p[..., 1], MAT_GROUND))
    body = sd_ellipsoid(p, np.array([0, 1.0, 0]), np.array([1.0, 0.94, 1.0]))
    ds.append((body, MAT_BODY))
    eyes = np.minimum(sd_ellipsoid(p, np.array([-0.33, 1.12, 0.86]), np.array([0.2, 0.25, 0.12])),
                      sd_ellipsoid(p, np.array([0.33, 1.12, 0.86]), np.array([0.2, 0.25, 0.12])))
    ds.append((eyes, MAT_EYE))
    pupils = np.minimum(sd_sphere(p, np.array([-0.3, 1.09, 0.95]), 0.115), sd_sphere(p, np.array([0.3, 1.09, 0.95]), 0.115))
    ds.append((pupils, MAT_PUPIL))
    feet = np.minimum(sd_ellipsoid(p, np.array([-0.45, 0.12, 0.35]), np.array([0.3, 0.14, 0.34])),
                      sd_ellipsoid(p, np.array([0.45, 0.12, 0.35]), np.array([0.3, 0.14, 0.34])))
    ds.append((feet, MAT_FOOT))
    stem = sd_capsule(p, np.array([0, 1.88, 0]), np.array([0.14, 2.28, 0.02]), 0.045)
    leaf = sd_ellipsoid(p, np.array([0.42, 2.36, 0.05]), np.array([0.32, 0.06, 0.17]))
    ds.append((smin(stem, leaf, 0.05), MAT_LEAF))
    clay = None
    flame = None
    for d, f in zip(DIYAS, FLAMES):
        c = sd_ellipsoid(p, d, np.array([0.34, 0.12, 0.24]))
        c = np.maximum(c, -(sd_ellipsoid(p, d + np.array([0, 0.09, 0]), np.array([0.26, 0.08, 0.17]))))
        fl = sd_ellipsoid(p, f, np.array([0.055, 0.13, 0.055]))
        clay = c if clay is None else np.minimum(clay, c)
        flame = fl if flame is None else np.minimum(flame, fl)
    ds.append((clay, MAT_CLAY))
    ds.append((flame, MAT_FLAME))
    d = ds[0][0].copy()
    mat = np.full(d.shape, ds[0][1], np.int8)
    for dd, m in ds[1:]:
        sel = dd < d
        d = np.where(sel, dd, d)
        mat = np.where(sel, m, mat)
    return d, mat


def dist(p):
    return scene(p)[0]


def normal(p):
    e = 1e-3
    ex, ey, ez = np.array([e, 0, 0]), np.array([0, e, 0]), np.array([0, 0, e])
    n = np.stack([dist(p + ex) - dist(p - ex), dist(p + ey) - dist(p - ey), dist(p + ez) - dist(p - ez)], -1)
    return norm(n)


def march(ro, rd, steps=140, tmax=40.0):
    t = np.zeros(rd.shape[0])
    hit = np.zeros(rd.shape[0], bool)
    active = np.ones(rd.shape[0], bool)
    for _ in range(steps):
        idx = np.where(active)[0]
        if len(idx) == 0:
            break
        p = ro + rd[idx] * t[idx, None]
        d = dist(p)
        t[idx] += d * 0.9
        h = d < 1e-3
        hit[idx[h]] = True
        active[idx[h | (t[idx] > tmax)]] = False
    return t, hit


def soft_shadow(p, ld, k=10.0, steps=40):
    res = np.ones(p.shape[0])
    t = np.full(p.shape[0], 0.03)
    for _ in range(steps):
        d = dist(p + ld * t[:, None])
        res = np.minimum(res, np.clip(k * d / t, 0, 1))
        t += np.clip(d, 0.02, 0.3)
    return np.clip(res, 0, 1)


def ambient_occ(p, n):
    occ = np.zeros(p.shape[0])
    for k in range(1, 6):
        h = 0.06 * k
        occ += (h - dist(p + n * h)) / (2 ** k)
    return np.clip(1 - 3.0 * occ, 0, 1)


def render():
    cam = np.array([0.0, 1.75, 5.6])
    look = np.array([0.0, 1.05, 0.0])
    fwd = norm(look - cam)
    right = norm(np.cross(fwd, [0, 1, 0]))
    up = np.cross(right, fwd)
    fov = np.tan(np.radians(19))
    ys, xs = np.mgrid[0:RH, 0:RW].astype(np.float32)
    u = (2 * (xs + 0.5) / RW - 1) * fov * RW / RH
    v = (1 - 2 * (ys + 0.5) / RH) * fov
    rd = norm(fwd[None, None] + u[..., None] * right + v[..., None] * up).reshape(-1, 3)
    t, hit = march(cam, rd)
    # background: warm night gradient with distant bokeh
    col = np.zeros((rd.shape[0], 3))
    sky_t = np.clip(rd[:, 1] * 2 + 0.4, 0, 1)[:, None]
    col[:] = np.array([0.35, 0.16, 0.12]) * (1 - sky_t) + np.array([0.06, 0.05, 0.12]) * sky_t
    depth = np.full(rd.shape[0], 40.0)
    idx = np.where(hit)[0]
    p = cam + rd[idx] * t[idx, None]
    d, mat = scene(p)
    n = normal(p)
    key_dir = norm(np.array([-0.55, 0.75, 0.6]))
    key_col = np.array([1.0, 0.84, 0.66]) * 0.8
    sh = soft_shadow(p + n * 0.01, key_dir)
    ao = ambient_occ(p, n)
    diff = np.clip(n @ key_dir, 0, 1) * sh
    vdir = -rd[idx]
    half = norm(key_dir + vdir)
    spec_pow = np.select([mat == MAT_BODY, mat == MAT_EYE, mat == MAT_PUPIL], [40, 90, 120], 8)
    spec_k = np.select([mat == MAT_BODY, mat == MAT_EYE, mat == MAT_PUPIL], [0.35, 0.8, 1.2], 0.05)
    spec = spec_k * np.clip(np.sum(n * half, -1), 0, 1) ** spec_pow * sh
    rim = np.clip(1 - np.sum(n * vdir, -1), 0, 1) ** 3
    albedo = np.zeros((len(idx), 3))
    albedo[mat == MAT_GROUND] = [0.32, 0.18, 0.11]
    albedo[mat == MAT_BODY] = [1.0, 0.42, 0.08]
    albedo[mat == MAT_EYE] = [0.97, 0.96, 0.95]
    albedo[mat == MAT_PUPIL] = [0.02, 0.015, 0.03]
    albedo[mat == MAT_FOOT] = [0.8, 0.28, 0.06]
    albedo[mat == MAT_LEAF] = [0.3, 0.72, 0.32]
    albedo[mat == MAT_CLAY] = [0.6, 0.3, 0.16]
    # body colour gradient (lighter on top), cheeks and smile painted on the surface
    body = mat == MAT_BODY
    pb = p[body]
    albedo[body] *= (0.85 + 0.25 * np.clip(pb[:, 1] - 0.5, 0, 1))[:, None]
    for sx in (-0.58, 0.58):
        ch = ((pb[:, 0] - sx) ** 2 / 0.03 + (pb[:, 1] - 0.86) ** 2 / 0.012) < 1
        ch &= pb[:, 2] > 0.5
        a = albedo[body]
        a[ch] = a[ch] * 0.5 + np.array([1.0, 0.45, 0.5]) * 0.5
        albedo[body] = a
    smile = (np.abs(pb[:, 1] - (0.8 + 1.6 * pb[:, 0] ** 2)) < 0.022) & (np.abs(pb[:, 0]) < 0.17) & (pb[:, 2] > 0.7)
    a = albedo[body]
    a[smile] = [0.35, 0.08, 0.06]
    albedo[body] = a
    # subsurface-ish warmth for the body
    sss = np.where(body, 0.12 * np.clip(1 - np.abs(n @ key_dir), 0, 1), 0)[:, None] * np.array([1.0, 0.35, 0.1])
    sky_amb = (0.5 + 0.5 * n[:, 1])[:, None] * np.array([0.22, 0.2, 0.32])
    lit = albedo * (diff[:, None] * key_col + sky_amb * ao[:, None]) + sss
    # flame point lights
    for f in FLAMES:
        L = f - p
        dl = np.linalg.norm(L, axis=-1)
        Ln = L / dl[:, None]
        lit += albedo * (np.clip(np.sum(n * Ln, -1), 0, 1) / (1 + 1.5 * dl * dl))[:, None] * np.array([1.0, 0.55, 0.2]) * 1.4
    lit += spec[:, None] * np.array([1.0, 0.95, 0.9])
    lit += (rim * 0.35)[:, None] * np.array([0.5, 0.6, 1.0]) * (mat != MAT_GROUND)[:, None]
    lit[mat == MAT_FLAME] = [3.0, 2.0, 0.8]
    # ground fades into the dark
    fog = np.clip((t[idx] - 6) / 10, 0, 1)[:, None]
    bg = col[idx]
    col[idx] = lit * (1 - fog) + bg * fog
    depth[idx] = t[idx]
    img = col.reshape(RH, RW, 3)
    depth = depth.reshape(RH, RW)
    # bokeh lights in the far background
    rng = np.random.default_rng(2)
    bok = np.zeros((RH, RW, 3))
    for _ in range(26):
        x, y = rng.integers(0, RW), rng.integers(0, int(RH * 0.55))
        r = rng.uniform(10, 26)
        yy, xx = np.ogrid[:RH, :RW]
        m = np.clip(1 - np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r, 0, 1) ** 0.6
        bok += m[..., None] * np.array([1.0, 0.65, 0.3]) * rng.uniform(0.15, 0.5)
    img = img + bok * (depth > 30)[..., None]
    # depth of field: blur by distance from the focus plane (Bindu ~5.5 away)
    blur_amt = np.clip(np.abs(depth - 5.5) / 4.0, 0, 1)
    blurred = ndimage.gaussian_filter(img, (5, 5, 0))
    img = img * (1 - blur_amt[..., None]) + blurred * blur_amt[..., None]
    img = img / (1 + img * 0.6)                  # filmic-ish tone map
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    out = Image.fromarray((img * 255).astype(np.uint8)).resize((OUT_W, OUT_H), Image.LANCZOS)
    out = finish(np.array(out), bloom=0.3, streak=0.25, grade=0.5, aberration=0.5)
    Image.fromarray(out).save(os.path.join(HERE, "bindu_3d.png"))


if __name__ == "__main__":
    render()
    print("done")
