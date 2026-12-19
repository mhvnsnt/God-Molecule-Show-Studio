import bpy, sys, json, math, mathutils
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
src, outpng = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
info = {'objects': []}
mins = mathutils.Vector((1e9,)*3); maxs = mathutils.Vector((-1e9,)*3)
for o in bpy.context.scene.objects:
    d = {'name': o.name, 'type': o.type}
    if o.type == 'MESH' and o.name != 'Icosphere':
        d['verts'] = len(o.data.vertices); d['shape_keys'] = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
        d['vgroups'] = len(o.vertex_groups); d['mats'] = [m.name for m in o.data.materials if m]
        for c in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(c)
            for i in range(3): mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    if o.type == 'ARMATURE':
        d['bones'] = [b.name for b in o.data.bones]
        d['actions'] = [a.name for a in bpy.data.actions]
    info['objects'].append(d)
[setattr(o,'hide_render',True) for o in bpy.context.scene.objects if o.name=='Icosphere']
info['bbox'] = [list(mins), list(maxs)]
print('INFO', json.dumps(info)[:4000])
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
if sc.render.engine == 'CYCLES': sc.cycles.samples = 16
sc.render.resolution_x, sc.render.resolution_y = 640, 480
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.02,0.02,0.03,1)
ctr = (mins+maxs)/2; h = max(maxs-mins)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
# front is -Y in blender after glTF import (glTF +Z forward -> blender -Y)
cam.location = ctr + mathutils.Vector((0, -2.2*h, 0.05*h))
cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z','Y').to_euler()
for loc,e in [((1,-1,1),600),((-1,-1,0.5),250),((0,1,1),300)]:
    L = bpy.data.objects.new('L', bpy.data.lights.new('L','AREA')); L.data.energy = e*h*h; L.data.size = h
    L.location = ctr + mathutils.Vector(loc)*h*1.5; L.rotation_euler = (ctr-L.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(L)
sc.render.filepath = outpng; bpy.ops.render.render(write_still=True)
