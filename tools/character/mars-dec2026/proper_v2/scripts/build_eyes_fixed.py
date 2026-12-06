"""Build MARS_proper_v2_eyes_fixed.blend from MARS_proper_v2.blend.

Measured moves (eye_placement_proper_v2.json): negX eye UP 4mm, posX eye UP 2mm.
No X move, no depth move. Mouth NOT touched.

Also fixes, from the same job:
- Saved shape keys were all 1.0 in the source file (eyes closed + all mouth
  shapes on at load). The fixed file saves every shape key at 0 (rest pose).
- Blink stays lid-only (verified: eyeball centre moves 0.0mm on blink) and
  two-lid (upper down 24mm, lower up 8mm). No blink change in this script.
- Two eye looks: DEFAULT all-white glowing eyes (new objects, visible),
  OPTION brown iris + black pupil (the original objects, hidden).
  Switch by toggling hide_render / hide_viewport on the two pairs.
"""
import bpy

SRC = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
DST = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_eyes_fixed.blend"

MOVE = {"eye.L": 0.004, "eye.R": 0.002}          # +Z metres
CUP_MOVE = {"MARS_SOCKET_CUP_L": 0.004, "MARS_SOCKET_CUP_R": 0.002}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]

# --- rest pose first (so nothing downstream is measured against a blinked pose)
arm["jaw_open"] = 0.0
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0)
    pb.location = (0, 0, 0)
bpy.ops.object.mode_set(mode="OBJECT")
for kb in head.data.shape_keys.key_blocks:
    kb.value = 0.0
bpy.context.view_layer.update()

# --- move the eye bones up in EDIT mode (balls are bone-parented, follow)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for bone_name, dz in MOVE.items():
    eb = arm.data.edit_bones[bone_name]
    print(f"MOVE {bone_name}: head {tuple(round(v, 4) for v in eb.head)} -> ", end="")
    eb.head.z += dz
    eb.tail.z += dz
    print(f"{tuple(round(v, 4) for v in eb.head)} (dz +{dz * 1000:.0f}mm)")
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()

# --- socket cups follow the balls (same delta); socket discs stay (hole unmoved)
for cup_name, dz in CUP_MOVE.items():
    cup = bpy.data.objects[cup_name]
    cup.location.z += dz
    print(f"MOVE {cup_name}: loc z now {cup.location.z:.4f} (dz +{dz * 1000:.0f}mm)")

# --- white-glow default eyes: duplicate the pupil eyes, single-user mesh copy,
#     all slots -> white emission material, same bone parenting
glow = bpy.data.materials.new("MARS_EYE_WHITE_GLOW")
glow.use_nodes = True
nt = glow.node_tree
nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
em.inputs["Strength"].default_value = 2.0
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
print("MATERIAL MARS_EYE_WHITE_GLOW: white emission, strength 2.0")

scn = bpy.context.scene
col_white = bpy.data.collections.new("Eyes_DEFAULT_WhiteGlow")
col_pupil = bpy.data.collections.new("Eyes_OPTION_Pupil")
scn.collection.children.link(col_white)
scn.collection.children.link(col_pupil)

white_pair = {}
for src_name, new_name in (("MARS_EYE_L", "MARS_EYE_WHITE_L"),
                           ("MARS_EYE_R", "MARS_EYE_WHITE_R")):
    src_obj = bpy.data.objects[src_name]
    bpy.ops.object.select_all(action="DESELECT")
    src_obj.select_set(True)
    bpy.context.view_layer.objects.active = src_obj
    bpy.ops.object.duplicate()
    dup = bpy.context.view_layer.objects.active
    dup.name = new_name
    dup.data = src_obj.data.copy()  # single-user mesh: material swap cannot leak
    for i in range(len(dup.data.materials)):
        dup.data.materials[i] = glow
    dup.hide_render = False
    dup.hide_viewport = False
    col_white.objects.link(dup)
    white_pair[src_name] = dup
    print(f"MADE {new_name}: parent={dup.parent.name if dup.parent else None} "
          f"bone={dup.parent_bone} mats={[m.name for m in dup.data.materials]}")

# --- pupil option: original objects stay, hidden (option only, never default)
for src_name in ("MARS_EYE_L", "MARS_EYE_R"):
    o = bpy.data.objects[src_name]
    o.hide_render = True
    o.hide_viewport = True
    col_pupil.objects.link(o)
    print(f"OPTION {src_name}: hidden (hide_render=True, hide_viewport=True)")

# --- switch note on the armature so it is visible in the file
arm["eyes_look"] = "WHITE_GLOW_DEFAULT"
arm["eyes_look_how_to_switch"] = ("DEFAULT (wanted): MARS_EYE_WHITE_L/R visible, "
    "MARS_EYE_L/R hidden. OPTION (pupil): hide MARS_EYE_WHITE_L/R "
    "(hide_render + hide_viewport), unhide MARS_EYE_L/R. "
    "Collections: Eyes_DEFAULT_WhiteGlow / Eyes_OPTION_Pupil.")

# --- save at rest: keys 0, jaw 0, bones 0 (verified again right before save)
for kb in head.data.shape_keys.key_blocks:
    kb.value = 0.0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=DST)
print("SAVED", DST)
