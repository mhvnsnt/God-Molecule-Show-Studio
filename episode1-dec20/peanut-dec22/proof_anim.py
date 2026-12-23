import bpy, os, math
from mathutils import Vector
BASE='/home/hatch/workspace/god-molecule-peanut-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{BASE}/rig/peanut_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for name,loc,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(name,ld); lo.location=loc; sc.collection.objects.link(lo)
# starfield points
import random; random.seed(7)
for i in range(140):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=6,ring_count=4,radius=random.uniform(0.004,0.012),
        location=(random.uniform(-3,3),random.uniform(1.5,4),random.uniform(-2,2.5)))
    o=bpy.context.active_object; o.name=f'star{i}'
    m=bpy.data.materials.new(f'starm{i}'); m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(1,1,1,1)
    try:
        bs.inputs['Emission Color'].default_value=(1,1,1,1); bs.inputs['Emission Strength'].default_value=2.0
    except: pass
    o.data.materials.append(m)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0.45,-2.5,0.15)
d=Vector((0,0,-0.02))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=8
sc.render.resolution_x=448; sc.render.resolution_y=448; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=1; sc.frame_end=120
sc.render.image_settings.file_format='PNG'
ao=bpy.data.objects['PeanutRig']
props=['blink','jaw_open','blink_L','blink_R']+[k.name for k in bpy.data.objects['Peanut'].data.shape_keys.key_blocks[1:]]
def key(prop,frame,val):
    ao[prop]=val; ao.keyframe_insert(data_path=f'["{prop}"]',frame=frame)
for p in set(props): key(p,1,0.0)
# timeline: float handled by root bone keys below; expressions/talk
seq=[(12,'blink',0),(15,'blink',1),(18,'blink',0),
 (24,'brow_raise',0.9),(24,'smile',0.7),(36,'brow_raise',0),(36,'smile',0.2),
 (40,'jaw_open',0.7),(40,'mouth_AA',1),(48,'jaw_open',0.15),(48,'mouth_AA',0),(48,'mouth_EE',0.9),
 (56,'mouth_EE',0),(56,'mouth_OO',1),(56,'jaw_open',0.3),(64,'mouth_OO',0),(64,'mouth_OH',1),(64,'jaw_open',0.8),
 (72,'mouth_OH',0),(72,'mouth_MM',1),(72,'jaw_open',0),(80,'mouth_MM',0),(80,'mouth_FV',0.9),(88,'mouth_FV',0),
 (88,'smile',1),(88,'cheek_raise',0.8),(88,'blink',0),(91,'blink',1),(94,'blink',0),
 (100,'smile',0),(100,'cheek_raise',0),(100,'brow_furrow',1),(100,'frown',0.8),(100,'squint',0.6),
 (112,'brow_furrow',0),(112,'frown',0),(112,'squint',0),(112,'wink',0),
 (116,'blink_L',1),(116,'smile',0.6),(124,'blink_L',0),(132,'smile',0.3),(144,'smile',0)]
from collections import defaultdict
by=defaultdict(list)
for f,p,v in seq:
    if p in ao: by[p].append((f,v))
for p,ks in by.items():
    ks.sort(); prev=0.0; prevf=1
    for f,v in ks:
        if f-prevf>6: key(p,f-4,prev)
        key(p,f,v); prev,prevf=v,f
root=ao.pose.bones['root']; head=ao.pose.bones['head']
for pb in (root,head): pb.rotation_mode='XYZ'
for f in range(1,145,12):
    t=(f-1)/24
    root.location=(0,0,0.035*math.sin(t*2*math.pi/3.2))
    root.keyframe_insert('location',frame=f)
    head.rotation_euler=(0.06*math.sin(t*1.7),0.05*math.sin(t*1.3+1),0.22*math.sin(t*2*math.pi/6))
    head.keyframe_insert('rotation_euler',frame=f)
out=f'{BASE}/rig/frames'; os.makedirs(out,exist_ok=True)
sc.render.filepath=f'{out}/f_'
bpy.ops.render.render(animation=True)
print('ANIM DONE')
