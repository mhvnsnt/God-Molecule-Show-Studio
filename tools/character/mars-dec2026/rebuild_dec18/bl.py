import sys, runpy
script=sys.argv[1]; args=sys.argv[2:]
sys.argv=["blender","-b","--python",script,"--"]+args
runpy.run_path(script, run_name="__main__")
