# Kevin clean turn fix, Dec 20 2026

Owner: arms crushed into body during turn = defect, cleaner rig +
self-collision. Legs hidden purposely in a scene can be a feature;
test proof must show whole body incl. legs.

## Root causes
1. Turn test used arms-down pose (hands crossed into belly) with no
   self-collision solver. Gate: hands/arm verts ~98mm inside torso
   ellipse, ~10k sampled verts penetrating at every turn angle.
2. Legs missing in test proof: raster header kev flag 1 drew only
   NTKT=840,361 triangles, cutting Kevin body before legs. Flag 2
   draws all NT=1,143,459. Permanent: test renders use flag 2 and
   full-body framing (head + feet in frame).

## Fix
- Clean pose: relaxed base + solver abduction delta 0.20 rad both
  arms (searched 0.175-0.20 per angle), forearm follow, outward z,
  clavicle differential. Turn chain v2: Hips .30 Spine .10 Spine1 .10
  Spine2 .12 Neck .14 Head .24 (less spine shear, hips/legs follow).
- Gate (gate.json, elliptical torso in Spine1 frame, arm-dominant
  verts): BEFORE min clearance -96 to -98mm, ~10-12k penetrating
  sampled verts all angles -0.9..0.9 rad. AFTER min clearance
  +5.0 to +10.0mm, 0 penetrating verts all angles.
- Permanent gate all characters: shoulder yaw >=50% turn, hip yaw
  >5deg at 0.9 rad, arm clearance >=0mm every sampled angle,
  full-body test framing head+feet, scene-hidden legs only when
  purposely staged in scene (feature), never in test proof.

## Safeguard
Static_v4 approved Kevin only (skin.bin 478a6fe8...). Talk exercised:
Rhubarb visemes AA/OH/EE/MM + jaw, blink_L/R, locked Kokoro
am_michael line01 audio muxed at 0.8s. Nothing regressed.

## Proof
- Side-by-side 8.0s 1280x360 faststart:
  ~/workspace/your_files/god-molecule-kevin-clean-turn-dec20.mp4
  sha256 5615ea3eb456e20ed2b9b162394e0465d4d99baacd702e81dae98cd9a03af011
- Contact: clean-contact.jpg (eye-checked: legs/feet present both
  sides, after arms clear of torso front and turned, whole body turns)
- Honest: 12fps test render, pose-space solver not cloth sim.
