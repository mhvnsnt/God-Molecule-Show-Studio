# bl.py [--blend file.blend] script.py [args...]  — Blender CLI script under the bpy module
import sys, runpy, bpy
a=sys.argv[1:]
if a and a[0]=="--blend":
    bpy.ops.wm.open_mainfile(filepath=a[1]); a=a[2:]
script=a[0]; args=a[1:]
sys.argv=["blender","-b","--python",script,"--"]+args
runpy.run_path(script, run_name="__main__")
