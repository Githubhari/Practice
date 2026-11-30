"""SHADE3D - give flat 2D vector characters a soft 3D (clay / toon-3D) look.

How: the character is drawn twice - once normally (colour), once through IDContext, which turns every filled
shape into its own flat ID colour (outlines, overlays and gradients are skipped). From the ID map we 'inflate'
each shape: distance to its own edge -> rounded height field -> surface normals -> key light + specular +
rim light + edge occlusion, applied on top of the original colours. Outlines stay as they were.

    img = render3d(W, H, draw_fn, line_cols)   # draw_fn(ctx) draws the character(s); returns ARGB32 surface
"""
import cairo
import numpy as np
from scipy import ndimage


class IDContext:
    """Proxy around a cairo.Context: every fill/stroke of a solid, opaque, non-outline colour gets a unique ID."""

    def __init__(self, ctx, line_cols):
        self._c = ctx
        self._next = 1
        self._skip = False
        self._lines = line_cols

    def __getattr__(self, name):
        return getattr(self._c, name)

    def _is_line(self, col):
        return any(abs(col[0] - l[0]) + abs(col[1] - l[1]) + abs(col[2] - l[2]) < 0.06 for l in self._lines)

    def set_source_rgb(self, r, g, b):
        self._skip = self._is_line((r, g, b))

    def set_source_rgba(self, r, g, b, a=1.0):
        self._skip = a < 0.85 or self._is_line((r, g, b))

    def set_source(self, pat):
        self._skip = True

    def _apply(self):
        i = self._next
        self._next += 1
        self._c.set_source_rgb((i & 255) / 255, ((i >> 8) & 255) / 255, ((i >> 16) & 255) / 255)

    def fill(self):
        if self._skip:
            self._c.new_path()
        else:
            self._apply()
            self._c.fill()

    def fill_preserve(self):
        if not self._skip:
            self._apply()
            self._c.fill_preserve()

    def stroke(self):
        if self._skip:
            self._c.new_path()
        else:
            self._apply()
            self._c.stroke()

    def stroke_preserve(self):
        if not self._skip:
            self._apply()
            self._c.stroke_preserve()

    def paint(self):
        pass

    def paint_with_alpha(self, a):
        pass


def _arr(surf):
    surf.flush()
    H, W = surf.get_height(), surf.get_width()
    return np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W]


LIGHT = np.array([-0.45, -0.6, 0.66])
LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0])
HALF /= np.linalg.norm(HALF)
RIM = np.array([0.75, -0.2, 0.25])
RIM /= np.linalg.norm(RIM)


def shade(col, ids, cap=46.0, bulge=0.95, ambient=0.5, diffuse=0.62, spec=0.14, rim=0.2, rim_col=(1.0, 0.92, 0.8)):
    """col: HxWx4 BGRA premultiplied uint8 (colour render); ids: HxW int ID map. Returns shaded BGRA uint8."""
    region = ids > 0
    # boundaries: where the ID changes between neighbours (or meets the background)
    b = np.zeros_like(region)
    b[:-1] |= ids[:-1] != ids[1:]
    b[1:] |= ids[1:] != ids[:-1]
    b[:, :-1] |= ids[:, :-1] != ids[:, 1:]
    b[:, 1:] |= ids[:, 1:] != ids[:, :-1]
    b |= ~region
    d = ndimage.distance_transform_edt(~b).astype(np.float32)
    uniq = np.unique(ids[region])
    if len(uniq) == 0:
        return col
    rmax = ndimage.maximum(d, labels=ids, index=uniq)
    lut = np.ones(int(ids.max()) + 1, np.float32)
    lut[uniq] = np.maximum(rmax, 1.0)
    R = lut[ids]
    depth = np.minimum(R, cap)
    hn = np.clip(d / np.minimum(R, cap * 1.6), 0, 1)
    h = np.sqrt(np.clip(1 - (1 - hn) ** 2, 0, 1)) * depth * bulge
    # round off the medial-axis ridge of the distance field so surfaces read as soft pillows, not pyramids
    h = ndimage.gaussian_filter(h, 3.2)
    h = ndimage.gaussian_filter(h, 1.5) * region
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    dif = np.clip(n @ LIGHT, 0, 1)
    spc = np.clip(n @ HALF, 0, 1) ** 28
    rm = np.clip(n @ RIM, 0, 1) ** 2.5 * (1 - np.clip(n[..., 2], 0, 1)) ** 0.5
    ao = 1 - 0.22 * np.exp(-d / 3.5)
    a = col[..., 3:4].astype(np.float32) / 255
    rgb = col[..., :3].astype(np.float32) / 255 / np.maximum(a, 1e-3)              # un-premultiply (BGR order)
    k = (ambient + diffuse * dif) * ao
    out = rgb * k[..., None] + spec * spc[..., None] + rim * rm[..., None] * np.array(rim_col[::-1], np.float32)
    out = np.where(region[..., None], out, rgb)
    out = np.clip(out, 0, 1) * a
    res = col.copy()
    res[..., :3] = (out * 255).astype(np.uint8)
    return res


def render3d(W, H, draw, line_cols, shadow=True, **kw):
    """Draw a character layer with the 3D look. Returns an ARGB32 surface to paint over a background."""
    cs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    draw(cairo.Context(cs))
    isurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ic = cairo.Context(isurf)
    ic.set_antialias(cairo.ANTIALIAS_NONE)
    draw(IDContext(ic, line_cols))
    ia = _arr(isurf).astype(np.int32)
    ids = ia[..., 2] + (ia[..., 1] << 8) + (ia[..., 0] << 16)
    ids[ia[..., 3] == 0] = 0
    col = _arr(cs)
    shaded = shade(col.copy(), ids, **kw)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    o = _arr(out)
    if shadow:                                                   # soft contact/drop shadow behind the figure
        al = ndimage.gaussian_filter(col[..., 3].astype(np.float32), 10)
        al = np.roll(np.roll(al, 14, axis=0), 10, axis=1) * 0.22
        sh = np.zeros_like(o)
        sh[..., 3] = al.astype(np.uint8)
        o[:] = sh
        fa = shaded[..., 3:4].astype(np.float32) / 255
        o[:] = (shaded.astype(np.float32) + o.astype(np.float32) * (1 - fa)).astype(np.uint8)
    else:
        o[:] = shaded
    out.mark_dirty()
    return out
