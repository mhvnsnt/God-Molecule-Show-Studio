import bpy, json, sys, collections, math, hashlib, struct
ROI=lambda v: abs(v.x)<0.175 and -0.39<v.z<-0.13 and v.y<-0.15
skin=bpy.data.objects["Peanut"]; basis=[v.co.copy() for v in skin.data.vertices]
roi=set(i for i,v in enumerate(basis) if ROI(v))
polys=[p for p in skin.data.polygons if all(v in roi for v in p.vertices)]
quads=sum(1 for p in polys if len(p.vertices)==4)
# boundary/nonmanifold ROI edges
ec=collections.Counter()
for p in skin.data.polygons:
    vs=list(p.vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]):
        if a in roi and b in roi: ec[tuple(sorted((a,b)))]+=1
boundary=sum(1 for c in ec.values() if c==1); nonman=sum(1 for c in ec.values() if c>2)
# delta jumps talk key combo approx jaw+AA keys
def jumps(keyname):
    k=skin.data.shape_keys.key_blocks[keyname]; d=[k.data[i].co-basis[i] for i in range(len(basis))]
    n=0; mx=0
    for e in skin.data.edges:
        a,b=e.vertices
        if a in roi and b in roi and (basis[a]-basis[b]).length<0.01:
            j=(d[a]-d[b]).length; mx=max(mx,j); n+= j>0.005
    return n,round(mx*1000,2)
# stretch talk: basis+ jaw_open+mouth_AA deltas
from mathutils import Vector
d=[Vector() for _ in basis]
for kn in ["jaw_open","mouth_AA"]:
    k=skin.data.shape_keys.key_blocks[kn]
    for i in range(len(basis)): d[i]+=k.data[i].co-basis[i]
ratios=[]
for e in skin.data.edges:
    a,b=e.vertices
    if a in roi and b in roi:
        rest=(basis[a]-basis[b]).length
        if rest>1e-6: ratios.append(((basis[a]+d[a])-(basis[b]+d[b])).length/rest)
ratios.sort(); p95=ratios[int(len(ratios)*0.95)] if ratios else 0
def gnm():
    h={}
    for o in bpy.data.objects:
        if o.name.startswith("GNM_"):
            data=b"".join(struct.pack("<3f",*v.co) for v in o.data.vertices)
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks: data+=b"".join(struct.pack("<3f",*p.co) for p in k.data)
            h[o.name]=hashlib.sha256(data).hexdigest()[:16]
    return h
print(json.dumps({"verts":len(basis),"roi_verts":len(roi),"roi_polys":len(polys),"roi_quads":quads,"roi_quad_pct":round(100*quads/max(len(polys),1),2),"boundary_roi":boundary,"nonmanifold_roi":nonman,"delta_jump_AA":jumps("mouth_AA"),"stretch_talk_p95":round(p95,3),"stretch_max":round(max(ratios),2) if ratios else 0,"gnm":gnm()}))
