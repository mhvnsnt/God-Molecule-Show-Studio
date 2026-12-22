# Ep2 3D v2 square-crop / layering fix, Dec 22 2026
Owner verdict: house + waiter cool, official rigs, quality locked;
square crop windows permanently banned; Mars corner circular faded
gradient ombre distant; layering depth occlusion in scene.
Root cause: prop loops rendered oversized touching frame edges +
preview_ground slab in alpha + compositor TRIM cutting bottoms.
Fix: re-rendered house/waiter/sandwich/concept/farm loops from official
blends, ground slab hidden, camera fit full-visible >=5% margin,
gate_no_square_crop PASS all 120 frames (margin>=20px). Compositor
v2: grounded depth layout, contact shadows, atmospheric haze,
plate-foreground occlusion (Kevin/Mars walk in front), Mars thought
head circular radial ombre alpha 0.60 desat/blur distant.
Chunks 72x5+50=410s, full 410.01s, same edit/audio/subs.
Defects: house smaller/distant in close framings; concept mouth low
behind Kevin; farm green base is farm model ground; nextcut plate
square inset bottom-right pre-existing in plate; Rhubarb lip owed.
