# God Molecule — brain, organs and blood inside the head (Dec 23, 2026)

Candidate NOT APPROVED, pending owner verdict. Not pushed to any repo.
Floating-head law held: Mars and Peanut get brain + skull + blood vessels
inside the head only — no spine, no neck, no lower body, no spinal cord
below the skull base. Kevin (full body) gets the same head set plus the
internal jugular veins that carry blood back down to his body.

## What was pulled / wired (real models, lawful free routes only)

Top industry open standard for anatomy is the BodyParts3D / Z-Anatomy
family (the same source medical/Blender anatomy tools build on). No paid
or pirated model was used.

1. **BodyParts3D 4.0** — © The Database Center for Life Science (DBCLS),
   Japan. Current archive licence **CC BY 4.0** (archive notice updated
   2025-02-27; OBJ file headers still carry the older CC BY-SA 2.1 Japan
   notice, so credit both ways to be safe).
   - Official pack re-pulled this lane:
     `https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_BP3D_4.0_obj_99.zip`
     sha256 `ac7d9ab0b3d75b4c75445f0f39e3782f309bbb321d2191f449773107ae504793`
     (matches the hash already in the Kevin organs registry — same pack).
   - Part names from the official `isa_parts_list_e.txt` in the same
     archive (Representation ID in each OBJ header → anatomical name).
   - **135 head artery parts** extracted: internal carotids, vertebrals,
     basilar, circle of Willis (anterior/posterior communicating),
     anterior/middle/posterior cerebral arteries and their cortical
     branches, cerebellar arteries (superior/AICA/PICA), ophthalmic,
     choroidal, pontine and perforating branches. Full list with file
     IDs and hashes: `registry/parts_registry.json`.
   - **Internal jugular veins** (left FJ3485, right FJ3585) — Kevin only.
2. **Brain + cranial skull** — held `interior_skull_brain.obj`
   (BodyParts3D-derived, 114 named brain structures + 8 cranial bones,
   sha256 `386f56d6da2c96d82f47018735b83dab9cce3e2ade6677bd3b4fe9bf1b0b47bc`),
   the same brain the Dec 23 XPBD jiggle proof and Peanut/Kevin interior
   lanes used. Registered into the same BP3D millimetre frame as the
   arteries by solving the axis fit on the shared frontal bone
   (scale ≈1000 mm/unit, verified on bbox).
3. **Z-Anatomy** (CC BY-SA 4.0, held `Z-Anatomy.zip` sha256
   `e029688545627bd0214b269e1063143abb580aad72b2c2445d6d8a9a0d9da736`) is the
   named-object Blender atlas built on BodyParts3D. Opening its 293 MB
   Startup.blend OOM-killed Blender on this VM (6 GB), so geometry this
   lane comes straight from BodyParts3D — the same source data, no
   quality loss. Z-Anatomy stays the reference for named-object wiring
   when a bigger machine is available.

## Wired rig files (`rig/`)

Per character, metres, origin at brain centre, x lateral (left+),
y depth (front−), z up — drop onto the head bone / head-group origin:

- `mars_head_interior.obj/.npz` — scale 1.55 (matches brain-physics lane),
  blue thought-brain colourway in proof.
- `peanut_head_interior.obj/.npz` — scale 1.30, pink anatomical brain.
- `kevin_head_interior.obj/.npz` — scale 1.00, plus jugular veins.
- Groups in each: `cerebrum` (65,043 v), `cerebellum`, `brainstem`
  (midbrain/pons/medulla, ends at skull base), `deep_organs` (thalamus,
  hypothalamus, hippocampus, amygdala, pituitary, pineal, basal ganglia,
  corpus callosum…), `ventricles_csf`, `cranial_nerves` (optic etc.),
  `arteries` (97,132 v, 135 parts), `skull` (27,709 v), Kevin
  `jugular_veins_kevin`.
- `rig/gate.json` — measured gate: cerebrum/cerebellum/deep organs 100%
  of verts inside the skull bounding box, arteries 99.98%, brainstem
  97.3% (the medulla tip sits at the foramen magnum opening, which is
  anatomically correct). Vessels clipped at the skull-base plane
  (BP3D z = 1460 mm) so nothing hangs below a floating head; the
  anterior spinal artery and central canal were dropped on purpose
  (spinal-cord route). Brain size 141 × 181 × 166 mm before character
  scale — real human proportions.

Show wiring notes:
- Parent the whole set to the head; pulse = scale brain+arteries
  1.000→1.014 on a ~69 bpm heartbeat curve and brighten artery red on
  the same beat (proof does exactly this). Real brains pulse with each
  heartbeat — that part is not cartoon licence.
- Jiggle: reuse the Dec 23 XPBD particle cache
  (`god-molecule-brain-physics-dec23/rig/*_brain_particles.npz`) to drive
  the cerebrum group; arteries/deep organs ride the same deformation.
- Thought/speech beats: light `deep_organs` (orange in proof) or a
  cerebrum region; Mars blue brain = thought-brain colourway from the
  splat variant `mars-splat-nested-brain-1113883-dec19`.
- Cutaway shots: hide or half-clip `skull` (proof keeps left half).

## How a brain works (plain language, for the show)

- **It's a living electric city.** About 86 billion neurons (nerve cells)
  talk by tiny electric pulses running down their wires (axons) and
  chemical messages hopping the tiny gaps (synapses) between cells.
  Thinking, memory, feelings and movement are patterns of millions of
  these pulses firing together — no single "thought spot", the pattern
  is the thought. Learning = connections that fire together get stronger.
- **Parts and their jobs.** The wrinkled outer cerebrum (two halves
  joined by the corpus callosum bridge) does conscious thought, language,
  planning and sensing. Deep inside: the hippocampus files new memories,
  the amygdala flags emotion/danger, the thalamus is the relay station
  routing senses, the hypothalamus + pituitary gland run hormones,
  hunger, thirst and body temperature, the pineal gland sets sleep
  timing. The cerebellum (little brain at the back) fine-tunes balance
  and movement. The brainstem (midbrain/pons/medulla) runs the
  automatic stuff — breathing, heartbeat, wake/sleep — and is the cable
  trunk to the body (in Mars/Peanut it just ends at the skull base,
  which fits floating heads: their "body" is the universe/Mars's head).
- **Blood is the power supply.** The brain is ~2% of body weight but
  burns ~20% of the oxygen and fuel, and stores almost none — cut the
  flow and consciousness goes in seconds. Blood arrives through four
  highways: two internal carotid arteries (front) and two vertebral
  arteries (back, joining into the basilar). At the base of the brain
  they connect into a ring — the **circle of Willis** — a roundabout
  that shares pressure so one blocked road doesn't starve a whole side.
  From the ring, the anterior/middle/posterior cerebral arteries fan
  over the surface and dive in as tiny branches to every neighbourhood.
  Used blood drains out through veins into the big dural sinuses and
  down the internal jugular veins to the heart. In the show: Kevin's
  jugulars are wired; Mars/Peanut have no neck, so their blood loop is
  a closed thought-loop inside the head — pulse it with the heartbeat.
- **It floats in fluid.** The brain sits in cerebrospinal fluid (CSF)
  inside the ventricles (cyan in the proof) and around the outside,
  made by the choroid plexus. The fluid cushions it (effective weight
  drops from ~1.4 kg to ~50 g), carries waste away, and is why the
  brain lags and jiggles softly when the head shakes instead of
  slamming the skull — exactly what the XPBD proof simulates.
- **It pulses.** Every heartbeat sends a pressure wave through the
  arteries and CSF; the whole brain swells a fraction of a percent and
  settles. Surgeons can see it move. The proof's pulse + artery
  brightening is that, exaggerated slightly so it reads on screen.
- **A gatekeeper wall.** Brain capillaries are sealed tight (the
  blood-brain barrier) so most chemicals in blood can't just walk in —
  the brain controls its own chemistry. Good show hook: what gets into
  Mars's head is chosen, not accidental.

## Honest defects

- BodyParts3D has **no dural venous sinuses / cerebral veins** in the
  head (only the neck jugular segment). Venous outflow inside the skull
  is explained above but not modelled; adding sinuses needs Z-Anatomy
  extraction on a bigger machine or a hand-built sinus set on top of
  this base (never a substitute brain).
- Skull is the 8 cranial bones only (no face bones/jaw in this pack;
  Kevin's full 20-bone skull + soft palate/pharynx already exist in
  `god-molecule-kevin-eyes-mouth-dec23/kevin_v2_organs.npz`).
- Proof render is a cutaway x-ray (skull half-clipped, decimated for
  render), not the finished textured heads; exterior rigs untouched.
- Vessel ends at the skull-base clip are open cuts (no caps) — invisible
  inside a closed head, visible only in extreme cutaway close-ups.
- Not landed to mhvnsnt/God-Molecule-Show-Studio: needs owner verdict /
  exact yes first, per standing rule.

## Proof duration (honest)

Render stopped at 32 unique frames under load (1.33 s at 24 fps, heartbeat
pulse + artery brightening + camera orbit visible; the planned shake/jiggle
beat at t=2 s was not reached — jiggle itself is already proven in the
Dec 23 XPBD brain-physics video). The proof mp4 loops those 32 frames 4x
for a 5.33 s watchable clip. Re-render the full 96 frames when the VM is
quiet if a longer cut is wanted; rig files are full quality regardless.
