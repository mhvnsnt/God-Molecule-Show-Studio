"""God Molecule Kevin+Mars performance wave 3 controllers, Dec 21 2026.
Ranked audit items 1,2,5 (armfinger KEVIN_RIG_AUDIT_RANKED_DEC20):
 1 foot roll heel-strike/flat/toe-off (ToeBase) + planted-foot grounding
 2 look-at solver + saccades + speech-tied blink
 5 idle weight shift / breathing life
Mars: look tracking + stateful dread spring-lag + blink.
Approved rig ONLY static_v6_approved. Mars floating head, silent.

Measured signs (this wave, FK probe on static_v6_approved):
- ToeBase local-X POSITIVE = toe dorsiflexion (tip rises: z -0.874 ->
  -0.838 per +0.4 rad both feet), same sagittal axis as Foot ankle.
  ToeBase Y/Z are lateral twist, never used.
- Kevin has NO eye bones and no eye-look shape dials (shape keys are
  blink/viseme/smile only), so saccades are implemented as fast head
  micro-shifts that LEAD the main gaze turn by ~80 ms (eye-lead proxy,
  stated honestly; Mars has real eye.L/eye.R bones and uses them).
"""
import math
import numpy as np

D = math.radians

def sm(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

def _interp(keys, ph):
    ph %= 1.0
    ks = sorted(keys)
    for i in range(len(ks)):
        p0, v0 = ks[i]; p1, v1 = ks[(i + 1) % len(ks)]
        span = (p1 - p0) % 1.0 or 1.0
        if ph >= p0 and (i == len(ks) - 1 or ph < ks[i + 1][0]):
            u = ((ph - p0) % 1.0) / span
            return v0 + (v1 - v0) * sm(u)
    return ks[0][1]

# Foot roll, phase 0 = heel strike, stance 0-0.60, swing 0.60-1.0.
# Ankle (dorsiflexion +): slight dorsi at strike, plantarflexion dip as
# foot slaps flat (loading), dorsi through midstance as tibia advances,
# strong plantarflexion at toe-off, neutral swing clearance.
ANKLE_ROLL = [(0.0, 4.0), (0.08, -7.0), (0.18, 2.0), (0.38, 13.0),
              (0.50, 6.0), (0.60, -24.0), (0.68, -10.0), (0.80, 3.0),
              (0.92, 5.0), (1.0, 4.0)]
# Toe MTP dorsiflexion (+ = toes bend up over planted toe pad):
# up at strike, flat in stance, heel-rise roll to ~48 deg at toe-off,
# release in swing.
TOE_ROLL = [(0.0, 10.0), (0.10, 2.0), (0.35, 4.0), (0.48, 22.0),
            (0.57, 42.0), (0.62, 48.0), (0.70, 12.0), (0.82, 6.0),
            (1.0, 10.0)]
TOE_LIMIT = (0.0, 55.0)   # MTP dorsiflexion ROM clamp
ANKLE_LIMIT = (-50.0, 25.0)

def foot_roll(side, phase):
    """Returns (pose dict Foot/ToeBase, ankle_deg, toe_deg)."""
    ankle = min(ANKLE_LIMIT[1], max(ANKLE_LIMIT[0], _interp(ANKLE_ROLL, phase)))
    toe = min(TOE_LIMIT[1], max(TOE_LIMIT[0], _interp(TOE_ROLL, phase)))
    return {side + "Foot": (D(ankle), 0.0, 0.0),
            side + "ToeBase": (D(toe), 0.0, 0.0)}, ankle, toe

def stance_weight(phase):
    """1 = fully planted stance, 0 = swing. Ramps at strike/toe-off."""
    ph = phase % 1.0
    if ph < 0.60:
        return sm(ph / 0.07) * (1.0 - sm((ph - 0.52) / 0.08)) if ph > 0.52 else sm(ph / 0.07)
    return 0.0

class Spring:
    """Stateful 2nd-order spring (dread lag, Mars head follow).
    Not sine-only: driven by target motion, integrates velocity."""
    def __init__(self, x0=0.0, stiff=38.0, damp=7.5):
        self.x, self.v, self.k, self.c = x0, 0.0, stiff, damp
    def step(self, target, dt):
        a = self.k * (target - self.x) - self.c * self.v
        self.v += a * dt; self.x += self.v * dt
        return self.x

class Saccades:
    """Seeded saccade schedule: fast micro gaze shifts. Each saccade
    steps in ~60 ms and decays back as the head catches up, so the
    micro-shift leads the slower head turn (eye-lead)."""
    def __init__(self, seed=21, dur=12.0, talk=(2.6, 7.61)):
        rng = np.random.default_rng(seed)
        self.events, t = [], 0.55
        while t < dur:
            talking = talk[0] <= t <= talk[1]
            gap = rng.uniform(0.45, 0.95) if talking else rng.uniform(0.8, 1.6)
            amp = rng.uniform(0.035, 0.075) * (1 if rng.random() < .5 else -1)
            self.events.append((t, amp, rng.uniform(-0.03, 0.03)))
            t += gap
    def offset(self, t):
        yaw = pitch = 0.0
        for (t0, ay, ap) in self.events:
            dt = t - t0
            if 0 <= dt < 0.55:
                step = sm(dt / 0.06) * math.exp(-dt / 0.22)
                yaw += ay * step; pitch += ap * step
        return yaw, pitch

def blink_train(t, talk=(2.6, 7.61), phrase_ends=(4.1, 7.61), seed_off=0.0):
    """Blink tied to speech: faster base rate while talking, plus a
    blink at phrase boundaries. Returns 0..1 lid closure."""
    talking = talk[0] <= t <= talk[1]
    period = 2.3 if talking else 3.4
    ph = (t + seed_off) % period
    v = max(0.0, 1 - abs(ph - .11) / .085) if ph < .24 else 0.0
    for pe in phrase_ends:
        dt = t - pe
        if 0 <= dt < .26:
            v = max(v, max(0.0, 1 - abs(dt - .12) / .09))
    return min(1.0, v)

def look_at_angles(head_world, target_world, facing_yaw):
    """Desired gaze yaw/pitch (rad) relative to body facing.
    World: x right-ish travel, y depth, z up. Facing yaw measured as
    Rz(face) applied to model front +x."""
    d = np.asarray(target_world, float) - np.asarray(head_world, float)
    world_yaw = math.atan2(d[1], d[0])
    rel = (world_yaw - facing_yaw + math.pi) % (2 * math.pi) - math.pi
    pitch = math.atan2(d[2], max(0.05, math.hypot(d[0], d[1])))
    return rel, pitch
