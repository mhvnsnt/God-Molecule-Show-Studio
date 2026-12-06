import bpy, numpy as np, json
from mathutils import Vector
F="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_eyes_fixed.blend"
alog=json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"))
bpy.ops.wm.open_mainfile(filepath=F)
head=bpy.data.objects["MARS_LOD2_proper"]
sk=head.data.shape_keys
basis=sk.key_blocks["Basis"]
n=len(head.data.vertices)
base=np.empty(n*3); basis.data.foreach_get("co",base); base=base.reshape(n,3)
# report rest y of lid-fold verts vs ball front, to ground the extra forward roll
for side,key in (("negX","eye_negX"),("posX","eye_posX")):
    kb=sk.key_blocks[f"blink_{'L' if side=='negX' else 'R'}"]
    ef=alog[key]; ez_up=np.array(ef["ez_up"]); ey_gaze=np.array(ef["ey_gaze"])
    cur=np.empty(n*3); kb.data.foreach_get("co",cur); cur=cur.reshape(n,3)
    off=cur-base
    along=off@ez_up
    upper=along<-0.001
    fall=np.zeros(n); fall[upper]=-along[upper]/0.024
    # extra forward 4mm * fall
    new=cur.copy()
    new[upper]-=(ey_gaze*0.004)[None,:]*fall[upper][:,None]
    kb.data.foreach_set("co",new.reshape(-1))
    print(f"{kb.name}: extra forward roll on {int(upper.sum())} verts, max extra {float(np.abs(new-cur)[:,1].max())*1000:.1f}mm (total forward roll now 8mm)")
bpy.ops.wm.save_mainfile()
print("SAVED",F)
