"""Whole-body turn chain standard (owner Dec 20, 2026).

Defect: head/neck/collarbones turned while shoulders/arms/body stayed.
Fix: a turn is distributed through the whole chain, never head-only.
Total yaw T is split Hips/Spine/Spine1/Spine2/Neck/Head; clavicles
(Left/RightShoulder) and arms are children of Spine2 and follow it,
plus a small clavicle differential so the shoulder line leads naturally.
Permanent gate for ALL characters: shoulder-line yaw and hip yaw must
track head yaw (see gate.py); head-only yaw FAILS.
"""
import copy

# fractions of total yaw per bone (sum = 1.0)
CHAIN = {"Hips": 0.18, "Spine": 0.14, "Spine1": 0.14,
         "Spine2": 0.16, "Neck": 0.16, "Head": 0.22}
CLAVICLE_DIFF = 0.04  # extra clavicle yaw fraction, both sides same sign


def apply_turn(pose, total_yaw):
    """Return pose dict with whole-body turn of total_yaw radians added."""
    p = {k: list(v) for k, v in pose.items()}
    for bone, frac in CHAIN.items():
        e = p.get(bone, [0.0, 0.0, 0.0])
        e[1] += frac * total_yaw
        p[bone] = e
    for side in ("Left", "Right"):
        b = side + "Shoulder"
        e = p.get(b, [0.0, 0.0, 0.0])
        e[1] += CLAVICLE_DIFF * total_yaw
        p[b] = e
    return {k: tuple(v) for k, v in p.items()}


def apply_turn_before(pose, total_yaw):
    """Defect reproduction: head/neck/collarbones only, body stays."""
    p = {k: list(v) for k, v in pose.items()}
    for bone, frac in (("Neck", 0.4), ("Head", 0.6),
                       ("LeftShoulder", 0.25), ("RightShoulder", 0.25)):
        e = p.get(bone, [0.0, 0.0, 0.0])
        e[1] += frac * total_yaw
        p[bone] = e
    return {k: tuple(v) for k, v in p.items()}
