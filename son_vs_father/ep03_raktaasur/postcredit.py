"""Episode 3 post-credit: the approved cut (_parts/v3_full.mp4) up to Arjun's "60 DAYS LEFT", then a post-credit tease:
black -> the Origin poster art with one more quote -> the poster titles ("HIS NAME... NEXT WEDNESDAY"),
slow push-in, the Raktaasur love theme (real instruments). Replaces the old "THIS SUNDAY" end card.
Usage: python postcredit.py
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "_parts")
ORIGIN = os.path.join(HERE, "..", "origin")
FONT = os.path.join(HERE, "..", "..", "shared", "fonts", "Bangers.ttf")
LOVE = os.path.join(HERE, "..", "..", "music", "love_theme_real.mp3")
BASE = os.path.join(TMP, "v3_full.mp4")
OUT = os.path.join(HERE, "the_hidden_prince_ep03_raktaasur.mp4")
CUT = 175.5                                  # just before the old end card dissolves in
BLACK, QA, QB, X = 1.2, 5.0, 5.5, 0.9        # black, quote card, title card, crossfade
QUOTE = ["EVERY MONSTER WAS ONCE", "A MAN WHO LOVED TOO MUCH."]


def quote_card(path):
    im = Image.open(os.path.join(ORIGIN, "poster_art.webp")).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    band = 1636
    y = np.arange(1920)[:, None, None]
    a[:band] *= (np.clip(1 - (y - (band - 150)) / 150, 0, 1) * 0.9 + 0.1)[:band]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for k, (txt, col) in enumerate(zip(QUOTE, [(255, 255, 255), (255, 201, 74)])):
        size = 84
        while d.textlength(txt, font=ImageFont.truetype(FONT, size)) > 960:
            size -= 2
        f = ImageFont.truetype(FONT, size)
        d.text(((1080 - d.textlength(txt, font=f)) / 2, 1610 + k * 100), txt, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
    im.save(path)


def main():
    qa = os.path.join(TMP, "post_quote.png")
    quote_card(qa)
    qb = os.path.join(ORIGIN, "poster_part1.png")
    post = BLACK + QA + QB - X
    fps = 24
    f = [f"[0:v]trim=0:{CUT},setpts=PTS-STARTPTS,fade=t=out:st={CUT - 1.0}:d=1.0[main]",
         f"[0:a]atrim=0:{CUT},asetpts=PTS-STARTPTS,afade=t=out:st={CUT - 1.2}:d=1.2[ma]",
         f"color=c=black:s=1080x1920:r={fps}:d={BLACK},format=yuv420p,setsar=1[blk]",
         f"[1:v]zoompan=z='1+0.00022*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={fps},"
         f"trim=0:{QA},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.8,format=yuv420p,setsar=1[a]",
         f"[2:v]zoompan=z='1+0.00022*({int(QA * fps)}+on)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={fps},"
         f"trim=0:{QB},setpts=PTS-STARTPTS,fade=t=out:st={QB - 0.8}:d=0.8,format=yuv420p,setsar=1[b]",
         f"[a][b]xfade=transition=fade:duration={X}:offset={QA - X}[ab]",
         "[blk][ab]concat=n=2:v=1:a=0[pc]",
         f"[3:a]atrim=0:{post:.2f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
         f"afade=t=in:st=0:d=1.5,afade=t=out:st={post - 2.0:.2f}:d=2.0,volume=0.9[pa]",
         "[main][ma][pc][pa]concat=n=2:v=1:a=1[v][au]",
         "[au]alimiter=limit=0.89[aout]"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", BASE, "-loop", "1", "-t", f"{QA + 1}", "-i", qa,
                    "-loop", "1", "-t", f"{QB + 1}", "-i", qb, "-i", LOVE, "-filter_complex", ";".join(f),
                    "-map", "[v]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({CUT + post:.1f} s)")


if __name__ == "__main__":
    main()
