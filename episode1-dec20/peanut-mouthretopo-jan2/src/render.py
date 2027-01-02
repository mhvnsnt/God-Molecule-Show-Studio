import bpy, sys, math
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:]; tag=argv[0]
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=16; scene.cycles.device='CPU'
scene.render.resolution_x=512; scene.render.resolution_y=512
scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.03,0.06,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.0
# lights
for loc,energy in [((-1,-2,1),800),((1,-2,0.5),500),((0,-1,2),400)]:
    ld=bpy.data.lights.new("L",'POINT'); ld.energy=energy
    lo=bpy.data.objects.new("L",ld); lo.location=loc; scene.collection.objects.link(lo)
cam_data=bpy.data.cameras.new("C"); cam=bpy.data.objects.new("C",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def look(cam,target):
    d=Vector(target)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
rig=bpy.data.objects["PeanutRig"]
poses={"rest":{}, "talk":{"jaw_open":0.7,"mouth_AA":0.8,"smile":0.2}, "OO":{"jaw_open":0.4,"mouth_OO":1.0}, "EE":{"mouth_EE":1.0,"smile":0.4}, "blink":{"blink":1.0}}
views={"full":((0,-1.55,0.05),(0,0,-0.02),50), "mouth":((0.12,-0.95,-0.18),(0,-0.25,-0.26),50), "cornerR":((0.55,-0.75,-0.12),(0.05,-0.28,-0.26),50), "cornerL":((-0.55,-0.75,-0.12),(-0.05,-0.28,-0.26),50)}
for pname,props in poses.items():
    for k in list(rig.keys()):
        if isinstance(rig[k],float): rig[k]=0.0
    for k,v in props.items(): rig[k]=v
    bpy.context.view_layer.update()
    for vname,(loc,tgt,lens) in views.items():
        if pname!="talk" and vname in ("cornerR","cornerL"): continue
        cam.location=loc; cam_data.lens=lens; look(cam,tgt)
        scene.render.filepath=f"/home/hatch/workspace/peanut-mouthretopo-jan2/proof/{tag}_{pname}_{vname}.png"
        bpy.ops.render.render(write_still=True)
print("rendered",tag)
