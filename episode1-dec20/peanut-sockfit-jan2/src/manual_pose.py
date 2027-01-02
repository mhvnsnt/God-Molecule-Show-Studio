import bpy, numpy as np, json
def posed(name,props):
 kb=bpy.data.objects[name].data.shape_keys.key_blocks
 a=np.array([v.co[:] for v in kb[0].data],float)
 for k in kb[1:]:
  if k.name in props: a+=(np.array([v.co[:] for v in k.data])-np.array([v.co[:] for v in kb[0].data]))*props[k.name]
 return a
poses={"rest":{}, "talk":{"jaw_open":0.7,"mouth_AA":0.8,"smile":0.2}, "OO":{"jaw_open":0.4,"mouth_OO":1.0}, "EE":{"mouth_EE":1.0,"smile":0.4}}
for pn,pr in poses.items():
 print('POSE',pn)
 for n in ['GNM_MouthSock','GNM_Teeth','GNM_Gums','GNM_Tongue']:
  a=posed(n,pr); print(n,'size',((a.max(0)-a.min(0))*1000).round(1).tolist(),'min',a.min(0).round(3).tolist(),'max',a.max(0).round(3).tolist())
# skin aperture boundary posed
import collections
skin=bpy.data.objects['Peanut']; cnt=collections.Counter()
for p in skin.data.polygons:
 vs=list(p.vertices)
 for i in range(len(vs)): cnt[tuple(sorted((vs[i],vs[(i+1)%len(vs)])))]+=1
bv=np.unique(np.array([e for e,c in cnt.items() if c==1]))
basis=posed('Peanut',{}); pts=basis[bv]; mask=(np.abs(pts[:,0])<0.16)&(pts[:,1]<-0.25)&(pts[:,2]>-0.34)&(pts[:,2]<-0.18); ids=bv[mask]
for pn,pr in poses.items():
 a=posed('Peanut',pr)[ids]; print('APERTURE',pn,'size',((a.max(0)-a.min(0))*1000).round(1).tolist(),'min',a.min(0).round(3).tolist(),'max',a.max(0).round(3).tolist())
