import bpy, numpy as np, json
for name in ["MARS_LOD2_proper","MARS_MOUTH_SOCK","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_TONGUE","MARS_EYE_L"]:
    o=bpy.data.objects[name]; me=o.data
    V=np.array([o.matrix_world @ v.co for v in me.vertices])
    smooth=np.mean([p.use_smooth for p in me.polygons]) if me.polygons else 0
    print(name,"bbox min",np.round(V.min(0),3),"max",np.round(V.max(0),3),"smoothfrac",round(float(smooth),3),"loc",tuple(round(x,3) for x in o.location))
    for m in me.materials:
        if not m: continue
        cols=[]
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED': cols.append(('bsdf',tuple(round(x,3) for x in n.inputs['Base Color'].default_value),round(n.inputs['Roughness'].default_value,2)))
                if n.type=='EMISSION': cols.append(('emit',tuple(round(x,3) for x in n.inputs['Color'].default_value),round(n.inputs['Strength'].default_value,2)))
        print("  mat",m.name,cols)
# tongue keys effect
t=bpy.data.objects["MARS_TONGUE"]; KB=t.data.shape_keys.key_blocks
base=np.array([v.co[:] for v in KB['Basis'].data])
for kb in KB:
    A=np.array([v.co[:] for v in kb.data]); d=np.linalg.norm(A-base,axis=1)
    print("tonguekey",kb.name,"val",kb.value,"maxmm",round(float(d.max()*1000),2),"meanmm",round(float(d.mean()*1000),2))
# dread weights
h=bpy.data.objects["MARS_LOD2_proper"]
for g in h.vertex_groups:
    ws=[x.weight for v in h.data.vertices for x in v.groups if x.group==g.index]
    print("vg",g.name,"n",len(ws),"max",round(max(ws),3) if ws else 0)
# head cavity faces
cav=[i for i,m in enumerate(h.data.materials) if m and 'CAVITY' in m.name]
print("cavity faces",sum(1 for p in h.data.polygons if p.material_index in cav))
# armature bones head/tail
arm=bpy.data.objects["MARS_rig_v2"]
for b in arm.data.bones: print("bone",b.name,np.round(b.head_local,3),np.round(b.tail_local,3),"parent",b.parent.name if b.parent else None)
