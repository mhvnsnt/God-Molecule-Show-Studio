# God Molecule — MARINE LIFE + GTA6-level water (Dec 23, 2026)

**NOT APPROVED — owner verdict pending.** Signed: Muse Fringe.
Owner order: "fish, marine, sea creatures, fauna HQ, water GTA6 quality,
everything GTA6 quality, lawful any way."
Base = animal-facing pack (PR #138 line). Episode 1 untouched, Kevin
inside Mars floating head, **ONE Mars by default** (second head removed
from world build; occasional feature only, canon Dec 23), planet colours
DEFAULT regular (noncanonical key C only), 18,500,000,001 planets,
0 GTA/NMS files held/used/claimed. Lawful CC0 only, licenses recorded
in `MARINE_REGISTRY_DEC23.json`. No flat procedural shapes: every animal
is a real model.

## What was built

- **50 marine species, 271 individuals** on the violet-ocean hero roster
  (Thokaor-23, seed 20263), offshore reef basin SE of the island.
  39 new species pulled from Mint.gg CC0 (page licence verified per
  species, URLs + sha256 in registry) + 11 held species reused
  (clownfish, goldfish, dunkleosteus, mosasaurus, plesiosaur, crocodile,
  hippo, penguin, frog from Mint held; blue crab + mantis shrimp
  Smithsonian CC0 held).
- **Fish schools (boids)**: clownfish 22, yellow tang 24, goldfish 18,
  koi 16, parrotfish 14, discus 14, betta 10, pufferfish 10, lionfish 8
  = 136 school fish with separation/alignment/cohesion + reef orbit +
  depth keeping, tail-undulation swim shader (travelling wave,
  amplitude grows head→tail).
- **Heroes**: great white / hammerhead / tiger / whale shark, swordfish,
  sailfish, halibut, dunkleosteus, giant manta + spotted eagle ray
  (wing-flap shader), green sea turtle (flipper stroke), humpback /
  sperm / beluga whale, bottlenose + spinner dolphin, orca, narwhal,
  manatee (vertical fluke undulation, dolphin/orca/humpback porpoising
  breach arcs), common octopus, giant squid, cuttlefish (mantle pulse),
  moon + box jellyfish (bell pulse, tentacle sway), mosasaurus,
  plesiosaur, penguin/crocodile/hippo/frog surface swim.
- **Benthic + reef**: blue/red/fiddler/hermit/horseshoe crab, shrimp,
  mantis shrimp (crabs walk sideways, real crab gait), brain coral,
  staghorn coral, sea anemone, sand dollar (current sway).
- **HQ prep**: source ~19k tris → schools 6k/512px, swimmers 12k/1024,
  heroes 16k/1024, benthic 9k, reef 12k (`prep_marine.py`,
  `prep_marine_report.json`). Unit-length, bbox-centred, no rotation,
  native facing probed per species (red=+Z/blue=−Z contact sheets in
  proof). Head −Z exceptions found and offset: horseshoe crab, blue
  crab, mantis shrimp, common octopus. Pitch corrections for posed
  bodies: giant squid, crocodile, penguin, beluga, humpback, orca,
  dolphins.
- **Per-planet water rosters**: Luph-73 lush 32 species/220 ind.,
  Simidr-19 savanna 14/64, **Thokaor-23 violet ocean 50/271 (hero)**,
  Ylaeio-2 crystal 34/190, Lukaph-62 ember 12/60, Ekmi-9 frost 12/48.
  Roster switches with keys 1–6; per-planet water clarity + caustic tint.

## Water — GTA6-level target, lawful/VM limits (honest)

Own shader, no GTA material: **6-wave Gerstner** sum with analytic
normals, Jacobian crest foam, Schlick fresnel (F0 0.02), shore foam
band, whitecaps, sun glitter, subsurface crest glow, detail-normal
micro waves, horizon haze, transparency by fresnel (see fish from
above), Snell-window bright underside. **Refraction is an
approximation** (normal-perturbed shallow colour + caustic dapple; no
screen-texture refraction on Compatibility renderer). **FFT ocean NOT
executed** — no Vulkan ICD on this VM, labelled honestly.
Underwater: depth fog + absorption tint per planet, animated caustics
on seabed and bodies, god-ray shafts (soft-edged), bubble vents,
marine snow, wet specular/fresnel sheen on every animal.

## Gates (measured)

- **Facing · velocity, 900 frames, violet roster**: worst min dot
  **0.99999976**, all 46 mover species min ≥ 0.999999 (law = 1; crabs
  measured on sideways travel axis, jellyfish on bell axis). No
  backward swimming. `proof/marine_gate.json`.
- Undulation: tail-tip amplitude ratio 0.06–0.10 of body length,
  frequency matched to speed/length per species (gate file).
- Counts/species: 50 species / 271 individuals violet; per-planet
  rosters in gate telemetry.

## Proof

- `god-molecule-marine-dec23.mp4` — 25s normal speed (dt=1/8 @ 8fps),
  plain species/planet labels burned in, HUD off, CPU llvmpipe.
- `god-molecule-marine-dec23-contact.jpg` — 6 labelled stills + gate.
- Probe contact sheets (all 50 species, red=+Z) in pack proof.

## Honest defects / limits

- **Seahorse NOT held**: probed 9 Mint slugs, all 404; no lawful CC0
  model found this lane. Not faked with a procedural shape (banned).
- Source bodies are static CC0 meshes (no rig/anim in source): swim is
  travelling-wave vertex undulation, not skeletal fin animation.
  Fins/flippers move with the body wave; no separate fin bones.
- Crocodile/hippo/penguin/frog are upright cartoon source bodies
  (kept, pitch-corrected to prone/treading surface swim).
- Blue crab + mantis shrimp Smithsonian scans render pale/white.
- Brain coral source is a near-sphere; sits half-buried as a boulder coral.
- Water surface at grazing angles is still sparkly on llvmpipe;
  refraction approximated, FFT ocean not executed (no Vulkan).
- Proof render CPU 720×405 upscaled; no realtime fps claimed.
- HQ GLBs (24MB) stay local-active; repo pack carries code, shaders,
  registry, manifest hashes and proof. Models re-pullable from recorded
  CC0 URLs via `prep_marine.py`.

## Ranked next

1. Owner verdict on marine look + water; fix named defects only.
2. Seahorse + starfish + lobster lawful pull (Smithsonian/Poly Haven scan hunt).
3. Skeletal/rigged hero swimmers (shark/whale fin bones) on GPU Forward+ pass with FFT ocean when Vulkan route exists.
4. Kelp/seagrass beds + reef rock arches (real scanned models), tide pools on shore.
5. Predator-prey events: shark passes scatter the schools (boids flee), dolphin bow-riding Mars.

— Muse Fringe
