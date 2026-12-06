import bpy, json
import numpy as np
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
head=bpy.data.objects["MARS_LOD2_proper"]
jw=head.vertex_groups["jaw"]
n=len(head.data.vertices)
co=np.empty(n*3); head.data.vertices.foreach_get("co", co); co=co.reshape(n,3)
w=np.zeros(n)
for i,v in enumerate(head.data.vertices):
    try: w[i]=jw.weight(i)
    except RuntimeError: pass
def region(c):
    x,y,z=c
    if abs(x+0.036)<0.13 and abs(z-0.237)<0.12 and y<-0.30: return "mouth_box"
    if z<0.20 and y<-0.30: return "chin"
    if z>0.35 and y<-0.20: return "eyes_brow"
    if y>-0.10: return "back_of_head"
    return "other_face"
from collections import Counter, defaultdict
stats=defaultdict(lambda: {"n":0,"partial":0,"w1":0,"w_mean":0.0})
for i in range(n):
    r=region(co[i]); s=stats[r]; s["n"]+=1; s["w_mean"]+=w[i]
    if 0<w[i]<1: s["partial"]+=1
    if w[i]==1: s["w1"]+=1
for r,s in stats.items():
    s["w_mean"]=round(s["w_mean"]/max(s["n"],1),3)
print(json.dumps(stats,indent=2))
# partial verts in mouth_box: list their z range and w
mask=np.array([region(c)=="mouth_box" for c in co])
part=np.where(mask & (w>0)&(w<1))[0]
print("mouth_box partial n", len(part))
if len(part):
    print("mouth_box partial z range", round(float(co[part][:,2].min()),3), round(float(co[part][:,2].max()),3), "y range", round(float(co[part][:,1].min()),3), round(float(co[part][:,1].max()),3), "w range", round(float(w[part].min()),3), round(float(w[part].max()),3))
    # histogram by z (height bands, 10mm)
    import collections
    h=collections.Counter()
    for i in part: h[round(float(co[i][2]),2)]+=1
    print("partial by z:", dict(sorted(h.items())[:30]))
# verts with w in 0.05..0.95 anywhere, by region
part2=np.where((w>0.05)&(w<0.95))[0]
print("global partial 0.05-0.95 n", len(part2), Counter(region(co[i]) for i in part2))
json.dump({"regions":stats,"mouth_box_partial_n":int(len(part))}, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/weights_map_v3.json","w"), indent=2)
print("WEIGHTS DONE")
