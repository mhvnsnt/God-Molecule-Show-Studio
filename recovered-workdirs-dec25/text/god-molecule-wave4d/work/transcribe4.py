import json, os, time, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
FILES={1:"let_me_show_u_line_1_0_cqkl.wav",2:"darkest_fears_line_2_2_dn0t.wav",3:"the_molecule_line_3_1_eqwm.wav",4:"you_are_real_line_4_3_shee.wav"}
SRC=os.path.expanduser("~/workspace/user/files")
def load(path,norm):
    af="highpass=f=70,volume=14dB,alimiter=limit=0.95" if norm else "anull"
    r=subprocess.run(["ffmpeg","-v","error","-i",path,"-af",af,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32).copy()
model=WhisperModel(os.path.join(BASE,"models/turbo-int8"),device="cpu",compute_type="int8",cpu_threads=6)
out={}
for ln in [int(x) for x in sys.argv[1:]] or [1,2,3,4]:
    fn=FILES[ln]; t=time.time(); audio=load(os.path.join(SRC,fn),norm=True)
    segs,info=model.transcribe(audio,language="en",beam_size=5,word_timestamps=True,
        vad_filter=True,vad_parameters={"min_silence_duration_ms":350,"speech_pad_ms":300,"threshold":0.28},
        condition_on_previous_text=False,temperature=0.0,no_speech_threshold=0.75)
    seglist=[]
    for s in segs:
        if not s.text.strip(): continue
        seglist.append({"start":round(s.start,3),"end":round(s.end,3),"text":s.text.strip(),
          "words":[{"w":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3),"p":round(w.probability,3)} for w in (s.words or [])]})
        print(ln,seglist[-1]["start"],seglist[-1]["end"],seglist[-1]["text"],flush=True)
    out[str(ln)]={"file":fn,"duration":round(len(audio)/16000,3),"segments":seglist,"seconds":round(time.time()-t,1)}
    print(f"L{ln} done {time.time()-t:.1f}s",flush=True)
    json.dump(out,open(os.path.join(BASE,"transcript_pass2.json"),"w"),indent=1)
