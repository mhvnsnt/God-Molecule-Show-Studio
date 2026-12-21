# Kevin walk hip/buttock shelf fix (Dec 20, 2026)

Owner defect (Dec 20 18:58 CST): walking legs do a backwards shelf at the
hip/buttock/pelvis connection; stepping forward, the leg top slides back
instead of connecting flush at pelvis to hip. Not an Episode 1 fix (already
posted): rig/environment upgrade for next cuts, next episode, next ideas.

## Root cause (measured)
Buttock/shorts-seat flesh ABOVE the hip joint (verts to z=0.213, joint
z=0.056) was weighted ~100% to UpLeg in static_v4. Above-pivot verts rotate
opposite the thigh: thigh swings forward, seat mass slides backward as a
shelf. Forward-swing buttock displacement v4: -28.3mm / -29.7mm mean
(5th percentile -55mm / -57mm), while thigh below joint moved +94.6mm.

## Fix: static_v5 hip weights
Above-joint buttock mass transfers UpLeg -> Hips (pelvis) with
height + backness falloff (trochanter keeps some leg), Laplacian smoothing
in the pelvis band, soft cap re-applied. Thigh below the joint stays on the
leg and rotates under the pelvis, flush at the hip crease.
- Rest pose unchanged; outside pelvis band weights byte-identical to v4.
- Head weights, shape keys (blink/AA/OH/EE/MM/FV/smile), bones, geometry,
  locked Kokoro am_michael voice untouched. Talk/blink safeguard exercised
  in proof (jaw + AA viseme + blink + locked voice muxed).
- static_v4 remains approved until owner verdict on v5; v5 is the candidate
  default for next cuts, not yet approved, Episode 1 unchanged.

## Gate (gate.json, per leg, +/-0.55 rad walk extremes)
- Forward swing buttock dx: -28.3/-29.7mm (v4) -> -2.9/-2.9mm (v5).
- Backward swing buttock dx: +61.8/+63.3mm -> +6.6/+6.6mm.
- Thigh swing preserved: +94.6mm -> +93.8mm (leg still strides).
- Pelvis edge stretch p99.9: 25.1-30.8 (v4 spike ring) -> 4.7-4.9 (v5).
  Honest: p99 rises 1.0 -> ~2.1-2.4 and frac>2 0.3% -> ~1.1-1.4%: the
  gluteal fold now stretches as the thigh rotates under a pelvis-held seat,
  which is the anatomical trade; eye-checked closeup shows no shelf/tear.
- Permanent gate for walk rigs: buttock/seat verts above hip joint must be
  pelvis-dominant; forward-swing seat displacement < 10mm mean while thigh
  stride > 80mm; side + back hip closeup eye-check before showing.

## Proof
- god-molecule-kevin-walk-hip-closeup-dec20.mp4 (8s, native 24fps,
  BEFORE v4 | AFTER v5, side hip 0-4s, back hip 4-8s, same walk cycle)
- god-molecule-kevin-walk-hip-contact-dec20.jpg
- build_hip_weights.py / render_closeup.py / gate.json in this pack.
- Local active: kevin_body_weights_v5_hip.npy, static_v5/ (kept for next
  cuts until verdict; binaries not in repo, rebuild via build script).
