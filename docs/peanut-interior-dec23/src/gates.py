import bpy, numpy as np, json, math
from mathutils import kdtree
OUT='/home/hatch/workspace/god-molecule-interior-dec23'
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
def eval_co(name,step=1):
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ev=bpy.data.objects[name].evaluated_get(dg)
    n=len(ev.data.vertices); c=np.empty(n*3); ev.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)
    M=np.array(ev.matrix_world); return (c@M[:3,:3].T+M[:3,3])[::step]
def tree(pts):
    kd=kdtree.KDTree(len(pts))
    for i,p in enumerate(pts): kd.insert(p,i)
    kd.balance(); return kd
def min_d(a,b):
    kd=tree(b); return min(kd.find(p)[2] for p in a)
PAL=[(-0.345,-0.242,0.078,0.010),(-0.320,-0.232,0.088,0.020),(-0.280,-0.226,0.090,0.024),
     (-0.240,-0.224,0.088,0.024),(-0.200,-0.226,0.084,0.022),(-0.160,-0.230,0.078,0.018),
     (-0.120,-0.238,0.070,0.012),(-0.090,-0.248,0.062,0.008),(-0.065,-0.258,0.052,0.004)]
def palate_pen(tongue):
    worst=-9
    for x,y,z in tongue:
        if -0.36<y<-0.05:
            ys=np.array([s[0] for s in PAL])
            ze=np.interp(y,ys,[s[1] for s in PAL]); hw=np.interp(y,ys,[s[2] for s in PAL]); va=np.interp(y,ys,[s[3] for s in PAL])
            u=min(abs(x)/hw,1); pz=ze+va*(1-u*u)
            worst=max(worst,z-pz)
    return worst*1000
POSES={
 'rest':{},'AA':{'mouth_AA':1},'OH':{'mouth_OH':1,'jaw_open':0.7},'OO':{'mouth_OO':1,'jaw_open':0.25},
 'MM':{'mouth_MM':1},'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5},
 'jaw1':{'jaw_open':1},'tongue_raise':{'tongue_raise':1,'jaw_open':0.4},
 'tongue_extend':{'tongue_extend':1,'jaw_open':0.5},
 'tongue_bulge':{'tongue_bulge':1,'mouth_AA':0.6},'uvula_sway':{'uvula_sway':1,'mouth_AA':0.9,'jaw_open':0.6},
 'uvula_lift':{'uvula_lift':1,'mouth_AA':0.9,'jaw_open':0.6},
 'blink':{'blink':1},}
_im=bpy.data.objects['Interior_Mouth']
_gi=_im.vertex_groups['uvula_2'].index
UV_IDX=np.array([v.index for v in _im.data.vertices if any(g.group==_gi and g.weight>0.3 for g in v.groups)])
res={}
rest_uvula=None; rest_tongue_tip=None
for name,pose in POSES.items():
    for p in props: ao[p]=float(pose.get(p,0.0))
    ao.update_tag(); bpy.context.view_layer.update()
    bpy.context.evaluated_depsgraph_get().update()
    tongue=eval_co('GNM_Tongue'); teeth=eval_co('GNM_Teeth'); interior=eval_co('Interior_Mouth')
    # uvula verts = interior verts near x0,y~-0.06,z<-0.25 in rest; approx by region each pose
    uv=interior[UV_IDX]
    mask=np.ones(len(interior),bool); mask[UV_IDX]=False; throat=interior[mask&(interior[:,1]>-0.07)]
    skin=eval_co('Peanut',8)
    lip=skin[(np.abs(skin[:,0])<0.13)&(skin[:,2]>-0.36)&(skin[:,2]<-0.17)&(skin[:,1]<-0.28)]
    entry={
      'tongue_palate_pen_mm':round(float(palate_pen(tongue)),2),
      'tongue_teeth_mindist_mm':round(float(min_d(tongue[::2],teeth)*1000),2),
      'uvula_tongue_mindist_mm':round(float(min_d(uv,tongue)*1000),2) if len(uv) else None,
      'uvula_throat_mindist_mm':round(float(min_d(uv,throat)*1000),2) if len(uv) else None,
      'teeth_lip_mindist_mm':round(float(min_d(teeth[::2],lip)*1000),2),
      'tongue_tip_y_mm':round(float(tongue[:,1].min()*1000),1),
      'tongue_top_z_mm':round(float(tongue[:,2].max()*1000),1),
      'uvula_tip':[round(float(v*1000),1) for v in uv[np.argmin(uv[:,2])]] if len(uv) else None}
    if name=='rest': rest_uvula=np.array(entry['uvula_tip']); rest_tongue_tip=entry['tongue_tip_y_mm']
    if entry['uvula_tip'] and rest_uvula is not None:
        entry['uvula_tip_travel_mm']=round(float(np.linalg.norm(np.array(entry['uvula_tip'])-rest_uvula)),1)
    res[name]=entry; print(name,entry,flush=True)
# containment + blink coverage
for p in props: ao[p]=0.0
skin=eval_co('Peanut',2); brain=eval_co('Peanut_Brain',2); skull=eval_co('Peanut_Skull',2)
eyes=np.vstack([eval_co('GNM_Eye_L'),eval_co('GNM_Eye_R')])
ao['blink']=1.0; ao.update_tag(); bpy.context.view_layer.update(); bpy.context.evaluated_depsgraph_get().update(); skin_blink=eval_co('Peanut',2); ao['blink']=0.0; ao.update_tag(); bpy.context.view_layer.update()
# eyelid coverage: skin verts in front of eye centres within eye radius, blink vs rest
cov={}
for label,sk in [('rest',skin),('blink',skin_blink)]:
    cnt=0
    for c in [(0.128,-0.185,0.016),(-0.141,-0.182,0.019)]:
        d=np.linalg.norm(sk-np.array(c),axis=1)
        cnt+=int(((d<0.062)&(sk[:,1]<c[1]-0.01)).sum())
    cov[label]=cnt
res['containment']={
 'skull_to_skin_mindist_mm':round(float(min_d(skull[::2],skin)*1000),2),
 'brain_to_skin_mindist_mm':round(float(min_d(brain[::2],skin)*1000),2),
 'brain_to_skull_mindist_mm':round(float(min_d(brain[::3],skull)*1000),2),
 'brain_to_eyes_mindist_mm':round(float(min_d(brain[::2],eyes)*1000),2),
 'brain_bbox_mm':{'min':[round(float(v*1000)) for v in brain.min(0)],'max':[round(float(v*1000)) for v in brain.max(0)]},
 'skull_bbox_mm':{'min':[round(float(v*1000)) for v in skull.min(0)],'max':[round(float(v*1000)) for v in skull.max(0)]},
 'eyelid_coverage_verts':cov}
json.dump(res,open(f'{OUT}/gates.json','w'),indent=1)
print('GATES DONE',json.dumps(res['containment']))
