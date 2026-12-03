"""THE HIDDEN PRINCE - Episode 2 'The Last Lullaby' - final continuous edit of the 11 Gemini clips.

Clip map (from frame + audio analysis):
  u1 0-30   wake (0-3.4) -> crowned in the throne hall -> Raktaasur on the throne ("you are my queen")
  u2 0-30   the light (0-10.1) -> pregnant by the red moon (10.1-20) -> Guru Vishwa's dream (20-30)
  u4 20-40  the vision + horror "not my child" (20-29.9, same frames as u3) -> escape through the gate (29.9-40)
  u5 30-40  the forest; u6 the door + Lakshmi; u7 30-40 the universe; u8 20-30 the earth celebrates
  u9 the birth; u10 the last lullaby (baby to Lakshmi, Nila dies); u11 "Find them."
Joins sit on natural breaks (dissolves on light, white flashes on the vision, fades through dark between places).
Usage: python edit_ep02.py   (needs ../../music/ep02_score.wav)
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "shared", "fonts")
SCORE = os.path.join(HERE, "..", "..", "music", "ep02_score.wav")
OUT = os.path.join(HERE, "the_hidden_prince_ep02_the_last_lullaby.mp4")

# (clip, in, out, transition into the next, duration)
SEGS = [
    ("u1", 0.00, 30.00, "dissolve", 0.6),
    ("u2", 0.00, 30.00, "fadewhite", 0.3),
    ("u4", 20.00, 40.00, "fadeblack", 0.6),
    ("u5", 30.05, 40.00, "fade", 0.5),
    ("u6", 0.00, 10.00, "dissolve", 0.8),
    ("u7", 30.00, 40.00, "dissolve", 0.8),
    ("u8", 20.10, 30.00, "fadewhite", 0.5),
    ("u9", 0.00, 10.00, "dissolve", 0.6),
    ("u10", 0.00, 10.00, "fadeblack", 1.2),
    ("u11", 0.00, 10.00, "fadeblack", 0.8),
    ("endcard", 0.0, 4.5, None, 0),
]


def end_card(path):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (4, 2, 5))
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse((140, 640, 940, 1240), fill=(120, 10, 20))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(140)), 0.6)
    d = ImageDraw.Draw(img)
    ban = lambda s: ImageFont.truetype(os.path.join(FONTS, "Bangers.ttf"), s)  # noqa: E731
    for txt, f, y, col in (("THE HIDDEN PRINCE", ban(112), 740, (245, 235, 220)),
                           ("18 YEARS LATER...", ban(70), 900, (255, 201, 74)),
                           ("EPISODE 3  ·  SOON", ban(64), 1010, (255, 201, 74)),
                           ("Follow The Hidden Prince", ban(66), 1160, (255, 60, 70))):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=col)
    img.save(path)


def timeline():
    t, starts = 0.0, []
    for i, s in enumerate(SEGS):
        if i:
            t -= SEGS[i - 1][4]
        starts.append(round(t, 3))
        t += s[2] - s[1]
    return starts, t


def main():
    card = os.path.join(HERE, "endcard.png")
    end_card(card)
    inputs, filt = [], []
    for i, (src, a, b, *_r) in enumerate(SEGS):
        if src == "endcard":
            inputs += ["-loop", "1", "-t", str(b), "-i", card]
            filt.append(f"[{i}:v]scale=1080:1920,fps=24,format=yuv420p,setsar=1[v{i}]")
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{b}[a{i}]")
        else:
            inputs += ["-i", os.path.join(HERE, "clips", src + ".mp4")]
            filt.append(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
                        f"format=yuv420p,setsar=1[v{i}]")
            filt.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    starts, total = timeline()
    cur_v, cur_a = "v0", "a0"
    for i in range(1, len(SEGS)):
        tr, xd = SEGS[i - 1][3], SEGS[i - 1][4]
        filt.append(f"[{cur_v}][v{i}]xfade=transition={tr}:duration={xd}:offset={starts[i]:.3f}[vx{i}]")
        filt.append(f"[{cur_a}][a{i}]acrossfade=d={xd}[ax{i}]")
        cur_v, cur_a = f"vx{i}", f"ax{i}"
    ban = os.path.join(FONTS, "Bangers.ttf")
    fade = lambda a, b: f"if(lt(t,{a}),0,if(lt(t,{a + 0.6}),(t-{a})/0.6,if(lt(t,{b}),1,if(lt(t,{b + 0.6}),({b + 0.6}-t)/0.6,0))))"  # noqa: E731
    title = (f"drawtext=fontfile={ban}:text='THE HIDDEN PRINCE':fontsize=118:fontcolor=white:x=(w-text_w)/2:y=h*0.64:"
             f"shadowcolor=black@0.8:shadowx=4:shadowy=4:alpha='{fade(3.8, 7.6)}',"
             f"drawtext=fontfile={ban}:text='EPISODE 2 · THE LAST LULLABY':fontsize=58:fontcolor=0xFFC94A:x=(w-text_w)/2:"
             f"y=h*0.64+130:shadowcolor=black@0.8:shadowx=3:shadowy=3:alpha='{fade(4.2, 7.6)}'")
    filt.append(f"[{cur_v}]{title},fade=t=in:st=0:d=0.6[v]")
    n = len(SEGS)
    inputs += ["-i", SCORE]
    filt.append(f"[{cur_a}]loudnorm=I=-16:TP=-1.5,asplit=2[d1][d2]")
    filt.append(f"[{n}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.5[bgm]")
    filt.append("[bgm][d1]sidechaincompress=threshold=0.1:ratio=5:attack=40:release=450[duck]")
    filt.append(f"[d2][duck]amix=inputs=2:weights='1 0.95':normalize=0,afade=t=out:st={total - 1.5:.3f}:d=1.5,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({total:.2f} s)")


if __name__ == "__main__":
    import sys
    if "--times" in sys.argv:
        s, tot = timeline()
        for (src, a, b, *_r), st in zip(SEGS, s):
            print(f"{st:8.2f}  {src:8s} {a:6.2f}-{b:6.2f}")
        print("total", round(tot, 2))
    else:
        main()
