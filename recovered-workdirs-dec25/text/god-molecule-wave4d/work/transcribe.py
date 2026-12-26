import json, os, time, hashlib, subprocess
import numpy as np
def load_audio(path):
    r=subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.float32).copy()
from faster_whisper import WhisperModel
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
FILES={1:"let_me_show_u_line_1_0_cqkl.wav",2:"darkest_fears_line_2_2_dn0t.wav",3:"the_molecule_line_3_1_eqwm.wav",4:"you_are_real_line_4_3_shee.wav"}
SRC=os.path.expanduser("~/workspace/user/files")
t0=time.time()
model=WhisperModel(os.path.join(BASE,"models/turbo-int8"),device="cpu",compute_type="int8",cpu_threads=4)
print("model loaded",round(time.time()-t0,1),"s",flush=True)
out={}
for n,fn in FILES.items():
    t=time.time()
    segs,info=model.transcribe(load_audio(os.path.join(SRC,fn)),language="en",beam_size=5,word_timestamps=True,vad_filter=False,condition_on_previous_text=False,temperature=0.0)
    seglist=[]
    for s in segs:
        seglist.append({"start":round(s.start,3),"end":round(s.end,3),"text":s.text.strip(),
          "words":[{"w":w.word.strip(),"start":round(w.start,3),"end":round(w.end,3),"p":round(w.probability,3)} for w in (s.words or [])]})
        print(n,seglist[-1]["start"],seglist[-1]["end"],seglist[-1]["text"],flush=True)
    out[str(n)]={"file":fn,"language":info.language,"language_probability":round(info.language_probability,4),"duration":info.duration,"segments":seglist,"seconds":round(time.time()-t,1)}
    print("L%d done %.1fs"%(n,time.time()-t),flush=True)
json.dump({"model":"Whisper large-v3-turbo, faster-whisper/CTranslate2 int8 (Zoont/faster-whisper-large-v3-turbo-int8-ct2), CPU","lines":out},open(os.path.join(BASE,"transcript_raw.json"),"w"),indent=1)
print("ALL",round(time.time()-t0,1))
