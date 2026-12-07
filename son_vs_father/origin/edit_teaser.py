"""Origin teaser (Episode 3 post-credit), Rajamouli-style title cards:
 0.0 - 4.8   black, silence, one temple bell: "A PURE LOVE..." / "BETWEEN A COMMANDER AND A PRINCESS" (gold, light sweep)
 4.8 - 14.4  clips/gA.mp4: the throne room, Tara's smile, Devansh's smile - the love theme
14.4 - 15.3  black, silence
15.3 - 25.3  clips/gB.mp4: the ashes -> GLITCH (RGB split, tearing, blocks, stutters, flashes of Tara's smile) -> the
             exact frame Raktaasur appears (gB 5.5 s) is clean -> "THE BIRTH OF RAKTAASUR" glitches in over him,
             settles, and the whole frame glitches out at the end.
Rendered frame by frame at 1080x1920. Score: music/origin_teaser_score.py.  Usage: python edit_teaser.py
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(HERE, "clips")
TMP = os.path.join(HERE, "_parts")
SCORE = os.path.join(HERE, "..", "..", "music", "origin_teaser_score.wav")
CINZEL = os.path.join(HERE, "..", "..", "shared", "fonts", "Cinzel.ttf")
OUT = os.path.join(HERE, "origin_teaser.mp4")
W, H, FPS, SR = 1080, 1920, 24, 48000
CARD = 4.8                            # opening title card
A_END, GAP = 9.6, 0.9                 # love part length, silence
A0 = CARD                             # love starts
B0 = CARD + A_END + GAP               # 15.3: the ashes
G_START, REVEAL, BURST = 0.2, 5.5, 2.75   # glitch window / clean reveal / ash burst (gB time)
TARA_FLASH = [3.5, 4.4, 5.0]
T_IN, T_SET, T_OUT = 6.8, 7.6, 9.55   # the title: glitches in, settles, everything glitches out (gB time)
GOLD, RED = (233, 190, 104), (214, 28, 28)


def font(size, weight="Black"):
    f = ImageFont.truetype(CINZEL, size)
    f.set_variation_by_name(weight)
    return f


def text_layer(lines, glow):
    """RGBA float layer (H, W, 4), lines = [(text, size, colour, weight, y)]."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for txt, size, col, wt, y in lines:
        f = font(size, wt)
        while d.textlength(txt, font=f) > W - 110:
            size -= 2
            f = font(size, wt)
        x = (W - d.textlength(txt, font=f)) / 2
        d.text((x, y), txt, font=f, fill=col + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    g = im.filter(ImageFilter.GaussianBlur(14))
    ga = np.asarray(g).astype(np.float32) / 255
    a = np.asarray(im).astype(np.float32) / 255
    glow_rgb = np.array(glow, np.float32) / 255
    out = np.zeros_like(a)
    ga_a = ga[..., 3:] * 0.9
    out[..., :3] = a[..., :3] * a[..., 3:] + glow_rgb * ga_a * (1 - a[..., 3:])
    out[..., 3:] = np.clip(a[..., 3:] + ga_a * (1 - a[..., 3:]), 0, 1)
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
    return out


def over(frame, layer, alpha=1.0):
    a = layer[..., 3:] * alpha
    return (frame.astype(np.float32) * (1 - a) + layer[..., :3] * 255 * a).astype(np.uint8)


def reader(path, size=f"{W}x{H}"):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={size.replace('x', ':')}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def intensity(t):
    if t < G_START or t >= REVEAL:
        return 0.0
    if t < BURST:
        return 0.15 + 0.25 * (t - G_START) / (BURST - G_START)
    return min(1.0, 0.55 + 0.45 * (t - BURST) / (REVEAL - 0.4 - BURST))


def glitch(f, e, rng, tara=None):
    s = W / 720
    o = f.astype(np.int16)
    dx = int((4 + e * 26 * rng.random()) * s)
    o[..., 0] = np.roll(o[..., 0], dx, axis=1)
    o[..., 2] = np.roll(o[..., 2], -dx, axis=1)
    if rng.random() < 0.35 + 0.6 * e:
        for _ in range(int(2 + 8 * e)):
            y = int(rng.integers(0, H - 30))
            h = int(rng.integers(9, int((30 + 90 * e) * s)))
            o[y:y + h] = np.roll(o[y:y + h], int(rng.normal(0, (30 + 110 * e) * s)), axis=1)
    if rng.random() < 0.6 * e:
        for _ in range(int(1 + 4 * e)):
            bw, bh = int(rng.integers(90, 390)), int(rng.integers(30, 180))
            x, y = int(rng.integers(0, W - bw)), int(rng.integers(0, H - bh))
            small = o[y:y + bh, x:x + bw][::24, ::24]
            o[y:y + bh, x:x + bw] = np.repeat(np.repeat(small, 24, 0), 24, 1)[:bh, :bw]
    o[::3] = (o[::3] * (1 - 0.35 * e)).astype(np.int16)
    if e > 0.5 and rng.random() < 0.15:
        o[..., 1:] = (o[..., 1:] * 0.45).astype(np.int16)
        o[..., 0] = np.minimum(255, o[..., 0] * 1.3).astype(np.int16)
    o += rng.normal(0, 6 + 18 * e, (H, W, 1)).astype(np.int16)
    if tara is not None:
        t = tara.astype(np.int16)
        t[..., 0] = np.roll(t[..., 0], 18, axis=1)
        o = (0.35 * o + 0.65 * t).astype(np.int16)
        o[::2] = (o[::2] * 0.7).astype(np.int16)
    return np.clip(o, 0, 255).astype(np.uint8)


def glitch_text(frame, layer, e, rng):
    """The title arrives broken: its colours split, slices tear sideways, it flickers."""
    L = layer.copy()
    dx = int(6 + 40 * e * rng.random())
    L[..., 0] = np.roll(layer[..., 0], dx, axis=1)
    L[..., 2] = np.roll(layer[..., 2], -dx, axis=1)
    L[..., 3] = np.maximum(np.roll(layer[..., 3], dx, axis=1), np.roll(layer[..., 3], -dx, axis=1))
    for _ in range(int(2 + 6 * e)):
        y = int(rng.integers(1300, 1700))
        h = int(rng.integers(8, 60))
        L[y:y + h] = np.roll(L[y:y + h], int(rng.normal(0, 140 * e)), axis=1)
    alpha = 1.0 if rng.random() > 0.3 * e else 0.25
    return over(frame, L, alpha)


def card_frames(rng):
    lay = text_layer([("A PURE LOVE...", 104, GOLD, "Bold", 800),
                      ("BETWEEN A COMMANDER", 62, (245, 240, 230), "Regular", 960),
                      ("AND A PRINCESS", 62, (245, 240, 230), "Regular", 1045)], (150, 100, 30))
    top, bot = lay.copy(), lay.copy()
    top[930:, ..., 3] = 0
    bot[:930, ..., 3] = 0
    xs = np.arange(W)[None, :] + 0.35 * np.arange(H)[:, None]
    black = np.zeros((H, W, 3), np.uint8)
    for i in range(int(CARD * FPS)):
        t = i / FPS
        fade_out = np.clip((CARD - 0.3 - t) / 0.7, 0, 1)
        f = over(black, top, np.clip((t - 0.4) / 1.0, 0, 1) * fade_out)
        f = over(f, bot, np.clip((t - 1.3) / 1.0, 0, 1) * fade_out)
        if 2.2 < t < 3.6:                                    # a slow golden light sweep across the words
            pos = -300 + (t - 2.2) / 1.4 * (W + 1000)
            m = np.exp(-((xs - pos) / 70) ** 2)[..., None] * lay[..., 3:] * fade_out
            f = np.clip(f + m * np.array([255, 235, 190]) * 0.8, 0, 255).astype(np.uint8)
        yield f, None


def love_frames():
    for i, f in enumerate(reader(os.path.join(CL, "gA.mp4"))):
        t = i / FPS
        if t >= A_END:
            break
        k = min(1, t / 0.6, (A_END - t) / 0.8)
        yield (f.astype(np.float32) * max(k, 0)).astype(np.uint8), None
    for _ in range(int(GAP * FPS)):
        yield np.zeros((H, W, 3), np.uint8), None


def doom_frames(tara):
    rng = np.random.default_rng(7)
    title = text_layer([("THE BIRTH OF", 70, (240, 235, 225), "Bold", 1380),
                        ("RAKTAASUR", 150, RED, "Black", 1470)], (120, 0, 0))
    flashes = {int(t * FPS) for t in TARA_FLASH}
    prev = None
    for i, f in enumerate(reader(os.path.join(CL, "gB.mp4"))):
        t = i / FPS
        e = intensity(t)
        if t >= T_IN:                                        # the title over the clean Raktaasur
            base = f.astype(np.float32)
            base[1250:] *= np.linspace(1, 0.45, H - 1250)[:, None, None]   # darken under the words
            base = base.astype(np.uint8)
            if t < T_SET:
                g = glitch_text(base, title, 1 - (t - T_IN) / (T_SET - T_IN) * 0.6, rng)
                yield g, "title"
            elif t >= T_OUT:
                yield glitch(over(base, title), 1.0, rng), "glitch"
            elif rng.random() < 0.06:                        # a small twitch while it holds
                yield glitch_text(base, title, 0.25, rng), "twitch"
            else:
                yield over(base, title), None
            continue
        if e == 0:
            prev = None
            yield f, None
            continue
        if i == int(BURST * FPS):
            yield np.full_like(f, 255), "flash"
            continue
        if prev is not None and rng.random() < 0.08 + 0.25 * e:
            yield prev, "stutter"
            continue
        g = glitch(f, e, rng, tara if i in flashes else None)
        prev = g
        yield g, ("tara" if i in flashes else "glitch")


def audio(events):
    def pcm(path):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
        return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    mus = pcm(SCORE)
    n = int((B0 + 10.0) * SR)
    mix = np.zeros((n, 2), np.float32)
    mix[:min(n, len(mus))] += mus[:n]
    vb = pcm(os.path.join(CL, "gB.mp4"))
    s = int(B0 * SR)
    m = min(len(vb), n - s)
    mix[s:s + m] += 0.75 * vb[:m]
    rng = np.random.default_rng(11)
    step = SR // FPS
    for t, kind in events:                                   # t: seconds in the teaser
        a = int(t * SR)
        seg = mix[a:a + step]
        e = max(intensity(t - B0), 0.5 if kind in ("title", "twitch") else 0)
        if kind == "stutter":
            mix[a:a + step] = mix[a - step:a]
        elif kind == "flash":
            mix[a:a + step] *= 1.4
        elif kind == "tara":
            mix[a:a + step] *= 0.15
        elif kind == "glitch" and t - B0 >= T_OUT:
            mix[a:a + step] = np.repeat(np.round(seg[::12] * 8) / 8, 12, 0)[:len(seg)]
        elif rng.random() < 0.5 * e + 0.2:
            bits = 2 ** int(3 + 5 * (1 - e))
            hold = int(2 + 10 * e)
            c = np.round(seg * bits) / bits
            mix[a:a + len(seg)] = np.repeat(c[::hold], hold, 0)[:len(seg)]
    mix[int((A0 + A_END) * SR):s] = 0                        # true silence between the two worlds
    p = os.path.join(TMP, "teaser_audio.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    f"alimiter=limit=0.9,afade=t=out:st={B0 + 9.75}:d=0.25", p],
                   input=np.clip(mix, -1, 1).tobytes(), check=True)
    return p


def main():
    os.makedirs(TMP, exist_ok=True)
    tara = next(f for i, f in enumerate(reader(os.path.join(CL, "gA.mp4"))) if i == int(4.0 * FPS))
    rng = np.random.default_rng(3)
    vid = os.path.join(TMP, "teaser_video.mkv")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                            "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    events, k = [], 0
    for src in (card_frames(rng), love_frames(), doom_frames(tara)):
        for f, kind in src:
            if kind:
                events.append((k / FPS, kind))
            enc.stdin.write(np.ascontiguousarray(f).tobytes())
            k += 1
    enc.stdin.close()
    enc.wait()
    au = audio(events)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", au, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({k / FPS:.1f} s)")


if __name__ == "__main__":
    main()
