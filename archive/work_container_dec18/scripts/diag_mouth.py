import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy
pose, MOUTH, EYES = g["pose"], g["MOUTH"], g["EYES"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540
tag = sys.argv[-1] if len(sys.argv) > 3 else "x"
pose(0.55, AA=0.8); sc.camera = MOUTH
sc.render.filepath = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_mouthAA.png"; bpy.ops.render.render(write_still=True)
pose(); sc.camera = EYES
sc.render.filepath = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_eyesopen.png"; bpy.ops.render.render(write_still=True)
