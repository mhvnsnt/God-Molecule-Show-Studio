import bpy, re, json
print("OBJECTS", len(bpy.data.objects))
keys=["brain","cerebr","cerebell","skull","cranium","frontal bone","parietal","temporal bone","occipital","sphenoid","ethmoid","mandible","maxilla","zygomatic","nasal bone","hair","scalp","dura","mening","ventricle","thalamus","hippocamp","amygdala","corpus callosum","brainstem","pons","medulla"]
out=[]
for o in bpy.data.objects:
    n=o.name.lower()
    if any(k in n for k in keys):
        out.append((o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0, [round(x,3) for x in o.dimensions], [round(x,3) for x in o.matrix_world.translation]))
for r in out: print(r)
print("MATCHES",len(out))
# collections
for c in bpy.data.collections:
    if any(k in c.name.lower() for k in ["brain","skull","skeleton","nervous","head"]):
        print("COLLECTION",c.name,len(c.objects),len(c.children))
