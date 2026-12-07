"""Episode 3 fix: rebuild ONLY the first 41.6 s (Nani: "from 42 s to the end all is good, don't touch it").
- 'Clean it.' was spoken twice (two Gemini takes): only the second take is kept.
- The finger tap now sits in the flow of the king scene: king on the throne -> finger tapping -> the pour -> the spill.
The new opening is joined to the approved version (_parts/v2_full.mp4) on the exact same source frame of the
'Clean it' close-up (in03 at 11.608 s = old 41.625 s), so everything after it is the approved edit, untouched.
Usage: python fix_head.py
"""
import json
import os
import subprocess

import edit_ep03 as e

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(e.TMP, "v2_full.mp4")
SPLICE_OLD = 999 / 24                      # 41.625 s in the approved version
SPLICE_SRC = 8.4 + (SPLICE_OLD - 922 / 24)  # the same frame in in03 (the close-up started at old frame 922)
OLD_COLD = 4.2
OLD_CUES = {"gates": 7.6, "hall": 14.4, "king": 24.4, "drop": 30.0, "clean": 38.8, "general": 49.8, "kneel": 60.1,
            "line": 64.95, "finger": 72.0, "rise": 75.15, "remain": 80.7, "chance": 86.45, "eighteen": 93.0, "light": 100.6,
            "bath_line": 106.5, "bow": 110.4, "bath": 112.4, "scars": 121.4, "thread": 130.3, "forge": 146.95,
            "end_thread": 168.75, "two": 134.9, "DUR": 179.25}
D = e.DARK
HEAD = [
    ("in11", 2.25, 4.85, 1.0, None, D, 0, None, 0),        # cold open: "You had eighteen."
    ("TITLE", 0, 2.2, 1.0, None, None, 0, None, 0),
    ("in01", 0.3, 8.2, 1.0, None, D, 0.6, "start", 0),     # the demon kingdom
    ("in01", 10.0, 13.4, 1.0, None, D, 0.3, "gates", 0),   # the gates
    ("in01", 14.4, 20.0, 1.0, None, D, 0.3, "hall", 0),    # the silent hall
    ("in01", 24.8, 29.8, 1.0, None, D, 0.3, None, 0),      # the trembling spear
    ("in01", 30.0, 31.0, 1.0, None, D, 0.3, "king", 0),    # the king on his throne
    ("in07", 31.1, 35.1, 1.0, None, D, 0.2, None, 0),      # his finger taps the armrest
    ("in01", 31.0, 35.9, 1.0, None, D, 0.2, "drop", 3.6),  # the servant pours... and spills
    ("in03", 8.4, SPLICE_SRC, 1.0, None, D, 0.3, None, 0), # the servant trembles at his feet -> joins the approved cut
]


def main():
    parts = [e.part(200 + i, s) for i, s in enumerate(HEAD)]
    starts, t = [], 0.0
    for i, (p, d) in enumerate(parts):
        if i and HEAD[i][6] > 0.05:
            t -= HEAD[i][6]
        starts.append(t)
        t += d
    groups = []
    for i, (p, d) in enumerate(parts):
        x = HEAD[i][6]
        if i and x > 0.05:
            g, gd = groups[-1]
            m = os.path.join(e.TMP, f"h{i:02d}.mkv")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", g, "-i", p, "-filter_complex",
                            f"[0:v][1:v]xfade=transition=fade:duration={x}:offset={gd - x:.3f}[v];"
                            f"[0:a][1:a]acrossfade=d={x}:c1=tri:c2=tri[a]", "-map", "[v]", "-map", "[a]",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "pcm_s16le", m], check=True)
            groups[-1] = [m, gd + d - x]
        else:
            groups.append([p, d])
    head = sum(d for _, d in groups)
    cold = starts[2]
    # score: opening cues on the new cuts, later cues shifted so nothing new sounds before the join
    delta = (head - cold) - (SPLICE_OLD - OLD_COLD)
    cues = {k: round(v + delta, 2) for k, v in OLD_CUES.items()}
    for i, s in enumerate(HEAD):
        if s[7] and s[7] != "start":
            cues[s[7]] = round(starts[i] + s[8] - cold, 2)
    subprocess.run(["python3", "ep03_raktaasur_score.py"], cwd=e.MUSIC, env=dict(os.environ, EP3_CUES=json.dumps(cues)), check=True)
    score = os.path.join(e.MUSIC, "ep03_raktaasur_score.wav")
    # subtitles of the opening
    ass = os.path.join(e.TMP, "head.ass")
    src = open(os.path.join(e.TMP, "ep03.ass")).read().split("[Events]")[0]
    ev = ["Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
          f"Dialogue: 0,{e.ts(0.6)},{e.ts(2.25)},King,,0,0,0,,{{\\fad(80,120)}}You had eighteen.",
          f"Dialogue: 1,{e.ts(starts[2] + 0.6)},{e.ts(starts[2] + 3.9)},Cap,,0,0,0,,{{\\fad(400,500)}}EIGHTEEN YEARS AFTER THE STORM"]
    open(ass, "w").write(src + "[Events]\n" + "\n".join(ev) + "\n")
    # loudness of the approved opening, so the new one matches it
    meas = subprocess.run(["ffmpeg", "-nostats", "-t", f"{SPLICE_OLD}", "-i", OLD, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    target = float(meas.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    inputs = sum([["-i", g] for g, _ in groups], [])
    n = len(groups)
    f = ["".join(f"[{k}:v][{k}:a]" for k in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]",
         f"[vc]ass={ass}:fontsdir={e.FONTS}[hv]",
         "[ac]highpass=f=40,acompressor=threshold=0.1:ratio=3:attack=10:release=200:makeup=2,asplit=2[dia][key]",
         f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(cold * 1000)}|{int(cold * 1000)},"
         f"atrim=0:{head:.3f},volume=0.62[mus]",
         "[mus][key]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[duck]",
         f"[dia][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I={target}:TP=-1.2:LRA=11,aresample=48000[ha]",
         f"[{n + 1}:v]trim=start={SPLICE_OLD},setpts=PTS-STARTPTS[tv]",
         f"[{n + 1}:a]atrim=start={SPLICE_OLD},asetpts=PTS-STARTPTS[ta]",
         "[hv][ha][tv][ta]concat=n=2:v=1:a=1[v][a]"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-i", score, "-i", OLD, "-filter_complex", ";".join(f),
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", e.OUT], check=True)
    print(f"head {head:.2f} s (was {SPLICE_OLD:.2f}); finger tap at {starts[7]:.1f} s; wrote {e.OUT}")


if __name__ == "__main__":
    main()
