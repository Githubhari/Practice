"""THE HIDDEN PRINCE - Episode 3 "RAKTAASUR": final edit from Nani's 22 Gemini/Flow clips.

Flow saves every Extend as a new file that repeats the whole chain, so most clips share the same first 30 s;
only each clip's new tail is used (found with frame matching). VFX: the bowing-hall clip (in14) had the king twice
(on the throne and walking up the aisle); it is re-framed on the walking king only.
Style: cold open hook -> title -> hard cuts on action and dialogue, silences held, dissolves only in the bath.
The original score (../../music/ep03_raktaasur_score.py) is re-rendered on the real cut times and ducked under dialogue.
Usage: python edit_ep03.py
"""
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(HERE, "clips")
FONTS = os.path.join(HERE, "..", "..", "shared", "fonts")
MUSIC = os.path.join(HERE, "..", "..", "music")
TMP = os.path.join(HERE, "_parts")
OUT = os.path.join(HERE, "the_hidden_prince_ep03_raktaasur.mp4")
W, H, FPS = 1080, 1920, 24
DARK = "eq=contrast=1.07:saturation=1.06:brightness=-0.015"
WARM = "eq=contrast=1.04:saturation=1.10,colorbalance=rs=0.03:gs=0.01:bs=-0.03"

# (clip, start, end, speed, crop "w:h:x:y" or None, grade, transition-in seconds, score cue key, cue offset in source s)
SHOTS = [
    # ---- cold open (hook)
    ("in11", 2.25, 4.85, 1.0, None, DARK, 0, None, 0),          # "You had eighteen."
    ("TITLE", 0, 2.2, 1.0, None, None, 0, None, 0),
    # ---- ACT I
    ("in01", 0.3, 8.2, 1.0, None, DARK, 0.6, "start", 0),       # the demon kingdom (full aerial)
    ("in01", 10.0, 13.4, 1.0, None, DARK, 0.3, "gates", 0),     # the gates
    ("in07", 31.1, 35.1, 1.0, None, DARK, 0.3, None, 0),        # his finger taps the armrest
    ("in01", 14.4, 20.0, 1.0, None, DARK, 0.3, "hall", 0),      # the silent hall
    ("in01", 24.8, 29.8, 1.0, None, DARK, 0.3, None, 0),        # the trembling spear
    ("in01", 30.0, 35.9, 1.0, None, DARK, 0.3, "king", 0),      # the king; the servant pours... and spills
    ("in03", 0.0, 4.6, 1.0, None, DARK, 0.3, "drop", 0),        # silence: he looks down
    ("in03", 8.4, 14.6, 1.0, None, DARK, 0.4, "clean", 4.6),    # the servant trembles. "Clean it."
    ("in03", 20.0, 30.0, 1.0, None, DARK, 0.3, None, 0),        # on his knees, cleaning the boots; the king drinks
    # ---- ACT II
    ("in04", 31.1, 40.0, 1.0, None, DARK, 0.3, "general", 0),   # the general enters (complete)
    ("in05", 31.6, 38.4, 1.0, None, DARK, 0.3, "kneel", 1.7),   # the giant kneels
    ("in06", 31.1, 38.4, 1.0, None, DARK, 0.25, "line", 0),     # "My king... I could not find the prince."
    ("in07", 35.2, 38.6, 1.0, None, DARK, 0.25, "finger", 0),   # silence: the king's stare
    ("in08", 31.2, 37.0, 1.0, None, DARK, 0.25, "rise", 0),     # he stands over him
    ("in09", 33.0, 39.0, 1.0, None, DARK, 0.25, "remain", 0),   # "Eighteen years I gave you. Two months remain."
    ("in10", 1.8, 8.6, 1.0, None, DARK, 0.25, "chance", 0),     # "One more chance, my king... I beg you."
    ("in11", 1.8, 6.6, 1.0, None, DARK, 0.25, "eighteen", 0),   # "You had eighteen." + held silence
    ("in12", 1.0, 10.0, 1.0, None, DARK, 0, "light", 2.8),      # one hand: the white light (hard cut)
    ("in13", 33.8, 38.0, 1.0, None, DARK, 0.3, "bath_line", 0), # "Prepare my bath."
    ("in14", 33.4, 36.0, 1.0, "382:680:169:600", "eq=contrast=1.12:saturation=1.08:brightness=0.05:gamma=1.15", 0.3, "bow", 0),
    # ---- ACT III (slow, smooth)
    ("in15", 31.2, 41.0, 1.0, None, DARK, 0.6, "bath", 0),      # the coat; into the water
    ("in16", 31.3, 40.9, 1.0, None, DARK, 0.8, "scars", 0),     # the scars glow (longer)
    ("in17", 0.0, 9.7, 1.0, None, DARK, 0.7, "thread", 0),      # the thread rises from the water... "Two months."
    ("in18", 2.0, 9.8, 1.0, None, DARK, 0.5, None, 0),          # steam fills the frame
    # ---- ACT IV (warm) - unchanged
    ("in19", 0.0, 7.5, 1.0, None, WARM, 0.35, "forge", 0),      # the forge: "Slower!"
    ("in22", 1.6, 8.9, 1.0, None, WARM, 0, None, 0),            # "Make a stronger one, Nanna!"
    ("in22", 10.2, 16.8, 1.0, None, WARM, 0, None, 0),          # the family
    ("in22", 20.0, 27.8, 1.0, None, WARM, 0, "end_thread", 0.4),  # Arjun's red thread
    ("CARD", 0, 3.6, 1.0, None, None, 0.5, None, 0),
]
# dialogue subtitles: (clip, src start, src end, style, text) - placed on whichever shot shows that source time
LINES = [
    ("in11", 2.85, 4.5, "King", "You had eighteen."),
    ("in03", 12.85, 14.2, "King", "Clean it."),
    ("in06", 31.5, 32.8, "Gen", "My king..."),
    ("in06", 34.6, 36.4, "Gen", "...I could not find the prince."),
    ("in09", 33.85, 35.7, "King", "Eighteen years I gave you."),
    ("in09", 36.5, 38.1, "King", "Two months remain."),
    ("in10", 3.15, 5.4, "Gen", "One more chance, my king..."),
    ("in10", 6.3, 7.8, "Gen", "I beg you."),
    ("in13", 35.0, 36.6, "King", "Prepare my bath."),
    ("in17", 4.9, 7.8, "King", "Two months."),
    ("in19", 1.3, 5.7, "Fam", "Slower! You'll break my anvil!"),
    ("in22", 3.3, 5.6, "Fam", "Make a stronger one, Nanna!"),
]
CAPTIONS = [("start", 0.6, 3.9, "Cap", "EIGHTEEN YEARS AFTER THE STORM"),
            ("end_thread", 2.6, 7.6, "Days", "60 DAYS LEFT")]


def ban(s):
    return ImageFont.truetype(os.path.join(FONTS, "Bangers.ttf"), s)


def card(path, rows, glow):
    img = Image.new("RGB", (W, H), (4, 1, 2))
    g = Image.new("RGB", (W, H))
    ImageDraw.Draw(g).ellipse((90, 640, 990, 1280), fill=glow)
    img = Image.blend(img, g.filter(ImageFilter.GaussianBlur(170)), 0.6)
    d = ImageDraw.Draw(img)
    for txt, size, y, col in rows:
        f = ban(size)
        d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
    img.save(path)


def part(i, s):
    clip, a, b, sp, crop, grade, *_ = s
    out = os.path.join(TMP, f"p{i:02d}.mp4")
    dur = (b - a) / sp
    if clip in ("TITLE", "CARD"):
        png = os.path.join(TMP, clip.lower() + ".png")
        if clip == "TITLE":
            card(png, [("THE HIDDEN PRINCE", 92, 780, (255, 201, 74)), ("EPISODE 3", 70, 900, (255, 255, 255)),
                       ("RAKTAASUR", 200, 990, (255, 45, 45))], (120, 8, 14))
        else:
            card(png, [("THE HIDDEN PRINCE", 96, 760, (255, 201, 74)), ("NEXT", 70, 900, (255, 255, 255)),
                       ("RAKTAASUR: ORIGIN", 120, 980, (255, 45, 45)), ("THIS SUNDAY", 74, 1130, (255, 255, 255))], (150, 10, 20))
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur}", "-i", png, "-f", "lavfi", "-t", f"{dur}",
               "-i", "anullsrc=r=48000:cl=stereo", "-vf", f"fps={FPS},format=yuv420p,setsar=1"]
    else:
        v = f"trim={a}:{b},setpts=(PTS-STARTPTS)/{sp},"
        if crop:
            v += f"crop={crop},"
        v += f"scale={W}:{H}:flags=lanczos,unsharp=5:5:{0.9 if crop else 0.5},{grade},fps={FPS},format=yuv420p,setsar=1"
        aud = f"atrim={a}:{b},asetpts=PTS-STARTPTS" + (f",atempo={sp}" if sp != 1 else "") + ",aresample=48000"
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", os.path.join(CL, clip + ".mp4"), "-filter_complex",
               f"[0:v]{v}[v];[0:a]{aud},aformat=channel_layouts=stereo[a]", "-map", "[v]", "-map", "[a]"]
    subprocess.run(cmd + ["-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "pcm_s16le",
                          out.replace(".mp4", ".mkv")], check=True)
    return out.replace(".mp4", ".mkv"), dur


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def main():
    os.makedirs(TMP, exist_ok=True)
    parts = [part(i, s) for i, s in enumerate(SHOTS)]
    # timeline: start time of every shot in the output (each transition overlaps the previous shot)
    starts, t = [], 0.0
    for i, (p, d) in enumerate(parts):
        if i and SHOTS[i][6] > 0.05:
            t -= SHOTS[i][6]
        starts.append(t)
        t += d
    # ---- join: dissolves are merged pairwise first, then every group is joined with hard cuts
    groups = []                                       # [file, duration]
    for i, (p, d) in enumerate(parts):
        x = SHOTS[i][6]
        if i and x > 0.05:
            g, gd = groups[-1]
            m = os.path.join(TMP, f"g{i:02d}.mkv")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", g, "-i", p, "-filter_complex",
                            f"[0:v][1:v]xfade=transition=fade:duration={x}:offset={gd - x:.3f}[v];"
                            f"[0:a][1:a]acrossfade=d={x}:c1=tri:c2=tri[a]", "-map", "[v]", "-map", "[a]",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "pcm_s16le", m], check=True)
            groups[-1] = [m, gd + d - x]
        else:
            groups.append([p, d])
    inputs = sum([["-i", g] for g, _ in groups], [])
    f = ["".join(f"[{k}:v][{k}:a]" for k in range(len(groups))) + f"concat=n={len(groups)}:v=1:a=1[vc][ac]"]
    cur_v, cur_a = "[vc]", "[ac]"
    total = sum(d for _, d in groups)
    parts_n = len(groups)
    # ---- score on the real cuts
    cold = starts[2]

    cues = {}
    for i, s in enumerate(SHOTS):
        if s[7] and s[7] != "start" and s[7] not in cues:
            cues[s[7]] = round(starts[i] + s[8] / s[3] - cold, 2)
    i17 = next(k for k, s in enumerate(SHOTS) if s[0] == "in17")
    cues["two"] = round(starts[i17] + 4.6 - cold, 2)
    cues["DUR"] = round(total - cold, 2)
    env = dict(os.environ, EP3_CUES=json.dumps(cues))
    subprocess.run(["python3", "ep03_raktaasur_score.py"], cwd=MUSIC, env=env, check=True)
    score = os.path.join(MUSIC, "ep03_raktaasur_score.wav")
    # ---- subtitles
    ass = os.path.join(TMP, "ep03.ass")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: King,Bangers,84,&H004060FF,&H004060FF,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,6,3,2,60,60,360,1
Style: Gen,Bangers,80,&H00D8D8D8,&H00D8D8D8,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,6,3,2,60,60,360,1
Style: Fam,Bangers,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&HAA000000,0,0,0,0,100,100,2,0,1,6,3,2,60,60,360,1
Style: Cap,Bangers,58,&H004AC9FF,&H004AC9FF,&H00000000,&HAA000000,0,0,0,0,100,100,6,0,1,4,2,8,60,60,240,1
Style: Days,Bangers,170,&H002D2DFF,&H002D2DFF,&H00000000,&HAA000000,0,0,0,0,100,100,6,0,1,9,5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for clip, a, b, st, txt in LINES:
        for i, s in enumerate(SHOTS):
            if s[0] == clip and s[1] - 0.05 <= a and b <= s[2] + 0.4:
                ta, tb = starts[i] + (a - s[1]) / s[3], min(starts[i] + (b - s[1]) / s[3], starts[i] + parts[i][1] - 0.05)
                ev.append(f"Dialogue: 0,{ts(ta)},{ts(tb)},{st},,0,0,0,,{{\\fad(80,120)}}{txt}")
    for key, a, b, st, txt in CAPTIONS:
        i = next(k for k, s in enumerate(SHOTS) if s[7] == key)
        pop = "{\\fad(400,500)}" if st == "Cap" else "{\\fad(150,400)\\fscx135\\fscy135\\t(0,260,\\fscx100\\fscy100)}"
        ev.append(f"Dialogue: 1,{ts(starts[i] + a)},{ts(starts[i] + b)},{st},,0,0,0,,{pop}{txt}")
    with open(ass, "w") as fh:
        fh.write(head + "\n".join(ev) + "\n")
    # ---- final mix: clip sound + score (starts after the cold open), ducked under the voices
    f.append(f"{cur_v}ass={ass}:fontsdir={FONTS},fade=t=out:st={total - 0.6:.2f}:d=0.6[vout]")
    f.append(f"{cur_a}highpass=f=40,acompressor=threshold=0.1:ratio=3:attack=10:release=200:makeup=2,asplit=2[dia][key]")
    f.append(f"[{parts_n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(cold * 1000)}|{int(cold * 1000)},"
             f"atrim=0:{total:.2f},volume=0.62[mus]")
    f.append("[mus][key]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[duck]")
    f.append(f"[dia][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=11,"
             f"afade=t=out:st={total - 0.8:.2f}:d=0.8[aout]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-i", score, "-filter_complex", ";".join(f), "-map", "[vout]",
                    "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    json.dump({"starts": [round(x, 2) for x in starts], "cues": cues, "total": round(total, 2)},
              open(os.path.join(TMP, "timeline.json"), "w"), indent=1)
    print(f"wrote {OUT} ({total:.1f} s)")


if __name__ == "__main__":
    main()
