import bpy
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                t=n.inputs.get('Transmission Weight')
                if t and t.default_value>0: print("TRANSMISSION",m.name,t.default_value)
print("images",[(i.name,i.size[0],i.size[1]) for i in bpy.data.images])
print("meshes",len(bpy.data.meshes),"verts",sum(len(m.vertices) for m in bpy.data.meshes))
