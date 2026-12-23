import bpy, os, sys
from mathutils import Vector
BASE='/home/hatch/workspace/god-molecule-peanut-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{BASE}/rig/peanut_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for name,loc,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(name,ld); lo.location=loc; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0.55,-2.35,0.18)
d=Vector((0,0,-0.02))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=8; sc.render.resolution_x=512; sc.render.resolution_y=512
sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'
ao=bpy.data.objects['PeanutRig']
props=['blink','jaw_open','blink_L','blink_R']+[k.name for k in bpy.data.objects['Peanut'].data.shape_keys.key_blocks[1:]]
def reset():
    for p in set(props): ao[p]=0.0
    ao.update_tag()
    bpy.context.view_layer.update()
out=f'{BASE}/rig/stills'; os.makedirs(out,exist_ok=True)
poses={'rest':{},'blink':{'blink':1.0},'jaw_AA':{'jaw_open':0.85,'mouth_AA':1.0},
 'smile_brow':{'smile':1.0,'brow_raise':0.8,'cheek_raise':0.7},
 'OO':{'mouth_OO':1.0,'jaw_open':0.25},'furrow_frown':{'brow_furrow':1.0,'frown':0.9,'squint':0.6,'nose_wrinkle':0.7},
 'EE_talk':{'mouth_EE':0.9,'jaw_open':0.3},'wink':{'blink_L':1.0,'smile':0.6}}
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(poses)
for name in only:
    reset()
    for k,v in poses[name].items(): ao[k]=v
    ao.update_tag()
    bpy.context.view_layer.update()
    # chin check for jaw sign
    sc.render.filepath=f'{out}/{name}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED',name,flush=True)
