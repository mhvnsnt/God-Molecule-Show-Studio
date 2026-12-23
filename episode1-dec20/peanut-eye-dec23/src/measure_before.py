import bpy, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend')
dg=bpy.context.evaluated_depsgraph_get()
trees={}
for name in ['Peanut','GNM_Eye_L','GNM_Eye_R']:
    o=bpy.data.objects[name]; eo=o.evaluated_get(dg)
    me=eo.to_mesh()
    verts=[eo.matrix_world@v.co for v in me.vertices]
    polys=[tuple(p.vertices) for p in me.polygons]
    trees[name]=(BVHTree.FromPolygons(verts,polys),verts,polys)
    print(name,len(verts),len(polys))
# eye centers from bbox
centers={}
for name in ['GNM_Eye_L','GNM_Eye_R']:
    vs=trees[name][1]
    centers[name]=Vector(((min(v.x for v in vs)+max(v.x for v in vs))/2,(min(v.y for v in vs)+max(v.y for v in vs))/2,(min(v.z for v in vs)+max(v.z for v in vs))/2))
    print('CENTER',name,[round(v,4) for v in centers[name]],'size',[round(max(v[i] for v in vs)-min(v[i] for v in vs),4) for i in range(3)])

def cast(origin,direction):
    best=None
    for name,(t,vs,ps) in trees.items():
        loc,norm,idx,dist=t.ray_cast(origin,direction,3.0)
        if loc is not None and (best is None or dist<best[2]):
            best=(name,loc,dist,norm)
    return best

def scan(eye,dirv,up_hint,label,half=0.085,n=171):
    c=centers[eye]; d=Vector(dirv).normalized()  # ray direction (into head)
    u=Vector(up_hint).cross(d).normalized(); v=d.cross(u).normalized()
    origin0=c-d*0.6
    counts={}; gap_pts=[]; skin_front_y=[]
    for i in range(n):
        for j in range(n):
            a=-half+2*half*i/(n-1); b=-half+2*half*j/(n-1)
            o=origin0+u*a+v*b
            hit=cast(o,d)
            if hit is None: k='none'
            else:
                name,loc,dist,norm=hit
                back = norm.dot(d)>0.05
                if name==eye: k='globe'
                elif name=='Peanut': k='skin_backface' if back else 'skin_front'
                else: k='other_eye'
                if k=='skin_backface': gap_pts.append((round(a,4),round(b,4),round(dist,4)))
            counts[k]=counts.get(k,0)+1
    cell=(2*half/(n-1))**2
    print('SCAN',eye,label,counts,'gap_area_mm2',round(counts.get('skin_backface',0)*cell*1e6,1),'none_mm2',round(counts.get('none',0)*cell*1e6,1))
    return counts,gap_pts

results={}
for eye,side in [('GNM_Eye_L',1),('GNM_Eye_R',-1)]:
    for label,dirv,up in [('front',(0,1,0),(0,0,1)),('side_out',( -side,0.25,0),(0,0,1)),('threequarter',( -side*0.55,0.84,0.1),(0,0,1)),('topdown',(0,0.75,-0.66),(0,1,0)),('bottomup',(0,0.75,0.66),(0,-1,0))]:
        counts,gaps=scan(eye,dirv,up,label)
        results[f'{eye}_{label}']={'counts':counts,'gap_sample':gaps[::max(1,len(gaps)//40)][:40]}
json.dump(results,open('/home/hatch/workspace/god-molecule-peanut-eye-dec23/measure_before.json','w'),indent=1)
# skin verts near each eye: distance to center, frontmost skin in annulus; blink displacement
skin=bpy.data.objects['Peanut']
kb=skin.data.shape_keys.key_blocks
import numpy as np
basis=np.array([tuple(v.co) for v in skin.data.vertices])
blinkL=np.array([tuple(v.co) for v in kb['blink_L'].data]); blinkR=np.array([tuple(v.co) for v in kb['blink_R'].data])
for eye,blink in [('GNM_Eye_L',blinkL),('GNM_Eye_R',blinkR)]:
    c=np.array(centers[eye]); d=np.linalg.norm(basis-c,axis=1)
    disp=np.linalg.norm(blink-basis,axis=1)
    lid=(disp>0.005)
    print('LID',eye,'lidverts',int(lid.sum()),'maxdisp_mm',round(float(disp.max())*1000,1))
    if lid.sum():
        lv=basis[lid]
        print(' LID bbox min',np.round(lv.min(0),4),'max',np.round(lv.max(0),4))
    near=d<0.11
    nv=basis[near]
    print(' SKIN near<110mm',int(near.sum()),'frontmost y',round(float(nv[:,1].min()),4))
    # skin verts in front hemisphere of globe center within radius bands: min y per radial (xz) band
    r=np.linalg.norm(basis[:,[0,2]]-c[[0,2]],axis=1)
    for lo,hi in [(0,0.02),(0.02,0.035),(0.035,0.05),(0.05,0.065),(0.065,0.08),(0.08,0.10)]:
        m=(r>=lo)&(r<hi)&(basis[:,1]<c[1]+0.02)
        if m.sum(): print(f'  band {lo}-{hi} n={int(m.sum())} skin_y min {basis[m,1].min():.4f} p5 {np.percentile(basis[m,1],5):.4f} median {np.median(basis[m,1]):.4f}')
