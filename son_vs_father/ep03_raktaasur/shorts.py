"""Episode 3 Shorts (30 s each, no BGM - Nani adds it): built frame by frame for maximum retention.
Techniques: a hook in the first second, hard cuts on action, punch-in zooms, whip-pans, white flashes, camera shake,
glitch cuts, speed ramps (smooth slow-motion by frame blending), word-by-word captions, stamped titles, vignette and
grade, sound design (booms, whooshes, risers, glitches, ticks, a silence before the reveal) and a loop ending that
flows back into the first shot.
  short_wed.mp4  'HE GAVE HIM 18 YEARS'     - finger tap -> (wipe up) he ends the general -> (slide) the bath, "Two months."
  short_fri.mp4  'THE DEMON KING WAS ONCE IN LOVE' - Raktaasur -> the love -> the ashes -> the birth -> next Wednesday
Usage: python shorts.py [wed|fri]
"""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = os.path.join(HERE, "..", "origin")
sys.path.insert(0, ORIGIN)
from edit_teaser import glitch  # noqa: E402  (the same glitch look as the teaser)

TMP = os.path.join(HERE, "_parts")
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
W, H, FPS, SR = 1080, 1920, 24, 48000
SRC = {**{f"in{i:02d}": os.path.join(HERE, "clips", f"in{i:02d}.mp4") for i in range(1, 23)},
       "gA": os.path.join(ORIGIN, "clips", "gA.mp4"), "gB": os.path.join(ORIGIN, "clips", "gB.mp4")}
RED, WHITE, GOLD = (255, 40, 50), (255, 255, 255), (255, 201, 74)


def S(clip, a, b, speed=1.0, z=(1.0, 1.08), c=(0.5, 0.5), grade="dark", tin=None, shake=0.0, gl=0.0, gain=1.0,
      caps=(), sfx=(), dur=None):
    """One shot. dur: output length (default (b-a)/speed). caps: (t0, t1, text, kind). sfx: (t, name, gain)."""
    d = dur if dur is not None else (b - a) / speed
    return dict(clip=clip, a=a, b=b, speed=speed, z=z, c=c, grade=grade, tin=tin, shake=shake, gl=gl, gain=gain,
                caps=list(caps), sfx=list(sfx), dur=d)


# ------------------------------------------------------------------ the two Shorts
WED = [   # Nani: finger tap -> the screen is covered from bottom to top: he ends the general -> from the side: the bath,
          # the scars, the thread, "Two months."
    S("in07", 31.15, 35.0, speed=0.9, z=(1.0, 1.12), c=(0.5, 0.55), tin="punch",
      caps=[(0.0, 4.4, "HE GAVE HIM 18 YEARS|TO FIND THE PRINCE.", "hook")], sfx=[(0.0, "boom", 0.9), (3.4, "riser", 0.7)]),
    S("in11", 2.45, 4.6, z=(1.08, 1.2), tin="wipe_up", caps=[(0.3, 2.15, "You had eighteen.", "line")],
      sfx=[(0.0, "whoosh", 1.0)]),
    S("in12", 1.0, 4.1, z=(1.0, 1.08), tin="punch", sfx=[(0.0, "hit", 0.6), (1.8, "riser", 0.8)]),
    S("in12", 4.1, 6.0, speed=0.65, z=(1.05, 1.22), tin="flash", shake=10, gl=0.35,
      sfx=[(0.0, "boom", 1.3), (0.0, "glitch", 0.6)]),
    S("in13", 35.0, 36.7, z=(1.0, 1.08), tin="glitch", caps=[(0.0, 1.7, "Prepare my bath.", "line")],
      sfx=[(0.0, "glitch", 0.5)]),
    S("in15", 35.4, 38.4, speed=0.85, z=(1.0, 1.1), tin="slide_left", gain=0.7, sfx=[(0.0, "whoosh", 1.0)]),
    S("in16", 33.4, 37.4, speed=0.8, z=(1.0, 1.12), tin="fade", gain=0.6,
      caps=[(0.6, 4.8, "HIS SCARS REMEMBER WARS|THE WORLD HAS FORGOTTEN.", "hook")], sfx=[(0.6, "hit", 0.5)]),
    S("in17", 1.6, 3.6, speed=0.7, z=(1.0, 1.15), tin="fade", gain=0.7, sfx=[(0.6, "riser", 0.7)]),
    S("in17", 4.7, 8.9, z=(1.1, 1.32), c=(0.5, 0.42), tin="punch",
      caps=[(0.3, 2.6, "Two months.", "line"), (2.4, 4.2, "60 DAYS LEFT", "stamp_low"),
            (2.9, 4.2, "FULL EPISODE ON THE CHANNEL", "tag")],
      sfx=[(0.0, "hit", 0.8), (2.4, "boom", 1.2)]),
]
FRI = [
    S("gB", 7.0, 8.8, z=(1.1, 1.0), tin="punch", caps=[(0.0, 1.8, "THE MOST FEARED|DEMON KING...", "hook")],
      sfx=[(0.0, "boom", 1.0)]),
    S("in03", 12.7, 14.3, z=(1.05, 1.18), tin="whip", caps=[(0.1, 1.6, "Clean it.", "line")], sfx=[(0.0, "whoosh", 0.8)]),
    S("in03", 21.0, 22.8, z=(1.0, 1.08), tin="punch", sfx=[(0.0, "hit", 0.5)]),
    S("in07", 31.4, 33.4, z=(1.1, 1.25), tin="punch", sfx=[(0.0, "tick", 0.9), (0.5, "tick", 0.9), (1.0, "tick", 0.9), (1.5, "tick", 0.9)]),
    S("in11", 2.6, 4.6, z=(1.15, 1.3), tin="punch", shake=3, caps=[(0.2, 2.0, "You had eighteen.", "line")],
      sfx=[(0.0, "hit", 0.7)]),
    S("REWIND", 0, 0.7, dur=0.7, gl=0.9, caps=[(0.0, 0.7, "", "none")], sfx=[(0.0, "rewind", 1.0)]),
    S("gA", 0.2, 2.8, z=(1.0, 1.08), grade="warm", tin="flash", gain=0.25,
      caps=[(0.0, 2.6, "...WAS ONCE IN LOVE", "hook")], sfx=[(0.0, "hit", 0.4)]),
    S("gA", 3.4, 5.6, speed=0.8, z=(1.0, 1.1), c=(0.5, 0.4), grade="warm", tin="fade", gain=0.25,
      caps=[(0.4, 2.7, "THE PRINCESS", "tag")]),
    S("gA", 6.2, 8.6, speed=0.85, z=(1.0, 1.1), c=(0.5, 0.4), grade="warm", tin="fade", gain=0.25,
      caps=[(0.4, 2.8, "THE COMMANDER", "tag")]),
    S(None, 0, 0.9, dur=0.9, caps=[(0.15, 0.9, "THEN THEY TOOK EVERYTHING.", "big_soft")]),
    S("gB", 0.0, 2.0, z=(1.0, 1.12), tin="fade", gain=0.9, sfx=[(0.3, "riser", 0.9)]),
    S("gB", 2.0, 5.45, z=(1.05, 1.2), tin="glitch", shake=8, gl=0.75, gain=1.0, sfx=[(0.75, "boom", 0.9), (0.0, "glitch", 0.7)]),
    S("gB", 5.5, 7.4, z=(1.15, 1.0), tin="flash", shake=6, sfx=[(0.0, "boom", 1.3)],
      caps=[(0.3, 1.9, "THE BIRTH OF RAKTAASUR", "stamp")]),
    S("gB", 7.4, 9.9, z=(1.0, 1.1), tin=None, caps=[(0.0, 2.5, "HIS NAME...|NEXT WEDNESDAY", "hook"),
                                                    (0.9, 2.5, "STORY ON THE CHANNEL", "tag")], sfx=[(0.0, "hit", 0.5)]),
]


# ------------------------------------------------------------------ pictures
def decode(clip, a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(a - 0.05, 0):.3f}", "-t", f"{b - a + 0.3:.3f}", "-i",
                          SRC[clip], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)
    return fr, max(a - 0.05, 0)


YY, XX = np.mgrid[0:H, 0:W]
VIGNETTE = (1 - 0.42 * np.clip(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.6)) ** 2, 0, 1))[..., None]
VIGNETTE = VIGNETTE.astype(np.float32)


def grade(img, kind):
    f = img.astype(np.float32)
    if kind == "dark":
        f = (f - 128) * 1.12 + 124
        f[..., 0] *= 1.04
        f[..., 2] *= 0.98
    else:
        f = (f - 128) * 1.06 + 132
        f[..., 0] *= 1.05
        f[..., 2] *= 0.93
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * 1.12
    return np.clip(f * VIGNETTE, 0, 255).astype(np.uint8)


def view(frame, z, c, dx=0.0, dy=0.0):
    """Crop a 720x1280 frame by zoom z around centre c (+shake), upscale to 1080x1920."""
    cw, ch = 720 / z, 1280 / z
    x0 = np.clip(c[0] * 720 - cw / 2 + dx, 0, 720 - cw)
    y0 = np.clip(c[1] * 1280 - ch / 2 + dy, 0, 1280 - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def ease(x):
    return 0.5 - 0.5 * np.cos(np.pi * min(max(x, 0), 1))


# ------------------------------------------------------------------ text
_fonts = {}


def font(size):
    size = max(8, int(size))
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def fit(d, txt, size, maxw):
    while d.textlength(txt, font=font(size)) > maxw and size > 20:
        size -= 3
    return size


def wrap(d, txt, size, maxw):
    if "|" in txt:
        return txt.split("|")
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font(size)) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def draw_caps(img, caps, t, rng):
    if not any(c0 <= t < c1 and kind != "none" for c0, c1, _, kind in caps):
        return img
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for c0, c1, txt, kind in caps:
        if not (c0 <= t < c1) or kind == "none":
            continue
        lt = t - c0
        out = min(1.0, (c1 - t) / 0.12)                              # quick fade at the end
        if kind == "line":                                           # dialogue: words appear one by one
            words = txt.split()
            n = min(len(words), 1 + int(lt / max(0.16, (c1 - c0) * 0.6 / len(words))))
            size = 100
            lines = wrap(d, txt, size, W - 180)
            y = 1200
            k = 0
            for ln in lines:
                lw = d.textlength(ln, font=font(size))
                x = (W - lw) / 2
                for w_ in ln.split():
                    if k < n:
                        pop = 1 + 0.25 * max(0, 1 - (lt - k * (c1 - c0) * 0.6 / len(words)) / 0.1) if k == n - 1 else 1
                        col = GOLD if k == n - 1 else WHITE
                        f = font(size * pop)
                        d.text((x, y + size * (1 - pop) / 2), w_, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
                    x += d.textlength(w_ + " ", font=font(size))
                    k += 1
                y += size * 1.1
        elif kind in ("hook", "stamp", "stamp_low", "big", "big_soft", "tag"):
            base = {"hook": 104, "stamp": 150, "stamp_low": 150, "big": 190, "big_soft": 92, "tag": 72}[kind]
            col = {"hook": WHITE, "stamp": RED, "stamp_low": RED, "big": RED, "big_soft": WHITE, "tag": GOLD}[kind]
            y0 = {"hook": 330, "stamp": 820, "stamp_low": 1020, "big": 760, "big_soft": 900, "tag": 1430}[kind]
            pop = 1.0
            if kind in ("hook", "stamp", "stamp_low", "big"):
                pop = 1 + 0.6 * (1 - ease(lt / 0.16)) if lt < 0.16 else 1.0
            sw = 10 if kind != "tag" else 6
            lines = wrap(d, txt, base, W - 140)
            for i, ln in enumerate(lines):
                size = fit(d, ln, base, W - 140) * pop
                f = font(size)
                lw = d.textlength(ln, font=f)
                jx = rng.normal(0, 6) if kind in ("stamp", "stamp_low", "big") and lt < 0.3 else 0
                yy = y0 + i * base * 1.05 - (size - base) / 2
                if kind == "hook" and i == len(lines) - 1 and len(lines) > 1:
                    col_i = RED
                else:
                    col_i = col
                if out < 1:
                    col_i = tuple(int(v * out) for v in col_i)
                d.text(((W - lw) / 2 + jx, yy), ln, font=f, fill=col_i, stroke_width=sw, stroke_fill=(0, 0, 0))
    return np.asarray(im).copy()


# ------------------------------------------------------------------ sound design
def sos(kind, f, order=4):
    return butter(order, f, btype=kind, fs=SR, output="sos")


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.exp(-np.linspace(0, 5, nr))
    return e


def sfx(name, rng):
    if name == "boom":
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        f = 55 * np.exp(-t * 1.2) + 28
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
        s += sosfilt(sos("lowpass", 300), rng.normal(0, 1, n)) * np.exp(-t * 9) * 0.8
        return s * 0.9
    if name == "hit":
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 8) + sosfilt(sos("bandpass", [400, 4000]), rng.normal(0, 1, n)) * np.exp(-t * 30) * 0.6
        return s * 0.8
    if name == "whoosh":
        n = int(0.45 * SR)
        x = rng.normal(0, 1, n)
        lo = sosfilt(sos("bandpass", [300, 1500]), x)
        hi = sosfilt(sos("bandpass", [1500, 6000]), x)
        k = np.linspace(0, 1, n)
        return (lo * (1 - k) + hi * k) * np.sin(np.pi * k) ** 2 * 1.2
    if name == "riser":
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        x = sosfilt(sos("highpass", 800), rng.normal(0, 1, n)) * (t / t[-1]) ** 2 * 0.5
        x += np.sin(2 * np.pi * np.cumsum(200 + 600 * (t / t[-1]) ** 2) / SR) * (t / t[-1]) ** 2 * 0.3
        return x
    if name == "glitch":
        n = int(0.5 * SR)
        s = np.zeros(n)
        for _ in range(9):
            a = int(rng.integers(0, n - 2400))
            ln = int(rng.integers(600, 2400))
            fq = rng.choice([110, 220, 440, 880, 1760])
            s[a:a + ln] += np.sign(np.sin(2 * np.pi * fq * np.arange(ln) / SR)) * 0.25
        return np.round(s * 4) / 4
    if name == "tick":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        return sosfilt(sos("bandpass", [1500, 5000]), rng.normal(0, 1, n)) * np.exp(-t * 60) * 1.5 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 50) * 0.3
    if name == "rewind":
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * np.cumsum(900 - 800 * t / t[-1]) / SR) * 0.25
        s += sosfilt(sos("bandpass", [500, 3000]), rng.normal(0, 1, n)) * 0.3
        return s * np.sin(np.pi * t / t[-1])
    raise ValueError(name)


def clip_audio(clip, a, b, speed):
    af = f"atrim=0:{b - a:.3f},asetpts=PTS-STARTPTS"
    if abs(speed - 1) > 0.01:
        af += f",atempo={speed:.3f}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", SRC[clip], "-af", af, "-ac", "1", "-ar",
                          str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


# ------------------------------------------------------------------ render
def render(name, shots):
    os.makedirs(TMP, exist_ok=True)
    rng = np.random.default_rng(5)
    total = sum(s["dur"] for s in shots)
    vid = os.path.join(TMP, f"short_{name}_v.mkv")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                            "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    audio = np.zeros(int((total + 2) * SR))
    t0, last = 0.0, np.zeros((H, W, 3), np.uint8)
    history = []
    for si, s in enumerate(shots):
        n = int(round(s["dur"] * FPS))
        # sound of the shot
        if s["clip"] not in (None, "REWIND"):
            au = clip_audio(s["clip"], s["a"], s["b"], s["speed"]) * s["gain"]
            k = int(t0 * SR)
            m = min(len(au), int(s["dur"] * SR))
            fade = np.ones(m)
            q = min(240, m // 2)
            fade[:q] = np.linspace(0, 1, q)
            fade[-q:] = np.linspace(1, 0, q)
            audio[k:k + m] += au[:m] * fade
        for tt, nm, g in s["sfx"]:
            x = sfx(nm, rng) * g * 0.5
            k = int((t0 + tt) * SR)
            audio[k:k + len(x)] += x[:len(audio) - k]
        # pictures
        if s["clip"] == "REWIND":                                   # the last second, played backwards and broken
            src = history[-n * 3::3][::-1] if len(history) >= n * 3 else history[::-1][:n]
            frames, base = None, 0
        elif s["clip"]:
            frames, base = decode(s["clip"], s["a"], s["b"])
        for j in range(n):
            lt = j / FPS
            if s["clip"] is None:
                img = np.zeros((H, W, 3), np.uint8)
            elif s["clip"] == "REWIND":
                img = glitch(src[min(j, len(src) - 1)], 0.9, rng)
            else:
                st = s["a"] + lt * s["speed"] - base
                fi = st * FPS
                i0 = int(np.clip(np.floor(fi), 0, len(frames) - 1))
                i1 = min(i0 + 1, len(frames) - 1)
                w1 = fi - np.floor(fi)
                fr = frames[i0] if w1 < 0.05 or s["speed"] >= 0.99 else cv2.addWeighted(frames[i0], 1 - w1, frames[i1], w1, 0)
                prog = lt / max(s["dur"], 1e-3)
                z = s["z"][0] + (s["z"][1] - s["z"][0]) * ease(prog)
                if s["tin"] == "punch" and lt < 0.25:                 # punch-in: snaps in from wider
                    z *= 1 + 0.18 * (1 - ease(lt / 0.25))
                amp = s["shake"] * (1.6 if lt < 0.3 else 1.0)
                dx, dy = (rng.normal(0, amp), rng.normal(0, amp)) if amp else (0, 0)
                if s["tin"] == "whip" and lt < 0.2:                   # whip-pan in
                    dx += (1 - ease(lt / 0.2)) * 260
                img = grade(view(fr, z, s["c"], dx, dy), s["grade"])
                if s["tin"] in ("wipe_up", "slide_left") and lt < 0.4:   # the new shot covers the screen
                    p = ease(lt / 0.4)
                    k = int(3 + 70 * (1 - p)) | 1
                    if s["tin"] == "wipe_up":
                        off = int(H * (1 - p))
                        inc = cv2.blur(img, (1, k))
                        img = last.copy()
                        img[:off] = (img[:off] * (0.55 + 0.45 * (1 - p))).astype(np.uint8)
                        img[off:] = inc[:H - off]
                    else:
                        off = int(W * (1 - p))
                        inc = cv2.blur(img, (k, 1))
                        img = last.copy()
                        img[:, :off] = (img[:, :off] * (0.55 + 0.45 * (1 - p))).astype(np.uint8)
                        img[:, off:] = inc[:, :W - off]
                if s["tin"] == "whip" and lt < 0.2:
                    k = int(3 + 60 * (1 - lt / 0.2)) | 1
                    img = cv2.blur(img, (k, 1))
                e = s["gl"] if not callable(s["gl"]) else s["gl"](lt)
                if s["tin"] == "glitch" and lt < 0.3:
                    e = max(e, 0.8 * (1 - lt / 0.3))
                if e > 0 and rng.random() < 0.55 + 0.4 * e:
                    img = glitch(img, e, rng)
                if s["tin"] == "flash" and lt < 0.25:                 # white flash
                    a = 1 - lt / 0.25
                    img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
                if s["tin"] == "fade" and lt < 0.3:
                    img = cv2.addWeighted(img, lt / 0.3, last, 1 - lt / 0.3, 0)
            img = draw_caps(img, s["caps"], lt, rng)
            enc.stdin.write(np.ascontiguousarray(img).tobytes())
            history.append(img)
            history = history[-120:]
            last = img
        t0 += n / FPS
    enc.stdin.close()
    enc.wait()
    audio = audio[:int(t0 * SR)]
    audio = np.tanh(audio * 1.2) / 1.2
    wav = os.path.join(TMP, f"short_{name}_a.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11,aformat=channel_layouts=stereo", "-ar", str(SR), wav],
                   input=audio.tobytes(), check=True)
    out = os.path.join(HERE, f"short_{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"wrote {out} ({t0:.1f} s)")


if __name__ == "__main__":
    which = sys.argv[1:] or ["wed", "fri"]
    for w in which:
        render(w, {"wed": WED, "fri": FRI}[w])
