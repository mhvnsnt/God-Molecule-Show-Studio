import bpy, math, sys, os
from mathutils import Vector
OUT=sys.argv[sys.argv.index("--")+1]
os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True
try: sc.cycles.use_adaptive_sampling=True
except: pass
sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=-0.6
sc.render.resolution_x,sc.render.resolution_y=640,480
w=bpy.data.worlds.new("void"); w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0,0,0,1); sc.world=w
for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
def L(name,loc,energy,size,color=(1,1,1)):
    ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
    o=bpy.data.objects.new(name,ld); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,-0.25,0.35))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
L("key",(-1.2,-2.2,1.4),300,1.5); L("fill",(1.4,-1.8,0.6),130,2.0,(0.8,0.85,1)); L("rim",(0,1.8,1.5),200,1.5,(0.6,0.75,1)); L("mouth",(0,-1.3,0.22),25,0.6)
def cam(name,loc,target,lens):
    cd=bpy.data.cameras.new(name); cd.lens=lens
    o=bpy.data.objects.new(name,cd); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
FRONT=cam("front",(-0.02,-2.9,0.38),(-0.02,-0.2,0.36),50)
EYES=cam("eyes",(-0.02,-1.4,0.45),(-0.02,-0.25,0.44),70)
MOUTH=cam("mouth",(-0.03,-1.3,0.24),(-0.03,-0.42,0.21),85)
try:
    em=bpy.data.materials["MARS_EYE_WHITE_CANON"].node_tree.nodes["Emission"]; em.inputs["Strength"].default_value=5.0
except Exception as e: print("eye mat",e)
arm=bpy.data.objects["MARS_rig_v2"]; head=bpy.data.objects["MARS_LOD2_proper"]
KB=head.data.shape_keys.key_blocks
def pose(jaw=0.0,**k):
    arm["jaw_open"]=jaw
    for kb in KB: kb.value=0.0
    for n,v in k.items(): KB[n].value=v
    arm.update_tag(); bpy.context.view_layer.update()
def shot(c,name):
    sc.camera=c; sc.render.filepath=os.path.join(OUT,name); bpy.ops.render.render(write_still=True); print("RENDERED",name,flush=True)
pose(blink_L=1,blink_R=1); shot(EYES,"eyes_closed.png")
pose(0.55,AA=0.8); shot(MOUTH,"mouth_AA.png")
pose(); shot(MOUTH,"mouth_rest.png")
pose(); shot(FRONT,"front_rest.png")
