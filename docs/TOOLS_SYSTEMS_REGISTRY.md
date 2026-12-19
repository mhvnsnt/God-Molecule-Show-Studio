# God Molecule — Tools & Systems Registry

**Show:** God Molecule (scientific / theoretic / hypothetical / ideological / conceptual 3D show)
**Cast / world:** Mars + Kevin; Gaussian-splat nested world (space → planet → setting → Kevin living inside Mars's head → thought/concept worlds → molecular level)
**Owner order (2026-12-19):** every board area to 100%, pulling and wiring in top industry-standard tools and systems — Toon Boom Harmony, Tahoma2D, Blender, GTA VI-class, WWE 2K26-class, and all top 3D-show tools; lighting, textures, water, gases, particles (air / space / water), reflections, god rays, and everything between.
**This file is the registry of record for that order.** It says, for each tool/system: what it does for *this* show, its honest status, and its source/license.

## Status key (honesty rules — never blurred)

| Status | Meaning |
|---|---|
| **Wired here** | Installed / in the pipeline for this show and usable now, free. |
| **Available free** | Free/open, verified route exists, not yet wired into this show's pipeline; wiring is a named next job, not a claim. |
| **Paid-gated** | Commercial/closed; not held. Never claim its output, features, or assets as ours. Use the free equivalent listed. |
| **Reference-only** | Class/standard to match (look, quality bar, system design). Its assets/code are **not held for this show** and were **not pulled**. Never claim otherwise. |

**Hard honesty lines (owner rules, permanent):**
1. **Toon Boom Harmony is paid/closed and not held.** Its free equivalents — Tahoma2D, OpenToonz, Blender Grease Pencil — are the wired route for 2D/2.5D work in this show.
2. **GTA VI and WWE 2K26 assets/code are NOT held for this show.** They appear here only as *class/standard reference* (lighting, water, weather, character/rig quality bar). Held GTA material elsewhere in the owner's repos is saves/layout/catalogue data only — no RAGE engine, meshes, water, or lighting code — and none of it is claimed as pulled into God Molecule.
3. **Free-unlimited routes first.** No paid/limited generation route is prepped as a gate; concept art and rigs come from free routes and locked reference.
4. **No procedural-prototype proof.** Systems below are proven on the real Mars/Kevin material and real splat worlds, assembled and performing in scene — never on flat stand-ins, floating pieces, or exploded sheets.
5. **Clean alpha / no square crops / no invisible window** applies to every 2D element composited into this 3D show; **facing gate** applies to Mars↔Kevin dialogue; **approval gate** applies to every character/concept/rig version (APPROVED / NOT APPROVED / SUPERSEDED, dated).
6. A status moves to **Wired here** only on proof (render/video in repo), never on install alone.

---

## 1. Core engines & renderers

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Blender 5.3.1 — Eevee (~/workspace/tools/blender-5.3.1-linux-x64, verified Dec 19; system 4.0.2 cannot open the 5.02 .blend files) | Real-time/preview render, look-dev, fast iteration on Mars/Kevin shots, splat-world plates, lighting tests | Wired here (5.3.1) | blender.org — GPL, free |
| Blender 5.3.1 — Cycles | Final-quality path-traced render: skin, volumetrics, god rays, caustics-adjacent water, molecular-scale glass/liquid | Wired here (5.3.1) | blender.org — GPL, free |
| Blender Compositor (node) | In-Blender comp: glare/bloom, mist pass, depth-of-field, color management (AgX), denoise | Wired here | Bundled with Blender — GPL |
| Godot 4 | Interactive/almost-interactive presentation layer, real-time nested-world navigation, promo/episode interactive cuts, Jolt physics scenes | Available free | godotengine.org — MIT, free |
| OpenImageDenoise / Cycles denoise | Clean low-sample volumetrics and interiors so render time stays sane | Wired here | Intel OpenImageDenoise — Apache-2.0, bundled |
| AgX / Filmic color management | Film-grade highlight rolloff for space, god rays, emissive molecules | Wired here | Bundled with Blender (OCIO) — free |
| OpenEXR multilayer pipeline | Render passes (beauty, depth, mist, cryptomatte) for comp and splat plate matching | Wired here | ASWF OpenEXR — BSD-style, free |
| Unreal Engine 5 (Lumen/Nanite class) | Real-time GI/geometry quality bar for world scenes | Reference-only | Epic — proprietary; not held, not claimed |
| GTA VI / RAGE class | Open-world lighting, water, weather, vegetation, reflection quality bar | Reference-only | Rockstar — proprietary; **assets/code not held for this show** |
| WWE 2K26 class | Character model/rig/animation quality bar (skin, hair, cloth, facial) | Reference-only | 2K/Visual Concepts — proprietary; **assets/code not held for this show** |

## 2. 2D / 2.5D animation (Harmony-class, free equivalents wired)

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Toon Boom Harmony | Industry 2D rig/cutout standard (deformers, node comp, lip-sync) — the bar, not the tool | Paid-gated | Toon Boom — commercial subscription; **not held** |
| Tahoma2D | Free Harmony/OpenToonz-lineage 2D: cutout rigs, onion-skin, inbetweens for concept-world inserts, diagrams, thought-world 2D layers | Available free | tahoma2d.org — BSD-style (OpenToonz fork), free |
| OpenToonz | Ghibli-lineage 2D production: scanning, ink/paint, effects, X-sheet timing for inserts | Available free | opentoonz.github.io — BSD, free |
| Blender Grease Pencil | 2D drawings living in 3D space: annotations, molecular diagrams, energy lines, 2D FX over splat worlds, cleanup | Wired here | Bundled with Blender — GPL |
| Krita | Concept art, model sheets, texture painting, storyboard frames | Available free | krita.org — GPL, free |
| Storyboarder / Blender VSE | Boards, animatic, edit timeline for promo + episode rough cut | Wired here (VSE) | Blender VSE GPL; Storyboarder MIT |
| Moho / TVPaint class | Bone/deformer 2D rig and hand-drawn quality bar | Reference-only | Commercial; not held |
| Gumball-hybrid / Foster's / Metalocalypse method | Mixed-media rig standard: clean alphas, exploded cutout sheets, assembled-character proof | Reference-only (method wired via Grease Pencil/Tahoma2D) | Production method, not software |

## 3. Characters — Mars & Kevin (face, body, rig, performance)

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| MediaPipe Face Mesh / Face Landmarker (478 landmarks) | Kevin/Mars face tracking: blink, mouth, teeth/jaw, lip-sync drive data from performance or reference | Wired here | Google MediaPipe — Apache-2.0, free |
| Rhubarb Lip Sync | Phoneme timing from dialogue audio → mouth-shape keys, industry indie standard | Available free | github.com/DanielSWolf/rhubarb-lip-sync — MIT, free |
| Blender shape keys + corrective sculpt | Mouth cavity, lip/cheek/brow morphs, visemes, blink lids (no white slivers), tongue | Wired here | Bundled — GPL |
| Rigify (Blender) | Full body/face rig base, IK/FK, retarget target for Mars/Kevin | Wired here | Bundled add-on — GPL |
| Auto-Rig Pro class | One-click rig/retarget quality bar | Reference-only | Commercial add-on; not held (Rigify is the wired route) |
| Mixamo / free mocap libraries | Body motion reference/base clips, retargeted onto show rigs | Available free | Adobe Mixamo — free with account, license per clip |
| SMPL / GNM-style parametric face/body models | Anatomy-correct face/body base reference (teeth, mouth cavity) | Available free | Research licenses vary — check per model before use |
| Hair systems (Blender curves / geometry nodes) | Kevin dreads physics-ready groom; Mars hair; attached to scalp, never ghost wig | Wired here | Bundled — GPL |
| Cloth simulation (Blender) | Kevin shirt (pinch fix, arms-down gate), Mars garments; per-material stiffness, collision, no phasing | Wired here | Bundled — GPL |
| Marvelous Designer class | Garment pattern/sewing quality bar | Reference-only | Commercial; not held |
| Skin/SSS shading (Principled BSDF) | Mars/Kevin skin, subsurface, sheen, clearcoat; zoomed-crop eye-check gate | Wired here | Bundled — GPL |
| WWE 2K26-class character standard | Skin/hair/cloth/facial fidelity bar for both leads | Reference-only | Proprietary; **not held for this show** |

## 4. Gaussian splat & nested-world capture

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| 3D Gaussian Splatting (3DGS) pipeline | Nested world itself: space→setting→head→molecule splat scenes (~1.1M splats / 5 levels / 10 settings held) | Wired here | Original 3DGS research code — free for research; check commercial terms per implementation |
| COLMAP | Camera pose / SfM from photos/video for splat reconstruction | Available free | colmap.github.io — BSD, free |
| gsplat / Nerfstudio | Training/rendering splats, dataset tooling, viewer export | Available free | Apache-2.0 / MIT, free |
| SuperSplat / PlayCanvas viewer | Browser splat inspection, cleanup, shareable world previews | Available free | PlayCanvas — MIT / free tier |
| Spark / three.js splat viewers | Web-embeddable splat scenes for promo/interactive episode | Available free | MIT, free |
| Blender 3DGS add-ons (splat import/render) | Splat worlds inside Blender scenes with Mars/Kevin, matched lighting, shadow catchers | Available free | Community add-ons — GPL/MIT, check per add-on |
| Godot 4 3DGS plugins | Real-time splat navigation in the interactive layer | Available free | Community plugins — MIT, check per plugin |
| Luma / Polycam class | Capture-to-splat convenience quality bar | Reference-only | Commercial/freemium; free tiers only if used, never a paid gate |

## 5. Lighting, atmosphere, volumetrics, god rays

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| HDRI lighting (Poly Haven) | Image-based light for every setting level; matched sun/sky per world | Available free | polyhaven.com — CC0 |
| Blender world / Nishita sky | Physical sky + sun for exterior settings, time-of-day | Wired here | Bundled — GPL |
| Volumetric scattering (Cycles/Eevee) | Fog, haze, atmosphere depth between nested levels, space nebula gas | Wired here | Bundled — GPL |
| God rays (volumetric light shafts) | Sun shafts through trees/windows/molecular structures; the signature "divine" light of the show | Wired here | Cycles volumetrics + compositor glare — GPL |
| Principled Volume / gas shading | Gases: nebula, steam, breath, chemical vapor, molecular clouds | Wired here | Bundled — GPL |
| Smoke/fire simulation (Mantaflow) | Fire, smoke, explosions, energy events at every scale | Wired here | Bundled with Blender — GPL |
| Light linking / light groups | Per-character/per-level light control (Kevin lit inside Mars's head independent of outer world) | Wired here | Bundled (Cycles) — GPL |
| GTA VI-class lighting/weather bar | Dynamic sky, wet reflections, atmospheric perspective standard | Reference-only | Proprietary; **not held** |
| Unreal Lumen-class GI bar | Real-time global illumination standard | Reference-only | Proprietary; not held |

## 6. Textures, materials, surfaces

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Poly Haven PBR textures + HDRIs | CC0 ground/rock/metal/wood/fabric surfaces for all settings | Available free | polyhaven.com — CC0 |
| ambientCG PBR materials | CC0 surfaces incl. dirt, grass, mud, concrete, water-adjacent rock | Available free | ambientcg.com — CC0 |
| Blender procedural materials (noise/musgrave/voronoi) | Molecular surfaces, energy fields, alien ground, infinite-detail closeups | Wired here | Bundled — GPL |
| Substance 3D class | PBR authoring quality bar | Reference-only | Adobe commercial; not held (procedural + CC0 is the wired route) |
| Quixel Megascans class | Photoscanned surface quality bar | Reference-only | Epic commercial; not held |
| Displacement / adaptive subdivision | Real silhouette detail: terrain, bark, rock, skin pores at molecular zoom | Wired here | Bundled (Cycles) — GPL |
| UDIM / texture painting (Blender/Krita) | Mars/Kevin hero textures, hand-painted detail | Wired here | GPL, free |

## 7. Water, ocean, fluids

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Ocean modifier (Blender) | Open water surface for world settings, animated waves/foam maps | Wired here | Bundled — GPL |
| FLIP fluids (Mantaflow liquid) | Splashes, pours, molecular liquid, Kevin-scale water interaction | Wired here | Bundled — GPL |
| FLIP Fluids add-on class | Production liquid quality/speed bar | Reference-only | Commercial add-on; not held (Mantaflow wired) |
| Water shader (transmission/absorption/foam) | Lakes, rain puddles, tanks, cellular fluid; refraction + reflection | Wired here | Bundled Principled/volume — GPL |
| Caustics (Cycles, light-path tricks) | Underwater/pool light patterns; honest note: true caustics are render-expensive, faked where needed and labelled | Wired here | Bundled — GPL |
| Godot 4 water shaders | Real-time water in interactive layer | Available free | MIT + community shaders |
| GTA VI-class water bar | Ocean/river/wet-surface standard | Reference-only | Proprietary; **not held** |

## 8. Particles — air, space, water

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Geometry Nodes particle systems | Dust motes in god rays, pollen, spores, molecular drift, starfields | Wired here | Bundled — GPL |
| Blender particle systems (hair/emitter) | Rain, snow, sparks, bubbles, plankton, debris | Wired here | Bundled — GPL |
| Point-cloud / volume-to-mesh | Nebula gas, molecular clouds, thought-world particulate matter | Wired here | Bundled — GPL |
| Bubbles / underwater particulate | Water-column life: bubbles, marine snow, god-ray shafts underwater | Wired here | Geometry Nodes + volumetrics — GPL |
| Space particulate (stars/asteroids/dust) | Nested-world outer levels; parallax depth on the dive | Wired here | Geometry Nodes — GPL |
| Niagara / Houdini-class particle bar | Film/game particle density and control standard | Reference-only | Proprietary; not held |
| Houdini (SideFX) | Procedural FX industry standard — the bar for destruction/fluids/particles | Paid-gated | Commercial; Apprentice free non-commercial only, not a production route |

## 9. Weather, vegetation, terrain, environment

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Weather system (rain/snow/wind/fog rigs) | Per-setting weather: rain streaks, wet surfaces, wind on trees/cloth/dreads | Wired here | Blender particles + volumetrics — GPL |
| Geometry Nodes vegetation scatter | Grass, trees, plants, ground cover with wind sway; no clone-row look (randomized scale/rotation/tint) | Wired here | Bundled — GPL |
| Sapling / tree generators + CC0 foliage | Hero trees per setting | Available free | Bundled add-on GPL; CC0 assets Poly Haven/ambientCG |
| Terrain (heightmap + displacement + scatter) | Ground, dirt, mud, rock formations for each nested level | Wired here | Bundled + CC0 height/texture sources |
| Dynamic sky / day-night rig | Time-of-day per scene, matched HDRI/sun | Wired here | Bundled Nishita + HDRI — GPL/CC0 |
| GTA VI-class vegetation/weather bar | Living-world density standard | Reference-only | Proprietary; **not held** |

## 10. Physics, breaking, collision

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Bullet physics (Blender rigid body) | Falling, stacking, impact, character-prop interaction | Wired here | Bullet — zlib license, bundled |
| Jolt physics (Godot 4) | Real-time rigid bodies in interactive layer | Available free | Jolt — MIT, bundled in Godot 4 |
| Cell Fracture (Blender add-on) | Breaking: rock, glass, molecular structures shattering with real shards | Wired here | Bundled add-on — GPL |
| Soft body / cloth / hair dynamics | Dreads, garments, organic deformation, squish | Wired here | Bundled — GPL |
| Collision everywhere (no phasing) | Characters/props/particles collide; penetration measured before any "fixed" claim | Wired here | Bundled — GPL |
| Euphoria / Endorphin-class dynamic motion bar | Physics-driven character reaction standard | Reference-only | Proprietary; not held for this show |
| Chaos (Unreal) destruction bar | Large-scale breaking standard | Reference-only | Proprietary; not held |

## 11. Reflections, glass, molecular scale

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| PBR reflections (GGX, clearcoat) | Wet ground, metal, eyes, molecular bonds; roughness variation, never mirror-flat everywhere | Wired here | Bundled — GPL |
| Glass / transmission shading | Molecules, lenses, tanks, ice; dispersion where Cycles allows, labelled fakes elsewhere | Wired here | Bundled — GPL |
| Screen-space / planar reflections (Eevee, Godot) | Real-time reflection in preview/interactive layers | Wired here (Eevee) / Available free (Godot) | GPL / MIT |
| Molecular visualization (ball-and-stick, space-filling, electron cloud) | The show's deepest level: atoms, bonds, orbitals, God Molecule itself | Wired here | Geometry Nodes + volumetrics — GPL |
| Blender Molecular / Atomic add-ons class | Scientific-structure import (PDB etc.) reference route | Available free | Community — GPL, check per add-on |

## 12. Audio, voice, lip sync

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Rhubarb Lip Sync | Dialogue → viseme timing for Mars/Kevin mouths | Available free | MIT, free |
| MediaPipe landmarks → face rig | Performance-driven blink/mouth/jaw on top of phoneme base | Wired here | Apache-2.0, free |
| Blender VSE / Audacity | Edit, mix, SFX placement; generated SFX kept, generated voice out (owner rule) | Wired here | GPL, free |
| Free-unlimited voice/concept generation routes | Concept art and reference only; final voice is performed/recorded, never slop-prompted | Available free | Per-route terms; no paid credits without ready-before-credits gate |
| Flow / Veo / Higgsfield class | Image-to-video generation bar (2D-route tool: panels/frames → shots; for this 3D show, previz/reference/inserts only) | Paid-gated / credit-limited | Commercial; ready-before-credits applies, free routes first |

## 13. Compositing, edit, delivery

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Blender Compositor | Glare, mist, DOF, color, splat-plate integration, clean-alpha comp | Wired here | GPL, bundled |
| Natron | Node comp (Nuke-class, free): keying, rotoscope, multi-pass EXR comp | Available free | natrongithub.github.io — GPL, free |
| Nuke / After Effects class | Film comp/motion-graphics quality bar | Reference-only / Paid-gated | Commercial; not held |
| DaVinci Resolve (free tier) | Final color grade, edit, delivery master | Available free | Blackmagic — free tier (Studio paid-gated, not needed) |
| FFmpeg | Encode/transcode, proof videos, frame extraction for eye-checks | Wired here | LGPL/GPL, free |
| OpenColorIO / AgX | Consistent color across Blender, comp, and grade | Wired here | BSD-style, free |

## 14. Pipeline, versioning, proof gates

| Tool / system | What it does for this show | Status | Source / license |
|---|---|---|---|
| Git + GitHub (show repos) | Every asset/scene/render landed on main same session, manifests/hashes, nothing hostage in temp/downloads | Wired here | Git GPL; GitHub account |
| Approval registry | Every Mars/Kevin concept/rig version: APPROVED / NOT APPROVED / SUPERSEDED with date + owner words | Wired here (this registry + repo docs) | Repo docs |
| Proof gate | Assembled character performing in scene, eye-checked, video for movement; defects named and shown, never withheld | Wired here (standing rule) | Owner rule |
| Clean-alpha / no-square-crop / no-invisible-window gate | Alpha-edge audit on every 2D piece; bound-clipping fails the render | Wired here (standing rule) | Owner rule |
| Facing gate | Mars↔Kevin face each other in dialogue unless scene direction says otherwise | Wired here (standing rule) | Owner rule |
| Render queue / resume (`--start` builders) | Long renders resume, never restart from zero | Wired here | Repo scripts |

---

## Board mapping (Dec 19 board → registry sections)

| Board area | Dec 19 state | Registry sections that carry it to 100% |
|---|---|---|
| Mars face | ~85 | §3 (landmarks, shape keys, SSS), §12 |
| Kevin face | ~80 | §3, §12 (Rhubarb + MediaPipe) |
| Kevin body / shirt | ~50, gate fail (pinch) | §3 cloth, §10 soft body/collision |
| Dreads | ~10 | §3 hair curves, §10 dynamics |
| Splat world | ~60 | §4, §5, §9 |
| Lighting / water / weather / vegetation / physics | ~5 | §5–§11 |
| Promo / episode | 0 | §2, §13, §14 — finish-first: one locked-scope promo/episode rough cut on real material before polish lanes |

## Named wiring jobs (Available free → Wired here, in order)

1. Tahoma2D + OpenToonz install and one real thought-world insert each, proof in repo.
2. Rhubarb lip-sync wired to Kevin/Mars mouth keys on a real dialogue line.
3. Poly Haven + ambientCG CC0 PBR/HDRI pack landed in repo (manifest + hashes), applied to one full setting.
4. Godot 4 interactive nested-world shell with Jolt physics and one splat level navigable.
5. Natron + DaVinci Resolve free-tier comp/grade path proven on one finished shot.
6. COLMAP → gsplat/Nerfstudio splat-training route proven on one new setting.
7. SuperSplat/Spark web viewer export of the nested world for shareable proof.
8. Blender 5.3.1 is the wired engine (system 4.0.2 cannot open 5.02 blends); re-prove each scene on Mars/Kevin material before claiming a 5.3 feature.

*No item above is claimed done until its proof (video/render) is in the repo and eye-checked. Paid-gated and reference-only rows are never upgraded by wording — only by the owner actually holding the tool, or by the free equivalent reaching the bar on proof.*
