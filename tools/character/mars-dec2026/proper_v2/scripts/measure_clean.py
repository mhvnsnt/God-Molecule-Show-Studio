import bpy, bmesh, json, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/MARS_LOD2_proper.blend")
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
print("OBJ", o.name, "verts", len(o.data.vertices), "faces", len(o.data.polygons))
print("materials", [m.name for m in o.data.materials], "uv layers", [u.name for u in o.data.uv_layers])
me=o.data; bm=bmesh.new(); bm.from_mesh(me)
print("boundary", sum(1 for e in bm.edges if e.is_boundary), "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold))
bm.free()
# nearest verts to measured points on clean head (use KDTree)
import mathutils
kd=mathutils.kdtree.KDTree(len(me.vertices))
for i,v in enumerate(me.vertices): kd.insert(v.co,i)
kd.balance()
pts={
 "mouth_centre":(-0.036,-0.432,0.237),"mouth_Lcorner":(-0.145,-0.393,0.205),"mouth_Rcorner":(0.089,-0.393,0.223),
 "eye_negX_centre":(-0.157,-0.255,0.427),"eye_posX_centre":(0.102,-0.253,0.448),
 "eye_negX_top":(-0.152,-0.255,0.444),"eye_negX_bot":(-0.152,-0.268,0.422),
 "eye_posX_top":(0.102,-0.256,0.458),"eye_posX_bot":(0.100,-0.264,0.440),
 "chin":(-0.026,-0.462,0.032),"nose_tip":(-0.045,-0.400,0.351),"forehead":(-0.033,-0.231,0.609),
 "top_dread":(0.0,-0.05,0.84),"back_head":(0.0,0.48,0.42),"left_dread":(-0.45,0.0,0.5),"right_dread":(0.45,0.0,0.5),
}
for k,p in pts.items():
    co,idx,dist=kd.find(Vector(p))
    print(f"{k}: nearest vert {idx} at {[round(v,4) for v in co]} dist {dist*1000:.1f}mm")
# vertex counts by region (for hair / jaw weighting design)
V=[v.co for v in me.vertices]
def cnt(pred): return sum(1 for v in V if pred(v))
print("verts z>0.60 (dread top):", cnt(lambda v: v.z>0.60))
print("verts z>0.55:", cnt(lambda v: v.z>0.55))
print("verts |x|>0.35 and z>0.30 (side dreads):", cnt(lambda v: abs(v.x)>0.35 and v.z>0.30))
print("verts y>0.20 (back of head):", cnt(lambda v: v.y>0.20))
print("verts z<0.20 (chin/jaw zone):", cnt(lambda v: v.z<0.20))
print("verts z<0.24 and y<-0.35 (lower face front):", cnt(lambda v: v.z<0.24 and v.y<-0.35))
# mouth region: verts within 30mm of mouth centre, front surface y<-0.38
print("verts near mouth (within 0.04 of centre):", cnt(lambda v: (v-Vector((-0.036,-0.432,0.237))).length<0.04))
# eye region counts
print("verts near negX eye (within 0.04):", cnt(lambda v: (v-Vector((-0.157,-0.255,0.427))).length<0.04))
print("verts near posX eye (within 0.04):", cnt(lambda v: (v-Vector((0.102,-0.253,0.448))).length<0.04))
# edge length stats near mouth (mesh density at cut site)
import statistics
els=[]
for e in me.edges:
    a=me.vertices[e.vertices[0]].co; b=me.vertices[e.vertices[1]].co
    if (a-Vector((-0.036,-0.432,0.237))).length<0.06: els.append((a-b).length)
print("mouth-zone edges:", len(els), "mean len mm", round(statistics.mean(els)*1000,2) if els else None, "max", round(max(els)*1000,2) if els else None)
