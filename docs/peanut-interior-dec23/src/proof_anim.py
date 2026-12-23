import bpy, math, os
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-interior-dec23'
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('mouth',(0.3,-1.2,-0.1),80),('throat',(0,-0.55,-0.22),6)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55; cam.clip_start=0.01
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_cavity=True
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        c=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        m.diffuse_color=(c[0],c[1],c[2],1)
sc.render.resolution_x=512; sc.render.resolution_y=512; sc.render.resolution_percentage=100
sc.render.fps=24
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
ghost=bpy.data.objects['Peanut_SkinGhost_Xray']; skin=bpy.data.objects['Peanut']
def look(loc,tgt):
    co.location=loc; d=Vector(tgt)-co.location
    co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
os.makedirs(f'{OUT}/proof/frames',exist_ok=True)
N=72
import sys
RANGE=range(48,64) if '--xray' in sys.argv else range(N)
for f in RANGE:
    t=f/(N-1)
    for p in props: ao[p]=0.0
    if f<48:  # talk + tongue + uvula, mouth close then front
        ph=f/48*math.pi*4
        ao['jaw_open']=0.45+0.3*math.sin(ph); ao['mouth_AA']=0.7+0.3*math.sin(ph+0.6)
        ao['tongue_raise']=max(0,math.sin(ph*0.5)); ao['tongue_extend']=max(0,math.sin(ph*0.5+2.2))*0.8
        ao['uvula_sway']=0.8*math.sin(ph*1.5+1.0)  # secondary jiggle
        ao['uvula_lift']=0.4+0.3*math.sin(ph)
        ao['blink']=1.0 if f in (28,29) else 0.0
        ghost.hide_render=True; skin.hide_render=False
        for bn in ('Peanut_Brain','Peanut_Skull'): bpy.data.objects[bn].hide_render=True
        if f<32: look((0.30,-1.05,-0.14),(0,-0.22,-0.26))
        else: look((0.35,-2.3,0.05),(0,0,-0.05))
    else:  # x-ray brain pulse
        ao['brain_pulse']=0.5+0.5*math.sin((f-48)/24*math.pi*4)
        ao['jaw_open']=0.3; ao['mouth_AA']=0.5
        ghost.hide_render=True; skin.hide_render=True  # workbench ignores alpha: cutaway
        bpy.data.objects['Peanut_Brain'].hide_render=False; bpy.data.objects['Peanut_Skull'].hide_render=True  # workbench opaque skull would hide pink brain
        a=(f-48)/24*0.9
        look((2.2*math.sin(a),-2.2*math.cos(a),0.25),(0,0,0.02))
    ao.update_tag(); bpy.context.view_layer.update()
    sc.render.filepath=f'{OUT}/proof/frames/f{(f-26 if f>=48 else f):03d}.png'
    bpy.ops.render.render(write_still=True)
    print('FRAME',f,flush=True)
print('ANIM DONE')
