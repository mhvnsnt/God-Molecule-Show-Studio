import bpy, numpy as np
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm=bpy.data.objects["MARS_rig_v2"]
head=bpy.data.objects["MARS_LOD2_proper"]
print("head parent", head.parent, head.parent_type, "matrix_parent_inverse", head.matrix_parent_inverse)
for m in head.modifiers:
    print("modifier", m.name, m.type, "object", m.object.name if getattr(m,'object',None) else None, "show_viewport", m.show_viewport, "show_render", m.show_render, "use_vertex_groups", getattr(m,'use_vertex_groups',None), "vertex_group", getattr(m,'vertex_group',None))
print("vgroups", [(g.name, g.index) for g in head.vertex_groups])
for vi in (28389,):
    print("vert", vi, "co", tuple(round(v,4) for v in head.data.vertices[vi].co))
    for g in head.vertex_groups:
        try: print("  ", g.name, round(g.weight(vi),3))
        except RuntimeError: print("  ", g.name, "no weight")
# count jaw weights
jw=head.vertex_groups["jaw"]
cnt={"w0":0,"wmid":0,"w1":0}
for v in head.data.vertices:
    try: w=jw.weight(v.index)
    except RuntimeError: w=0.0
    if w==0: cnt["w0"]+=1
    elif w==1: cnt["w1"]+=1
    else: cnt["wmid"]+=1
print("jaw weight counts", cnt)
# depsgraph: list evaluated objects
dg=bpy.context.evaluated_depsgraph_get()
print("dg objects:", [o.name for o in dg.objects if 'MARS' in o.name])
# try evaluated armature pose
ev_arm=arm.evaluated_get(dg)
print("eval arm pose jaw rot", tuple(round(v,4) for v in ev_arm.pose.bones["jaw"].rotation_euler))
