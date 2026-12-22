import os, sys, json
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work/pylibs"))
sys.path.append(os.path.expanduser("~/workspace/cape-measure-dec20-venv/lib/python3.12/site-packages"))
sys.path.append(os.path.expanduser("~/workspace/tools/kaggle-pylibs"))
from kokoro_onnx import Kokoro
import soundfile as sf
ROOT=os.path.expanduser("~/workspace/god-molecule-dec19/repo")
k=Kokoro(f"{ROOT}/voice/kokoro/kokoro-v1.0.int8.onnx", f"{ROOT}/voice/kokoro/voices-v1.0.bin")
lines={
"K2-01":"Okay. New place. Quick question. Where is the food part of this place?",
"K2-02":"Right. And the food part is...",
"K2-03":"I am so hungry I could eat a concept.",
"K2-04":"What about soup?",
"K2-05":"Then fix it with soup.",
}
out=os.path.expanduser("~/workspace/god-molecule-ep02-cut-dec21/work/voice")
os.makedirs(out,exist_ok=True)
meta={}
for id_,text in lines.items():
    if os.path.exists(f"{out}/{id_}.wav"):
        import soundfile as _sf; _i=_sf.info(f"{out}/{id_}.wav"); meta[id_]={"text":text,"dur":round(_i.frames/_i.samplerate,3),"sr":_i.samplerate}; print(id_,meta[id_]["dur"],"held"); continue
    s,sr=k.create(text,voice="am_michael",speed=0.95,lang="en-us")
    sf.write(f"{out}/{id_}.wav",s,sr)
    meta[id_]={"text":text,"dur":round(len(s)/sr,3),"sr":sr}
    print(id_,meta[id_]["dur"],flush=True)
json.dump(meta,open(f"{out}/kevin_lines.json","w"),indent=1)
