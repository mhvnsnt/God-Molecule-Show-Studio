import os, sys, json
sys.path.insert(0, os.path.expanduser("~/workspace/god-molecule-ep02-chunks-dec21/work/pylibs"))
sys.path.append(os.path.expanduser("~/workspace/cape-measure-dec20-venv/lib/python3.12/site-packages"))
sys.path.append(os.path.expanduser("~/workspace/tools/kaggle-pylibs"))
from kokoro_onnx import Kokoro
import soundfile as sf
ROOT=os.path.expanduser("~/workspace/god-molecule-dec19/repo")
k=Kokoro(f"{ROOT}/voice/kokoro/kokoro-v1.0.int8.onnx", f"{ROOT}/voice/kokoro/voices-v1.0.bin")
lines={
"K2-06":"Munch. Munch. ...It is crunchy in a way that feels permanent.",
"K2-07":"My teeth are windows now.",
"K2-08":"I see... my own tongue. From the front. I do not like it.",
"K2-09":"Unauthorized existence. It is suing you.",
"K2-10":"It says you made it without asking it. It says that is the whole case.",
"K2-11":"How long is the wait?",
"K2-12":"I am still hungry, but now I am hungry in a building shape.",
"K2-13":"Oh no. I am in season.",
"K2-14":"Now there are hundreds of me and we are all still hungry. You made more problem.",
"K2-15":"Finders keepers is the oldest law.",
"K2-16":"Do not encourage me. Them. Us.",
"K2-17":"That was my stomach. In your head. It sounds important in there.",
"K2-18":"Oh. Oh, it is looking at us like we are the menu.",
"K2-19":"It ate everything and I am still here. That feels like winning.",
"K2-20":"So I am safe because I am right?",
"K2-21":"I am still hungry.",
"K2-CHANT":"Munch. Munch. Munch. Munch.",
}
out=os.path.expanduser("~/workspace/god-molecule-ep02-chunks-dec21/work/voice")
os.makedirs(out,exist_ok=True)
meta={}
for id_,text in lines.items():
    if os.path.exists(f"{out}/{id_}.wav"):
        i=sf.info(f"{out}/{id_}.wav"); meta[id_]={"text":text,"dur":round(i.frames/i.samplerate,3)}; print(id_,meta[id_]["dur"],"held"); continue
    s,sr=k.create(text,voice="am_michael",speed=0.95,lang="en-us")
    sf.write(f"{out}/{id_}.wav",s,sr)
    meta[id_]={"text":text,"dur":round(len(s)/sr,3),"sr":sr}
    print(id_,meta[id_]["dur"],flush=True)
json.dump(meta,open(f"{out}/kevin_lines_rest.json","w"),indent=1)
