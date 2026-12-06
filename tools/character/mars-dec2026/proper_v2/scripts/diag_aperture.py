"""DIAG — map the right/left eye apertures: raycast a grid across each
aperture (in its gaze frame) from the front camera and report which grid
points are blocked by head skin (a flap across the hole would show as a
blocked band). Also list any head-mesh faces whose centre lies inside the
aperture ellipse (in the gaze frame) — those are flap faces.
"""
import bpy, json
import numpy as np
from mathutils import Vector

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
cam_pos = Vector((-0.1, -1.35, 0.48))
alog = json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"))
head = [o for o in bpy.data.objects if o.name.startswith("MARS_LOD2_proper")][0]

for side in ("negX", "posX"):
    ef = alog["eye_" + side]
    centre = np.array(ef["centre"]); ex = np.array(ef["ex"]); ez = np.array(ef["ez_up"])
    fwd = -np.array(ef["ey_gaze"])
    hw = ef["fissure"] / 2; hh = ef["opening"] / 2
    print(f"--- {side}: centre {centre.round(3)} hw {hw*1000:.0f}mm hh {hh*1000:.0f}mm")
    # grid raycast
    for zi in range(-2, 3):
        row = ""
        for xi in range(-5, 6):
            t = centre + ex * (xi * hw / 5) + ez * (zi * hh / 2)
            d = Vector(t) - cam_pos; d.normalize()
            hit, loc, normal, idx, obj, mat = scene.ray_cast(dg, cam_pos, d)
            row += "." if (hit and obj is not None and obj.name.startswith("MARS_EYE")) else ("X" if hit else "?")
        print(f"  z {zi:+d} : {row}   ('.'=eyeball visible, 'X'=head skin blocks, '?'=no hit)")
    # head faces inside the aperture ellipse (gaze frame)
    me = head.data
    co = np.empty(len(me.vertices) * 3, dtype=float)
    me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    rel = co - centre
    gx = rel @ ex; gz = rel @ ez; gy = rel @ (-fwd)  # gy = depth into head (fwd is out)
    inside = (gx / hw) ** 2 + (gz / hh) ** 2 < 1.0
    near = inside & (np.abs(gy) < 0.02)
    print(f"  head verts inside aperture ellipse & within 20mm depth: {int(near.sum())}")
    for i in np.where(near)[0][:20]:
        print(f"    vert {i}: pos {co[i].round(3)} gx {gx[i]*1000:.1f} gz {gz[i]*1000:.1f} gy {gy[i]*1000:.1f} mm")
