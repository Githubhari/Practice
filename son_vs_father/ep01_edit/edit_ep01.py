"""THE HIDDEN PRINCE - Episode 1 final edit: all Gemini clips joined as one continuous film.

Order (story): palace -> Nila -> lightning, Raktaasur enters ("Good evening") -> Nila ("Who are you?")
-> his eyes turn red -> "You will come with me", smoke, empty balcony -> the tikka -> Guru Vishwa -> end card.
Continuity fixes: lamp flame removed in the wide shot (fix_lamp.py), hidden joins on lightning / smoke,
dissolve on the same balcony floor, fade through dark to the far-away forest, Guru ends on his line.
Usage: python fix_lamp.py clips/c.mp4 clips/c_fixed.mp4 ; python edit_ep01.py
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "shared", "fonts")
SCORE = os.path.join(HERE, "..", "..", "music", "ep01_score.wav")
OUT = os.path.join(HERE, "the_hidden_prince_ep01_the_storm.mp4")

# (input, start, end, transition INTO the next segment, its duration)
SEGS = [
    ("clips/b.mp4", 0.00, 41.00, "fade", 0.12),        # palace, Nila, lightning, Raktaasur enters + "Good evening"
    ("clips/a.mp4", 30.83, 41.00, "fade", 0.12),       # Nila: "Who... who are you?", lightning, fear
    ("clips/c_fixed.mp4", 0.00, 10.08, "fade", 0.10),  # his close-up, eyes turn red
    ("clips/c_fixed.mp4", 10.08, 20.08, "dissolve", 0.8),   # "You will come with me", smoke, empty balcony
    ("clips/c_fixed.mp4", 20.08, 30.04, "fadeblack", 1.0),  # the tikka on the wet floor
    ("clips/c_fixed.mp4", 30.04, 37.80, "fadeblack", 0.8),  # Guru Vishwa: "It has begun."
    ("endcard", 0.0, 4.2, None, 0),
]


def end_card(path):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (4, 2, 5))
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((140, 640, 940, 1240), fill=(120, 10, 20))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(140)), 0.6)
    d = ImageDraw.Draw(img)
    ban = lambda s: ImageFont.truetype(os.path.join(FONTS, "Bangers.ttf"), s)  # noqa: E731
    for txt, f, y, col in (("THE HIDDEN PRINCE", ban(112), 760, (245, 235, 220)),
                           ("EPISODE 2  ·  SOON", ban(64), 900, (255, 201, 74)),
                           ("Follow to know WHY.", ban(78), 1080, (255, 60, 70))):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=col)
    img.save(path)


def main():
    card = os.path.join(HERE, "endcard.png")
    end_card(card)
    inputs, vlab, alab, filt = [], [], [], []
    for i, (src, a, b, *_r) in enumerate(SEGS):
        if src == "endcard":
            inputs += ["-loop", "1", "-t", str(b), "-i", card]
            filt.append(f"[{i}:v]scale=1080:1920,fps=24,format=yuv420p,setsar=1[v{i}]")
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{b}[a{i}]")
        else:
            inputs += ["-i", os.path.join(HERE, src)]
            filt.append(f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
                        f"format=yuv420p,setsar=1[v{i}]")
            filt.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    # chain the transitions
    cur_v, cur_a, t = "v0", "a0", SEGS[0][2] - SEGS[0][1]
    for i in range(1, len(SEGS)):
        tr, xd = SEGS[i - 1][3], SEGS[i - 1][4]
        off = t - xd
        filt.append(f"[{cur_v}][v{i}]xfade=transition={tr}:duration={xd}:offset={off:.3f}[vx{i}]")
        filt.append(f"[{cur_a}][a{i}]acrossfade=d={xd}[ax{i}]")
        cur_v, cur_a = f"vx{i}", f"ax{i}"
        t = off + (SEGS[i][2] - SEGS[i][1])
    total = t
    ban = os.path.join(FONTS, "Bangers.ttf")
    title = (f"drawtext=fontfile={ban}:text='THE HIDDEN PRINCE':fontsize=118:fontcolor=white:x=(w-text_w)/2:y=h*0.62:"
             "shadowcolor=black@0.8:shadowx=4:shadowy=4:alpha='if(lt(t,1.2),0,if(lt(t,1.8),(t-1.2)/0.6,if(lt(t,5.2),1,if(lt(t,5.8),(5.8-t)/0.6,0))))',"
             f"drawtext=fontfile={ban}:text='EPISODE 1 · THE STORM':fontsize=58:fontcolor=0xFFC94A:x=(w-text_w)/2:y=h*0.62+130:"
             "shadowcolor=black@0.8:shadowx=3:shadowy=3:alpha='if(lt(t,1.6),0,if(lt(t,2.2),(t-1.6)/0.6,if(lt(t,5.2),1,if(lt(t,5.8),(5.8-t)/0.6,0))))'")
    filt.append(f"[{cur_v}]{title},fade=t=in:st=0:d=0.5[v]")
    n = len(SEGS)
    inputs += ["-i", SCORE]
    filt.append(f"[{cur_a}]loudnorm=I=-16:TP=-1.5,asplit=2[d1][d2]")
    filt.append(f"[{n}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.5[bgm]")
    filt.append("[bgm][d1]sidechaincompress=threshold=0.1:ratio=5:attack=40:release=450[duck]")
    filt.append(f"[d2][duck]amix=inputs=2:weights='1 0.95':normalize=0,afade=t=out:st={total - 1.5:.3f}:d=1.5,alimiter=limit=0.95[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", OUT]
    subprocess.run(cmd, check=True)
    print(f"wrote {OUT}  ({total:.2f} s)")


if __name__ == "__main__":
    main()
