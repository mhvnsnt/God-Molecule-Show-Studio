import numpy as np, os
F=os.path.dirname(__file__)
pool=np.load('/home/hatch/workspace/god-molecule-promo-redo/work/curves.npz')['keys']
new=np.load(os.path.join(F,'curves_ep1.npz'))['keys']; NF=len(new)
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
os.makedirs(os.path.join(F,'picked'),exist_ok=True)
prev=2400
for i in range(NF):
 a,b=rng(i/24); lo,hi=int(a*24),min(len(pool),int(b*24)); cand=np.arange(lo,hi)
 cost=np.abs(pool[cand,8]-new[i,8])*2+np.abs(pool[cand,2]-new[i,2])+np.abs(pool[cand,0]-new[i,0])*0.7+np.abs(cand-prev)*0.0006
 j=int(cand[np.argmin(cost)]); prev=j
 dst=os.path.join(F,'picked',f'f{i:04d}.jpg')
 if os.path.exists(dst): os.remove(dst)
 os.link(os.path.join(F,'pool',f'f{j+1:04d}.jpg'),dst)
print('picked',NF)
