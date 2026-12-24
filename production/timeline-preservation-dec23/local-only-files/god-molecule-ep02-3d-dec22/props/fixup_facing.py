"""Fix raw-mesh facing: Kevin farm rows + Mars head face -Y (camera).
Re-render affected previews/loops, re-export GLBs, save master."""
import bpy, math, os
from mathutils import Vector
OUT=os.path.expanduser("~/workspace/god-molecule-ep02-3d-dec22/props")
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'ep02-props-master.blend'))
sc=bpy.context.scene
for o in bpy.data.collections['kevin_farm'].objects:
    if o.name.startswith('kevin_farm_r'):
        ad=o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path=='rotation_euler' and fc.array_index==2:
                    for kp in fc.keyframe_points:
                        kp.co.y+=math.pi; kp.handle_left.y+=math.pi; kp.handle_right.y+=math.pi
                    fc.update()
        o.rotation_mode='XYZ'; o.rotation_euler.z+=math.pi
mars=bpy.data.objects['mars_head_held']; mars.rotation_mode='XYZ'; mars.rotation_euler=(0,0,-math.pi/2)
cam=bpy.data.objects['camera']; ground=bpy.data.objects['preview_ground']
def show(coll):
    def walk(lc):
        lc.exclude=lc.name not in (coll,'_stage','Scene Collection')
        for ch in lc.children: walk(ch)
    walk(bpy.context.view_layer.layer_collection)
def look(pos,tgt):
    cam.location=pos
    cam.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def bg(rgb): sc.world.node_tree.nodes['Background'].inputs[0].default_value=(*rgb,1)
sc.frame_set(12); sc.render.resolution_x,sc.render.resolution_y=960,640
sc.eevee.taa_render_samples=12; sc.render.film_transparent=False; ground.hide_render=False
show('kevin_farm'); bg((0.60,0.80,0.95)); look((5.6,-13.5,5.6),(0,0.2,1.15))
ground.scale=(7.5,5.5,1); ground.location=(0,0,-0.06)
sc.render.filepath=os.path.join(OUT,'kevin-farm-preview.png'); bpy.ops.render.render(write_still=True)
print('farm preview done',flush=True)
show('mars_head'); bg((0.16,0.14,0.34)); look((1.0,-5.4,1.45),(0,0,1.15))
ground.scale=(2.2,2.2,1)
sc.render.filepath=os.path.join(OUT,'mars-head-preview.png'); bpy.ops.render.render(write_still=True)
sc.render.film_transparent=True; ground.hide_render=True
sc.render.filepath=os.path.join(OUT,'mars-head-alpha.png'); bpy.ops.render.render(write_still=True)
print('mars stills done',flush=True)
sc.render.resolution_x,sc.render.resolution_y=854,480; sc.eevee.taa_render_samples=4
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
for coll,campos,tgt,step,name in [
  ('mars_head',(1.0,-5.4,1.45),(0,0,1.15),1,'mars-head'),
  ('kevin_farm',(5.6,-13.5,5.6),(0,0.2,1.15),2,'kevin-farm')]:
    show(coll); look(campos,tgt); sc.frame_step=step
    sc.render.filepath=os.path.join(OUT,'anim',f'{name}-loop','frame_')
    bpy.ops.render.render(animation=True); print('loop',name,flush=True)
sc.frame_step=1; ground.hide_render=False
def walk_all(lc):
    lc.exclude=False
    for ch in lc.children: walk_all(ch)
walk_all(bpy.context.view_layer.layer_collection); bpy.context.view_layer.update()
for name,coll in [('kevin-farm','kevin_farm'),('mars-head','mars_head')]:
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.collections[coll].objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,f'{name}.glb'),
        export_format='GLB',use_selection=True,export_apply=True,export_animations=True)
    print('glb',name,flush=True)
sc.frame_set(12)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'ep02-props-master.blend'))
print('FIXUP DONE')
