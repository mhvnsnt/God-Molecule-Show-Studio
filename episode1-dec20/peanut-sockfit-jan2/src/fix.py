import bpy, numpy as np, collections, json, hashlib
# --- SOCK FIT: widen x to gums width, tame jaw/AA downward overtravel ---
sock=bpy.data.objects['GNM_MouthSock']; kb=sock.data.shape_keys.key_blocks
basis=np.array([v.co[:] for v in kb[0].data],float)
cx=basis[:,0].mean()
for k in kb:
    a=np.array([v.co[:] for v in k.data],float)
    a[:,0]=cx+(a[:,0]-cx)*1.10
    if k.name in ('jaw_open','mouth_AA','mouth_OH'):
        d=a-basis.copy(); d[:,0]=0  # x already widened in a; recompute z delta from original below
        orig=np.array([v.co[:] for v in k.data],float)
        dz=orig[:,2]-basis[:,2]
        ramp=np.clip((-0.24-basis[:,2])/0.05,0,1)  # lower sock only
        a[:,2]=basis[:,2]+dz*(1-0.46*ramp)
    for i,v in enumerate(k.data): v.co=a[i]
# --- SKIN aperture/dent clean ---
skin=bpy.data.objects['Peanut']; me=skin.data; skb=me.shape_keys.key_blocks
B=np.array([v.co[:] for v in skb[0].data],float)
adj=[[] for _ in range(len(B))]
for e in me.edges:
    a,b=e.vertices; adj[a].append(b); adj[b].append(a)
roi=np.where((np.abs(B[:,0])<0.16)&(B[:,1]<-0.24)&(B[:,2]>-0.36)&(B[:,2]<-0.20))[0]
# pin mustache/upper detail: z>-0.225 pinned; dent zone z -0.245..-0.228 gets smooth
pin=set(np.where(B[:,2]>-0.225)[0].tolist())
smooth_ids=[i for i in roi if i not in pin]
# basis smoothing toward neighbor centroid, 3 iter, factor .35, dent cluster stronger
S=B.copy()
for it in range(3):
    N=S.copy()
    for i in smooth_ids:
        if adj[i]:
            c=S[adj[i]].mean(0)
            f=0.55 if (abs(B[i,0])>0.09 and -0.25<B[i,2]<-0.225) else 0.35
            N[i]=S[i]+(c-S[i])*f
    S=N
offset=S-B
# apply offset to basis+all keys (deltas preserved), then delta-discontinuity repair in ROI
for k in skb:
    a=np.array([v.co[:] for v in k.data],float)+offset
    for i,v in enumerate(k.data): v.co=a[i]
# delta repair: smooth key positions in ROI toward neighbor mean of delta, 2 iter factor .3, only mouth keys
mouth_keys=['jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile','upper_lip_raise','lower_lip_depress']
newB=np.array([v.co[:] for v in skb[0].data],float)
for k in skb[1:]:
    if k.name not in mouth_keys: continue
    a=np.array([v.co[:] for v in k.data],float); d=a-newB
    for it in range(2):
        nd=d.copy()
        for i in smooth_ids:
            if adj[i]: nd[i]=d[i]+(d[adj[i]].mean(0)-d[i])*0.30
        d=nd
    a=newB+d
    for i,v in enumerate(k.data): v.co=a[i]
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/peanut-sockfit-jan2/peanut_sockfit_candidate.blend')
print('saved candidate roi',len(roi),'smooth',len(smooth_ids))
