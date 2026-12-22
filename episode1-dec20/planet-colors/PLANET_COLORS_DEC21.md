# God Molecule lane D - Planet Colors Registry + Proof (Dec 21, 2026)

Owner direction: planet colors like pink ground, green skies, atmosphere scientific but cartoony, noncanonical intentional.
**Canon status: NONCANONICAL INTENTIONAL, pending owner verdict.** These are designed palettes, not the accidental pink patches killed in Godot PR #109.

Method: segmented luminance-preserving palette map on existing world-v4 surface stills (sky zenith->horizon gradient + cloud detail, water/flora by source hue, ground shadow->base by terrain value, atmospheric fog band at horizon). No new procedural landscape; shapes/texture from world-v4. Renderer preset = palette hex + mechanisms in planet_colors_registry.json.

Proof: ~/workspace/your_files/god-molecule-planet-colors-dec21-contact.jpg (before|after|swatches) and god-molecule-planet-colors-dec21-proof.mp4 (1280x720, 24fps, 7.5s, before->wipe->after per planet). Eye-checked.

## Palettes

| Planet | Ground | Sky zenith->horizon | Fog | Water | Flora | Fauna body/accent | Exaggeration |
|---|---|---|---|---|---|---|---|
| Luph-73 20261 lush 0.97g N2/O2 rain | #E86AA8 (shadow #9E3A6E) | #14965E->#8FE3A8 | #CFF7D8 | #12B5C9 | #0E7A4D / #FFD23F | #FFF3D6 / #7A2E8F | x2.6 |
| Simidr-19 20262 savanna 0.84g N2/O2 + dust dust | #E87A8A (shadow #9E3A4A) | #3A9E3A->#E8F2A0 | #F2E8B8 | #1FA8A0 | #A85A12 / #5A7A1E | #E8D8B0 / #8A3A1E | x2.2 |
| Thokaor-23 20263 violet ocean 1.14g N2/O2 heavy, humid heavy rain | #C94F8E (shadow #6E2450) | #6FCF3A->#D8F7A8 | #E8F7C9 | #7A3AE0 | #12C9B0 / #FF5A8A | #B8F7FF / #FF5A8A | x2.8 |
| Ylaeio-2 20264 crystal 0.65g thin CO2/Ar/He thin, clear | #E87AA8 (shadow #9E4470) | #0E8A6E->#A8F2D0 | #D8F7EA | #3AC9E8 | #D95F9E / #8A6AE0 | #E8F7FF / #E86AA8 | x2.0 |
| Lukaph-62 20265 ember ringed 1.28g CO2/SO2 ash RINGED | #D94F6A (shadow #7A1E2E) | #8AC91A->#F2E86A | #F7F2B8 | #0E6E6E | #F27A1A / #FFD23F | #2A1A12 / #FFD23F | x2.4 |
| Ekmi-9 20266 frost ringed 0.72g N2/CH4 snow RINGED | #F2A8C4 (shadow #B86A8E) | #1FA88A->#C9F7E8 | #E8F7F2 | #1A5AC9 | #1E7A66 / #E88AB0 | #FFFFFF / #3A6EA8 | x2.3 |

## Scientific mechanisms (real effect, cartoon saturation)

### Luph-73 seed 20261
- **sky:** Rayleigh scattering (N2/O2, blue) carved into a green window: ozone Chappuis band absorbs orange-red, trace NO2 + spore/pollen Mie haze absorbs blue-violet; what survives to the eye is green. Real version = pale mint at horizon (seen on Earth in severe storms); cartoon pushes it to full canopy green.
- **ground:** Pink ground: rhodochrosite (MnCO3) + rose-quartz sand + bacteriorhodopsin halophile mats in wet soil. Bacteriorhodopsin is a real purple-pink photosynthetic pigment (retinal-based, pre-chlorophyll Earth). Wet rain climate spreads the mats as ground cover, not patches.
- **water:** Cyan water: pure-water absorption (red absorbed first) + dissolved copper carbonate traces shifting blue toward teal.
- **flora:** Deep green flora keeps chlorophyll; yellow accent flowers read against pink ground (complementary pop).
- **Readability:** fauna vs ground contrast 2.7:1, fauna accent vs sky 2.12:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.359->0.58 (no-flatten), green-sky frac 1.0, pink-ground frac 0.384, sky-vs-pink RGB dist 165.9, gate_pass=True

### Simidr-19 seed 20262
- **sky:** Dust Mie scattering: sub-micron iron-oxide dust forward-scatters and reddens direct sun, while the diffuse sky away from sun loses blue to dust absorption and red to ozone Chappuis -> yellow-green savanna sky. Dustier = greener-yellow, so weather drives sky color.
- **ground:** Peach-pink ground: hematite (Fe2O3) diluted in pale quartz sand = pink-orange, same pigment family as Mars red but washed out by rain seasons and pale parent rock.
- **water:** Teal waterholes: shallow water over pale pink sand mixes cyan absorption with pink bottom reflectance.
- **flora:** Amber dry grass (carotenoids after chlorophyll shutdown in dry season) + olive shrubs; amber on peach-pink separates by value, not hue.
- **Readability:** fauna vs ground contrast 1.96:1, fauna accent vs sky 2.27:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.33->0.501 (no-flatten), green-sky frac 1.0, pink-ground frac 0.774, sky-vs-pink RGB dist 127.0, gate_pass=True

### Thokaor-23 seed 20263
- **sky:** Chartreuse sky: thick humid air (1.14g, deep Rayleigh column) + dense ozone layer absorbing orange-red (Chappuis) + water-vapour continuum absorbing deep red; blue is eaten by Mie rain haze, leaving lime green. Heaviest air of the six = most saturated green.
- **ground:** Magenta-pink shores: purple sulfur bacteria + rhodochrosite muds at the violet-ocean edge; ground is the ocean pigment's land cousin, designed as one family.
- **water:** Violet ocean (kept from world-v4 identity): retinal/bacteriorhodopsin plankton blooms absorb green, reflect red+blue = violet. Real halophile blooms turn lakes exactly this pink-violet.
- **flora:** Cyan-teal flora: phycocyanin-dominant photosynthesis (blue-green algae pigment) harvesting the green sky light the ocean rejects.
- **Readability:** fauna vs ground contrast 3.56:1, fauna accent vs sky 1.51:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.417->0.544 (no-flatten), green-sky frac 1.0, pink-ground frac 0.423, sky-vs-pink RGB dist 140.9, gate_pass=True

### Ylaeio-2 seed 20264
- **sky:** Deep teal-green sky: thin air = weak Rayleigh (dark zenith like high altitude), plus permanent oxygen airglow at 557.7nm (the exact green of aurora) and argon emission lines; low gravity lets the airglow layer sit visible all day.
- **ground:** Pale rose crystal ground: rose quartz + kunzite (pink spodumene, manganese-tinted) crystal fields; pink is mineral, not soil, so it sparkles and stays clean in thin air.
- **water:** Icy cyan meltwater: pure-water red absorption, no plankton tint in thin cold air.
- **flora:** Pink crystal flora: kunzite/rose-quartz growths as the 'plants', lavender amethyst accent tips; flora and ground are one crystal family so the whole landmass reads pink against cyan water and teal-green sky.
- **Readability:** fauna vs ground contrast 2.47:1, fauna accent vs sky 1.45:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.444->0.54 (no-flatten), green-sky frac 1.0, pink-ground frac 0.328, sky-vs-pink RGB dist 125.4, gate_pass=True

### Lukaph-62 seed 20265
- **sky:** Acid green-yellow sky: SO2 absorbs blue/UV strongly, sulfur aerosol Mie haze scatters yellow-green, CO2 column deepens it (1.28g). Same family as Venus yellow + sulfur chemistry, pushed green. Ash falls tint the horizon sulfur-yellow.
- **ground:** Ember pink-red ground: hematite ash + sulfur-stained basalt; pink-red is iron oxide at high concentration, darkened by fresh ash in shadow areas.
- **water:** Dark teal acid lakes: dissolved copper/iron sulfates (copper sulfate is blue, iron sulfate green) in acid water = deep teal, steaming edges.
- **flora:** Ember-orange flora: carotenoid-heavy heat flora, orange against pink-red ground separates by saturation + dark fauna silhouettes carry readability.
- **Readability:** fauna vs ground contrast 4.2:1, fauna accent vs sky 1.39:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.732->0.7 (no-flatten), green-sky frac 0.769, pink-ground frac 0.74, sky-vs-pink RGB dist 154.9, gate_pass=True

### Ekmi-9 seed 20266
- **sky:** Mint-green sky: methane absorbs red (CH4 bands, why Neptune/Uranus are blue-green and Titan haze is orange); here cold N2/CH4 air with ice-crystal Mie scattering flips Titan orange to mint. Ring shadow bands cross the sky pale.
- **ground:** Pink snow: snow algae (Chlamydomonas nivalis, real 'watermelon snow' on Earth) blooms pink-red in the snowpack; designed as full pink snowfields, not patches. Coldest planet, softest pink.
- **water:** Deep blue melt lakes: pure-water absorption at depth, no sediment, strongest blue of the six against pink snow.
- **flora:** Frost-teal flora + pink coral accents: teal conifer-analogues with algae-pink new growth matching the snow.
- **Readability:** fauna vs ground contrast 1.88:1, fauna accent vs sky 1.77:1. Kevin/Mars silhouettes: keep dark outline + pale rim; fauna body chosen to contrast pink ground, accent to contrast green sky.
- **Measured gate:** mean sat 0.267->0.473 (no-flatten), green-sky frac 0.977, pink-ground frac 0.493, sky-vs-pink RGB dist 150.4, gate_pass=True

## Gate (all 6 PASS)
- No-flatten: recolored mean saturation >= 92% of world-v4 still (actual: rises on 5/6, Lukaph 0.732->0.700 within bound).
- Green sky: >=50% of top third green-hue (actual 0.77-1.00). Pink ground: >=22% of lower frame pink-hue (actual 0.33-0.77).
- Separation: green-sky vs pink-ground pixel RGB distance >=65 (actual 125-166).

## Honest defects / limits
- Recolor proof on world-v4 stills, NOT yet implemented in Godot/world renderer; registry hex+mechanisms are the preset to wire in on owner verdict.
- Fauna palette is swatch/contrast design only; no fauna in source stills to recolor.
- Simidr-19 flora/ground separation is the softest (amber-brown flora on rose ground, readable by value). Ekmi-9 teal flora mostly reads as pink snow in this still (source flora pale). Sky cloud detail is reduced by gradient (luminance detail kept, hue flattened by design).
- Exaggeration factors are design targets vs the pale real-world effect, not measured radiative transfer.

## Next (ranked)
1. Owner verdict on palettes (keep/tune per planet). 2. Wire approved palettes into Godot world presets (sky shader zenith/horizon/fog + ground/flora/water material tints) and re-proof in-engine. 3. Fauna tint pass once fauna models are in frame.
