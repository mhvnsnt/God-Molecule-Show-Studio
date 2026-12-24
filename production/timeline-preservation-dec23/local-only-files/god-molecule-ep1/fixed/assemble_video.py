import numpy as np, subprocess, os
from PIL import Image
F=os.path.dirname(__file__)
pool=np.load('/home/hatch/workspace/god-molecule-promo-redo/work/curves.npz')['keys']  # blink,blink,AA,OH,EE,MM,smile,tongue,jaw
new=np.load(os.path.join(F,'curves_ep1.npz'))['keys']
NF=len(new)
def rng(t):
 if t<19: return (95,112)
 if t<45: return (24,40)
 if t<64: return (41,57)
 if t<82: return (58,75)
 if t<102: return (28,40)
 if t<121: return (58,88)
 if t<145: return (91,116)
 if t<151.2: return (86,91)
 if t<172: return (41,57)
 return (95,116)
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','854x480','-r','24','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',os.path.join(F,'video_new.mp4')],stdin=subprocess.PIPE)
prev=2400
for i in range(NF):
 t=i/24; a,b=rng(t); lo,hi=int(a*24),min(len(pool),int(b*24))
 cand=np.arange(lo,hi)
 cost=(np.abs(pool[cand,8]-new[i,8])*2+np.abs(pool[cand,2]-new[i,2])+np.abs(pool[cand,0]-new[i,0])*0.7
       +np.abs(cand-prev)*0.0006)
 j=int(cand[np.argmin(cost)]); prev=j
 im=Image.open(os.path.join(F,'pool',f'f{j+1:04d}.jpg')).convert('RGB')
 ff.stdin.write(im.tobytes())
 if i%480==0: print(i,NF,flush=True)
ff.stdin.close(); ff.wait(); print('done')
