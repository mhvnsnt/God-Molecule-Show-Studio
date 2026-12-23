# Peanut — God Molecule character registry

Owner direction (Dec 22, 2026): Peanut is another celestial being like Mars, but
yellow, and a few million years younger than Mars. Floating head, no body,
same class of being as Mars. Do not give Peanut a body. Do not recolor him
into Mars or merge the two characters.

## Source model

- Tripo Studio page: https://studio.tripo3d.ai/3d-model/f81bd781-4bcf-461a-8d37-1b8f93ee6c9f
- Page title at pull time: "Golden Mask Head 3d Model", published 2026-12-22.
- Prompt on page: "A human-shaped head with a smooth golden texture, featuring
  glowing white eyes and small embedded circular details on the forehead,
  floating in deep space."
- Pull route (the Tripo page model pull way): public Studio project detail
  endpoint `GET https://api.tripo3d.ai/v2/studio/project/detail/v3/<project_id>`
  returns `model_url`; download that GLB immediately (signed URL).
- Source GLB: `model/peanut_tripo.glb`, 45,750,080 bytes,
  sha256 `4bf037189d1990af0c33200bb947826300c327649cf72e71d3287bf4e04cd907`.
  Meshopt-compressed (EXT_meshopt_compression), 2,472,302 verts,
  4,869,068 tris, PBR textured (Color/ORM/NormalGL), unrigged statue,
  model_version v3.5-20261108, image_to_model.
- Owner reference images: `peanut_ref_front.jpg` (front, space),
  `peanut_ref_turnaround.jpg` (front/profile/back). Gold/yellow skin, glowing
  white eyes, forehead symbol (dots around a circle, portal class like Mars),
  orange wire arcs on top of the head, orange M squiggles at the sides.

## Production mesh

- `model/peanut_production.glb`: meshoptimizer simplifyWithAttributes
  (UV + normal weighted) to 200,000 tris / 109,965 verts, error 0.00052.
  sha256 `5bc05e8f7cb2c81028cfdadc87acea9497ec6556aee8a763fa4a9495c44e49eb`.
- `decode_meshopt.mjs` + `simplify.mjs` reproduce decoded/production GLBs
  from the source. Hi-res source stays untouched; rig lives on production
  mesh, same as Mars/Kevin practice.
- Orientation: source faces +X. Rig reorients to Blender standard forward -Y,
  up +Z. Head height 0.981 units, width 0.640, depth 0.812.

## Rig (rig/peanut_rig.blend, built by rig/build_rig.py)

Armature `PeanutRig`: root (floating bob) -> head -> jaw.
Vertex groups Head/Jaw with smooth jaw falloff below the mouth seam.
Custom-property controllers on PeanutRig drive everything (drivers):

- blink, blink_L, blink_R — eyelid shells close over the white eyes while
  the eyeball surface retracts/collapses; wink works per side.
- jaw_open — jaw bone rotation; lower teeth + tongue ride the jaw.
- Mouth cavity (dark interior ellipsoid), upper teeth row (head), lower
  teeth row (jaw), tongue (jaw). Teeth/cavity only read when the mouth opens.
- Talk visemes: mouth_AA, mouth_OH, mouth_OO, mouth_EE, mouth_MM, mouth_FV.
- Expressions: smile, frown, brow_raise, brow_furrow, nose_wrinkle, squint,
  cheek_raise.
- 15 shape keys total on the head mesh, all driver-controlled.

Landmarks measured from the mesh/texture (Blender coords): eyes
(±0.12, -0.29, 0.095), nose tip (0, -0.406, -0.111), mouth seam z=-0.27,
chin (0, -0.25, -0.49), forehead symbol (0, -0.30, 0.21).

## Honest defects / next upgrades

- Eyelid shells are smooth gold ovals; they read as closed lids in motion
  but are not sculpted lid skin with lashes/crease. Upgrade: sculpted lids
  or texture-matched lid material.
- No separate eyeball geometry: white eyes are surface texture, so gaze is
  head movement, not eye tracking. Upgrade: fitted emissive eyeballs.
- Teeth are a simple two-row band; no individual tooth sculpt, gums, or
  mouth interior detail beyond cavity + tongue.
- Shape-key deformations are gaussian-falloff authored, not sculpted
  correctives; extreme combos can crease the brow band.
- Production mesh is 200k tris; close-up hero shots should use the hi-res
  source with the same rig transferred, or a higher LOD.
- Voice not assigned yet. Peanut is younger than Mars; owner decides voice
  (recorded vs generated) before any dialogue. Never TTS Mars; Peanut voice
  is an open owner call.

## Wiring

- Proof: rig/peanut_rig_proof.mp4 (floating bob/turn, blink, brow/smile,
  talk viseme cycle AA/EE/OO/OH/MM/FV, furrow/frown, wink),
  rig/peanut_rig_contact.jpg (pose sheet).
- Export: rig/peanut_rigged.glb (armature + morph targets) for Godot/show.
- Next: owner verdict on look/rig, voice decision, first scene with Mars
  (younger celestial being introduction), forehead symbol portal behavior.
