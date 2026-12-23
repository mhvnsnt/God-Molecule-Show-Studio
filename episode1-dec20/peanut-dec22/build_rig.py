import bpy, math, os
from mathutils import Vector, Matrix
BASE='/home/hatch/workspace/god-molecule-peanut-dec22'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{BASE}/model/peanut_production.glb')
obj=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
obj.name='Peanut'; obj.data.name='PeanutMesh'
# reorient: forward +X -> -Y (Blender standard), apply
obj.data.transform(Matrix.Rotation(-math.pi/2,4,'Z'))
obj.data.update()
for im in bpy.data.images:
    if im.size[0]>1024: im.scale(1024,1024)
me=obj.data
verts=[v.co.copy() for v in me.vertices]
print('verts',len(verts),'bbox x',min(v.x for v in verts),max(v.x for v in verts),'y',min(v.y for v in verts),max(v.y for v in verts),'z',min(v.z for v in verts),max(v.z for v in verts))
# landmarks (Blender: x side, y depth fwd=-y, z up)
EYE={'L':Vector((0.12,-0.29,0.095)),'R':Vector((-0.12,-0.29,0.095))}
MOUTH_Z=-0.27; MOUTH_Y=-0.36
def smooth(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def gauss(d,s): return math.exp(-(d*d)/(2*s*s))
def front(v): return smooth(-0.12,-0.24,v.y)  # 1 at face front (y negative)
# ---- vertex groups: Head / Jaw ----
vg_head=obj.vertex_groups.new(name='Head'); vg_jaw=obj.vertex_groups.new(name='Jaw')
jaw_w=[]
for i,v in enumerate(verts):
    w=smooth(MOUTH_Z+0.015,MOUTH_Z-0.09,v.z)*smooth(0.16,0.02,abs(v.x))*0.0  # placeholder
    # jaw region: below mouth seam, front half, taper at sides/back
    w=smooth(-0.255,-0.34,v.z)  # increases downward (note a>b smooth handles? (x-a)/(b-a) works)
    w*=smooth(0.30,0.10,abs(v.x)) if abs(v.x)>0.10 else 1.0
    w*=smooth(0.18,-0.05,v.y) if v.y>-0.05 else 1.0
    # chin/jawline strongest, fade near neck bottom sides
    jaw_w.append(max(0.0,min(1.0,w)))
for i,w in enumerate(jaw_w):
    vg_head.add([i],1.0-w,'REPLACE')
    if w>0.001: vg_jaw.add([i],w,'REPLACE')
# ---- armature ----
arm=bpy.data.armatures.new('PeanutArmature')
ao=bpy.data.objects.new('PeanutRig',arm); bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active=ao; ao.select_set(True); obj.select_set(False)
bpy.ops.object.mode_set(mode='EDIT')
root=arm.edit_bones.new('root'); root.head=(0,0,-0.55); root.tail=(0,0,-0.35)
head=arm.edit_bones.new('head'); head.head=(0,0,-0.30); head.tail=(0,0,0.25); head.parent=root
jaw=arm.edit_bones.new('jaw'); jaw.head=(0,0.03,-0.16); jaw.tail=(0,-0.30,-0.34); jaw.parent=head
bpy.ops.object.mode_set(mode='OBJECT')
mod=obj.modifiers.new('Armature','ARMATURE'); mod.object=ao
obj.parent=ao
# ---- per-vertex base color (white eye detection) ----
is_white=[False]*len(verts)
try:
    img=[im for im in bpy.data.images if im.name.startswith('Color')][0]
    W,H=img.size; px=img.pixels[:]
    uv_layer=me.uv_layers.active.data
    seen=set()
    for loop in me.loops:
        vi=loop.vertex_index
        if vi in seen: continue
        seen.add(vi)
        u,vv=uv_layer[loop.index].uv
        x=int((u%1)*(W-1)); y=int((vv%1)*(H-1)); o=(y*W+x)*4
        r,g_,b=px[o],px[o+1],px[o+2]
        if min(r,g_,b)>0.55 and max(r,g_,b)-min(r,g_,b)<0.18: is_white[vi]=True
    print('white verts',sum(is_white))
except Exception as e:
    print('white detect fail',e)
# ---- shape keys ----
obj.shape_key_add(name='Basis')
def add_key(name, fn):
    sk=obj.shape_key_add(name=name)
    for i,v in enumerate(verts):
        d=fn(v,i)
        if d: sk.data[i].co=v+Vector(d)
    sk.value=0.0
    return sk
def blink_fn(side):
    c=EYE[side]; seam=c.z-0.010
    def fn(v,i=None):
        gx=gauss((v.x-c.x)/0.095,1.0)*front(v)
        if gx<0.01: return None
        if (i is not None and is_white[i]) or (((v.x-c.x)/0.072)**2+((v.z-c.z)/0.036)**2<1.0 and v.y<-0.255):
            g=gx*gauss((v.z-c.z)/0.06,1.0)
            return (0,0.060*g,(seam-v.z)*0.75*g)
        lid=gauss((v.z-(c.z+0.022))/0.026,1.0)*gx
        low=gauss((v.z-(c.z-0.045))/0.028,1.0)*gx
        dy=-0.010*lid
        dz=-0.040*lid+0.024*low
        if abs(dy)<0.0005 and abs(dz)<0.0005: return None
        return (0,dy,dz)
    return fn
add_key('blink_L',blink_fn('L')); add_key('blink_R',blink_fn('R'))
def mouth_weight(v,zw=0.075,xw=0.15):
    return gauss(abs(v.z-MOUTH_Z),zw)*gauss(abs(v.x),xw)*front(v)
# jaw/lip parting helpers
def lip_part(v,up,down):
    g=mouth_weight(v)
    if g<0.01: return None
    if v.z>=MOUTH_Z: return (0,0.004*g,up*g)
    return (0,0.004*g,-down*g)
add_key('mouth_AA',lambda v,i=None: lip_part(v,0.016,0.030))
add_key('mouth_OH',lambda v,i=None: (lambda g: (-v.x*0.35*g,-0.020*g,(0.020 if v.z>=MOUTH_Z else -0.026)*g) if g>=0.01 else None)(mouth_weight(v,0.065,0.13)))
add_key('mouth_OO',lambda v,i=None: (lambda g: (-v.x*0.55*g,-0.034*g,(MOUTH_Z-v.z)*0.45*g) if g>=0.01 else None)(mouth_weight(v,0.055,0.11)))
add_key('mouth_EE',lambda v,i=None: (lambda g: (v.x*0.38*g,0.006*g,(MOUTH_Z-v.z)*0.30*g) if g>=0.01 else None)(mouth_weight(v,0.05,0.16)))
add_key('mouth_MM',lambda v,i=None: (lambda g: (0,0.010*g,(MOUTH_Z-v.z)*0.55*g) if g>=0.01 else None)(mouth_weight(v,0.045,0.14)))
add_key('mouth_FV',lambda v,i=None: (lambda g: (0,0.012*g,0.020*g) if (g>=0.01 and v.z<MOUTH_Z) else None)(mouth_weight(v,0.05,0.13)))
def smile_fn(v,i=None):
    # corners up/out, cheeks raise
    corner=gauss(abs(abs(v.x)-0.115),0.045)*gauss(abs(v.z-MOUTH_Z),0.05)*front(v)
    cheek=gauss(abs(abs(v.x)-0.14),0.07)*gauss(abs(v.z+0.16),0.07)*front(v)
    if corner<0.01 and cheek<0.01: return None
    return ((0.018 if v.x>0 else -0.018)*corner,0.004*corner,0.030*corner+0.014*cheek)
add_key('smile',smile_fn)
def frown_fn(v,i=None):
    corner=gauss(abs(abs(v.x)-0.115),0.045)*gauss(abs(v.z-MOUTH_Z),0.05)*front(v)
    if corner<0.01: return None
    return (0,0.002*corner,-0.026*corner)
add_key('frown',frown_fn)
def brow_fn(mode):
    def fn(v,i=None):
        g=0
        for s in ('L','R'):
            c=EYE[s]; dx=(abs(v.x)-abs(c.x))/0.085; dz=(v.z-0.175)/0.045
            g=max(g,gauss(math.sqrt(dx*dx+dz*dz),0.9))
        g*=front(v)
        if g<0.01: return None
        if mode=='raise': return (0,0.004*g,0.034*g)
        return ((-0.016 if v.x>0 else 0.016)*g,0.006*g,-0.028*g)  # furrow down/in
    return fn
add_key('brow_raise',brow_fn('raise')); add_key('brow_furrow',brow_fn('furrow'))
def nose_fn(v,i=None):
    g=gauss(abs(v.x),0.06)*gauss(abs(v.z+0.045),0.05)*front(v)
    if g<0.01: return None
    return (0,0.010*g,0.016*g)
add_key('nose_wrinkle',nose_fn)
def squint_fn(v,i=None):
    g=0
    for s in ('L','R'):
        c=EYE[s]; dx=(v.x-c.x)/0.09; dz=(v.z-(c.z-0.045))/0.04
        g=max(g,gauss(math.sqrt(dx*dx+dz*dz),0.9))
    g*=front(v)
    if g<0.01: return None
    return (0,0.004*g,0.020*g)
add_key('squint',squint_fn)
def cheek_fn(v,i=None):
    g=gauss(abs(abs(v.x)-0.15),0.08)*gauss(abs(v.z+0.14),0.08)*front(v)
    if g<0.01: return None
    return (0,-0.008*g,0.018*g)
add_key('cheek_raise',cheek_fn)
# ---- mouth cavity, teeth, tongue ----
def mat(name,color,rough=0.5,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough
    if emit:
        try:
            bs.inputs['Emission Color'].default_value=(*emit,1); bs.inputs['Emission Strength'].default_value=0.6
        except: pass
    return m
cav_mat=mat('MouthCavity',(0.16,0.015,0.02),0.85)
teeth_mat=mat('Teeth',(0.55,0.53,0.46),0.35)
tongue_mat=mat('Tongue',(0.45,0.10,0.12),0.55)
def ellipsoid(name,loc,scale,material,parent_bone=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    o=bpy.context.active_object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    o.parent=ao
    if parent_bone:
        vg=o.vertex_groups.new(name=parent_bone)
        vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
        m=o.modifiers.new('Armature','ARMATURE'); m.object=ao
    return o
cavity=ellipsoid('MouthCavity',(0,-0.235,MOUTH_Z),(0.115,0.075,0.062),cav_mat,'head')
tongue=ellipsoid('Tongue',(0,-0.28,MOUTH_Z-0.042),(0.062,0.075,0.020),tongue_mat,'jaw')
# teeth arcs: small rounded boxes along arc
def teeth_row(name,z,y0,parent_bone,upper=True):
    objs=[]
    for i in range(10):
        t=(i/9-0.5)*2  # -1..1
        x=t*0.082; y=y0+abs(t)**2*0.045
        bpy.ops.mesh.primitive_cube_add(location=(x,y,z))
        o=bpy.context.active_object; o.name=f'{name}_{i}'
        w=0.0215; h=0.018 if abs(t)<0.5 else 0.014; d=0.010
        o.scale=(w/2,d/2,h/2)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bev=o.modifiers.new('bev','BEVEL'); bev.width=0.004; bev.segments=2
        o.data.materials.append(teeth_mat); objs.append(o)
    # join
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    row=bpy.context.active_object; row.name=name
    row.parent=ao
    vg=row.vertex_groups.new(name=parent_bone)
    vg.add(list(range(len(row.data.vertices))),1.0,'REPLACE')
    m=row.modifiers.new('Armature','ARMATURE'); m.object=ao
    return row
teeth_row('UpperTeeth',MOUTH_Z+0.002,-0.335,'head',True)
teeth_row('LowerTeeth',MOUTH_Z-0.028,-0.332,'jaw',False)
# ---- eyelid shells ----
lid_mat=mat('EyelidGold',(0.42,0.20,0.02),0.38)
lids={}
for side in ('L','R'):
    c=EYE[side]
    lid=ellipsoid(f'Eyelid_{side}',(c.x,-0.292,c.z+0.032),(0.078,0.022,0.052),lid_mat,'head')
    lid.scale=(1,1,0.12); lid.rotation_euler=(0.25,0,0)
    lids[side]=lid
# ---- controllers (custom props + drivers) ----
keys=[k.name for k in me.shape_keys.key_blocks[1:]]
print('shape keys',keys)
ao['blink']=0.0; ao['jaw_open']=0.0
for k in keys: ao[k]=0.0
def drive(target_obj,prop,expr):
    # shape key driver
    sk=me.shape_keys.key_blocks[prop]
    fc=sk.driver_add('value')
    var=fc.driver.variables.new(); var.name='v'; var.type='SINGLE_PROP'
    var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
    fc.driver.expression=expr
for k in keys: drive(obj,k,'v')
# blink master: blink_L/R = max(individual, blink)
for side in ('blink_L','blink_R'):
    sk=me.shape_keys.key_blocks[side]
    # remove existing driver on value
    for fc in list(me.shape_keys.animation_data.drivers):
        if fc.data_path==f'key_blocks["{side}"].value':
            me.shape_keys.animation_data.drivers.remove(fc)
    fc=sk.driver_add('value')
    for nm,prop in [('v',side),('b','blink')]:
        var=fc.driver.variables.new(); var.name=nm; var.type='SINGLE_PROP'
        var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
    fc.driver.expression='v if v>b else b'
# jaw bone driver from jaw_open
pb=ao.pose.bones['jaw']; pb.rotation_mode='XYZ'
fc=pb.driver_add('rotation_euler',0)
var=fc.driver.variables.new(); var.name='v'; var.type='SINGLE_PROP'
var.targets[0].id=ao; var.targets[0].data_path='["jaw_open"]'
fc.driver.expression='v*0.42'  # sign checked in proof render
for side,lid in lids.items():
    for path,idx,expr in [('scale',2,'0.12+0.88*(v if v>b else b)'),('location',2,f"{EYE[side].z+0.032:.4f}-0.070*(v if v>b else b)")]:
        fc=lid.driver_add(path,idx)
        for nm,prop in [('v',f'blink_{side}'),('b','blink')]:
            var=fc.driver.variables.new(); var.name=nm; var.type='SINGLE_PROP'
            var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
        fc.driver.expression=expr
bpy.ops.wm.save_as_mainfile(filepath=f'{BASE}/rig/peanut_rig.blend')
print('SAVED blend')
