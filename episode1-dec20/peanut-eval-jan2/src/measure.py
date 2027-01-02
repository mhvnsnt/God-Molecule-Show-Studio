import bpy, json, collections, math
from mathutils import Vector
skin=bpy.data.objects["Peanut"]; me=skin.data
basis=[v.co.copy() for v in me.vertices]
normals=[v.normal.copy() for v in me.vertices]
adj=[[] for _ in basis]
for e in me.edges:
    a,b=e.vertices; adj[a].append(b); adj[b].append(a)
# dent depth: offset of vert from neighbor centroid along normal (negative = dent inward)
def dent_scan(name, pred):
    rows=[]
    for i,v in enumerate(basis):
        if not pred(v) or not adj[i]: continue
        c=sum((basis[j] for j in adj[i]),Vector())/len(adj[i])
        depth=(v-c).dot(normals[i])  # negative inward
        rows.append((depth,i))
    rows.sort()
    worst=[{"vert":i,"depth_mm":round(d*1000,2),"xyz":[round(x,4) for x in basis[i]]} for d,i in rows[:12]]
    deep=[r for r in rows if r[0]<-0.0015]
    return {"region":name,"verts":len(rows),"deep_gt1.5mm":len(deep),"worst":worst,
      "deep_bbox_mm": [round(min(basis[i].x for d,i in deep)*1000,1),round(max(basis[i].x for d,i in deep)*1000,1),round(min(basis[i].z for d,i in deep)*1000,1),round(max(basis[i].z for d,i in deep)*1000,1)] if deep else None}
out={}
out["dentR_top_lip_side"]=dent_scan("R",lambda v:0.035<v.x<0.16 and -0.27<v.z<-0.16 and v.y<-0.22)
out["dentL_top_lip_side"]=dent_scan("L",lambda v:-0.16<v.x<-0.035 and -0.27<v.z<-0.16 and v.y<-0.22)
out["inner_mouth"]=dent_scan("inner",lambda v:abs(v.x)<0.14 and -0.34<v.z<-0.20 and v.y>-0.30)
# region topology stats
def region_stats(name,pred):
    roi=set(i for i,v in enumerate(basis) if pred(v))
    polys=[p for p in me.polygons if all(v in roi for v in p.vertices)]
    ec=collections.Counter()
    for p in me.polygons:
        vs=list(p.vertices)
        for a,b in zip(vs,vs[1:]+vs[:1]):
            if a in roi and b in roi: ec[tuple(sorted((a,b)))]+=1
    # slivers: tri min angle <10deg or aspect
    sliver=0; tris=0; flipped=0
    for p in polys:
        if len(p.vertices)!=3: continue
        tris+=1
        a,b,c=[basis[v] for v in p.vertices]
        area=((b-a).cross(c-a)).length/2
        longest=max((a-b).length,(b-c).length,(c-a).length)
        if longest>0 and area/(longest*longest)<0.02: sliver+=1
    # weight gradient jaw
    gi=skin.vertex_groups["jaw"].index
    w={}
    for i in roi:
        w[i]=next((g.weight for g in me.vertices[i].groups if g.group==gi),0.0)
    grads=sorted(abs(w[a]-w[b]) for a in roi for b in adj[a] if b in roi and a<b)
    # delta jumps + stretch per pose keys
    def pose(keys):
        d=[Vector() for _ in basis]
        for kn,amt in keys:
            k=me.shape_keys.key_blocks[kn]
            for i in roi: d[i]+=(k.data[i].co-basis[i])*amt
        jumps=[]; ratios=[]
        for a in roi:
            for b in adj[a]:
                if b<=a or b not in roi: continue
                rest=(basis[a]-basis[b]).length
                if rest<1e-7: continue
                ratios.append(((basis[a]+d[a])-(basis[b]+d[b])).length/rest)
                if rest<0.01: jumps.append((d[a]-d[b]).length)
        ratios.sort(); jumps.sort()
        return {"stretch_p95":round(ratios[int(len(ratios)*.95)],3) if ratios else 0,
          "stretch_max":round(max(ratios),2) if ratios else 0,
          "stretch_gt3":sum(r>3 for r in ratios),
          "delta_jump_gt5mm":sum(j>0.005 for j in jumps),
          "delta_jump_max_mm":round(max(jumps)*1000,2) if jumps else 0}
    return {"verts":len(roi),"polys":len(polys),"quads":sum(len(p.vertices)==4 for p in polys),
      "boundary":sum(c==1 for c in ec.values()),"nonmanifold":sum(c>2 for c in ec.values()),
      "tris":tris,"sliver_tris":sliver,"sliver_pct":round(100*sliver/max(tris,1),2),
      "jaw_weight_grad_p95":round(grads[int(len(grads)*.95)],4) if grads else 0,
      "jaw_weight_grad_max":round(max(grads),4) if grads else 0,
      "talk":pose([("jaw_open",.7),("mouth_AA",.8),("smile",.2)]),
      "OO":pose([("jaw_open",.4),("mouth_OO",1.0)]),
      "EE":pose([("mouth_EE",1.0),("smile",.4)])}
out["stats_dentR"]=region_stats("R",lambda v:0.035<v.x<0.16 and -0.27<v.z<-0.16 and v.y<-0.22)
out["stats_dentL"]=region_stats("L",lambda v:-0.16<v.x<-0.035 and -0.27<v.z<-0.16 and v.y<-0.22)
out["stats_inner"]=region_stats("inner",lambda v:abs(v.x)<0.14 and -0.34<v.z<-0.20 and v.y>-0.30)
out["stats_mouthROI"]=region_stats("roi",lambda v:abs(v.x)<0.175 and -0.39<v.z<-0.13 and v.y<-0.15)
# opposite-normal near duplicate pairs mouth ROI (grid hash 1mm)
from collections import defaultdict
grid=defaultdict(list)
roi=[i for i,v in enumerate(basis) if abs(v.x)<0.175 and -0.39<v.z<-0.13]
for p in me.polygons:
    if all(v in set(roi) for v in p.vertices):
        c=p.center; grid[tuple(round(x/0.002) for x in c)].append(p)
pairs=0
for cell,ps in grid.items():
    for i in range(len(ps)):
        for j in range(i+1,len(ps)):
            if (ps[i].center-ps[j].center).length<0.002 and ps[i].normal.dot(ps[j].normal)<-0.5: pairs+=1
out["opposite_normal_pairs_mouth"]=pairs
# sock/skin closest distance inner region sample
sock=bpy.data.objects["GNM_MouthSock"]
import mathutils
bvh=mathutils.bvhtree.BVHTree.FromPolygons([v.co[:] for v in sock.data.vertices],[p.vertices[:] for p in sock.data.polygons])
dists=[]
for i,v in enumerate(basis):
    if abs(v.x)<0.14 and -0.34<v.z<-0.20:
        loc,n,idx,dist=bvh.find_nearest(v)
        if dist is not None: dists.append(dist)
dists.sort()
out["skin_to_sock_mm"]={"min":round(dists[0]*1000,2),"p5":round(dists[len(dists)//20]*1000,2),"median":round(dists[len(dists)//2]*1000,2),"verts_lt1mm":sum(d<0.001 for d in dists),"sampled":len(dists)}
print("MEASURE_JSON_START"); print(json.dumps(out,indent=1)); print("MEASURE_JSON_END")
