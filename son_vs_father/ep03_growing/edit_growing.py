"""THE HIDDEN PRINCE - 'Growing Up' standalone Short (42.8 s): one 40 s Gemini clip (newborn -> 14 at the forge),
original score, story captions (no dialogue: the captions narrate), year tags, hook text, end card.
Usage: python edit_growing.py   (needs ../../music/ep03_growing_score.wav)
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "shared", "fonts")
SCORE = os.path.join(HERE, "..", "..", "music", "ep03_growing_score.wav")
OUT = os.path.join(HERE, "the_hidden_prince_growing_up.mp4")
CLIP_END, CARD = 40.0, 2.8

CAPTIONS = [  # (start, end, text)  - story narration in the episode voice
    (1.0, 4.6, "She left him one red thread..."),
    (5.0, 9.4, "...and a family who never asked why."),
    (10.4, 14.6, "He grew up between fire and iron,"),
    (15.0, 19.4, "always holding his Akka's hand."),
    (20.4, 24.6, "Every Diwali, Amma checked the thread."),
    (25.0, 29.4, "Every year... it was still there."),
    (30.4, 34.6, "Eighteen years of love..."),
    (35.0, 39.4, "...hiding one secret."),
]
YEARS = [(0.3, 9.7, "YEAR 1"), (10.3, 19.7, "YEAR 3"), (20.3, 29.7, "YEAR 6"), (30.3, 39.7, "YEAR 14")]


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def write_ass(path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display SemiBold,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,5,3,2,70,70,330,1
Style: Hook,Bangers,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,7,4,8,60,60,230,1
Style: Year,Inter Display Black,44,&H004AC9FF,&H004AC9FF,&H00000000,&H96000000,0,0,0,0,100,100,6,0,1,4,2,7,60,60,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 1,{ts(0.2)},{ts(3.2)},Hook,,0,0,0,,{{\\fad(200,350)}}REMEMBER THE BABY\\N{{\\c&H3C3CFF&}}SHE DIED FOR?"]
    for a, b, t in CAPTIONS:
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(300,300)}}{t}")
    for a, b, t in YEARS:
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Year,,0,0,0,,{{\\fad(250,250)}}{t}")
    with open(path, "w") as f:
        f.write(head + "\n".join(ev) + "\n")


def end_card(path):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (6, 3, 4))
    glow = Image.new("RGB", (W, H))
    ImageDraw.Draw(glow).ellipse((140, 620, 940, 1300), fill=(150, 70, 10))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(150)), 0.55)
    d = ImageDraw.Draw(img)
    ban = lambda s: ImageFont.truetype(os.path.join(FONTS, "Bangers.ttf"), s)  # noqa: E731
    for txt, f, y, col in (("18 YEARS LATER...", ban(118), 780, (255, 255, 255)),
                           ("THE HIDDEN PRINCE", ban(80), 940, (255, 201, 74)),
                           ("NEXT: EPISODE 3", ban(70), 1050, (255, 70, 70))):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
    img.save(path)


def main():
    ass = os.path.join(HERE, "growing.ass")
    card = os.path.join(HERE, "endcard.png")
    write_ass(ass)
    end_card(card)
    total = CLIP_END + CARD - 0.6
    filt = (
        f"[0:v]trim=0:{CLIP_END},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,"
        "eq=contrast=1.05:saturation=1.08,format=yuv420p,setsar=1[clip];"
        f"[1:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[card];"
        f"[clip][card]xfade=transition=fadeblack:duration=0.6:offset={CLIP_END - 0.6}[vx];"
        f"[vx]ass={ass}:fontsdir={FONTS},fade=t=in:st=0:d=0.4[v];"
        f"[0:a]atrim=0:{CLIP_END},asetpts=PTS-STARTPTS,aresample=48000,volume=0.32,highpass=f=120[amb];"
        f"[2:a]atrim=0:{total:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.9[bgm];"
        f"[bgm][amb]amix=inputs=2:duration=first:normalize=0,afade=t=in:st=0:d=0.3,"
        f"afade=t=out:st={total - 1.0:.2f}:d=1.0,loudnorm=I=-14:TP=-1.2[a]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "clips", "grow.mp4"),
                    "-loop", "1", "-t", str(CARD), "-i", card, "-i", SCORE, "-filter_complex", filt,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({total:.1f} s)")


if __name__ == "__main__":
    main()
