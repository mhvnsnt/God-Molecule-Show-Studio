import sys, runpy
sys.argv = [sys.argv[0], "--", "none"]
g = runpy.run_path("/home/user/work/stream2/derived/proper_v2/scripts/render_dec18.py", run_name="diag")
import bpy
pose, shot, EYES = g["pose"], g["shot"], g["EYES"]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 960, 540
OUT = "/home/user/work/stream2/derived/proper_v2/renders_dec18/diag_"
eyes = [o for o in bpy.data.objects if o.type=='MESH' and ('EYE' in o.name.upper() or 'SOCKET' in o.name.upper())]
print("EYEOBJS", [o.name for o in eyes])
pose(blink_L=1.0, blink_R=1.0)
sc.render.filepath = OUT + "closed_with_eyes.png"; sc.camera = EYES; bpy.ops.render.render(write_still=True)
for o in eyes: o.hide_render = True
sc.render.filepath = OUT + "closed_no_eyes.png"; bpy.ops.render.render(write_still=True)
