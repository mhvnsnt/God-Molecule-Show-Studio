import json,os
meas=json.load(open(os.path.expanduser("~/workspace/god-molecule-animal-rig-registry-dec24/glb_measurements.json")))
# name: (plain, set, bodyplan, rig_needed, motion, priority)
Q="Quadruped rig: root/pelvis/spine x3/chest/neck/head/jaw/ears, tail chain x4-6, 4 legs (upper/lower/foot/toes) IK+FK, walk/trot/graze/idle clips"
QTAIL="Quadruped predator rig: spine/neck/head/jaw, long tail chain, 4 legs IK (digitigrade hind), walk/run/pounce clips"
BIRD="Bird rig: pelvis/spine/neck x3/head/beak, 2 wings (shoulder/elbow/wrist/feather fan) fold+flap, tail fan, 2 legs IK, flap/glide/perch clips"
FISH="Fish rig: spine chain x6-8 lateral undulation, jaw/gill, pectoral+pelvic+dorsal+tail fin bones, swim/turn clips"
SHARK="Shark rig: spine chain x8, jaw, pectoral/dorsal/caudal fin bones, gill slits morph, swim/bite clips"
WHALE="Cetacean rig: spine chain x8 vertical fluke, jaw, 2 flipper bones, tail fluke L/R, swim/breach clips"
CRAB="Decapod rig: carapace root, 2 claw arms (3 seg), 8 walking legs IK (3 seg each), antennae/eye stalks, sideways-walk clip"
SESS="Sessile: no locomotion rig needed; optional sway/pulse morph or 3-bone sway chain only"
def E(plain,set_,plan,rig,motion,prio): return dict(plain=plain,set=set_,body_plan=plan,rig_needed=rig,current_motion=motion,priority=prio)
LEG="computed vertex leg-swing shader (diagonal pairs) + body bob/roll/graze pitch; NO joints"
GLIDE="static body gliding on circular path, bank+bob; wings do not flap"
WING="wing-bend vertex flap shader + path flight; no wing joints"
CRAWL="computed vertex leg-swing shader + wander; no leg joints"
UND="travelling-wave vertex undulation shader (mode 0 lateral) + boids/path swim; no spine/fin bones"
FLK="vertical-fluke vertex undulation shader (mode 1) + path swim/breach arc; no spine/fluke bones"
L={}
# LAND HQ 30
land={
"cartoon-crocodile":E("Cartoon crocodile = THE ANTHRO ALLIGATOR-TYPE (upright biped)","land+marine surface","biped anthro reptile","ANTHRO BIPED RIG (specific, #1): humanoid pelvis/spine x3/chest/neck/head, hinged jaw + teeth row, brow/eye look, 2 arms (shoulder/elbow/wrist/clawed fingers x4), 2 digitigrade legs IK + clawed toes, thick tail chain x6 counter-balance, belly squash; clips: idle/walk/run/jaw-snap/swim/tail-sway","vertex leg-swing shader on upright body (land grazer) + pitch-corrected surface swim undulation (marine); arms/tail/jaw frozen in source pose",1),
"cartoon-hippo":E("Cartoon hippo (upright)","land+marine surface","biped anthro mammal","Anthro biped rig: humanoid spine/head/hinged jaw, 2 arms+fingers, 2 legs IK, ear wiggle; idle/walk/swim clips (same family as crocodile, no tail chain)",LEG+" ; marine flipper-stroke shader",2),
"low-poly-deer-doe":E("Deer (doe, low-poly)","land","quadruped ungulate",Q,LEG,3),
"low-poly-zebra":E("Zebra (low-poly)","land","quadruped ungulate",Q,LEG,3),
"low-poly-gray-wolf":E("Gray wolf (low-poly)","land","quadruped predator",QTAIL,LEG,3),
"cheetah":E("Cheetah","land","quadruped predator",QTAIL+" + flexible spine gallop",LEG,4),
"mountain-lion":E("Mountain lion","land","quadruped predator",QTAIL,LEG,4),
"golden-jackal":E("Golden jackal","land","quadruped predator",QTAIL,LEG,5),
"low-poly-bear":E("Bear","land","quadruped plantigrade",Q+" + jaw, can rear biped",LEG,5),
"low-poly-elephant":E("Elephant","land","quadruped pachyderm","Elephant rig: spine/neck/head, trunk chain x8, ear flaps, jaw/tusks, tail, 4 column legs IK; walk/ear-flap/trunk clips",LEG,4),
"low-poly-giraffe":E("Giraffe","land","quadruped long-neck","Giraffe rig: spine, neck chain x6, head/jaw/ossicones, tail, 4 long legs IK; walk/browse clips",LEG,5),
"argali-sheep":E("Argali sheep","land","quadruped ungulate",Q+" + horn/headbutt",LEG,6),
"tapir":E("Tapir","land","quadruped ungulate",Q+" + short trunk/proboscis chain",LEG,6),
"wallaroo":E("Wallaroo","land","biped hopper marsupial","Hopper rig: pelvis/spine/neck/head/ears, 2 small arms, 2 big hind legs IK, long tail chain tripod; hop/idle/graze clips","vertex leg-swing + hop bob; tail/arms frozen",5),
"ostrich":E("Ostrich","land","flightless bird","Ratite rig: pelvis/spine, neck chain x5, head/beak, vestigial wings, tail feathers, 2 long legs IK; walk/run/peck clips",LEG,6),
"low-poly-penguin":E("Penguin","land+marine","flightless bird / swimmer","Penguin rig: spine/neck/head/beak, 2 flipper wings, tail, 2 short legs IK; waddle/swim-porpoise clips","waddle roll + vertex leg-swing; marine flipper-stroke shader",5),
"flying-bald-eagle":E("Bald eagle","land (birds)","bird of prey",BIRD+" + talons",GLIDE,4),
"blue-jay":E("Blue jay","land (birds)","songbird",BIRD,GLIDE,6),
"great-hornbill":E("Great hornbill","land (birds)","bird",BIRD+" + heavy beak/casque head counterweight",GLIDE,6),
"low-poly-owl":E("Owl","land (birds)","bird of prey",BIRD+" + head-swivel neck x4, silent-flight wing shape",GLIDE,5),
"orchid-mantis":E("Orchid mantis (upright)","land","insect, raptorial","Mantis rig: abdomen chain, thorax, neck/head/compound eyes/antennae, 2 raptorial forelegs (coxa/femur/tibia/claw), 4 walking legs IK, wing cases; sway/strike clips",LEG+" (hero close-up, mantis tint)",4),
"burmese-python":E("Burmese python (coiled pose)","land","snake","Snake rig: spine chain x24-32, jaw (quad), tongue; slither/coil/strike clips. NOTE source is coiled pose - needs uncoil/retopo before rigging","glides as a coil, vertex swing; no spine",5),
"brown-tarantula":E("Brown tarantula","land","arachnid 8-leg","Spider rig: cephalothorax/abdomen, chelicerae/fangs, pedipalps, 8 legs IK (coxa/femur/patella/tibia/tarsus); walk/rear clips",CRAWL,5),
"desert-scorpion":E("Desert scorpion","land","arachnid","Scorpion rig: prosoma, mesosoma, metasoma tail chain x6 + stinger, 2 pedipalp claws, 8 legs IK, chelicerae; walk/sting clips",CRAWL,5),
"dung-beetle":E("Dung beetle","land","insect beetle","Beetle rig: head/antennae, thorax, elytra wing-cases hinge, abdomen, 6 legs IK; walk/push-ball clips",CRAWL,7),
"garden-snail":E("Garden snail","land","gastropod","Snail rig: foot undulation chain, shell root, head + 2 eye stalks + tentacles; glide/retract clips (soft-body, morph+chain)",CRAWL,7),
"low-poly-frog":E("Frog","land+marine surface","amphibian hopper","Frog rig: spine/head/jaw/throat sac, 2 forelegs, 2 hind legs IK (folded), toes; hop/swim/croak clips",CRAWL+" ; marine flipper-stroke shader",6),
"low-poly-butterfly":E("Butterfly","land (insects)","insect winged","Butterfly rig: head/antennae, thorax, abdomen chain, 4 wings (fore/hind hinge), 6 legs; flap/perch clips",WING,7),
"fuzzy-bumblebee":E("Bumblebee","land (insects)","insect winged","Bee rig: head/antennae, thorax, abdomen, 4 wings hinge, 6 legs, stinger; hover/flap clips",WING,7),
"blue_crab":E("Blue crab","land crawlers + marine benthic","decapod crab",CRAB,CRAWL+" ; marine benthic scuttle shader (mode 7), sideways travel",6),
"fox":E("Fox","land","quadruped predator","ALREADY RIGGED - no new rig needed; add graze/ear/tail polish clips only","source skeletal Survey/Walk/Run, Walk played in scene",0),
"horse":E("Horse","land","quadruped ungulate","Quadruped rig (replace morphs): "+Q+" + mane/tail dynamics","PARTIAL: morph-target gallop clip only, no skeleton/joints/skin",4),
"stork":E("Stork","land (birds)","bird",BIRD+" (replace morphs)","PARTIAL: morph-target flap clip only, no skeleton",6),
"parrot":E("Parrot","land (birds)","bird",BIRD+" + zygodactyl feet (replace morphs)","PARTIAL: morph-target flap clip only, no skeleton",6),
"flamingo":E("Flamingo","land (birds)","bird",BIRD+" + S-neck chain, long legs (replace morphs)","PARTIAL: morph-target flap clip only, no skeleton",6),
"dragonfly":E("Dragonfly","land (insects, npc asset folder)","insect winged","Dragonfly rig: head/compound eyes, thorax, abdomen chain x8, 4 wings hinge, 6 legs; hover/dart clips","PARTIAL node rig: 23 named part nodes, 4 wing nodes flap by node rotation in code; no skin/joints/clips in file",7),
}
marine_extra={
"clownfish":E("Clownfish","marine school","fish",FISH,UND,8),"yellow-tang":E("Yellow tang","marine school","fish",FISH,UND,8),
"goldfish":E("Goldfish","marine school","fish",FISH+" + flowing tail fin bones",UND,8),"koi-fish":E("Koi","marine school","fish",FISH,UND,8),
"parrotfish":E("Parrotfish","marine school","fish",FISH,UND,8),"discus-fish":E("Discus fish","marine school","fish",FISH+" (deep body, small amplitude)",UND,8),
"betta-fish":E("Betta fish","marine school","fish",FISH+" + veil fin bones",UND,8),"pufferfish":E("Pufferfish","marine school","fish",FISH+" + inflate morph",UND,8),
"lionfish":E("Lionfish","marine school","fish",FISH+" + venomous spine/fin-ray bones",UND,8),
"great-white-shark":E("Great white shark","marine hero","shark",SHARK,UND,4),"hammerhead-shark":E("Hammerhead shark","marine hero","shark",SHARK+" + cephalofoil head",UND,5),
"tiger-shark":E("Tiger shark","marine hero","shark",SHARK,UND,5),"whale-shark":E("Whale shark","marine hero","shark",SHARK+" + mouth-open filter morph",UND,5),
"swordfish":E("Swordfish","marine","fish billfish",FISH+" + bill/sail dorsal",UND,6),"sailfish":E("Sailfish","marine","fish billfish",FISH+" + sail raise/lower",UND,6),
"halibut":E("Halibut","marine","flatfish","Flatfish rig: spine chain vertical-wave, fin fringe bones, eye stalks; swim/settle clips",UND,7),
"dunkleosteus-armored-fish":E("Dunkleosteus","marine hero","armored fish",FISH+" + armored head plate/jaw snap",UND,6),
"giant-manta-ray":E("Giant manta ray","marine hero","ray","Ray rig: spine, 2 wing chains x5 (flap wave), cephalic fins, tail whip, jaw; flap/glide clips","ray wing-flap vertex shader (mode 2); no wing bones",4),
"spotted-eagle-ray":E("Spotted eagle ray","marine","ray","Ray rig: as manta + long tail chain","ray wing-flap vertex shader (mode 2)",6),
"green-sea-turtle":E("Green sea turtle","marine","sea turtle","Turtle rig: shell root, neck/head/jaw, 2 front flippers (3 seg), 2 rear flippers, tail; swim stroke clips","flipper-stroke vertex shader (mode 3)",5),
"humpback-whale":E("Humpback whale","marine hero","whale",WHALE+" + long pectoral flippers, throat pouch morph",FLK,4),
"sperm-whale":E("Sperm whale","marine hero","whale",WHALE+" + jaw",FLK,5),"beluga-whale":E("Beluga whale","marine","whale",WHALE+" + melon morph, neck bend",FLK,6),
"bottlenose-dolphin":E("Bottlenose dolphin","marine","dolphin",WHALE,FLK,5),"spinner-dolphin":E("Spinner dolphin","marine","dolphin",WHALE+" + spin breach clip",FLK,6),
"orca":E("Orca","marine hero","dolphin/whale",WHALE,FLK,4),"narwhal":E("Narwhal","marine","whale",WHALE+" + tusk root",FLK,6),
"manatee":E("Manatee","marine","sirenian",WHALE+" + paddle fluke, lip morph",FLK,6),
"common-octopus":E("Common octopus","marine","cephalopod","Octopus rig: mantle/head/eyes, 8 arm chains x8-10 (IK + curl), siphon; crawl/jet/camouflage morph clips","mantle-pulse + arm-sway vertex shader (mode 5); arms not articulated",4),
"giant-squid":E("Giant squid","marine hero","cephalopod","Squid rig: mantle, head/eyes, 8 arms + 2 tentacle chains, fins; jet-pulse/grab clips","mantle-pulse vertex shader (mode 5)",5),
"cuttlefish":E("Cuttlefish","marine","cephalopod","Cuttle rig: mantle, fin fringe wave bones, 8 arms + 2 tentacles, W-pupil eyes; hover/jet clips","mantle-pulse vertex shader (mode 5)",6),
"moon-jellyfish":E("Moon jellyfish","marine","jellyfish","Jelly rig: bell morph/pulse bones x4, oral arms, tentacle chains x12+ (sim); pulse/drift clips","bell-pulse + tentacle-sway vertex shader (mode 4)",7),
"box-jellyfish":E("Box jellyfish","marine","jellyfish","Jelly rig: box bell, 4 pedalium + tentacle chains; pulse/swim clips","bell-pulse vertex shader (mode 4)",7),
"cartoon-mosasaurus":E("Mosasaurus (cartoon)","marine hero","marine reptile","Mosasaur rig: spine chain x10 lateral, jaw, 4 flippers, tail fluke; swim/bite clips",UND,5),
"cartoon-plesiosaur":E("Plesiosaur (cartoon)","marine hero","marine reptile","Plesiosaur rig: body spine, long neck chain x8, head/jaw, 4 flippers; swim clips","flipper-stroke vertex shader (mode 3)",5),
"red-crab":E("Red crab","marine benthic","decapod crab",CRAB,"benthic scuttle vertex shader (mode 7), sideways travel",7),
"fiddler-crab":E("Fiddler crab","marine benthic","decapod crab",CRAB+" + one oversized claw wave", "benthic scuttle shader (mode 7)",7),
"hermit-crab":E("Hermit crab","marine benthic","decapod crab",CRAB+" + shell root, abdomen curl","benthic scuttle shader (mode 7)",7),
"horseshoe-crab":E("Horseshoe crab","marine benthic","chelicerate","Horseshoe rig: prosoma/opisthosoma hinge, telson tail, 6 leg pairs under shell, book gills; walk/flip clips","benthic scuttle shader (mode 7)",7),
"shrimp":E("Shrimp","marine benthic","decapod shrimp","Shrimp rig: carapace, abdomen chain x6 curl, tail fan, antennae chains, swimmerets, walking legs; flick-escape clip","benthic scuttle shader (mode 7)",7),
"mantis_shrimp":E("Mantis shrimp","marine benthic","stomatopod","Mantis-shrimp rig: carapace, stalk eyes, raptorial appendages (strike), abdomen chain, tail fan; strike clip","benthic scuttle shader (mode 7); pale scan",6),
"brain-coral":E("Brain coral","marine reef","sessile coral",SESS,"gentle sway shader (mode 6); static reef",9),
"staghorn-coral":E("Staghorn coral","marine reef","sessile coral",SESS,"gentle sway shader (mode 6)",9),
"sea-anemone":E("Sea anemone","marine reef","sessile cnidarian","Anemone rig: column + tentacle chains x20 (sim sway), mouth; pulse clip","gentle sway shader (mode 6)",8),
"sand-dollar":E("Sand dollar","marine reef","echinoderm",SESS+" + spine fuzz morph","current sway shader (mode 6)",9),
}
npc={
"door_tender":E("Door Tender","NPC side inhabitant","living door","NPC rig: door slab hinge, eye look, mouth morph, 2 tube arms (shoulder/elbow/wrist/fingers), 2 legs/boots IK; idle/wave/bow clips","static part-node model (49 nodes), whole-node bob/turn in code; no skin/clips",3),
"rain_carrier":E("Rain Carrier","NPC side inhabitant","living vessel","NPC rig: vessel root, eyes/cheeks, umbrella hinge, 2 arms+fingers, feet; idle/walk clips","static part-node model (73 nodes); no skin/clips",4),
"bell_cousin":E("Bell Cousin","NPC side inhabitant","living bell","NPC rig: bell swing pivot, clapper, eyes, 2 arms, feet; ring/sway clips","static part-node model (56 nodes); no skin/clips",4),
"lantern_keeper":E("Lantern Keeper","NPC side inhabitant","living lantern","NPC rig: lantern root, eyes, 2 arms, feet, light flicker; idle/walk clips","static part-node model (39 nodes); no skin/clips",4),
}
allsp={**land,**marine_extra}
def measured(name):
 for s in ("land_hq","land_legacy","marine","npc"):
  if name in meas[s]: return s,meas[s][name]
 return None,{}
rows=[]
for name,e in allsp.items():
 src,m=measured(name)
 if m.get("joints",0)>0 and m.get("skin_weights"): status="RIGGED"
 elif m.get("morph_targets",0)>0 or name=="dragonfly": status="PARTIAL"
 else: status="UNRIGGED"
 rows.append(dict(id=name,**e,status=status,measured_in=src,skins=m.get("skins",0),joints=m.get("joints",0),clips=m.get("clips",[]),morph_targets=m.get("morph_targets",0),skin_weights=m.get("skin_weights",False),verts=m.get("verts"),nodes=m.get("nodes")))
npcrows=[]
for name,e in npc.items():
 src,m=measured(name)
 npcrows.append(dict(id=name,**e,status="UNRIGGED (NPC, part-node model)",measured_in=src,skins=0,joints=0,clips=[],morph_targets=0,skin_weights=False,verts=m.get("verts"),nodes=m.get("nodes")))
from collections import Counter
print(len(rows),Counter(r['status'] for r in rows), "npc",len(npcrows))
reg=dict(title="God Molecule animal rig registry Dec 24 2026",signed="Muse Fringe",status="NOT APPROVED - owner verdict pending; merged is not approved",
method="Every GLB in marine project assets (creatures_hq 30, creatures legacy, marine 50, npc 5) parsed directly: skins/joints/JOINTS_0 skin weights/animation clips/morph targets counted from file. Source pulls (flora-fauna 43, marine 39) also parsed: only Fox rigged there too, so decimation stripped nothing.",
anthro_alligator=dict(identity="cartoon-crocodile (Mint.gg CC0 cartoon crocodile) - upright biped green reptile with arms, clawed feet, tail, jaw; the only anthropomorphic alligator/crocodile-type model in any animal set. No file named alligator/anthro/lizard exists in God Molecule workspaces (searched).",
 status="UNRIGGED",joints=0,clips=[],rig_needed=land["cartoon-crocodile"]["rig_needed"],priority=1,
 appears="land grazer (3.8m) + marine surface swim; HQ creatures_hq/cartoon-crocodile.glb"),
totals=dict(unique_animals=len(rows),rigged=sum(r['status']=='RIGGED' for r in rows),partial=sum(r['status']=='PARTIAL' for r in rows),unrigged=sum(r['status']=='UNRIGGED' for r in rows),npc_separate=len(npcrows),
 note="81 unique animals = 30 land HQ + fox/horse/stork/parrot/flamingo + dragonfly + 45 marine-only (croc/hippo/penguin/frog/blue crab counted once, used land+marine). 4 sessile reef (brain/staghorn coral, anemone, sand dollar) counted UNRIGGED but need no locomotion rig."),
canon="ONE Mars default (double head occasional only); regular planet colors default, C noncanonical; no procedural substitutes; current animals kept as fallback, HQ alongside.",
animals=sorted(rows,key=lambda r:(r['priority'],r['id'])),npc=npcrows)
out=os.path.expanduser("~/workspace/god-molecule-animal-rig-registry-dec24")
json.dump(reg,open(out+"/ANIMAL_RIG_REGISTRY_DEC24.json","w"),indent=1)
# MD
md=[f"# God Molecule — every animal labeled RIGGED / PARTIAL / UNRIGGED (Dec 24, 2026)\n\n**NOT APPROVED — owner verdict pending. Merged is not approved.** Signed: Muse Fringe.\n",
f"## Totals (measured from the actual GLB files)\n\n- **{len(rows)} unique animals: {reg['totals']['rigged']} RIGGED, {reg['totals']['partial']} PARTIAL, {reg['totals']['unrigged']} UNRIGGED** (+4 NPC side inhabitants, all unrigged, listed separately).\n- RIGGED = real skeleton + skin weights in file. Only the **Fox** (24 joints, Survey/Walk/Run).\n- PARTIAL = morph-target clips, no skeleton (Horse, Stork, Parrot, Flamingo) or named part-nodes moved by code (Dragonfly wings).\n- UNRIGGED = static mesh; all motion is computed vertex shader (leg-swing / undulation / wing-bend / bell pulse) + whole-body path/bob. Source pulls parsed too — decimation stripped no rigs; sources were static.\n",
"## The anthropomorphic alligator-type thing\n\nIt is **cartoon-crocodile**: upright biped green crocodile with arms, clawed feet, thick tail and jaw (land grazer + marine surface swim). No alligator/anthro/lizard-named model exists in the God Molecule sets (searched filenames + registries). **UNRIGGED: 0 joints, 0 clips, 0 morphs.** It needs its own specific anthro biped rig (priority #1): humanoid pelvis/spine/chest/neck/head, hinged jaw + teeth, eye look, arms with clawed fingers, digitigrade legs IK, tail chain x6, idle/walk/run/jaw-snap/swim clips. Same family rig then covers cartoon hippo (also upright biped).\n"]
for st in ("RIGGED","PARTIAL","UNRIGGED"):
 md.append(f"\n## {st}\n\n| Priority | Animal | Set | Body plan | Measured | Current motion | Specific rig needed |\n|---|---|---|---|---|---|---|")
 for r in sorted([x for x in rows if x['status']==st],key=lambda r:(r['priority'],r['plain'])):
  md.append(f"| {r['priority']} | {r['plain']} (`{r['id']}`) | {r['set']} | {r['body_plan']} | {r['joints']} joints, clips {r['clips'] or 'none'}, morphs {r['morph_targets']} | {r['current_motion']} | {r['rig_needed']} |")
md.append("\n## NPC side inhabitants (separate, all UNRIGGED part-node models)\n\n| Priority | NPC | Measured | Specific rig needed |\n|---|---|---|---|")
for r in npcrows: md.append(f"| {r['priority']} | {r['plain']} (`{r['id']}`) | 0 joints, 0 clips, {r['nodes']} part nodes | {r['rig_needed']} |")
md.append("""
## Ranked rigging order (next)

1. **Anthro crocodile/alligator biped rig** (+ cartoon hippo on same family rig) — owner-named, hero close, currently frozen arms/tail/jaw.
2. Deer / zebra / wolf quadruped rig (low-poly named before; one quadruped template retargets to cheetah, mountain lion, jackal, bear, argali, tapir, giraffe, elephant variants).
3. Horse skeleton to replace morph gallop; eagle/owl bird rig (wings fold/flap) retargeting jay/hornbill/stork/parrot/flamingo/ostrich/penguin variants.
4. Marine heroes: shark spine+fin rig (great white first), orca/humpback cetacean rig, manta ray wing chains, octopus arm chains.
5. Mantis / tarantula / scorpion multi-leg IK; python spine chain (after uncoil); wallaroo hopper; frog.
6. Fish school spine+fin template (one rig, 9 school species), crab decapod template (5 crabs + shrimp/mantis shrimp), jelly bell+tentacles, turtle/plesiosaur flippers, mosasaur.
7. Insects (butterfly/bee/dragonfly/beetle/snail), NPC rigs (Door Tender first).
8. Sessile reef: no rig, sway only.

Canon kept: ONE Mars default (double head occasional only), regular colors default / C noncanonical, no procedural substitutes, current animals kept fallback with HQ alongside.

— Muse Fringe
""")
open(out+"/ANIMAL_RIG_REGISTRY_DEC24.md","w").write("\n".join(md))
print("written")
