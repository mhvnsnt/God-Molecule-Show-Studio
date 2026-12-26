import sys,json,subprocess
sys.path.insert(0,'/home/hatch/workspace/god-molecule-ep02-voice-dec24/pylibs')
import numpy as np
from faster_whisper import WhisperModel
path='/home/hatch/workspace/user/files/god_molecule_lines_2_5_8lwl.wav'
raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','16000','-f','f32le','-'])
a=np.frombuffer(raw,dtype=np.float32).copy()
print('dur',len(a)/16000,'peak',float(abs(a).max()),'rms',float((a*a).mean()**.5),flush=True)
m=WhisperModel('/home/hatch/workspace/god-molecule-wave4d/work/models/turbo-int8',device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
segs,info=m.transcribe(a,language='en',word_timestamps=True,vad_filter=False,beam_size=2,condition_on_previous_text=False,initial_prompt='Oh, hey. They say the customer is always right. There is no food part. There is sand, and the idea of sand, and under that, more sand that is shy. Soup is the only honest food.')
out=[]
for s in segs:
    print(f"{s.start:.2f}-{s.end:.2f}",s.text,flush=True)
    out.append({'start':s.start,'end':s.end,'text':s.text,'words':[{'w':w.word,'start':w.start,'end':w.end,'p':w.probability} for w in (s.words or [])]})
json.dump(out,open('/home/hatch/workspace/god-molecule-ep02-voice-dec24/transcript2.json','w'),indent=1)
print('DONE')
