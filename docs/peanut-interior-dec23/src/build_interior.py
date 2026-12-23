import bpy, numpy as np, json, math, os
from mathutils import kdtree
OUT='/home/hatch/workspace/god-molecule-interior-dec23'
ao=bpy.data.objects['PeanutRig']
report={}

def mat(name,color,rough=0.55,alpha=1.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True; bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    if 'Subsurface Weight' in bs.inputs: bs.inputs['Subsurface Weight'].default_value=0.35
    if alpha<1:
        bs.inputs['Alpha'].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
    return m
MATS={'palate':mat('Interior_Palate',(0.62,0.22,0.20),0.5),
 'throat':mat('Interior_Throat',(0.38,0.08,0.09),0.65),
 'cheek':mat('Interior_Cheek',(0.42,0.13,0.12),0.6),
 'uvula':mat('Interior_Uvula',(0.70,0.28,0.26),0.45),
 'floor':mat('Interior_Floor',(0.55,0.18,0.17),0.6),
 'root':mat('Interior_TongueRoot',(0.66,0.30,0.30),0.5)}
MATLIST=list(MATS.values()); MATIDX={k:i for i,k in enumerate(MATS)}

verts=[]; faces=[]; fmat=[]; weights=[]  # weights: dict group->w
def add_grid(grid,matname,wfun,flip=False):
    # grid: list of rows, each row list of (x,y,z)
    base=len(verts); R=len(grid); C=len(grid[0])
    for i,row in enumerate(grid):
        for j,p in enumerate(row):
            verts.append(p); weights.append(wfun(i/(R-1),j/(C-1),p))
    for i in range(R-1):
        for j in range(C-1):
            a=base+i*C+j; b=a+1; c=a+C; d=c+1
            faces.append((a,c,d,b) if flip else (a,b,d,c)); fmat.append(MATIDX[matname])
def smooth(t): return t*t*(3-2*t)

# ---- Palate (hard -> soft), sections measured from teeth/gums bbox ----
PAL=[(-0.345,-0.242,0.078,0.010),(-0.320,-0.232,0.088,0.020),(-0.280,-0.226,0.090,0.024),
     (-0.240,-0.224,0.088,0.024),(-0.200,-0.226,0.084,0.022),(-0.160,-0.230,0.078,0.018),
     (-0.120,-0.238,0.070,0.012),(-0.090,-0.248,0.062,0.008),(-0.065,-0.258,0.052,0.004)]
def palate_z(x,y):
    ys=np.array([s[0] for s in PAL]); ze=np.interp(y,ys,[s[1] for s in PAL])
    hw=np.interp(y,ys,[s[2] for s in PAL]); va=np.interp(y,ys,[s[3] for s in PAL])
    u=min(abs(x)/max(hw,1e-6),1.0); return ze+va*(1-u*u)
grid=[]
for (y,ze,hw,va) in PAL:
    row=[]
    for j in range(17):
        u=-1+2*j/16; row.append((u*hw,y,ze+va*(1-u*u)))
    grid.append(row)
add_grid(grid,'palate',lambda i,j,p:{'head':1.0},flip=True)

# ---- Inner cheeks (close mouth-corner gap) ----
for sign in (1,-1):
    grid=[]
    for i in range(13):  # front -> back
        t=i/12; y=-0.312+0.242*t
        hw=0.066+0.042*smooth(min(t*2.2,1.0))-0.030*smooth(max(0,(t-0.7)/0.3))
        ztop=-0.218-0.024*t; zbot=-0.338+0.010*t
        row=[]
        for j in range(9):
            v=j/8; z=ztop+(zbot-ztop)*v
            x=sign*(hw+0.006*math.sin(math.pi*v))
            row.append((x,y,z))
        grid.append(row)
    add_grid(grid,'cheek',lambda i,j,p:{'head':1-smooth(j),'jaw':smooth(j)},flip=(sign<0))

# ---- Floor of mouth ----
grid=[]
for i in range(11):
    t=i/10; y=-0.300+0.260*t; hw=0.062+0.010*t; zc=-0.340+0.010*t
    row=[(( -1+2*j/12)*hw,y,zc-0.006*(1-(-1+2*j/12)**2)) for j in range(13)]
    grid.append(row)
add_grid(grid,'floor',lambda i,j,p:{'jaw':0.85-0.55*i,'head':0.15+0.55*i})

# ---- Pharynx / throat tube ----
grid=[]
for i in range(15):
    t=i/14; z=-0.155-0.300*t; cy=-0.008+0.028*t
    rx=0.074-0.010*t; ry=0.054-0.006*t
    row=[]
    for j in range(25):
        a=2*math.pi*j/24; row.append((rx*math.cos(a),cy+ry*math.sin(a),z))
    grid.append(row)
add_grid(grid,'throat',lambda i,j,p:{'head':1.0},flip=True)
# throat cap (bottom disc)
base=len(verts); verts.append((0,0.020,-0.455)); weights.append({'head':1.0})
ring_start=base-25
for j in range(24):
    faces.append((base,ring_start+j,ring_start+j+1)); fmat.append(MATIDX['throat'])

# ---- Palatoglossal arches (pillars) ----
for sign in (1,-1):
    grid=[]
    for i in range(9):
        t=i/8
        cx=sign*(0.056-0.006*t); cy=-0.075-0.055*t; cz=-0.255-0.075*t
        row=[]
        for j in range(9):
            a=2*math.pi*j/8; r=0.011
            row.append((cx+r*math.cos(a),cy+r*math.sin(a),cz))
        grid.append(row)
    add_grid(grid,'cheek',lambda i,j,p:{'head':1-smooth(i),'jaw':smooth(i)})

# ---- Tongue root + epiglottis flap ----
grid=[]
prof=[(-0.175,-0.312),(-0.140,-0.330),(-0.105,-0.345),(-0.075,-0.340),(-0.058,-0.318),(-0.052,-0.298)]
for i,(y,zc) in enumerate(prof):
    hw=0.046-0.008*i/5
    row=[((-1+2*j/10)*hw,y,zc+0.008*(1-(-1+2*j/10)**2)) for j in range(11)]
    grid.append(row)
add_grid(grid,'root',lambda i,j,p:{'jaw':0.9-0.8*i,'head':0.1+0.8*i},flip=True)

# ---- Uvula (lathe) ----
UV_TOP=(0.0,-0.062,-0.254); UV_LEN=0.052
grid=[]
for i,(t,r) in enumerate([(0,0.015),(0.2,0.017),(0.45,0.015),(0.7,0.011),(0.88,0.006),(1.0,0.0015)]):
    cy=UV_TOP[1]+0.006*t; cz=UV_TOP[2]-UV_LEN*t
    row=[]
    for j in range(17):
        a=2*math.pi*j/16; row.append((r*math.cos(a),cy+r*0.8*math.sin(a),cz))
    grid.append(row)
uv_base=len(verts)
add_grid(grid,'uvula',lambda i,j,p:{'uvula_1':1-smooth(i),'uvula_2':smooth(i)},flip=True)
report['interior_verts']=len(verts); report['interior_faces']=len(faces)

me=bpy.data.meshes.new('Interior_Mouth_Mesh')
me.from_pydata(verts,[],faces); me.update()
for m in MATLIST: me.materials.append(m)
for poly,mi in zip(me.polygons,fmat): poly.material_index=mi; poly.use_smooth=True
interior=bpy.data.objects.new('Interior_Mouth',me)
bpy.context.scene.collection.objects.link(interior)
interior.parent=ao
for gname in ('head','jaw','uvula_1','uvula_2'): interior.vertex_groups.new(name=gname)
for idx,w in enumerate(weights):
    for g,val in w.items():
        if val>0.001: interior.vertex_groups[g].add([idx],val,'REPLACE')
mod=interior.modifiers.new('Armature','ARMATURE'); mod.object=ao
wn=interior.modifiers.new('WeightedNormal','WEIGHTED_NORMAL')

# ---- Uvula bones ----
bpy.context.view_layer.objects.active=ao
bpy.ops.object.mode_set(mode='EDIT')
eb=ao.data.edit_bones
for name,head,tail,parent in [('uvula_1',UV_TOP,(0,-0.058,-0.284),'head'),
                              ('uvula_2',(0,-0.058,-0.284),(0,-0.055,-0.308),'uvula_1')]:
    if name in eb: eb.remove(eb[name])
    b=eb.new(name); b.head=head; b.tail=tail; b.parent=eb[parent]; b.use_connect=(parent!='head')
bpy.ops.object.mode_set(mode='OBJECT')

# props + drivers helper
def add_prop(name,lo=-1.0,hi=1.0):
    if name not in ao: ao[name]=0.0
    ao.id_properties_ui(name).update(min=lo,max=hi,soft_min=lo,soft_max=hi)
def drive_key(obj,keyname,prop,expr='v'):
    kb=obj.data.shape_keys.key_blocks[keyname]
    kb.driver_remove('value')
    fc=kb.driver_add('value'); d=fc.driver; d.type='SCRIPTED'; d.expression=expr
    v=d.variables.new(); v.name='v'; v.type='SINGLE_PROP'
    v.targets[0].id=ao; v.targets[0].data_path=f'["{prop}"]'

# calibrate uvula bone axes by measurement: rotate each euler axis, watch tip
def tip_pos():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ev=interior.evaluated_get(dg)
    co=np.empty(len(ev.data.vertices)*3); ev.data.vertices.foreach_get('co',co)
    co=co.reshape(-1,3); M=np.array(ev.matrix_world); w=co@M[:3,:3].T+M[:3,3]
    return w[uv_base:].mean(0), w[uv_base:][np.argmin(w[uv_base:,2])]
rest_tip=tip_pos()[1]
axes={}
for bone in ('uvula_1','uvula_2'):
    pb=ao.pose.bones[bone]; pb.rotation_mode='XYZ'
    best={}
    for ax in range(3):
        e=[0,0,0]; e[ax]=0.5; pb.rotation_euler=e
        d=tip_pos()[1]-rest_tip; best[ax]=d
        pb.rotation_euler=(0,0,0)
    axes[bone]={str(k):[round(float(x),4) for x in v] for k,v in best.items()}
report['uvula_axis_calibration_mm']={b:{k:[round(x*1000,1) for x in v] for k,v in d.items()} for b,d in axes.items()}
# choose axis with max |x| for sway, max |y|+|z| lift for swallow on uvula_1
def pick(bone,score):
    return max(range(3),key=lambda ax:score(np.array(axes[bone][str(ax)])))
sway_ax=pick('uvula_1',lambda d:abs(d[0])); lift_ax=pick('uvula_1',lambda d:abs(d[1])+abs(d[2]) if abs(d[0])<0.01 else -1)
sway_sign=1 if axes['uvula_1'][str(sway_ax)][0]>0 else -1
for prop in ('uvula_sway','uvula_lift','brain_pulse'): add_prop(prop)
# drivers: sway rotates uvula_1+2 (secondary lag via smaller coef), lift rotates uvula_1
for bone,coef in [('uvula_1',0.55),('uvula_2',0.45)]:
    pb=ao.pose.bones[bone]
    fc=pb.driver_add('rotation_euler',sway_ax); d=fc.driver; d.type='SCRIPTED'
    d.expression=f'{coef*sway_sign:.3f}*v'
    v=d.variables.new(); v.name='v'; v.type='SINGLE_PROP'; v.targets[0].id=ao; v.targets[0].data_path='["uvula_sway"]'
pb=ao.pose.bones['uvula_1']
fc=pb.driver_add('rotation_euler',lift_ax); d=fc.driver; d.type='SCRIPTED'; d.expression='0.7*v'
v=d.variables.new(); v.name='v'; v.type='SINGLE_PROP'; v.targets[0].id=ao; v.targets[0].data_path='["uvula_lift"]'
report['uvula_sway_axis']=sway_ax; report['uvula_lift_axis']=lift_ax

# ---- Tongue: measured shrink + speech morphs with palate collision clamp ----
tongue=bpy.data.objects['GNM_Tongue']
if not tongue.data.shape_keys: tongue.shape_key_add(name='Basis')
basis=tongue.data.shape_keys.key_blocks['Basis']
n=len(tongue.data.vertices); co=np.empty(n*3); basis.data.foreach_get('co',co); co=co.reshape(-1,3)
center=np.array([0.0,-0.205,-0.314])
shrunk=center+(co-center)*np.array([0.90,0.96,0.85])
# update basis + all existing keys by same shrink about center (keeps their deltas scaled)
for kb in tongue.data.shape_keys.key_blocks:
    kc=np.empty(n*3); kb.data.foreach_get('co',kc); kc=kc.reshape(-1,3)
    kc=center+(kc-center)*np.array([0.90,0.96,0.85])
    kb.data.foreach_set('co',kc.ravel())
co=shrunk
s=np.clip((co[:,1]+0.268)/0.106,0,1)      # 0 tip -> 1 root
zn=np.clip((co[:,2]+0.331)/0.035,0,1)
def clamp_pen(p):
    p=p.copy()
    for i in range(len(p)):
        if -0.36<p[i,1]<-0.05:
            pz=palate_z(p[i,0],p[i,1])-0.004
            if p[i,2]>pz: p[i,2]=pz
        p[i,0]=np.clip(p[i,0],-0.052,0.052); p[i,2]=max(p[i,2],-0.362)
    return p
tongue_keys={}
d=np.zeros_like(co); d[:,2]=0.058*np.sin(np.pi*np.clip(s*1.12,0,1))**0.8*(0.35+0.65*zn); d[:,0]=-0.08*co[:,0]
tongue_keys['tongue_raise']=d
d=np.zeros_like(co); d[:,2]=0.052*np.exp(-(s/0.30)**2)*(0.4+0.6*zn); d[:,1]=0.034*np.exp(-(s/0.32)**2)
tongue_keys['tongue_curl']=d
d=np.zeros_like(co); d[:,1]=-0.058*(1-s)**1.5; d[:,2]=-0.014*(1-s); d[:,0]=-0.20*(1-s)*co[:,0]
tongue_keys['tongue_extend']=d
d=np.zeros_like(co); d[:,2]=0.046*np.exp(-((s-0.82)/0.24)**2)*(0.4+0.6*zn); d[:,1]=0.012*np.exp(-((s-0.82)/0.24)**2)
tongue_keys['tongue_bulge']=d
d=np.zeros_like(co); d[:,2]=-0.015*np.exp(-(co[:,0]/0.016)**2)*np.sin(np.pi*s)+0.007*np.abs(co[:,0])/0.035*np.sin(np.pi*s)
tongue_keys['tongue_groove']=d
d=np.zeros_like(co); d[:,0]=-0.28*co[:,0]; d[:,2]=0.010*np.sin(np.pi*s)
tongue_keys['tongue_narrow']=d
for name,delta in tongue_keys.items():
    if name in tongue.data.shape_keys.key_blocks:
        tongue.shape_key_remove(tongue.data.shape_keys.key_blocks[name])
    kb=tongue.shape_key_add(name=name)
    kb.data.foreach_set('co',clamp_pen(co+delta).ravel())
    add_prop(name,0.0,1.0); drive_key(tongue,name,name)
report['tongue_keys']=list(tongue_keys)

# ---- Brain + skull from BodyParts3D obj (CC BY-SA 2.1 Japan) ----
before=set(bpy.data.objects)
bpy.ops.wm.obj_import(filepath='/home/hatch/workspace/god-molecule-wave5-gnm/data/interior_skull_brain.obj')
imported_names=[o.name for o in bpy.data.objects if o not in before]
def join_group(prefix,newname,material,decimate_ratio):
    objs=[bpy.data.objects[nm] for nm in imported_names if nm.startswith(prefix) and nm in bpy.data.objects]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=newname
    o.data.materials.clear(); o.data.materials.append(material)
    if decimate_ratio<1:
        m=o.modifiers.new('Decimate','DECIMATE'); m.ratio=decimate_ratio
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth=True
    return o
brain=join_group('brain_','Peanut_Brain',mat('Brain_Pink',(0.85,0.45,0.48),0.42),0.30)
skull=join_group('skull_','Peanut_Skull',mat('Skull_Bone',(0.82,0.76,0.64),0.6),0.55)
for nm in imported_names:
    if nm in bpy.data.objects and bpy.data.objects[nm] not in (brain,skull):
        bpy.data.objects.remove(bpy.data.objects[nm],do_unlink=True)

def world_co(o):
    n=len(o.data.vertices); c=np.empty(n*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)
    M=np.array(o.matrix_world); return c@M[:3,:3].T+M[:3,3]
# obj frame: x lateral, y depth (back +), z up; centre brain/skull jointly
bc=world_co(brain); sc_=world_co(skull)
src_center=(np.vstack([bc,sc_]).min(0)+np.vstack([bc,sc_]).max(0))/2
skin=bpy.data.objects['Peanut']; skin_w=world_co(skin)[::4]
kd=kdtree.KDTree(len(skin_w))
for i,p in enumerate(skin_w): kd.insert(p,i)
kd.balance()
eye_w=np.vstack([world_co(bpy.data.objects['GNM_Eye_L']),world_co(bpy.data.objects['GNM_Eye_R'])])
kde=kdtree.KDTree(len(eye_w))
for i,p in enumerate(eye_w): kde.insert(p,i)
kde.balance()
def min_dist(pts,tree):
    return min(tree.find(p)[2] for p in pts[::max(1,len(pts)//3000)])
best=None
for scale in np.arange(2.4,3.61,0.1):
    for cy in (0.04,0.07,0.10):
        for cz in (0.15,0.18,0.21):
            tgt=np.array([0.0,cy,cz])
            bpts=(bc-src_center)*scale+tgt; spts=(sc_-src_center)*scale+tgt
            d_skin=min_dist(spts,kd); d_eye=min_dist(bpts,kde)
            d_mouth=min(np.linalg.norm(bpts-np.array([0,-0.25,-0.26]),axis=1))
            ok=d_skin>=0.012 and d_eye>=0.006
            score=scale if ok else -1
            if best is None or score>best[0]:
                best=(score,round(float(scale),2),cy,cz,round(float(d_skin*1000),1),round(float(d_eye*1000),1),round(float(d_mouth*1000),1))
_,scale,cy,cz,d_skin,d_eye,d_mouth=best
report['brain_skull_fit']={'scale':scale,'center':[0,cy,cz],'skull_to_skin_min_mm':d_skin,
 'brain_to_eye_min_mm':d_eye,'brain_to_mouth_center_mm':d_mouth,'src_center':src_center.round(3).tolist()}
tgt=np.array([0.0,cy,cz])
for o in (brain,skull):
    n=len(o.data.vertices); c=np.empty(n*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)
    # imported obj verts already world-ish (identity transform assumed; verify via matrix)
    M=np.array(o.matrix_world); w=c@M[:3,:3].T+M[:3,3]
    w=(w-src_center)*scale+tgt
    o.matrix_world=np.eye(4).tolist() if False else o.matrix_world
    o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1)
    o.data.vertices.foreach_set('co',w.ravel()); o.data.update()
    o.parent=ao
    vg=o.vertex_groups.new(name='head'); vg.add(list(range(n)),1.0,'REPLACE')
    mod=o.modifiers.new('Armature','ARMATURE'); mod.object=ao
    report[o.name+'_verts']=n
# brain pulse shape key (1.6% swell about centre)
brain.shape_key_add(name='Basis')
kb=brain.shape_key_add(name='brain_pulse')
n=len(brain.data.vertices); c=np.empty(n*3); brain.data.vertices.foreach_get('co',c); c=c.reshape(-1,3)
kb.data.foreach_set('co',(tgt+(c-tgt)*1.016).ravel())
drive_key(brain,'brain_pulse','brain_pulse')

# ghost skin for x-ray proof (decimated duplicate, hidden by default)
bpy.ops.object.select_all(action='DESELECT')
skin.select_set(True); bpy.context.view_layer.objects.active=skin
bpy.ops.object.duplicate()
ghost=bpy.context.view_layer.objects.active; ghost.name='Peanut_SkinGhost_Xray'
ghost.data=ghost.data.copy()
ghost.data.materials.clear(); ghost.data.materials.append(mat('Skin_Ghost',(0.95,0.75,0.45),0.3,alpha=0.16))
# strip shape keys on ghost (rest shell only)
if ghost.data.shape_keys:
    for kb in list(ghost.data.shape_keys.key_blocks)[1:]: ghost.shape_key_remove(kb)
    ghost.shape_key_remove(ghost.data.shape_keys.key_blocks[0])
for mm in list(ghost.modifiers): ghost.modifiers.remove(mm)
m=ghost.modifiers.new('Decimate','DECIMATE'); m.ratio=0.12
bpy.context.view_layer.objects.active=ghost
try: bpy.ops.object.modifier_apply(modifier=m.name)
except Exception as e: report['ghost_decimate_error']=str(e)
ghost.hide_render=True; ghost.hide_viewport=True
report['ghost_verts']=len(ghost.data.vertices)

ao['interior']='palate/pharynx/uvula/tongue-morphs/inner-cheeks Dec23 lane5; brain+skull BodyParts3D CC BY-SA'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_interior_rig.blend')
json.dump(report,open(f'{OUT}/build_report.json','w'),indent=1)
print('BUILD DONE',json.dumps(report))
