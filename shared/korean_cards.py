"""Korean-style (manhwa) humans in Nani's two approved presentation styles.
  style 1: ink cards (B&W manga ink + screentone, busts)           -> korean_cards/ink_leads.png
  style 2: colour full-body cards (clean linework + flat colour)    -> korean_cards/color_leads.png
"""
import math
import os
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ink_cards as ic  # noqa: E402  (layout + fonts only)
import korean_rig as kr  # noqa: E402

OUT = os.path.join(HERE, "korean_cards")
CARDS = [("arjun", "Arjun", "అర్జున్", "The hidden prince", "Raised in a village and never told the truth. The red thread on his neck hides what he really is."),
         ("raktaasur", "Raktaasur", "రక్తాసుర్", "The demon king", "Handsome, calm, never in a hurry. When his eyes turn red, a kingdom goes dark."),
         ("nila", "Queen Nila", "నీల", "The lost queen", "Taken on the night of the storm. Nobody knows why. Not yet."),
         ("guru", "Guru Vishwa", "గురు విశ్వ", "The one who knows", "Has kept one secret for eighteen years. When he speaks, everything changes.")]


def ink_sheet():
    def mk(who):
        return lambda c, h: (c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND),
                             kr.bust(c, h.x, h.y - 10, 1.0, who, "ink"))
    ic.OUT = OUT
    ic.sheet("ink_leads.png", "THE HIDDEN PRINCE  ·  KOREAN MANHWA STYLE", "The Leads",
             "Black-and-white ink with screentone. Slim V-line faces, long almond eyes, smooth layered Korean hair.",
             [(mk(w), n, t, r, b) for w, n, t, r, b in CARDS])


def color_sheet():
    W, H = 1600, 1100
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(1.0, 0.97, 0.93)
    c.paint()
    bgs = [(0.98, 0.88, 0.82), (0.86, 0.9, 0.97), (0.96, 0.92, 0.78), (0.88, 0.9, 0.84)]
    cw, gap, x0, y0, ch = 346, 28, 64, 188, 856
    for k, (who, *_r) in enumerate(CARDS):
        x = x0 + k * (cw + gap)
        r = 22
        c.new_sub_path()
        c.arc(x + cw - r, y0 + r, r, -math.pi / 2, 0)
        c.arc(x + cw - r, y0 + ch - r, r, 0, math.pi / 2)
        c.arc(x + r, y0 + ch - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y0 + r, r, math.pi, 3 * math.pi / 2)
        c.close_path()
        c.set_source_rgb(*bgs[k])
        c.fill_preserve()
        c.set_source_rgb(0.12, 0.1, 0.1)
        c.set_line_width(2)
        c.stroke()
        cx = x + cw / 2
        c.save()
        c.translate(cx, y0 + 486)
        c.scale(1, 0.16)
        c.arc(0, 0, 62, 0, math.tau)
        c.restore()
        c.set_source_rgba(0, 0, 0, 0.12)
        c.fill()
        kr.full(c, cx, y0 + 76, 0.31, who)
    surf.flush()
    arr = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W]
    img = Image.fromarray(arr[..., [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    red = (166, 32, 44)
    d.text((64, 56), "CHARACTER SHEET  ·  KOREAN MANHWA STYLE", font=ic.font("InterBold", 15), fill=red)
    d.text((62, 76), "THE HIDDEN PRINCE", font=ic.font("Bangers.ttf", 78), fill=(24, 22, 26))
    for j, ln in enumerate(ic.wrap(d, "Clean manga linework with bold flat colour. Slim Korean faces, smooth layered hair, ~7-head proportions.",
                                   ic.font("Inter", 17), 430)):
        d.text((1110, 80 + j * 24), ln, font=ic.font("Inter", 17), fill=(70, 66, 66))
    tel = ic.font("NotoSansTelugu.ttf", 17)
    for k, (who, name, telugu, role, text) in enumerate(CARDS):
        x = x0 + k * (cw + gap)
        f = ic.font("Bangers.ttf", 46)
        d.text((x + cw / 2 - d.textlength(name.upper(), font=f) / 2, 708), name.upper(), font=f, fill=(24, 22, 26))
        rf = ic.font("InterBold", 15)
        tw = d.textlength(telugu, font=tel)
        rs = "  ·  " + role.upper()
        rw = d.textlength(rs, font=rf)
        sx = x + cw / 2 - (tw + rw) / 2
        d.text((sx, 760), telugu, font=tel, fill=red)
        d.text((sx + tw, 765), rs, font=rf, fill=red)
        bf = ic.font("Inter", 16)
        for j, ln in enumerate(ic.wrap(d, text, bf, cw - 50)):
            d.text((x + cw / 2 - d.textlength(ln, font=bf) / 2, 796 + j * 23), ln, font=bf, fill=(60, 56, 56))
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, "color_leads.png"))


if __name__ == "__main__":
    ink_sheet()
    color_sheet()
    print("done")
