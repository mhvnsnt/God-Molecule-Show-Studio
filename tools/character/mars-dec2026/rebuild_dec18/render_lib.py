import bpy, mathutils, math, os, json
def open_face(path="mars_src/MARS_FACE.blend"):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24
    sc.cycles.use_denoising=True
    sc.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new("void"); w.use_nodes=True
    w.node_tree.nodes["Background"].inputs[0].default_value=(0,0,0,1)
    w.node_tree.nodes["Background"].inputs[1].default_value=0
    sc.world=w
    # canon white eyes
    mat=bpy.data.materials.get("MARS_EYE_WHITE_GLOW") or bpy.data.materials.new("MARS_EYE_WHITE_GLOW")
    mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(0.904,0.947,0.972,1); em.inputs[1].default_value=1.6
    out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0],out.inputs[0])
    for n in ("MARS_EYE_L","MARS_EYE_R"):
        o=bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(mat)
    # lights
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    def L(name,loc,energy,size=1.0,color=(1,1,1)):
        ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
        o=bpy.data.objects.new(name,ld); sc.collection.objects.link(o); o.location=loc
        d=mathutils.Vector((0,-0.2,0.42))-mathutils.Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    L("key",(-1.2,-2.2,1.4),260,1.5); L("fill",(1.4,-1.8,0.6),110,2.0,(0.8,0.85,1)); L("rim",(0,1.8,1.5),180,1.5,(0.6,0.75,1))
    return sc
def cam(sc,loc,target,lens=50,name="CAM"):
    cd=bpy.data.cameras.new(name); cd.lens=lens
    o=bpy.data.objects.new(name,cd); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(mathutils.Vector(target)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.camera=o; return o
def keys(**kw):
    m=bpy.data.objects["MARS_MESH"].data.shape_keys.key_blocks
    for k in m: 
        if k.name!='Basis': k.value=0
    for k,v in kw.items(): m[k].value=v
def render(sc,path,res=(640,480)):
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
