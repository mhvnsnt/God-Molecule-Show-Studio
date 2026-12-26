import bpy, json, re
keys=["carotid","cerebral","vertebral","basilar","willis","sinus","jugular","meningeal","ophthalmic","communicating","choroid","brain","cerebellum","thalamus","hippocampus","amygdala","hypothalamus","pituitary","pineal","ventricle","corpus callosum","pons","medulla","midbrain","dura","pia","arachnoid","falx","tentorium","skull","frontal bone","parietal","temporal bone","occipital bone","sphenoid","ethmoid"]
out=[]
for o in bpy.data.objects:
    n=o.name.lower()
    if any(k in n for k in keys):
        try:
            bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
            mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
        except Exception:
            mn=mx=[0,0,0]
        out.append({"name":o.name,"type":o.type,"verts":len(o.data.vertices) if o.type=='MESH' else 0,"min":[round(x,3) for x in mn],"max":[round(x,3) for x in mx],"collections":[c.name for c in o.users_collection]})
print("TOTAL_OBJECTS",len(bpy.data.objects),"MATCHED",len(out))
for r in out: print(json.dumps(r))
json.dump(out,open("/tmp/zanat/matched.json","w"),indent=1)
