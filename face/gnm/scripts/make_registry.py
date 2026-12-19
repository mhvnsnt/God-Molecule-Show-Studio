#!/usr/bin/env python3
import json, os, hashlib
ROOT=os.path.expanduser("~/workspace/god-molecule-wave5-gnm")
meas=json.load(open(f"{ROOT}/proof/gnm_measurements.json"))
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()
# OpenXR name -> (Mars shape key, FACS AU, DAZ Genesis-style dial label, region)
MAP={
 'brow_lowerer':('browFurrow','AU4 brow lowerer','Brow Squeeze / Brow Down','brow'),
 'cheek_puff':('cheekPuff','AU34 cheek puff','Cheeks Inflated','cheek'),
 'cheek_raiser':('cheekRaise','AU6 cheek raiser','Cheek Raise','cheek'),
 'cheek_suck':('cheekSuck','AU35 cheek suck','Cheeks Hollow','cheek'),
 'chin_raiser':('chinRaise','AU17 chin raiser','Chin Up','chin'),
 'dimpler':('dimpler','AU14 dimpler','Dimple','mouth'),
 'eyes_closed':('blink','AU43 eyes closed','Eyes Closed','eye'),
 'eyes_look_down':('gazeDown','M64 eyes down','Eye Look Down','eye'),
 'eyes_look_left':('gazeLeft','M61/M62 gaze','Eye Look Side','eye'),
 'eyes_look_right':('gazeRight','M61/M62 gaze','Eye Look Side','eye'),
 'eyes_look_up':('gazeUp','M63 eyes up','Eye Look Up','eye'),
 'inner_brow_raiser':('browLiftInner','AU1 inner brow raiser','Brow Inner Up','brow'),
 'jaw_drop':('jawOpen','AU26/27 jaw drop','Jaw Open','jaw'),
 'jaw_sideways_left':('jawLeft','AU30 jaw sideways','Jaw Side-Side','jaw'),
 'jaw_sideways_right':('jawRight','AU30 jaw sideways','Jaw Side-Side','jaw'),
 'jaw_thrust':('jawForward','AU29 jaw thrust','Jaw Forward','jaw'),
 'lid_tightener':('lidTighten','AU7 lid tightener','Eyelid Tighten','eye'),
 'lip_corner_depressor':('lipCornerDown','AU15 lip corner depressor','Mouth Corner Down','mouth'),
 'lip_corner_puller':('lipCornerUp','AU12 lip corner puller','Mouth Corner Up','mouth'),
 'lip_funneler':('lipFunnel','AU22 lip funneler','Lip Funnel','mouth'),
 'lip_pressor':('lipPress','AU24 lip pressor','Lips Pressed','mouth'),
 'lip_pucker':('lipPucker','AU18 lip pucker','Lip Pucker','mouth'),
 'lip_stretcher':('lipStretch','AU20 lip stretcher','Lip Stretch','mouth'),
 'lip_suck':('lipSuck','AU28 lip suck','Lip Suck','mouth'),
 'lip_tightener':('lipTighten','AU23 lip tightener','Lip Tighten','mouth'),
 'lips_toward':('lipsToward','AU22/18 lips toward','Lips Toward','mouth'),
 'lower_lip_depressor':('lowerLipDown','AU16 lower lip depressor','Lower Lip Down','mouth'),
 'mouth_left':('mouthLeft','AU30 mouth shift','Mouth Side-Side','mouth'),
 'mouth_right':('mouthRight','AU30 mouth shift','Mouth Side-Side','mouth'),
 'nose_wrinkler':('noseWrinkle','AU9 nose wrinkler','Nose Wrinkle / Sneer','nose'),
 'outer_brow_raiser':('browLiftOuter','AU2 outer brow raiser','Brow Outer Up','brow'),
 'upper_lid_raiser':('upperLidRaise','AU5 upper lid raiser','Eyelid Upper Up','eye'),
 'upper_lip_raiser':('upperLipRaise','AU10 upper lip raiser','Upper Lip Up','mouth'),
 'tongue_out':('tongueOut','tongue protrusion','Tongue Out','tongue'),
 'tongue_left':('tongueLeft','tongue lateral','Tongue Side','tongue'),
 'tongue_right':('tongueRight','tongue lateral','Tongue Side','tongue'),
 'tongue_up':('tongueUp','tongue raise','Tongue Up','tongue'),
 'tongue_down':('tongueDown','tongue lower','Tongue Down','tongue'),
}
import numpy as np
z=np.load(f"{ROOT}/data/gnm_openxr_head.npz",allow_pickle=False)
EN=list(z['expression_names'].astype(str))
dials=[]
for name in EN:
    base=name; side=None
    for suf,s in [('_l','L'),('_r','R'),('_lb','LB'),('_lt','LT'),('_rb','RB'),('_rt','RT'),('_b','B'),('_t','T')]:
        if name.endswith(suf) and name[:-len(suf)] in MAP:
            base=name[:-len(suf)]; side=s; break
    mars,au,daz,region=MAP[base]
    dials.append({
      "mars_shape_key": mars+(('_'+side) if side else ''),
      "gnm_openxr": name, "source": "GNM v4 OpenXR expression_basis (native)",
      "facs": au, "daz_genesis_style_dial": daz+((' '+side) if side else ''),
      "region": region, "range": [0,1], "default": 0,
      "max_displacement_mm_at_1.0": meas[name]['max_disp_mm'],
      "microexpression_use": "drive 0.08-0.35 for micro; 0.6-1.0 full; asymmetric L/R offsets sell life"})
# authored nostril family: GNM/OpenXR/ARKit have NO AU38; DAZ G9 packs do (Nostril More Open, NasalFlare)
AUTH=[('nostrilFlare','AU38 nostril dilator','Nasal Flare / Nostril More Open','flare'),
 ('nostrilWiden','AU38 lateral component','Nose Nostrils Wide','widen'),
 ('nostrilOpen','AU38 rim lift','Nostril Up / More Open','open'),
 ('nostrilExtend','alar lengthen (authored)','Nose Wings Up/Forward','extend'),
 ('nostrilCompress','AU39 nostril compressor','Nose Press','compress')]
for mars,au,daz,mode in AUTH:
    for side,gn in [('L',f'nostril_{mode}_l'),('R',f'nostril_{mode}_r')]:
        dials.append({
          "mars_shape_key": f"{mars}_{side}", "gnm_openxr": None,
          "source": "AUTHORED displacement field masked by GNM nose_region+left/right groups (scripts/render_gnm.py:nostril); NOT native GNM/OpenXR/ARKit",
          "facs": au, "daz_genesis_style_dial": f"{daz} {side}", "region":"nose",
          "range":[0,1],"default":0,
          "max_displacement_mm_at_1.0": meas[gn]['max_disp_mm'],
          "microexpression_use":"breathing 0.05-0.18 at breath rate; anger/effort flare 0.5-1.0; sniff = 2 quick 0.4 pulses"})
reg={
 "registry":"god-molecule Mars face dials <- Google GNM v4 (OpenXR semantic set) + authored AU38/AU39 nostril family",
 "version":"wave5-gnm 2026-12-19",
 "gnm_files":{
   "gnm_head.npz":{"bytes":os.path.getsize(f"{ROOT}/data/gnm_head.npz"),"sha256":sha(f"{ROOT}/data/gnm_head.npz"),
     "identity_dim":253,"expression_dim":383,
     "expression_names":"left_eye_region_000..099, right_eye_region_000..099, lower_face_region_000..149, tongue_mean, tongue_000..030, pupils_000 (PCA region basis, NOT semantic; no named nostril/brow dial)"},
   "gnm_openxr_head.npz":{"bytes":os.path.getsize(f"{ROOT}/data/gnm_openxr_head.npz"),"sha256":sha(f"{ROOT}/data/gnm_openxr_head.npz"),
     "identity_dim":126,"expression_dim":68,"expression_names":EN}},
 "gnm_mesh":{"vertices":17821,"triangles":35324,"quads":17662,
   "components":["skin","left_eye","right_eye","upper_teeth_and_gums","lower_teeth_and_gums","tongue"],
   "joints":["neck","head","left_eye","right_eye"],
   "vertex_groups":list(z['vertex_group_names'].astype(str))},
 "nostril_finding":"Neither GNM set contains a nostril dilator/flare dial. Full set = numbered PCA regions; OpenXR 68 = FACS-style semantic set whose only nose dials are nose_wrinkler_l/r (AU9, max 10.58mm). ARKit likewise lacks AU38/AU39. DAZ Genesis 9 ecosystem DOES ship them (JW Face Control: Nostril L/R More Open, Nostril Up; G9 FACS micro: NasalFlare). So Mars nostrilFlare/widen/open/extend/compress are authored here and measured: wing width 43.31mm neutral -> 48.35mm flare / 49.47mm widen at 1.0.",
 "dials":dials,
 "microexpression_presets":{
   "breathing_nostrils":{"nostrilFlare_L":0.14,"nostrilFlare_R":0.14,"note":"oscillate 0.03..0.16 at breath rate, phase-locked to chest"},
   "suppressed_anger":{"nostrilFlare_L":0.55,"nostrilFlare_R":0.5,"browFurrow_L":0.35,"browFurrow_R":0.35,"lidTighten_L":0.3,"lidTighten_R":0.3,"lipPress_L":0.4,"lipPress_R":0.4},
   "surprise_micro":{"browLiftInner_L":0.4,"browLiftInner_R":0.4,"browLiftOuter_L":0.35,"browLiftOuter_R":0.35,"upperLidRaise_L":0.4,"upperLidRaise_R":0.4,"jawOpen":0.15},
   "disgust_micro":{"noseWrinkle_L":0.45,"noseWrinkle_R":0.45,"nostrilCompress_L":0.3,"nostrilCompress_R":0.3,"upperLipRaise_L":0.3,"upperLipRaise_R":0.3},
   "genuine_smile":{"cheekRaise_L":0.6,"cheekRaise_R":0.6,"lipCornerUp_L":0.7,"lipCornerUp_R":0.65},
   "sniff":{"nostrilFlare_L":0.45,"nostrilFlare_R":0.45,"nostrilOpen_L":0.35,"nostrilOpen_R":0.35,"note":"two 120ms pulses"}} ,
 "transfer_to_mars":[
   "1. Correspondence: register Mars head to GNM template (landmarks: eye corners, nose tip/alar wings, lip corners, brow line) or use GNM as the DAZ-level base and fit Mars identity into identity basis (126 OpenXR / 253 full dims).",
   "2. Native dials: barycentric-transfer each expression_basis delta through the correspondence; bake as Mars shape keys with the mars_shape_key names above; keep L/R separate, range 0..1 (allow -0.2..1.2 in rig for overshoot).",
   "3. Nostril family: re-run the authored field on Mars using his nose/alar mask (same recipe, wing centre from his alar landmarks); gate on wing-width delta + no bridge/tip movement.",
   "4. Eyes/gaze: blink = shape key; gaze = left_eye/right_eye joint rotation (GNM joints), not shape keys; pupils_000 (full set) for pupil dilation.",
   "5. Oral attachment gate (owner law): teeth/gums/tongue are separate GNM components parented head/jaw; verify head-turn extremes, zero oral clipping, before any proof is shown.",
   "6. Tripo statue -> DAZ-level: do NOT rig the statue; fit GNM identity to Mars reference, transfer skin/texture/hair/dreads onto GNM topology, keep statue as identity reference only."],
 "interior_head":{
   "skull_brain_obj":"data/interior_skull_brain.obj",
   "source":"BodyParts3D 4.0 (c) The Database Center for Life Science, CC BY-SA 2.1 Japan, via brainlocation.com derived meshes (brain.bin/json, skull.bin/json)",
   "skull_bones":["FJ3200 frontal","FJ3274/FJ3380 parietal L/R","FJ3281/FJ3386 temporal L/R","FJ3309 occipital","FJ3394 sphenoid","FJ3199 ethmoid"],
   "brain_meshes":128,"note":"brain-case bones only in this derived set: NO facial bones/mandible/maxilla. Full BodyParts3D part-of archive (62MB) or Z-Anatomy (CC BY-SA 4.0, data/Z-Anatomy.zip) carries the rest; Z-Anatomy Startup.blend (293MB) timed out loading in Blender 4.0.2 under current machine load, not yet extracted.",
   "alignment":"BP3D mm frame -> GNM metre frame, offset [0,0.312,0.008]; skull top meets GNM cranial top; refine by ICP to Mars cranium on integration",
   "kevin":"cyan figure in proof is an 85mm scale mannequin ONLY, not the Kevin rig; real Kevin stands in a carved cranial-cavity room set, brain beside him"},
 "licenses":{
   "gnm":"Apache-2.0 (google/gnm-v4, checksums verified against v4_0/checksums.sha256)",
   "bodyparts3d_derived":"CC BY-SA 2.1 Japan - attribution + share-alike on derived interior meshes; keep interior files separately licensed in repo",
   "z_anatomy":"CC BY-SA 4.0 (some included components NC - verify per-object before commercial use; not used in proof renders)",
   "daz":"dial NAMES referenced for naming standard only; no DAZ assets included or redistributed"}}
json.dump(reg,open(f"{ROOT}/mars_face_dial_registry.json","w"),indent=1)
print("dials",len(dials),"registry written")
