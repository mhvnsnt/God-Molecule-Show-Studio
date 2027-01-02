import bpy, numpy as np, json, collections, math
def co(o):
    a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def edges(o):
    a=np.empty(len(o.data.edges)*2,dtype=np.int32); o.data.edges.foreach_get('vertices',a); return a.reshape(-1,2)
def boundary(o):
    cnt=collections.Counter()
    for p in o.data.polygons:
        vs=list(p.vertices)
        for i in range(len(vs)): cnt[tuple(sorted((vs[i],vs[(i+1)%len(vs)])))]+=1
    return np.array([e for e,c in cnt.items() if c==1])
def stats(name,a):
    return {name:{'min':a.min(0).round(4).tolist(),'max':a.max(0).round(4).tolist(),'size_mm':((a.max(0)-a.min(0))*1000).round(1).tolist(),'center':((a.max(0)+a.min(0))/2).round(4).tolist()}}
out={}
for n in ['Peanut','GNM_MouthSock','GNM_Teeth','GNM_Gums','GNM_Tongue']:
    o=bpy.data.objects[n]; out.update(stats(n,co(o)))
    b=boundary(o); out[n+'_boundary_edges']=len(b)
    if len(b):
        bv=np.unique(b); out.update(stats(n+'_boundary_verts',co(o)[bv]))
# skin aperture: boundary verts in mouth zone
skin=bpy.data.objects['Peanut']; sc=co(skin); sb=boundary(skin)
bv=np.unique(sb); pts=sc[bv]
mask=(np.abs(pts[:,0])<0.16)&(pts[:,1]<-0.25)&(pts[:,2]>-0.34)&(pts[:,2]<-0.18)
ap=pts[mask]; out.update(stats('skin_aperture_boundary',ap)); out['skin_aperture_boundary_verts']=len(ap)
# aperture edges both ends in mask set
ids=set(bv[mask].tolist()); ae=np.array([e for e in sb if e[0] in ids and e[1] in ids])
out['aperture_edges']=len(ae)
if len(ae):
    L=np.linalg.norm(sc[ae[:,0]]-sc[ae[:,1]],axis=1)*1000
    out['aperture_edge_len_mm']={'mean':round(float(L.mean()),2),'p95':round(float(np.percentile(L,95)),2),'max':round(float(L.max()),2),'cv':round(float(L.std()/L.mean()),3)}
    for label,zm in [('top',sc[ae].mean(1)[:,2]>-0.255),('bottom',sc[ae].mean(1)[:,2]<=-0.255)]:
        ll=L[zm]; out[f'aperture_{label}']={'edges':int(zm.sum()),'mean_mm':round(float(ll.mean()),2),'p95':round(float(np.percentile(ll,95)),2),'max':round(float(ll.max()),2),'cv':round(float(ll.std()/ll.mean()),3)}
# sock front rim: boundary verts most front y
sock=bpy.data.objects['GNM_MouthSock']; kc=co(sock); kb=boundary(sock); kv=np.unique(kb); kp=kc[kv]
out.update(stats('sock_boundary',kp))
front=kp[kp[:,1]<np.percentile(kp[:,1],25)]; out.update(stats('sock_front_quartile',front))
# distances aperture to sock verts (sample)
from mathutils import kdtree
kd=kdtree.KDTree(len(kc))
for i,p in enumerate(kc): kd.insert(p,i)
kd.balance()
d=np.array([kd.find(p)[2] for p in ap])*1000
out['aperture_to_sock_mm']={'mean':round(float(d.mean()),2),'p95':round(float(np.percentile(d,95)),2),'max':round(float(d.max()),2)}
# sharp tris mouth ROI skin
me=skin.data; sharp=0; tot=0; sliver=0
for p in me.polygons:
    c=np.array(p.center)
    if abs(c[0])<0.16 and c[1]<-0.25 and -0.34<c[2]<-0.18:
        tot+=1; vs=sc[list(p.vertices)]
        if len(vs)>=3:
            a=np.linalg.norm(np.cross(vs[1]-vs[0],vs[2]-vs[0]))/2
            ls=[np.linalg.norm(vs[i]-vs[(i+1)%len(vs)]) for i in range(len(vs))]
            if max(ls)>0 and a/(max(ls)**2)<0.02: sliver+=1
            # min angle approx via edges
            if min(ls)/max(ls)<0.15: sharp+=1
out['mouth_roi_polys']=tot; out['mouth_roi_sharp_ratio_lt015']=sharp; out['mouth_roi_sliver']=sliver
# shape keys list
out['skin_keys']=[k.name for k in skin.data.shape_keys.key_blocks]
out['sock_keys']=[k.name for k in sock.data.shape_keys.key_blocks]
print('MEASURE',json.dumps(out,indent=1))
