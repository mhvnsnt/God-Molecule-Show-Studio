import bpy, json, math
import numpy as np
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm=bpy.data.objects["MARS_rig_v2"]
head=bpy.data.objects["MARS_LOD2_proper"]
def eval_co(frac):
    arm["jaw_open"]=frac
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ev=head.evaluated_get(dg)
    n=len(ev.data.vertices)
    co=np.empty(n*3); ev.data.vertices.foreach_get("co", co)
    return co.reshape(n,3)
rest=eval_co(0.0)
open1=eval_co(1.0)
arm["jaw_open"]=0.0; bpy.context.view_layer.update()
disp=open1-rest
d=np.linalg.norm(disp,axis=1)
# weights
jw=np.zeros(len(rest)); hd=np.zeros(len(rest))
for gname, arr in (("jaw",jw),("head",hd)):
    g=head.vertex_groups.get(gname)
    if g:
        for i,v in enumerate(head.data.vertices):
            try: arr[i]=g.weight(i)
            except RuntimeError: pass
mouth_c=np.array([-0.036,-0.432,0.237])
# mouth region: within 0.15m of mouth centre in X/Z, Y<-0.30
near=np.array([abs(c[0]-mouth_c[0])<0.15 and abs(c[2]-mouth_c[2])<0.15 and c[1]<-0.30 for c in rest])
out={}
for label, mask in (("all", np.ones(len(rest),bool)), ("mouth_region", near)):
    sel=np.where(mask)[0]
    dd=d[sel]
    out[label]={
      "n": int(len(sel)),
      "disp_mm_mean": round(float(dd.mean()*1000),1),
      "disp_mm_max": round(float(dd.max()*1000),1),
      "verts_disp_5_70mm": int(((dd>0.005)&(dd<0.070)).sum()),
      "verts_disp_gt70mm": int((dd>=0.070).sum()),
      "verts_disp_lt5mm": int((dd<=0.005).sum()),
    }
# partial-weight verts in mouth region: jaw weight 0.05..0.95 and disp 5..70
part=np.where(near & (jw>0.05) & (jw<0.95) & (d>0.005) & (d<0.070))[0]
out["mouth_partial_weight_shards"]={"n": int(len(part)),
  "jaw_weight_range": [round(float(jw[part].min()),3), round(float(jw[part].max()),3)] if len(part) else None,
  "disp_mm_range": [round(float(d[part].min()*1000),1), round(float(d[part].max()*1000),1)] if len(part) else None,
  "sample_verts": [{"i": int(i), "rest": [round(float(v),4) for v in rest[i]], "disp_mm": round(float(d[i]*1000),1), "jaw_w": round(float(jw[i]),3), "head_w": round(float(hd[i]),3)} for i in part[:25]]}
# rim verts: boundary verts of head mesh
import bmesh
bm=bmesh.new(); bm.from_mesh(head.data)
rim=[e for e in bm.edges if e.is_boundary]
rim_idx=set()
for e in rim:
    for v in e.verts: rim_idx.add(v.index)
rim_idx=np.array(sorted(rim_idx))
out["rim_verts"]={"n": int(len(rim_idx)),
  "jaw_w_dist": {"w0": int((jw[rim_idx]==0).sum()), "w_partial": int(((jw[rim_idx]>0)&(jw[rim_idx]<1)).sum()), "w1": int((jw[rim_idx]==1).sum())},
  "disp_mm": {"mean": round(float(d[rim_idx].mean()*1000),1), "max": round(float(d[rim_idx].max()*1000),1)},
  "rim_partial_sample": [{"i": int(i), "rest": [round(float(v),4) for v in rest[i]], "disp_mm": round(float(d[i]*1000),1), "jaw_w": round(float(jw[i]),3)} for i in rim_idx if 0<jw[i]<1][:20]}
bm.free()
# longest stretched edges at jaw open: edge length rest vs open
import itertools
# use mesh edges
edges=np.array([(e.vertices[0], e.vertices[1]) for e in head.data.edges], dtype=int)
lr=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
lo=np.linalg.norm(open1[edges[:,0]]-open1[edges[:,1]],axis=1)
stretch=lo/np.maximum(lr,1e-9)
mouth_edge = near[edges[:,0]] | near[edges[:,1]]
idx=np.where(mouth_edge)[0]
order=idx[np.argsort(-stretch[idx])[:15]]
out["worst_stretched_edges_mouth"]=[{"v0": int(edges[i][0]), "v1": int(edges[i][1]), "len_rest_mm": round(float(lr[i]*1000),1), "len_open_mm": round(float(lo[i]*1000),1), "stretch_x": round(float(stretch[i]),2), "v0_jaw_w": round(float(jw[edges[i][0]]),3), "v1_jaw_w": round(float(jw[edges[i][1]]),3)} for i in order]
json.dump(out, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/deform_v3.json","w"), indent=2)
print(json.dumps(out, indent=2))
print("DEFORM DONE")
