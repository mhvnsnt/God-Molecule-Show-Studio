import bpy, numpy as np, json, os, math
OUT='/home/hatch/workspace/god-molecule-peanut-collision-dec22'
sol=np.load(f'{OUT}/collision_solve.npz'); spec=json.load(open(f'{OUT}/collision_spec.json'))
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-fix-dec22/rig/peanut_gnm_rig.blend')
ao=bpy.data.objects['PeanutRig']; skin=bpy.data.objects['Peanut']
def get_co(obj,kb_name=None):
    me=obj.data; n=len(me.vertices)
    src=me.shape_keys.key_blocks[kb_name].data if kb_name else me.vertices
    co=np.empty(n*3,np.float32); src.foreach_get('co',co); return co.reshape(n,3)
def set_co(obj,co,kb_name=None):
    me=obj.data
    dst=me.shape_keys.key_blocks[kb_name].data if kb_name else me.vertices
    dst.foreach_set('co',co.astype(np.float32).ravel())
# --- skin: basis delta applied to basis + every key (deltas preserved), residual jaw keys
basis_delta=sol['basis_delta'].astype(float)
kb_names=[kb.name for kb in skin.data.shape_keys.key_blocks]
basis_co=get_co(skin,'Basis')+basis_delta
for name in kb_names:
    co=get_co(skin,name)+basis_delta
    if name in ('jaw_open','mouth_AA','mouth_OH','mouth_OO','jawline'):
        co=basis_co+sol[f'resid_skin_{name}'].astype(float)
    set_co(skin,co,name)
set_co(skin,basis_co)
print('skin basis+residual keys applied')
# --- correctives as shape keys with drivers
def add_driver(sk,expr,props):
    fc=sk.driver_add('value')
    for i,prop in enumerate(props):
        var=fc.driver.variables.new(); var.name=chr(97+i); var.type='SINGLE_PROP'
        var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
    fc.driver.expression=expr
for name in spec['correctives']:
    field=sol[f'corr_{name}'].astype(float)
    sk=skin.shape_key_add(name=name)
    set_co(skin,basis_co+field,name); sk.value=0.0; sk.slider_max=2.0
    rest=name[5:]
    if '_x_' in rest:
        a,b=rest.split('_x_'); b=b[:-2] if b.endswith('_b') else b
        add_driver(sk,'sqrt(max(a*b,0))',[a,b])
    else:
        add_driver(sk,'a',[rest])
print('correctives added',len(spec['correctives']))
# --- jaw weights skin
w=sol['w_jaw'].astype(float)
for gname,weights in [('head',1-w),('jaw',w)]:
    vg=skin.vertex_groups[gname]
    for i in range(len(w)): vg.add([i],float(weights[i]),'REPLACE')
print('skin jaw weights repainted, jaw verts>0.5',int((w>0.5).sum()))
# --- donors: seat shift, residual keys, head/jaw groups
for o_name in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']:
    o=bpy.data.objects[o_name]; seat=sol[f'donor_seat_{o_name}'].astype(float)
    scale=np.array([0.92,1,1]) if o_name=='GNM_MouthSock' else np.ones(3)
    names=[kb.name for kb in o.data.shape_keys.key_blocks]
    bco=get_co(o,'Basis')*scale+seat
    for name in names:
        if name=='Basis': co=bco
        elif name in ('jaw_open','mouth_AA','mouth_OH','mouth_OO','jawline'):
            co=bco+sol[f'resid_donor_{o_name}_{name}'].astype(float)
        else: co=get_co(o,name)*scale+seat
        set_co(o,co,name)
    set_co(o,bco)
    dw=sol[f'donor_w_{o_name}'].astype(float)
    if 'jaw' not in o.vertex_groups: o.vertex_groups.new(name='jaw')
    for gname,weights in [('head',1-dw),('jaw',dw)]:
        vg=o.vertex_groups[gname]
        for i in range(len(dw)): vg.add([i],float(weights[i]),'REPLACE')
    print(o_name,'seat/residual/weights done, jaw verts',int((dw>0.5).sum()))
# --- jaw bone actual: pivot at TMJ, rotation+condyle translation drivers
bpy.context.view_layer.objects.active=ao; ao.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
jb=ao.data.edit_bones['jaw']
jb.head=(0,0.03,-0.14); jb.tail=(0,-0.30,-0.34); jb.roll=0.0
bpy.ops.object.mode_set(mode='OBJECT')
pb=ao.pose.bones['jaw']; pb.rotation_mode='XYZ'
print('jaw bone matrix_local\n',np.array(pb.bone.matrix_local).round(3))
# remove old zero driver
if ao.animation_data and ao.animation_data.drivers:
    for fc in list(ao.animation_data.drivers):
        if 'pose.bones["jaw"]' in fc.data_path:
            ao.animation_data.drivers.remove(fc)
THETA=float(sol['theta']); TRANS=sol['trans'].astype(float)
S_EXPR='min(max(jaw_open+0.85*mouth_AA+0.55*mouth_OH+0.18*mouth_OO,-0.2),1.25)'
def bone_driver(path,index,coef):
    fc=pb.driver_add(path,index)
    for prop in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']:
        var=fc.driver.variables.new(); var.name=prop; var.type='SINGLE_PROP'
        var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
    fc.driver.expression=f'{coef}*({S_EXPR})'
# rotation about world X: sign verified by chin-drop gate after apply (flip via env if needed)
SIGN=float(os.environ.get('JAW_SIGN','1'))
bone_driver('rotation_euler',0,SIGN*THETA)
# pose-bone location is bone-local: convert desired world condyle translation
# into local Y/Z coefficients using measured bone axes from matrix_local
_m=np.array(pb.bone.matrix_local); _Y=_m[:3,1]; _Z=_m[:3,2]
_A=np.array([[_Y[1],_Z[1]],[_Y[2],_Z[2]]]); _ly,_lz=np.linalg.solve(_A,TRANS[1:])
print('condyle world trans',TRANS,'local ly lz',_ly,_lz)
bone_driver('location',1,float(_ly)); bone_driver('location',2,float(_lz))
# jaw_side / thrust bone translation (additive to morphs, small)
for path,index,expr,props in [
  ('location',0,'0.012*(jaw_side_L-jaw_side_R)',['jaw_side_L','jaw_side_R'])]:
    fc=pb.driver_add(path,index)
    for prop in props:
        var=fc.driver.variables.new(); var.name=prop; var.type='SINGLE_PROP'
        var.targets[0].id=ao; var.targets[0].data_path=f'["{prop}"]'
    fc.driver.expression=expr
ao['self_collision']='lip/teeth/gums/tongue/sock correctives solved measured, clearance 1.2mm, gate in collision report'
ao['jaw_bone']='actual jaw bone rotation TMJ pivot + condyle translation, morphs residualized projection'
os.makedirs(f'{OUT}/rig',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_collision_rig.blend')
print('SAVED collision rig')
