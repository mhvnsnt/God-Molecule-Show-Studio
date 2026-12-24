import json, subprocess, numpy as np
from faster_whisper import WhisperModel
def load(path,ss,t,gain=1.6):
    raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(ss),"-t",str(t),"-i",path,"-ac","1","-ar","16000","-f","f32le","-"])
    return np.clip(np.frombuffer(raw,dtype=np.float32).copy()*gain,-1,1)
model=WhisperModel("base",device="cpu",compute_type="int8",cpu_threads=1,local_files_only=True)
print("base loaded",flush=True)
L="/home/hatch/workspace/user/files/God_molecule_mats_lines_16_improv_lines_12_38r7.wav"
B="/home/hatch/workspace/user/files/oh_God_my_back_mars_line_1_11_i5cx.wav"
jobs=[("back_a",B,0,16),("back_b",B,14,15),("back_c",B,27,24),
 ("lines_a",L,0,16),("lines_b",L,15,17),("lines_c",L,32,17),("lines_d",L,49,29),
 ("lines_e",L,78,18),("lines_f",L,97,19),("lines_g",L,117,17),("lines_h",L,133,16)]
prompt="God Molecule. Mars. Kevin. consciousness, infrastructure, architecture, occupancy, dreamer, rent, furniture, my back."
out_all={}
for name,path,ss,t in jobs:
    audio=load(path,ss,t)
    segs,info=model.transcribe(audio,language="en",word_timestamps=True,vad_filter=False,beam_size=5,condition_on_previous_text=False,initial_prompt=prompt)
    out={"file":path,"offset":ss,"segments":[]}
    for s in segs:
        out["segments"].append({"start":s.start+ss,"end":s.end+ss,"text":s.text,"words":[{"w":w.word,"start":w.start+ss,"end":w.end+ss,"p":w.probability} for w in (s.words or [])]})
        print(name,f"{s.start+ss:.2f}-{s.end+ss:.2f}",s.text,flush=True)
    out_all[name]=out
    json.dump(out_all,open("/home/hatch/workspace/god-molecule-ep1/work/chunks_base.json","w"),indent=1)
print("DONE")
