#!/usr/bin/env python3
"""Per-strand dread physics: verlet chains, root pinned, segment constraints,
head/shoulder collision spheres. Exports per-frame strand points npz for
Blender/Godot bone driving. Render in-engine only.
Usage: dread_spring_sim.py --selftest | dread_spring_sim.py strands.npz head_motion.npz out.npz
strands.npz: roots (S,3), lengths (S,), segments int
head_motion.npz: root_pos (F,S,3), colliders (F,C,4) xyz+radius, dt
"""
import sys, numpy as np

def simulate(roots, lengths, seg, root_pos, colliders, dt=1/24, gravity=-9.8, damping=0.985, iters=40):
    S = len(roots); F = root_pos.shape[0]
    rest = lengths / seg
    # init hanging down
    pts = roots[:,None,:] + np.linspace(0,1,seg+1)[None,:,None]*np.array([0,0,-1.0])*lengths[:,None,None]
    prev = pts.copy(); frames = np.zeros((F,S,seg+1,3))
    for f in range(F):
        vel = (pts-prev)*damping; prev = pts.copy()
        pts = pts + vel; pts[:,:,2] += gravity*dt*dt
        pts[:,0] = root_pos[f]
        for _ in range(iters):
            pts[:,0] = root_pos[f]
            d = pts[:,1:]-pts[:,:-1]; dist = np.linalg.norm(d,axis=2,keepdims=True)+1e-12
            diff = (dist-rest[:,None,None])/dist
            corr = d*diff
            pts[:,1:] -= corr*0.5; pts[:,:-1] += corr*0.5
            pts[:,0] = root_pos[f]
            for c in colliders[f]:
                delta = pts - c[:3]; dist = np.linalg.norm(delta,axis=2,keepdims=True)+1e-12
                inside = dist < c[3]
                pts = np.where(inside, c[:3] + delta/dist*c[3], pts)
                pts[:,0] = root_pos[f]
        frames[f] = pts
    return frames

def selftest():
    S, seg, F = 24, 8, 96
    ang = np.linspace(0, 2*np.pi, S, endpoint=False)
    roots = np.c_[0.09*np.cos(ang), 0.09*np.sin(ang), np.full(S,1.72)]
    lengths = np.full(S, 0.45)
    t = np.linspace(0,4,F)
    head = np.c_[0.06*np.sin(2*t), np.zeros(F), np.full(F,1.62)]
    root_pos = roots[None] + (head-head[0])[:,None]
    colliders = np.zeros((F,1,4)); colliders[:,0,:3]=head; colliders[:,0,3]=0.11
    fr = simulate(roots, lengths, seg, root_pos, colliders)
    seglen = np.linalg.norm(np.diff(fr,axis=2),axis=3)
    err = np.abs(seglen - lengths[0]/seg).max()
    pen = (np.linalg.norm(fr-head[:,None,None],axis=3) < 0.105).any()
    tip_sway = fr[-1,:,-1,0].std()
    print(f"max segment err {err:.4f}m  head penetration {pen}  tip sway std {tip_sway:.3f}")
    assert err < 0.01 and not pen
    print("dread selftest OK")

if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    else:
        s = np.load(sys.argv[1]); h = np.load(sys.argv[2])
        fr = simulate(s['roots'], s['lengths'], int(s['segments']), h['root_pos'], h['colliders'])
        np.savez_compressed(sys.argv[3], frames=fr); print('wrote', sys.argv[3], fr.shape)
