"""PENCIL - a 'human hand' sketch renderer.

Everything is drawn the way an artist sketches on paper:
  * faint construction lines first, then the real contours on top
  * every contour is laid down as several short, overlapping, slightly-off strokes with pressure (alpha) that
    fades in and out - never one clean vector line
  * hatching (directional, jittered) + graphite smudge for shading
  * all graphite is modulated by a PAPER GRAIN texture, so dark strokes break up exactly like pencil on paper

Sheet(W, H) -> .stroke(...) .hatch(...) .smudge(...) -> .render(path)
"""
import math
import random

import cairo
import numpy as np
from scipy import ndimage


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def chain(*curves):
    out = []
    for c in curves:
        out += c if not out else c[1:]
    return out


def resample(pts, step):
    out = [pts[0]]
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        acc += d
        while acc >= step:
            k = 1 - (acc - step) / max(d, 1e-9)
            out.append((x0 + (x1 - x0) * k, y0 + (y1 - y0) * k))
            acc -= step
    out.append(pts[-1])
    return out


class Sheet:
    def __init__(self, W, H, seed=1):
        self.W, self.H = W, H
        self.r = random.Random(seed)
        self.ink = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)       # graphite strokes
        self.smd = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)       # smudge (blurred later)
        self.c = cairo.Context(self.ink)
        self.cs = cairo.Context(self.smd)
        for c in (self.c, self.cs):
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)

    # ------------------------------------------------------------------ strokes
    def stroke(self, pts, dark=0.75, w=2.2, passes=3, seg=70, jitter=1.6, overshoot=6, fade=True):
        """A hand-drawn contour: several passes of short overlapping strokes along pts (pixel coords)."""
        r, c = self.r, self.c
        pts = resample(pts, 3.0)
        n = len(pts)
        if n < 2:
            return
        for p in range(passes):
            i = -int(r.uniform(0, seg / 3 / 3))
            off_n = r.uniform(-jitter, jitter) * (1 + p * 0.6)
            while i < n - 1:
                ln = int(r.uniform(0.6, 1.3) * seg / 3)
                a, b = max(0, i), min(n - 1, i + ln)
                if b - a >= 2:
                    seg_pts = pts[a:b + 1]
                    drift = r.uniform(-jitter, jitter)
                    q = []
                    for k, (x, y) in enumerate(seg_pts):
                        j0, j1 = max(0, k - 1), min(len(seg_pts) - 1, k + 1)
                        dx, dy = seg_pts[j1][0] - seg_pts[j0][0], seg_pts[j1][1] - seg_pts[j0][1]
                        dl = math.hypot(dx, dy) + 1e-9
                        nx, ny = -dy / dl, dx / dl
                        t = k / (len(seg_pts) - 1)
                        o = off_n + drift * math.sin(t * math.pi)
                        q.append((x + nx * o, y + ny * o))
                    if overshoot and (a == 0 or b == n - 1) and p > 0:           # loose ends fly past the line
                        dx, dy = q[-1][0] - q[-2][0], q[-1][1] - q[-2][1]
                        dl = math.hypot(dx, dy) + 1e-9
                        q.append((q[-1][0] + dx / dl * overshoot * r.uniform(0.3, 1.2), q[-1][1] + dy / dl * overshoot * r.uniform(0.3, 1.2)))
                    self._pressure_line(q, dark * (1.0 if p == 0 else r.uniform(0.35, 0.6)), w * r.uniform(0.75, 1.15), fade)
                i += max(3, int(ln * r.uniform(0.55, 0.85)))

    def _pressure_line(self, q, dark, w, fade):
        """One continuous pencil stroke; pressure changes in a few chunks (no beading)."""
        c = self.c
        m = len(q)
        chunks = 1 if m < 6 or not fade else 4
        step = max(1, (m - 1) // chunks)
        k = 0
        while k < m - 1:
            e = min(m - 1, k + step)
            t = (k + e) / 2 / max(1, m - 1)
            pr = math.sin(math.pi * t) ** 0.6 if fade else 1.0
            c.move_to(*q[k])
            for j in range(k + 1, e + 1):
                c.line_to(*q[j])
            c.set_source_rgba(0, 0, 0, dark * (0.35 + 0.65 * pr))
            c.set_line_width(w * (0.55 + 0.45 * pr))
            c.stroke()
            k = e

    def line(self, p0, p1, **kw):
        self.stroke([p0, p1], **kw)

    def curve(self, *ctrl, **kw):
        self.stroke(bez(*ctrl), **kw)

    def construct(self, pts, dark=0.12, w=1.2):
        """Faint construction line (very light, single loose pass)."""
        self.stroke(pts, dark=dark, w=w, passes=1, seg=120, jitter=2.5, overshoot=20)

    # ------------------------------------------------------------------ shading
    def _clip(self, c, poly):
        c.move_to(*poly[0])
        for p in poly[1:]:
            c.line_to(*p)
        c.close_path()
        c.clip()

    def hatch(self, poly, ang=-0.9, gap=6.0, dark=0.35, w=1.3, cross=False, length=60, feather=None, soft=14):
        """Directional hatching inside poly, with soft fading edges (strokes drawn on a temp layer, masked by a
        blurred copy of the shape) - like an artist easing off the pressure at the edge of a shadow."""
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        pad = int(soft * 3 + length)
        bx0, by0 = int(min(xs)) - pad, int(min(ys)) - pad
        bw, bh = int(max(xs)) + pad - bx0, int(max(ys)) + pad - by0
        tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
        main_c = self.c
        c = cairo.Context(tmp)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.translate(-bx0, -by0)
        self.c = c
        r = self.r
        c.save()
        self._clip(c, [(x - (x - sum(xs) / len(xs)) * -0.0, y) for x, y in poly])
        c.reset_clip()
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        R = math.hypot(x1 - x0, y1 - y0) / 2 + length
        for a in ([ang, ang + 1.1] if cross else [ang]):
            ux, uy = math.cos(a), math.sin(a)
            vx, vy = -uy, ux
            k = -R
            while k < R:
                s = -R
                while s < R:
                    ln = length * r.uniform(0.6, 1.2)
                    px, py = cx + vx * (k + r.uniform(-1, 1)) + ux * s, cy + vy * (k + r.uniform(-1, 1)) + uy * s
                    bend = r.uniform(-2, 2)
                    q = [(px, py), (px + ux * ln / 2 + vx * bend, py + uy * ln / 2 + vy * bend), (px + ux * ln, py + uy * ln)]
                    dk = dark * r.uniform(0.6, 1.1)
                    if feather:                                            # fade with distance from a point
                        fx, fy, fr = feather
                        dk *= max(0.0, 1 - math.hypot(px + ux * ln / 2 - fx, py + uy * ln / 2 - fy) / fr)
                    if dk > 0.02:
                        self._pressure_line(q, dk, w * r.uniform(0.7, 1.2), True)
                    s += ln * r.uniform(0.7, 0.95)
                k += gap * r.uniform(0.8, 1.2)
        c.restore()
        self.c = main_c
        mask = cairo.ImageSurface(cairo.FORMAT_A8, bw, bh)
        mc = cairo.Context(mask)
        mc.translate(-bx0, -by0)
        mc.move_to(*poly[0])
        for p in poly[1:]:
            mc.line_to(*p)
        mc.close_path()
        mc.set_source_rgba(0, 0, 0, 1)
        mc.fill()
        mask.flush()
        a = np.ndarray((bh, mask.get_stride()), np.uint8, mask.get_data())
        a[:, :bw] = np.clip(ndimage.gaussian_filter(a[:, :bw].astype(np.float32), soft), 0, 255).astype(np.uint8)
        mask.mark_dirty()
        main_c.save()
        main_c.set_source_surface(tmp, bx0, by0)
        main_c.mask_surface(mask, bx0, by0)
        main_c.restore()

    def smudge(self, poly, dark=0.25):
        c = self.cs
        c.move_to(*poly[0])
        for p in poly[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(0, 0, 0, dark)
        c.fill()

    def smudge_ellipse(self, x, y, rx, ry, dark=0.25, rot=0.0):
        c = self.cs
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(0, 0, 0, dark)
        c.fill()

    def fill_dark(self, poly, dark=0.9):
        """Solid graphite (pupils, deep shadows) - still gets paper grain."""
        c = self.c
        c.move_to(*poly[0])
        for p in poly[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(0, 0, 0, dark)
        c.fill()

    def erase(self, poly):
        """Kneaded-eraser highlight: lift graphite."""
        for c in (self.c, self.cs):
            c.save()
            c.set_operator(cairo.OPERATOR_CLEAR)
            c.move_to(*poly[0])
            for p in poly[1:]:
                c.line_to(*p)
            c.close_path()
            c.fill()
            c.restore()

    # ------------------------------------------------------------------ output
    def render(self, path=None, paper=(0.965, 0.95, 0.92), lead=(0.16, 0.16, 0.19), smudge_sigma=22):
        W, H = self.W, self.H
        self.ink.flush()
        self.smd.flush()
        a = np.ndarray((H, W, 4), np.uint8, self.ink.get_data())[..., 3].astype(np.float32) / 255
        sm = np.ndarray((H, W, 4), np.uint8, self.smd.get_data())[..., 3].astype(np.float32) / 255
        sm = ndimage.gaussian_filter(sm, smudge_sigma)
        rng = np.random.default_rng(7)
        grain = ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), 0.8)
        grain = (grain - grain.min()) / (grain.max() - grain.min())
        fibre = ndimage.gaussian_filter(rng.random((H, W)).astype(np.float32), (0.6, 3.0))
        fibre = (fibre - fibre.min()) / (fibre.max() - fibre.min())
        tooth = np.clip(0.35 + 0.9 * grain * 0.7 + 0.3 * fibre, 0, 1)            # paper tooth: graphite catches on peaks
        g = 1 - (1 - np.clip(a * tooth * 1.15, 0, 1)) * (1 - np.clip(sm * (0.75 + 0.25 * grain), 0, 1))
        base = np.array(paper, np.float32)[None, None, :] * (0.97 + 0.03 * fibre[..., None])
        vign = np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)))
        base *= (1 - 0.06 * np.clip(vign - 0.6, 0, 1))[..., None]
        out = base * (1 - g[..., None]) + np.array(lead, np.float32)[None, None, :] * g[..., None]
        img = (np.clip(out, 0, 1) * 255).astype(np.uint8)
        if path:
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
            buf = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())
            buf[:, :W, 0], buf[:, :W, 1], buf[:, :W, 2] = img[..., 2], img[..., 1], img[..., 0]
            surf.mark_dirty()
            surf.write_to_png(path)
        return img
