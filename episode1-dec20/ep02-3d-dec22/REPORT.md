# God Molecule Ep2 real 3D props, Dec 22 2026

Replaces the flat PIL overlays named as defects in
god-molecule-ep02-chunks-dec21/pack/REPORT.md. Built headless in
Blender 4.0.2 (Eevee, AgX) by build_props.py; facing fix in
fixup_facing.py. Front of every prop faces -Y. Loop = 48 frames
@24fps, key at f49 == f1, alpha PNG sequence 854x480 + VP9 alpha
WebM (alpha_mode=1, corner alpha verified 0).

## Props (each: .blend + .glb with animations + preview PNG)
- sandwich-mirage: layered 3D sandwich (crust/crumb bread dome,
  sesame, lettuce ruffle frills, tomato slices with seeds, drooping
  cheese sheet, meat folds, onion rings, pickles), toothpick+olive,
  wavy DESERT SANDWICH flag with extruded 3D text, sand pile/grains,
  transparent heat-shimmer mirage duplicate behind + shimmer tubes.
  211 objects / 33,159 verts. Loop 24f (step 2): mirage bob.
- living-restaurant: full house depth (siding planks all sides,
  corner posts, stone foundation, shingled roof, ridge, chimney +
  smoke puffs, gable trim), mouth sign with lips/cavity/upper teeth/
  animated jaw+tongue, window eyes (eyeball/iris/pupil/glint,
  blinking lids, pupils look around), brows, flower boxes, hinged
  arched door with glow/knob/planks, striped awning, lanterns,
  steps, glowing side windows with mullions, MENU A-board.
  171 objects / 10,660 verts. Loop 48f: breathing scale, blink,
  pupil look, jaw chomp, door sway, smoke rise.
- vulture-waiter: bald wrinkled head, brow ridges, eyes with
  blinking lids, hooked two-part beak + cere/nostrils, animated jaw
  + tongue, wattle, segmented neck, ruff ring of fluff + points,
  red bowtie (pulsing), shirt/vest/lapels/buttons, layered body
  feathers, wings with coverts + primaries (left hangs, right
  raised), tail fan, scaly legs/feet/claws, tray with cloche + steam,
  duty plaque with extruded 3D text I SERVE WHO WAITS.
  218 objects / 40,098 verts. Loop 48f: bob, head tilt/nod, jaw
  talk, blink, wing sway, tray bob.
- kevin-farm: barn (planks, X doors, loft, glowing forehead-symbol
  brand), silo, fences + gate, furrows, crop rows (stems/leaves/
  corn/wheat), hay bales, crates, scarecrow, and 21 instances of
  the held kevin_skel.glb (static_v6_approved, 25,741 verts, linked
  mesh data, rows 5/7/9) facing camera with phase-varied chant
  bob/rock. No sprites. 335 objects. Loop 24f (step 2).
- concept-of-food: glowing lips/cavity/teeth/tongue, steam spirals,
  atoms with bonds + electron orbit rings, molecule umbrella canopy
  with ribs, sparkles. 93 objects / 9,420 verts. Loop 24f (step 2):
  pulse, atoms rotate, umbrella bob.
- service-bell: metal dome + groove/rim, chrome plate, base, red
  button (press + dome squash twice per loop), 3 expanding fading
  ring waves. 15 objects / 4,432 verts. Loop 48f.
- mars-head: held mars_skel.glb floating head (22,991 verts),
  clean alpha, no square crop anywhere. Loop 48f: bob + tilt.
  Alpha still mars-head-alpha.png; replaces the corner thought
  square in build_chunks.py wide shots.
- ep02-props-master.blend: all props + stage (lights/camera/ground).
- contact-sheet.png, contact-sheet-side.png (side depth proof),
  *-preview.png, *-preview-side.png, *-alpha.png stills.
- anim/<prop>-loop/frame_*.png + anim/<prop>-loop-alpha.webm.

## Timeline mapping (build_chunks.py chunks)
Sandwich chunk2 seg1-2 + chunk5 seg5; restaurant chunk2 seg9-15,
chunk3 seg1-5, chunk5 seg4 (scale down for eaten); waiter chunk2
seg14-15 + chunk3 seg0-4; farm chunk3 seg7-13 + chunk4 seg0-4 +
chunk5 seg3; concept chunk5 seg0-5/8/10; bell chunk4 seg10,
chunk5 seg10-11, chunk6 seg0/3/5-6; Mars alpha every wide shot.

## Eye-check defects, named
- Stylized smooth procedural builds, not sculpted/textured studio
  assets; AgX renders pastel/desaturated vs the script palette.
- Waiter primary feathers read spiky; tray floats at the wingtip,
  not gripped. Restaurant MENU board bottom is slightly cropped in
  the 854x480 loop framing. Concept lips pale peach, not fiery.
- Farm Kevins are the held mesh in static pose (armature removed
  for instancing): bob/rock only, no chant mouth or arm movement.
  Kevin/Mars are vertex-color only, as held.
- Mirage is the same sandwich geometry transparent + flattened,
  not a refraction shader. Loops rendered at 4 Eevee samples:
  slight noise. Farm/concept/sandwich loops are 24 frames (step 2
  of the 48f cycle): play at 12fps or frame-double for 2s.
- GLBs carry many separate animation actions (one per animated
  object). Per-prop .blend files include the stage collection.
- Blender binary vanished from /usr/bin after a service restart
  mid-lane; GLBs verified by glTF parse (nodes/meshes/materials/
  animations) instead of reimport. Rebuild needs Blender 4.x:
  blender -b --factory-startup --python build_props.py
  then fixup_facing.py (quaternion rotation-mode facing fix).
