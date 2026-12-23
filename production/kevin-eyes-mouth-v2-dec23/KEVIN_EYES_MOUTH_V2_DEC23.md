# Kevin eyes measured/seated + mouth aperture audit + GNM mouth/teeth + real organs (Dec 23, 2026)

**Candidate v2 NOT APPROVED — pending owner verdict.** Built on top of the only
approved Kevin rig `static_v6_approved`; approved body/legs/weights/voice
(Kokoro am_michael) byte-unchanged, Ep1 untouched. Supersedes PR #124
candidate defects (bright/round protruding eyes, ellipsoid skull/brain,
scratch palate/throat/uvula, throat red slab).

## Audit answer (measured from actual files)
- **Mouth aperture: YES, Kevin already had one.** Head mesh boundary-loop
  analysis finds a real 76-vertex mouth aperture loop: 55.7mm wide x 9.9mm
  high, depth x 98.7–122.2mm, centroid (0.114,-0.004,0.699). Owner was right.
- **Eye aperture: NO.** No boundary loop at the eyes; eyes were painted on
  head skin (dark cluster L centroid y+27.2mm z778.1mm, R y-35.4mm z777.0mm).
  That is why PR #124 had to cut an aperture, and why its globes looked googly.
- **Teeth/gums/tongue already in Kevin ARE Google GNM donor:** tongue
  933v/1824f and gums 1404v/2376f topology-identical to GNM donor
  (degree-sequence equal); teeth 738v upper + 738v lower = GNM
  upper/lower teeth+gums split (1440 = 738 teeth + 702 gums each side).
  Jaw bone pivot (0.052,0.009,0.744), chin drops 11.6mm at 0.16rad.
- **Mouth sock in Kevin was a reduced copy** (338v/608f vs GNM donor
  406v/752f). V2 seats the full GNM donor sock, affine-fitted to the measured
  Kevin sock seat bbox.
- **Teeth seating was already correct:** upper teeth front x123.7mm vs lip
  front x130.2mm = 6.4mm behind the lip (PR #124's 21.3mm used a mustache
  landmark — corrected here). Lip–teeth min distance >0 in rest/AA/OH/EE/MM/FV
  poses (worst EE 0.06mm near-contact, no penetration; gates_v2.json).
- PR #124 additions that were scratch: palate sheet, throat tube, uvula
  lathe, ellipsoid skull/brain. All replaced in v2 (below).

## V2 eyes (measured/computed)
- GNM donor eyeballs (Apache-2.0), midpoint-subdivided 771v→12,147v for smooth
  iris/pupil bands (no checker), fitted R=9.5mm globe to Kevin's narrow
  painted fissure (donor 29.2mm is GNM-frame scale, not Kevin's).
- Centers from measured painted-iris centroids; lid plane measured per side
  (L x118.2mm, R x113.2mm); corneal apex seated 0.8mm behind lid plane
  (recessed, not protruding). Iris 10mm dia, pupil 4mm, **iris color exact**
  measured dark brown L linear [0.071,0.028,0.016] R [0.067,0.027,0.015];
  sclera toned warm grey [0.17,0.155,0.135] (PR124 0.55 was the bright defect).
- Almond aperture cut 26x6mm (261 tris, candidate head copy only), lid-drape
  corrective wraps skin onto globe offset shell, whole-eye blink rotates lid
  about globe center: margin ends below lower fissure both sides (gates).
- Honest defect: aperture edge still slightly jagged in extreme closeup and
  visible globe band reads flat-topped; front rest matches painted narrow-eye
  read much closer than PR #124. Lid-margin rim built but left out of hero
  proof (read as a bar across the iris).

## V2 mouth/organs (real assets, no scratch)
- GNM: teeth/gums/tongue (already Kevin's, kept), full mouth sock (new seat),
  tongue speech keys (up/out/groove/retract; clearances to soft palate
  6.3–10.5mm, uvula 1.5–2.3mm, upper teeth 1.0–3.8mm — zero penetration).
- BodyParts3D 4.0 (c) The Database Center for Life Science, CC BY-SA 2.1
  Japan (LSDB archive lists CC BY), official isa_BP3D_4.0_obj_99.zip
  sha256 ac7d9ab0…504793 pulled Dec 23; per-part hashes in organ_registry.json:
  - Skull: 20 real bones (frontal, parietal/temporal/zygomatic/nasal/palatine
    L+R, occipital, sphenoid, ethmoid, vomer, maxilla L+R, mandible, inferior
    nasal concha L+R), cluster-decimated 74,754→24,787v, bbox-fitted inside
    Kevin head (min dist to skin 0.37mm at facial bones, brain 10.1mm).
  - Pink brain: 114 BP3D gyri/structures via held interior_skull_brain.obj
    (same BP3D source), 46,062v after decimation, inside skull.
  - Soft palate: uvular muscle + palatopharyngeus + levator/tensor veli
    palatini L+R; pharynx: superior/middle/inferior constrictors L+R;
    uvula: uvular muscle fitted hanging at palate back edge.
  - Gap stated plainly: BP3D isa set has no palate/pharynx mucosa surface
    (muscles only) — the GNM mouth sock provides the cavity surface. Z-Anatomy
    held blend (306MB) OOM-killed on open in this VM; its Soft palate/Uvula/
    Pharynx objects exist but were not extracted.
- Whole-face keys (brow/nostril/cheek/jawline) carried from PR124
  measured-anchor set, labelled not-GNM-kNN.

## Gates (gates_v2.json)
Blink closes below lower fissure L+R; lip–teeth >0 all talk poses; tongue
clearances >1mm; brain 10.1mm from skin; approved knee 5–62deg / zero
hyperextension / clearance +16.1mm / facing·velocity 1.0 carried by
byte-unchanged body/weights. Eye L: 14 lid verts inside globe radius outside
aperture ellipse = lid drape contact, intended.

## Files
build_v2.py, build_organs.py, render_v2.py, gates_v2.py, make_contact.py,
report_v2.json, gates_v2.json, organ_registry.json, kevin_v2_additions.npz,
kevin_v2_organs.npz, proof/ stills + contact + video.
Rebuild: python3 build_v2.py && python3 build_organs.py && blender -b --python render_v2.py
