"""Open-mouth aperture survey wrapper (own code).

Sets jaw_open=1.0 on the repaired surface and all oral anatomy, then runs
the project's survey_oral_aperture.py (read as plain text) against the
open mouth. Usage:
  blender -b MARS_LOD2_oral.blend --factory-startup --python survey_open.py -- \
    --mouth-frame rig_measure/mouth-frame.json \
    --output oral_proofs/aperture_survey_open.json --rays 64
"""
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
# Re-point argv so the survey script's own parser sees the same flags.
sys.argv = [sys.argv[0], "--"] + argv

for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        kb = o.data.shape_keys.key_blocks.get("jaw_open")
        if kb:
            kb.value = 1.0
bpy.context.view_layer.update()

survey = Path("/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/survey_oral_aperture.py")
code = compile(survey.read_text(encoding="utf-8"), str(survey), "exec")
exec(code, {"__name__": "__main__", "__file__": str(survey)})
