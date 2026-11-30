"""Manhwa speech bubbles for both series.

bubble(ctx, x, y, lines, kind="talk", tail=(tx, ty), p=1.0, words=1.0, size=46)
    kind : talk (round), shout (spiky burst), whisper (dashed), thought (cloud with dots), narrate (box)
    p    : pop-in progress 0..1 (scale overshoot)   words: 0..1 fraction of words revealed (typewriter)
"""
import math

import cairo

TAU = 2 * math.pi
FONT = "Inter Display"
FONT_BLACK = "Inter Display Black"


def _measure(ctx, lines, size, font):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    return max(ctx.text_extents(ln).x_advance for ln in lines), size * 1.22 * len(lines)


def _reveal(lines, words):
    allw = [w for ln in lines for w in ln.split()]
    n = math.ceil(len(allw) * max(0.0, min(1.0, words)))
    out, k = [], 0
    for ln in lines:
        ws = ln.split()
        take = ws[: max(0, min(len(ws), n - k))]
        k += len(ws)
        out.append(" ".join(take))
    return out


def bubble(ctx, x, y, lines, kind="talk", tail=None, p=1.0, words=1.0, size=46, a=1.0, font=None, shout_font=None):
    if p <= 0 or a <= 0:
        return
    shout = kind == "shout"
    font = (shout_font or FONT_BLACK) if shout else (font or FONT)
    tw, th = _measure(ctx, lines, size, font)
    rx, ry = tw / 2 + size * 0.9, th / 2 + size * 0.7
    # pop-in with a little overshoot
    k = 1 + 0.18 * math.sin(math.pi * min(1, p)) if p < 1 else 1.0
    k *= min(1, p * 1.6) ** 0.5
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    fill = (1, 1, 1) if kind != "narrate" else (0.06, 0.04, 0.06)
    ink = (0.05, 0.03, 0.05) if kind != "narrate" else (0.95, 0.85, 0.6)

    def shape():
        if kind == "shout":
            n = 22
            for i in range(n + 1):
                ang = i / n * TAU
                r = 1.0 if i % 2 == 0 else 1.22
                jit = 1 + 0.06 * math.sin(i * 2.3)
                px, py = math.cos(ang) * rx * r * jit * 1.05, math.sin(ang) * ry * r * jit * 1.15
                ctx.line_to(px, py) if i else ctx.move_to(px, py)
            ctx.close_path()
        elif kind == "thought":
            n = 11
            for i in range(n):
                ang = i / n * TAU
                cx, cy = math.cos(ang) * rx * 0.88, math.sin(ang) * ry * 0.82
                ctx.new_sub_path()
                ctx.arc(cx, cy, min(rx, ry) * 0.42, 0, TAU)
            ctx.new_sub_path()
            ctx.save()
            ctx.scale(rx * 0.92, ry * 0.88)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()
        elif kind == "narrate":
            ctx.rectangle(-rx, -ry * 0.9, 2 * rx, 1.8 * ry)
        else:
            ctx.save()
            ctx.scale(rx * 1.08, ry * 1.12)
            ctx.arc(0, 0, 1, 0, TAU)
            ctx.restore()

    def tail_path():
        if not tail or kind == "narrate":
            return
        tx, ty = (tail[0] - x) / k, (tail[1] - y) / k
        ang = math.atan2(ty, tx)
        if kind == "thought":
            return
        bw = 0.22 if not shout else 0.16
        b1 = (math.cos(ang - bw) * rx * 0.8, math.sin(ang - bw) * ry * 0.8)
        b2 = (math.cos(ang + bw) * rx * 0.8, math.sin(ang + bw) * ry * 0.8)
        ctx.move_to(*b1)
        ctx.curve_to(b1[0] * 0.4 + tx * 0.6, b1[1] * 0.4 + ty * 0.6, tx, ty, tx, ty)
        ctx.curve_to(tx, ty, b2[0] * 0.6 + tx * 0.4, b2[1] * 0.6 + ty * 0.4, *b2)
        ctx.close_path()

    # drop shadow
    ctx.save()
    ctx.translate(8, 10)
    shape()
    tail_path()
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    ctx.fill()
    ctx.restore()
    # outline + fill (tail merged into the body)
    for lw, col in ((10 if shout else 7, ink), (0, fill)):
        shape()
        tail_path()
        if lw:
            ctx.set_line_width(lw)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            if kind == "whisper":
                ctx.set_dash([14, 10])
            ctx.set_source_rgba(*col, a)
            ctx.stroke()
            ctx.set_dash([])
        else:
            ctx.set_source_rgba(*col, a)
            ctx.fill()
    if kind == "thought" and tail:                                   # trail of thought dots
        tx, ty = (tail[0] - x) / k, (tail[1] - y) / k
        for i, f in enumerate((0.55, 0.75, 0.92)):
            r = (16, 11, 7)[i]
            px, py = tx * f + 0 * (1 - f), ty * f
            ctx.arc(px, py, r, 0, TAU)
            ctx.set_source_rgba(*fill, a)
            ctx.fill_preserve()
            ctx.set_source_rgba(*ink, a)
            ctx.set_line_width(4)
            ctx.stroke()
    # words
    shown = _reveal(lines, words)
    ctx.select_font_face(font, cairo.FONT_SLANT_ITALIC if kind == "whisper" else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    y0 = -th / 2 + size * 0.95
    for j, ln in enumerate(lines):
        full = ctx.text_extents(ln).x_advance
        ctx.move_to(-full / 2, y0 + j * size * 1.22)
        ctx.set_source_rgba(*(0.7, 0.05, 0.1) if shout else ink, a)
        ctx.show_text(shown[j])
    ctx.restore()
