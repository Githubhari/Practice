"""Episode 3 ending: the approved cut (_parts/v3_full.mp4) up to the family and "60 DAYS LEFT", then a short black,
then the Origin teaser as the post-credit (Nani: "just add that, that is it"). Replaces the old "THIS SUNDAY" end card.
Usage: python postcredit.py
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "_parts")
ORIGIN = os.path.join(HERE, "..", "origin")
BASE = os.path.join(TMP, "v3_full.mp4")
OUT = os.path.join(HERE, "the_hidden_prince_ep03_raktaasur.mp4")
CUT = 175.5                                  # just before the old end card dissolves in
GAP = 2.0                                    # silence and black between the family and the teaser
TEASER = os.path.join(ORIGIN, "origin_teaser.mp4")   # origin/edit_teaser.py: love -> silence -> glitch -> Raktaasur
TEASER_GAIN = -3.4                           # dB, the teaser is mixed louder than the episode


def main():
    f = [f"[0:v]trim=0:{CUT},setpts=PTS-STARTPTS,fade=t=out:st={CUT - 1.0}:d=1.0,setsar=1[main]",
         f"[0:a]atrim=0:{CUT},asetpts=PTS-STARTPTS,afade=t=out:st={CUT - 1.2}:d=1.2[ma]",
         f"color=c=black:s=1080x1920:r=24:d={GAP},format=yuv420p,setsar=1[blk]",
         f"anullsrc=r=48000:cl=stereo,atrim=0:{GAP}[sil]",
         "[1:v]fps=24,format=yuv420p,setsar=1[tv]",
         f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={TEASER_GAIN}dB[ta]",
         "[main][ma][blk][sil][tv][ta]concat=n=3:v=1:a=1[v][au]",
         "[au]alimiter=limit=0.89[aout]"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", BASE, "-i", TEASER, "-filter_complex", ";".join(f),
                    "-map", "[v]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
