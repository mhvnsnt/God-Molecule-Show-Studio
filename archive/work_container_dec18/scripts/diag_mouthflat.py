import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy
pose, MOUTH = g["pose"], g["MOUTH"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.camera = MOUTH
nt = bpy.data.objects["MARS_LOD2_proper"].data.materials[0].node_tree
b = nt.nodes["Principled BSDF"]
for l in list(nt.links):
    if l.to_node == b and l.to_socket.name == "Base Color": nt.links.remove(l)
b.inputs["Base Color"].default_value = (0.25, 0.4, 0.9, 1)
pose(0.55, AA=0.8)
sc.render.filepath = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_mouthflat.png"; bpy.ops.render.render(write_still=True)
