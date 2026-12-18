# Mars face gates (standard as of Dec 18, 2026 — later work may not go below these)

1. **Mouth inside gate**: every teeth, gum and tongue vertex is inside the head at rest (9-direction ray parity, majority vote). 0 outside. The gate must also catch a 40 mm forward push (self-test).
2. **Mouth placement is solved, never typed**: centreline, incisal edge on the lip-meet line and recess come from `renders/_rig_measure/mouth_anatomy.json`. No hand offsets in any script.
3. **Eye coverage gate**: 100 % of gaze rays through the open aperture hit the canon white eye (no dark rim, no socket showing).
4. **Blink gate**: 2,250 rays per eye from 6 angles (level, ±20° pitch, ±25° yaw, −35° pitch). At blink 1.0, 0 rays reach the eye before skin. The white fraction never rises from one blink frame to the next (0, .25, .5, .75, 1).
5. **Lid skin gate**: with the eyeballs hidden, the closed lids show skin, not painted eye-white.
6. **Rest pose on save**: all shape keys 0, jaw_open 0.
7. **Proof**: every change ships stills (open / half / closed eyes, mouth rest / AA / OH / EE) and a clip rendered from the .blend itself.
