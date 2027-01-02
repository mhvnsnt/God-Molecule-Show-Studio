import bpy, sys
from mathutils import Vector
outdir=sys.argv[sys.argv.index('--')+1]
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=4; scene.cycles.device='CPU'
scene.render.resolution_x=384; scene.render.resolution_y=384
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.02,0.03,0.06,1)
for loc,e in [((-1,-2,1),800),((1,-2,.5),500),((0,-1,2),400)]:
    ld=bpy.data.lights.new("L",'POINT'); ld.energy=e; lo=bpy.data.objects.new("L",ld); lo.location=loc; scene.collection.objects.link(lo)
cd=bpy.data.cameras.new("C"); cam=bpy.data.objects.new("C",cd); scene.collection.objects.link(cam); scene.camera=cam
def look(t): cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
rig=bpy.data.objects["PeanutRig"]
poses={"rest":{}, "talk":{"jaw_open":0.7,"mouth_AA":0.8,"smile":0.2}, "OO":{"jaw_open":0.4,"mouth_OO":1.0}, "EE":{"mouth_EE":1.0,"smile":0.4},"blink":{"blink_L":1,"blink_R":1}}
views={"dentR":((0.42,-0.72,-0.10),(0.07,-0.30,-0.22),65),"dentL":((-0.42,-0.72,-0.10),(-0.07,-0.30,-0.22),65),"inner":((0.05,-0.78,-0.22),(0,-0.28,-0.27),70),"mouth":((0.10,-0.95,-0.16),(0,-0.25,-0.25),55),"full":((0,-1.6,0.05),(0,0,-0.05),50)}
for pname,props in poses.items():
    for k in list(rig.keys()):
        if isinstance(rig[k],float): rig[k]=0.0
    for k,v in props.items(): rig[k]=v
    bpy.context.view_layer.update()
    for vname,(loc,tgt,lens) in views.items():
        if pname in('EE','blink') and vname not in('mouth','full'): continue
        cam.location=loc; cd.lens=lens; look(tgt)
        scene.render.filepath=f"{outdir}/{pname}_{vname}.png"
        bpy.ops.render.render(write_still=True)
print('done')
