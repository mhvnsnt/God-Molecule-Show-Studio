import sys,json,subprocess
sys.path.insert(0,'/home/hatch/workspace/god-molecule-ep02-voice-dec24/pylibs')
import numpy as np
from faster_whisper import WhisperModel
path='/home/hatch/workspace/user/files/god_molecule_episode_2_lines_1_4_0vzs.wav'
raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','16000','-f','f32le','-'])
a=np.frombuffer(raw,dtype=np.float32).copy()
groups=[(1.0,2.4),(2.8,5.0),(5.7,11.7),(12.1,17.1),(17.9,19.1),(21.0,26.0),(26.1,33.3),(37.1,38.3),(45.1,46.7),(47.0,49.6),(52.5,61.4),(63.5,68.7),(68.3,76.4),(78.9,85.6),(87.5,88.9)]
m=WhisperModel('/home/hatch/workspace/god-molecule-wave4d/work/models/turbo-int8',device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
for lo,hi in groups:
    seg=a[int(lo*16000):int(hi*16000)]
    segs,_=m.transcribe(seg,language='en',word_timestamps=True,vad_filter=False,beam_size=2,condition_on_previous_text=False)
    txt=' '.join(s.text.strip() for s in segs)
    print(f"{lo:.1f}-{hi:.1f}: {txt}",flush=True)
