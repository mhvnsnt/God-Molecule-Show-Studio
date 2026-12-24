# Pantera round 8 — warp fix (V6), Dec 19 2026

Not pushed; coordinator lands. Proof eye-checked (`proof/proof_sheet.png`,
`proof/proof_v5_vs_v6.png`): assembled Pantera performing heavy/medium/block/
intro/fist, crimson tail intact, fists curled, no exploded verts, no visible
regression vs V5 same pose.

## Headline finding: round7 warp numbers were stale
`tekken/warp.json` (04:13 UTC) was measured on an earlier sweep build;
`build_king.py` changed 04:24 and final V5 GLBs landed 04:49-04:52, but
REPORT.md copied the stale table. Re-measured current V5 with the exact
`warp.py` method: heavy p95 **1.148** (not 1.415), medium **1.156** (not
1.403), max edge **2.92/3.47** (not 18-19x), fist **1.050** (not 1.305).
Current V5 already beat V4 on every clip except fist p95 (1.050 vs 1.040).

## Real remaining warp found + fixed
1. **Tail (crimson/bronze)**: V5 body-reweight excluded Tail-dominant verts,
   but 254/481 tail verts were Hips-dominant, so the gaussian field injected
   LeftUpLeg weight-sum 133 into the tail. Tail mesh heavy p95 2.354, max
   6.01, 102 edges >1.5x (V4 tail: p95 1.015, max 1.04). Fix: restore exact
   V4 tail weights (same vert order/positions verified), freeze tail.
2. **Torso/back + glove fist transition**: diffuse multi-joint weights
   (torso mesh heavy p95 1.77, Head weight down to y=1.29; glove fist p95
   1.158). Fix: per-mesh Laplacian weight smoothing 16 rounds x 0.4,
   top-4 renormalized. Frozen untouched: fingers mesh, finger-dominant
   verts, head/teeth/eyes, tail. Prune/sharpen/cross-mesh smoothing and
   V4-weight restore were swept and all measured worse; smoothing-only won.
3. Classic has no tail/chain mesh; snow = classic weights (belt differs),
   crimson = bronze identical. Same pass applied to all four attires.

## Results (exact warp.py method, worst of 9 samples by p99)
| clip | V4 p95 | V5 current p95 | V6 classic p95 | V6 crimson p95 | V6 max | V6 frac>1.5 |
|---|---|---|---|---|---|---|
| intro_a | 1.247 | 1.125 | **1.106** | **1.099** | 4.13 | 0.83% |
| intro_b | 1.240 | 1.106 | **1.090** | **1.089** | 2.92 | 0.55% |
| neutral | 1.247 | 1.130 | **1.111** | **1.104** | 2.86 | 0.69% |
| t3_heavy | 1.253 | 1.148 | **1.115** | **1.107** | 2.88 | 0.84% |
| t3_medium | 1.272 | 1.156 | **1.124** | **1.115** | 4.00 | 0.81% |
| t3_block | 1.284 | 1.152 | **1.132** | **1.123** | 3.15 | 0.85% |
| win_a | 1.248 | 1.125 | **1.105** | **1.099** | 3.12 | 0.69% |
| walk | 1.262 | 1.155 | **1.124** | **1.113** | 3.06 | 0.88% |
| hand_fist | 1.040 | 1.050 | **1.033** | **1.029** | 2.45 | 0.21% |

Snow V6 = classic V6 numbers; bronze V6 = crimson V6 numbers.
Targets: all clips p95 <= V4 PASS; heavy/medium <1.28 PASS (<=1.124);
max edge <8 PASS (<=4.13); frac>1.5 <=2.5% PASS (<=0.88%).

Dense scan (all 35 clips, 25 samples each, `dense_scan.json`): classic V6
worst p95 1.161 (t3_sidestep_b), worst max 5.41 (jumps), worst frac 1.35%;
crimson V6 worst p95 1.148, max 5.41, frac 1.29%. V5 dense worst p95 1.190.

## Preservation gates
- 35 clips each, 0 dead joints, 0 bad weight sums, rest-pose max diff vs
  V5 = 0.0 m (weights-only patch; skeleton/clips/pivots untouched, so
  facing is identical to V5 by construction; `facing.json` recorded).
- Finger curl: fingertip positions identical to V5 to the mm in fist pose
  (index tip [0.750,1.381,-0.019] etc.); hand-region stretch improved
  p95 1.275 -> 1.237, frac>1.5 1.78% -> 1.42%. Palm vert shift mean 2.8mm.
- Changed verts ~7.1k/11.4k classic; frozen 4,079 (fingers/head/teeth/eyes).

## Files
- `out/{classic,snow_leopard,crimson_rage,bronze}_V6_warpfix.glb` + build_stats.json (sha256)
- `warp_round8.json`, `dense_scan.json`, `facing.json`
- `proof/proof_sheet.png`, `proof/proof_v5_vs_v6.png`, 8 frames
- `tools/` evaluator.py, weight_pass.py, build_round8.py, warp_round8.py, dense_scan.py, render_proof.py

## Ranked next
1. Land V6 as the King-skeleton attires; retire stale warp.json table in round7 REPORT.
2. Torso mesh p95 still ~1.65 in heavy (diluted overall) — next lever is King
   spine/shoulder pivot placement vs mesh (8-14cm offsets), not weights.
3. Re-render swap/fight scenes on V6 and re-run facing gate on the cut.
