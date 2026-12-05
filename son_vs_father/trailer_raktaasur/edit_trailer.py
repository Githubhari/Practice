"""RAKTAASUR trailer Short (32.3 s): Gemini clip re-cut on the music, aura lines, drop flash on the king, end card.
Usage: python edit_trailer.py   (needs ../../music/raktaasur_trailer_bgm.wav)
"""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "shared", "fonts")
BGM = os.path.join(HERE, "clips", "bgm.mp3")          # drop Nani's BGM here; until then the trailer uses the clip's own sound
OUT = os.path.join(HERE, "raktaasur_trailer.mp4")
SEGS = [(0.5, 5.5), (10.2, 16.2), (20.0, 24.5), (25.3, 28.8), (30.2, 40.0)]   # palace | gates | hall+moon | spear | KING
CARD = 3.5
KING_AT = 19.0

LINES = [  # (start, end, text, style) - god-mode quotes
    (0.4, 2.6, "I AM NOT THE NIGHT.", "Aura"),
    (2.7, 4.8, "THE NIGHT KNEELS TO ME.", "Aura"),
    (5.3, 7.8, "KINGS BOW.", "Aura"),
    (8.0, 10.8, "GODS FALL SILENT.", "Aura"),
    (11.3, 13.3, "EIGHTEEN YEARS...", "Aura"),
    (13.4, 15.4, "RAKTAASUR WAITS FOR NO ONE.\\N...EXCEPT ONE.", "Gold"),
    (15.7, 18.8, "FEAR IS NOT MY WEAPON.\\NIT IS MY KINGDOM.", "Aura"),
    (19.0, 21.6, "RAKTAASUR", "Name"),
    (19.25, 21.6, "紅月の王", "Jp"),
    (21.8, 24.6, "FATE DOES NOT ASK ME.\\NFATE OBEYS.", "Aura"),
    (24.8, 27.2, "IN 3 DAYS...\\NTHE CRIMSON MOON ANSWERS.", "Gold"),
    (27.3, 28.8, "KNEEL.", "Name"),
]


def ts(t):
    return f"0:{int(t // 60):02d}:{t % 60:05.2f}"


def write_ass(path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Aura,Bangers,108,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,3,0,1,7,4,2,60,60,420,1
Style: Gold,Bangers,108,&H004AC9FF,&H004AC9FF,&H00000000,&HAA000000,0,0,0,0,100,100,3,0,1,7,4,2,60,60,420,1
Style: Jp,IPAGothic,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,24,0,1,4,3,5,40,40,0,1
Style: Name,Bangers,190,&H003030FF,&H003030FF,&H00000000,&HAA000000,0,0,0,0,100,100,10,0,1,9,6,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for a, b, t, st in LINES:
        pop = "{\\fad(120,200)\\fscx125\\fscy125\\t(0,180,\\fscx100\\fscy100)}"
        if st == "Name":
            pop = "{\\fad(60,250)\\fscx150\\fscy150\\t(0,220,\\fscx100\\fscy100)\\blur1}"
        if st == "Jp":
            pop = "{\\fad(300,250)\\pos(540,1080)}"
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{pop}{t}")
    open(path, "w").write(head + "\n".join(ev) + "\n")


def end_card(path):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (5, 1, 2))
    glow = Image.new("RGB", (W, H))
    ImageDraw.Draw(glow).ellipse((90, 600, 990, 1300), fill=(170, 10, 20))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.65)
    d = ImageDraw.Draw(img)
    ban = lambda s: ImageFont.truetype(os.path.join(FONTS, "Bangers.ttf"), s)  # noqa: E731
    for txt, f, y, col in (("RAKTAASUR", ban(200), 760, (255, 48, 48)),
                           ("THE HIDDEN PRINCE", ban(84), 960, (255, 201, 74)),
                           ("IN 3 DAYS  ·  STAY TUNED", ban(70), 1080, (255, 255, 255))):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
    jp = ImageFont.truetype("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", 56)
    w = d.textlength("紅月の王", font=jp)
    d.text(((W - w) / 2, 1190), "紅月の王", font=jp, fill=(230, 230, 230))
    img.save(path)


def main():
    ass, card = os.path.join(HERE, "trailer.ass"), os.path.join(HERE, "endcard.png")
    write_ass(ass)
    end_card(card)
    f = []
    for i, (a, b) in enumerate(SEGS):
        v = (f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,"
             "eq=contrast=1.08:saturation=1.12:brightness=-0.02,format=yuv420p,setsar=1")
        if i == len(SEGS) - 1:                                    # slow push-in on the king
            v += ",zoompan=z='1+0.0009*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24"
        f.append(v + f"[s{i}]")
    f.append(f"[1:v]scale=1080:1920,fps=24,format=yuv420p,setsar=1,trim=0:{CARD},setpts=PTS-STARTPTS[card]")
    f.append("".join(f"[s{i}]" for i in range(len(SEGS))) + f"[card]concat=n={len(SEGS) + 1}:v=1:a=0[vc]")
    f.append(f"[vc]drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{KING_AT},{KING_AT + 0.08})',"
             f"ass={ass}:fontsdir={FONTS},fade=t=in:st=0:d=0.3[v]")
    total = sum(b - a for a, b in SEGS) + CARD
    segs_a = "".join(f"[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS[a{i}];" for i, (x, y) in enumerate(SEGS))
    f.append(segs_a + "".join(f"[a{i}]" for i in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1,"
             f"apad=pad_dur={CARD},atrim=0:{total:.2f},highpass=f=35,"
             "dynaudnorm=f=250:g=15:m=12,loudnorm=I=-16:TP=-1.5[amb]")
    if os.path.exists(BGM):           # Nani's BGM, kept low under the real sounds
        f.append(f"[2:a]atrim=0:{total:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.22[bg]")
        f.append(f"[amb][bg]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total - 1.2:.2f}:d=1.2[a]")
    else:
        f.append(f"[amb]afade=t=out:st={total - 1.2:.2f}:d=1.2[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "clips", "t.mp4"), "-loop", "1", "-t", str(CARD),
                    "-i", card, *(["-i", BGM] if os.path.exists(BGM) else []), "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT} ({total:.1f} s)")


if __name__ == "__main__":
    main()
