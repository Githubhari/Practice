"""Offline speech alignment of the known dialogue to each raw clip (pocketsphinx, ships its own English model).
Run from shorts_special/raw: python ../align_lines.py  ->  word start/end times per clip."""
import subprocess
from pocketsphinx import Decoder
T={"in1":"eat kanna we already ate | amma don't leave me",
   "in2":"beggars don't belong here | i only picked it up | then let's teach you beggar",
   "in3":"get him | leave me alone",
   "in4":"who dares | three against one how brave | the princess",
   "in6":"how did you do that | you helped me first | i'm tara you're coming with me",
   "in7":"appa he stays with us | then welcome home little warrior"}
for k,txt in T.items():
    a=subprocess.run(["ffmpeg","-v","error","-i",k+".mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    d=Decoder(samprate=16000)
    words=txt.replace("|"," ").replace("kanna","kana").replace("amma","ama").replace("appa","apa").split()
    try:
        d.set_align_text(" ".join(words))
    except Exception as e:
        print(k,"ERR",e); continue
    d.start_utt(); d.process_raw(a,full_utt=True); d.end_utt()
    segs=[(s.word,s.start_frame/100,s.end_frame/100) for s in d.seg() if s.word not in ("<s>","</s>","<sil>")]
    print(k," ".join(f"{w}@{x:.2f}-{y:.2f}" for w,x,y in segs))
