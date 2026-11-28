"""Soft-style full-body characters built around the v2 heads (soft2.draw_head).

draw_person(ctx, x, ground, s, who, pose, expr, t, look=(0,0), child=False, corrupt=0)
  s     : head size in px (a standing adult is ~3.3 * s tall)
  pose  : stand | sit | kneel | raise | bless | hold | cry | reach
"""
import math
import os
import sys

import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft2  # noqa: E402

TAU = math.tau
hexc, mix = soft2.hexc, soft2.mix

OUTFIT = {
    "prakash": dict(top="#c0412a", top2="#9a3020", bottom="#f3ead8", shawl="#e8b04a", kind="kurta"),
    "amma": dict(top="#2e7d6b", top2="#24675a", bottom="#2e7d6b", shawl="#c0392b", border="#e8b04a", kind="saree"),
}


def _limb(ctx, pts, width, col):
    ctx.set_source_rgb(*col)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _hand(ctx, x, y, r, skin):
    ctx.set_source_rgb(*skin)
    ctx.arc(x, y, r, 0, TAU)
    ctx.fill()


ARMS = {  # (shoulder->elbow->hand) offsets in head units, for left and right arm
    "stand": ([(-0.42, 1.0), (-0.52, 1.5), (-0.5, 1.95)], [(0.46, 1.0), (0.56, 1.5), (0.54, 1.95)]),
    "sit": ([(-0.42, 1.0), (-0.5, 1.45), (-0.05, 1.7)], [(0.46, 1.0), (0.52, 1.45), (0.12, 1.72)]),
    "hold": ([(-0.42, 1.0), (-0.48, 1.4), (0.02, 1.36)], [(0.46, 1.0), (0.52, 1.4), (0.12, 1.38)]),
    "raise": ([(-0.42, 1.0), (-0.75, 0.45), (-0.55, -0.35)], [(0.46, 1.0), (0.8, 0.45), (0.62, -0.35)]),
    "bless": ([(-0.42, 1.0), (-0.5, 1.45), (-0.05, 1.7)], [(0.46, 1.0), (0.9, 0.75), (1.35, 0.55)]),
    "cry": ([(-0.42, 1.0), (-0.38, 0.65), (0.0, 0.25)], [(0.46, 1.0), (0.5, 0.65), (0.25, 0.25)]),
    "reach": ([(-0.42, 1.0), (-0.52, 1.5), (-0.5, 1.95)], [(0.46, 1.0), (0.9, 0.9), (1.4, 0.85)]),
    "kneel": ([(-0.42, 1.0), (-0.45, 1.45), (0.0, 1.5)], [(0.46, 1.0), (0.5, 1.45), (0.15, 1.52)]),
}


def draw_person(ctx, x, ground, s, who="prakash", pose="stand", expr="happy", t=0.0, look=(0.0, 0.0),
                child=False, corrupt=0.0, alpha=1.0):
    sp = soft2.CAST[who]
    of = OUTFIT[who]
    skin = hexc(sp["skin"])
    top, top2, bottom = hexc(of["top"]), hexc(of["top2"]), hexc(of["bottom"])
    sitting = pose in ("sit", "bless")
    kneeling = pose in ("kneel", "cry")
    leg_len = 0.0 if sitting else (0.45 if kneeling else 0.95)
    body_len = 0.85 if not child else 0.7
    hy = ground - (1.75 + leg_len + (0.25 if sitting else 0.0)) * s if not child else ground - (1.6 + leg_len * 0.75) * s
    if child:
        leg_len *= 0.75
    ctx.save()
    if alpha < 1:
        ctx.push_group()
    U = lambda dx, dy: (x + dx * s, hy + dy * s)  # noqa: E731
    waist = hy + (0.85 + body_len) * s
    # ---- legs / lower body
    if of["kind"] == "saree":
        ctx.set_source_rgb(*bottom)
        if sitting:
            ctx.move_to(*U(-0.95, (ground - hy) / s))
            ctx.curve_to(*U(-0.9, 1.55), *U(-0.4, 1.5), *U(0.0, 1.5))
            ctx.curve_to(*U(0.45, 1.5), *U(0.95, 1.55), *U(1.0, (ground - hy) / s))
        else:
            ctx.move_to(*U(-0.55, (ground - hy) / s))
            ctx.line_to(*U(-0.42, 1.6))
            ctx.line_to(*U(0.46, 1.6))
            ctx.line_to(*U(0.6, (ground - hy) / s))
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(*hexc(of["border"]))           # gold border along the hem
        ctx.set_line_width(0.06 * s)
        if sitting:
            ctx.move_to(*U(-0.95, (ground - hy) / s - 0.03))
            ctx.line_to(*U(1.0, (ground - hy) / s - 0.03))
        else:
            ctx.move_to(*U(-0.55, (ground - hy) / s - 0.03))
            ctx.line_to(*U(0.6, (ground - hy) / s - 0.03))
        ctx.stroke()
    else:
        if sitting:
            ctx.set_source_rgb(*bottom)
            soft2.ell(ctx, *U(0.02, (ground - hy) / s - 0.15), 0.85 * s, 0.22 * s)
            ctx.fill()
            for side in (-1, 1):                               # crossed feet
                ctx.set_source_rgb(*skin)
                soft2.ell(ctx, *U(side * 0.35, (ground - hy) / s - 0.08), 0.13 * s, 0.07 * s)
                ctx.fill()
        elif kneeling:
            for side in (-1, 1):
                _limb(ctx, [U(side * 0.2, 1.6), U(side * 0.3, (ground - hy) / s - 0.15)], 0.34 * s, bottom)
        else:
            for side in (-1, 1):
                _limb(ctx, [U(side * 0.18, 1.6), U(side * 0.2, 2.2), U(side * 0.22, (ground - hy) / s - 0.12)],
                      0.3 * s, bottom)
                ctx.set_source_rgb(*hexc("#7a4a2a"))           # sandals
                soft2.ell(ctx, *U(side * 0.24, (ground - hy) / s - 0.05), 0.16 * s, 0.07 * s)
                ctx.fill()
    # ---- torso (kurta or blouse + pallu)
    ctx.set_source_rgb(*top)
    ctx.move_to(*U(-0.5, 0.95))
    ctx.curve_to(*U(-0.6, 1.3), *U(-0.55, 1.6), *U(-0.5, 1.85 if of["kind"] == "kurta" else 1.65))
    ctx.line_to(*U(0.55, 1.85 if of["kind"] == "kurta" else 1.65))
    ctx.curve_to(*U(0.6, 1.6), *U(0.65, 1.3), *U(0.55, 0.95))
    ctx.close_path()
    ctx.fill()
    if of["kind"] == "kurta":
        ctx.set_source_rgb(*top2)                              # placket
        ctx.rectangle(*U(0.0, 0.95), 0.08 * s, 0.4 * s)
        ctx.fill()
        ctx.set_source_rgb(*hexc(of["shawl"]))                 # shawl across the chest
        ctx.move_to(*U(0.55, 0.95))
        ctx.line_to(*U(0.3, 0.92))
        ctx.line_to(*U(-0.45, 1.7))
        ctx.line_to(*U(-0.25, 1.75))
        ctx.close_path()
        ctx.fill()
    else:
        ctx.set_source_rgb(*hexc(of["shawl"]))                 # pallu over the shoulder
        ctx.move_to(*U(0.5, 0.92))
        ctx.curve_to(*U(0.2, 1.1), *U(-0.3, 1.4), *U(-0.55, 1.75))
        ctx.line_to(*U(-0.25, 1.8))
        ctx.curve_to(*U(0.0, 1.45), *U(0.35, 1.2), *U(0.6, 1.05))
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(*hexc(of["border"]))
        ctx.set_line_width(0.04 * s)
        ctx.move_to(*U(0.5, 0.92))
        ctx.curve_to(*U(0.2, 1.1), *U(-0.3, 1.4), *U(-0.55, 1.75))
        ctx.stroke()
    # ---- head (draws neck + shoulders)
    soft2.draw_head(ctx, x, hy, s, who, expr, t, look)
    if corrupt > 0:
        draw_cracks(ctx, x, hy, s, corrupt)
    # ---- arms in front
    arms = ARMS.get(pose, ARMS["stand"])
    for side, arm in zip((-1, 1), arms):
        pts = [U(*p) for p in arm]
        _limb(ctx, pts[:2], 0.24 * s, top2)
        _limb(ctx, pts[1:], 0.2 * s, top2)
        _hand(ctx, *pts[-1], 0.12 * s, skin)
    if alpha < 1:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(alpha)
    ctx.restore()
    return {"head": (x, hy), "hands": [U(*a[-1]) for a in arms], "s": s}


def draw_cracks(ctx, x, y, s, amount):
    """Red corruption cracks over the face (used as he turns into Andhakaar)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    soft2.face_path(ctx)
    ctx.clip()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts, w in ((((-0.4, -0.1), (-0.28, -0.02), (-0.3, 0.12), (-0.16, 0.2)), 0.02),
                   (((0.46, -0.22), (0.34, -0.12), (0.36, 0.0), (0.26, 0.08)), 0.02),
                   (((0.0, 0.6), (0.06, 0.48), (-0.02, 0.4)), 0.016),
                   (((-0.2, -0.3), (-0.1, -0.22), (-0.14, -0.1)), 0.014)):
        ctx.set_source_rgba(1, 0.15, 0.2, amount)
        ctx.set_line_width(w * 2)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.stroke()
    g = cairo.LinearGradient(-0.6, 0, 0.6, 0)
    g.add_color_stop_rgba(0, 0.1, 0.0, 0.08, 0.55 * amount)
    g.add_color_stop_rgba(1, 0.1, 0.0, 0.08, 0.15 * amount)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()


if __name__ == "__main__":
    W, H = 1080, 1920
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(1, 0.97, 0.92)
    ctx.paint()
    G = 900
    draw_person(ctx, 250, G, 150, "amma", "stand", "loving", 1.0)
    draw_person(ctx, 640, G, 150, "prakash", "stand", "happy", 1.0)
    draw_person(ctx, 930, G, 110, "prakash", "raise", "laugh", 1.0, child=True)
    G2 = 1800
    draw_person(ctx, 230, G2, 150, "amma", "sit", "happy", 1.0)
    draw_person(ctx, 560, G2, 120, "prakash", "sit", "laugh", 1.0, child=True)
    draw_person(ctx, 870, G2, 150, "prakash", "cry", "crying", 1.0)
    surf.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "body_test.png"))
    print("done")
