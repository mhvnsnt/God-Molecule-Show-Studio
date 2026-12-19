import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy
pose, EYES = g["pose"], g["EYES"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.camera = EYES
m = bpy.data.objects["MARS_LOD2_proper"].data.materials[0]
m.node_tree.nodes["Normal Map"].inputs["Strength"].default_value = 0.0
pose(blink_L=1.0, blink_R=1.0)
sc.render.filepath = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_nonormal.png"; bpy.ops.render.render(write_still=True)
