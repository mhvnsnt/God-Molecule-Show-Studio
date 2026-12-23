import bpy, numpy as np, os, json
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
s=np.load(f'{OUT}/solve.npz')
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-mouth-dec23/rig/peanut_mouth_rig.blend')
def set_co(obj,co,kb=None):
    dst=obj.data.shape_keys.key_blocks[kb].data if kb else obj.data.vertices
    dst.foreach_set('co',co.astype(np.float32).ravel())
def set_weights(obj,wjaw):
    for gname,w in [('head',1-wjaw),('jaw',wjaw)]:
        if gname not in obj.vertex_groups: obj.vertex_groups.new(name=gname)
        vg=obj.vertex_groups[gname]
        for i in range(len(w)): vg.add([i],float(w[i]),'REPLACE')
skin=bpy.data.objects['Peanut']; basis=s['skin_basis'].astype(float)
for kb in skin.data.shape_keys.key_blocks:
    if kb.name=='Basis': continue
    set_co(skin,basis+s[f'skin_delta_{kb.name}'].astype(float),kb.name)
set_co(skin,basis,'Basis'); set_co(skin,basis); set_weights(skin,s['skin_w_jaw'].astype(float))
print('skin applied')
for name in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']:
    o=bpy.data.objects[name]; b=s[f'{name}_basis'].astype(float)
    for kb in o.data.shape_keys.key_blocks:
        if kb.name=='Basis': continue
        key=f'{name}_delta_{kb.name}'
        if key in s: set_co(o,b+s[key].astype(float),kb.name)
    set_co(o,b,'Basis'); set_co(o,b); set_weights(o,s[f'{name}_w_jaw'].astype(float))
    print(name,'applied')
# jaw-weight viz color attribute (blue=head/skull, red=jaw)
for name,wkey in [('Peanut','skin_w_jaw'),('GNM_Gums','GNM_Gums_w_jaw'),('GNM_Teeth','GNM_Teeth_w_jaw'),('GNM_MouthSock','GNM_MouthSock_w_jaw')]:
    o=bpy.data.objects[name]; w=s[wkey].astype(float)
    if 'jaw_weight_viz' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['jaw_weight_viz'])
    ca=o.data.color_attributes.new(name='jaw_weight_viz',type='FLOAT_COLOR',domain='POINT')
    col=np.c_[w,0.25*(1-np.abs(2*w-1)),1-w,np.ones_like(w)]
    ca.data.foreach_set('color',col.astype(np.float32).ravel())
# --- merge eye lane: socket fillers + reseated globes from eye blend ---
EYE='/home/hatch/workspace/god-molecule-peanut-eye-dec23/rig/peanut_eye_rig.blend'
with bpy.data.libraries.load(EYE,link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n.startswith('GNM_SocketFiller')]
rig=bpy.data.objects['PeanutRig']
for o in dst.objects:
    if o is None: continue
    bpy.context.scene.collection.objects.link(o)
    o.parent=rig
    print('appended',o.name)
# globe coords from eye blend via temp append then copy + delete
with bpy.data.libraries.load(EYE,link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n in ('GNM_Eye_L','GNM_Eye_R')]
for o in dst.objects:
    if o is None: continue
    target=bpy.data.objects[o.name.split('.')[0]]
    co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co)
    assert len(o.data.vertices)==len(target.data.vertices), (o.name,len(o.data.vertices),len(target.data.vertices))
    target.data.vertices.foreach_set('co',co)
    bpy.data.objects.remove(o,do_unlink=True)
    print('globe reseat copied',target.name)
# --- merge interior brain/skull (static, inside head; Interior_Mouth skipped:
# duplicate wall vs mouth sock would z-fight; candidate NOT APPROVED) ---
INT='/home/hatch/workspace/god-molecule-interior-dec23/rig/peanut_interior_rig.blend'
try:
    with bpy.data.libraries.load(INT,link=False) as (src,dst):
        print('interior objects',src.objects)
        dst.objects=[n for n in src.objects if any(k in n.lower() for k in ('brain','skull')) and 'ghost' not in n.lower()]
    for o in dst.objects:
        if o is None: continue
        bpy.context.scene.collection.objects.link(o); o.parent=rig
        o.hide_render=True  # inside head; x-ray proof toggles
        print('appended interior',o.name,'hidden in render')
except Exception as ex:
    print('interior append failed',ex)
rig['mouthclamp_dec23']='welded-graph delta/weight smoothing lips/corners, basis clamp cap3mm, rigid lower teeth/gums (upper static 0mm), sock anatomical reweight, tongue delta smooth, eye filler+globe merged, brain/skull appended hidden; blink deltas byte-identical; teeth basis untouched'
os.makedirs(f'{OUT}/rig',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_mouthclamp_rig.blend')
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/rig/peanut_mouthclamp_rigged.glb',export_format='GLB',
    export_apply=False,export_yup=True,export_morph=True,export_skins=True,export_animations=False,
    export_morph_normal=False,export_morph_tangent=False)
print('SAVED blend+glb')
