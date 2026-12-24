import json, subprocess, numpy as np
from faster_whisper import WhisperModel
def load(path, ss=0, t=None, gain=1.0):
    cmd=["ffmpeg","-v","error","-ss",str(ss)]
    if t: cmd+=["-t",str(t)]
    cmd+=["-i",path,"-ac","1","-ar","16000","-f","f32le","-"]
    a=np.frombuffer(subprocess.check_output(cmd),dtype=np.float32).copy()
    return np.clip(a*gain,-1,1)
model=WhisperModel("/home/hatch/workspace/god-molecule-wave4d/work/models/turbo-int8",device="cpu",compute_type="int8",cpu_threads=1,local_files_only=True)
print("turbo loaded",flush=True)
jobs=[("back","/home/hatch/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav",0,None,1.0),
      ("back_intro","/home/hatch/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav",0,16,2.5),
      ("lines","/home/hatch/workspace/user/files/God_molecule_mats_lines_16_improv_lines_12_38r7.wav",0,None,1.0)]
for name,path,ss,t,gain in jobs:
    audio=load(path,ss,t,gain)
    segs,info=model.transcribe(audio,language="en",word_timestamps=True,vad_filter=False,beam_size=2,condition_on_previous_text=False)
    out={"file":path,"offset":ss,"duration":len(audio)/16000,"segments":[]}
    for s in segs:
        out["segments"].append({"start":s.start+ss,"end":s.end+ss,"text":s.text,
          "words":[{"w":w.word,"start":w.start+ss,"end":w.end+ss,"p":w.probability} for w in (s.words or [])]})
        print(name,f"{s.start+ss:.2f}-{s.end+ss:.2f}",s.text,flush=True)
    json.dump(out,open(f"/home/hatch/workspace/god-molecule-ep1/work/{name}_turbo.json","w"),indent=1)
print("DONE")
