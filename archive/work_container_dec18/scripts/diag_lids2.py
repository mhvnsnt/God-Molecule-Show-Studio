import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy, bmesh
pose, EYES = g["pose"], g["EYES"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.camera = EYES
h = bpy.data.objects["MARS_LOD2_proper"]
flat = bpy.data.materials.new("flat"); flat.use_nodes = True
flat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.4, 0.9, 1)
red = bpy.data.materials.new("red"); red.use_nodes = True
red.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 0, 0, 1)
me = h.data; n0 = len(me.materials)
# mark boundary-adjacent (wall) faces red
bm = bmesh.new(); bm.from_mesh(me)
bnd = set(v.index for e in bm.edges if e.is_boundary for v in e.verts); bm.free()
for i in range(n0): me.materials[i] = flat
me.materials.append(red); ri = len(me.materials) - 1
cnt = 0
for p in me.polygons:
    if any(v in bnd for v in p.vertices): p.material_index = ri; cnt += 1
print("wall faces", cnt)
for o in bpy.data.objects:
    if o.type == 'MESH' and ('EYE' in o.name or 'SOCKET' in o.name): o.hide_render = True
pose(blink_L=1.0, blink_R=1.0)
sc.render.filepath = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_flat.png"; bpy.ops.render.render(write_still=True)
