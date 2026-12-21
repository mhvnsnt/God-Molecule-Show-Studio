# Whole-body turn chain standard (owner, Dec 20, 2026)

Defect: Kevin's head/neck/collarbones turned while shoulders/arms/body
stayed. A turn is never head-only, on any character, ever.

## Chain (fraction of total yaw)
Hips 0.18, Spine 0.14, Spine1 0.14, Spine2 0.16, Neck 0.16, Head 0.22.
Clavicles (Left/RightShoulder) +0.04 differential; clavicles and arms
are children of Spine2 and follow it. Implementation: `turn_chain.py`
`apply_turn(pose, total_yaw)`.

## Permanent gate (all characters)
At total turn 0.9 rad: shoulder-line yaw magnitude >= 50% of turn,
hip-line yaw > 5 deg, head yaw = full turn. Head-only yaw fails.
Measured Kevin: BEFORE head 51.6deg, shoulders 0deg, hips 0deg (FAIL).
AFTER head 51.6deg, shoulders 32.0deg, hips 9.3deg (PASS).

## Proof
`god-molecule-kevin-turn-chain-dec20.mp4` side-by-side, same camera,
turn right/back/left/back. Kevin static_v4 (approved fixed model).
