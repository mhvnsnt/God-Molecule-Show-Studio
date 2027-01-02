import bpy, sys, os, math
sys.path.append('/home/hatch/workspace/peanut-loops-jan2/work')
from common import set_pose
argv=sys.argv[sys.argv.index('--')+1:]; outdir=argv[0]; tag=argv[1]
os.makedirs(outdir,exist_ok=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.device='CPU'
sc.render.resolution_x=384; sc.render.resolution_y=384; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
if not sc.world: sc.world=bpy.data.worlds.new('W')
sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.08,0.12,1)
cam=bpy.data.objects.get('ProofCam')
if not cam:
    cam=bpy.data.objects.new('ProofCam',bpy.data.cameras.new('ProofCam')); sc.collection.objects.link(cam)
sc.camera=cam
sun=bpy.data.objects.get('ProofSun')
if not sun:
    sun=bpy.data.objects.new('ProofSun',bpy.data.lights.new('ProofSun','SUN')); sc.collection.objects.link(sun)
sun.data.energy=3; sun.rotation_euler=(math.radians(50),0,math.radians(-20))
def shot(name,pose,loc,rot,lens=50):
    set_pose(pose); cam.location=loc; cam.rotation_euler=rot; cam.data.lens=lens
    sc.render.filepath=os.path.join(outdir,f'{tag}-{name}.png'); bpy.ops.render.render(write_still=True)
F=(math.radians(90),0,0)
shot('rest',{},(0,-1.15,-0.05),F)
shot('talk',{'jaw_open':1,'mouth_AA':1},(0,-1.15,-0.05),F)
shot('mouth',{'jaw_open':1,'mouth_AA':1},(0,-0.72,-0.26),F,60)
shot('cornerR',{'jaw_open':1,'mouth_AA':1},(0.42,-0.55,-0.24),(math.radians(90),0,math.radians(38)),60)
shot('cornerL',{'jaw_open':1,'mouth_AA':1},(-0.42,-0.55,-0.24),(math.radians(90),0,math.radians(-38)),60)
shot('oo',{'mouth_OO':1},(0,-0.8,-0.24),F,55)
shot('ee',{'mouth_EE':1},(0,-0.8,-0.24),F,55)
shot('blink',{'blink_L':1,'blink_R':1},(0,-1.15,-0.05),F)
print('renders done',tag)
