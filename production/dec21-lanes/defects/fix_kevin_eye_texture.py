#!/usr/bin/env python3
"""Kevin eye shards: inpaint shard texels inside eye UV islands.
Needs eye mask png (from MediaPipe landmarks back-projection, gate8) + texture.
Diffusion inpaint (numpy only): shard = high local variance inside mask.
Usage: fix_kevin_eye_texture.py texture.png eye_mask.png out.png | --selftest
"""
import sys, numpy as np

def inpaint(img, mask, iters=400):
    out = img.astype(float).copy(); known = ~mask
    for _ in range(iters):
        avg = (np.roll(out,1,0)+np.roll(out,-1,0)+np.roll(out,1,1)+np.roll(out,-1,1))/4
        out[mask] = avg[mask]
    out[known] = img[known]
    return np.clip(out,0,255).astype(np.uint8)

def shard_mask(img, eye_mask, thresh=45):
    g = img.mean(axis=2)
    lap = np.abs(np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1)-4*g)
    m = eye_mask & (lap > thresh)
    for _ in range(6):  # dilate to cover shard interiors, stay inside eye island
        m = eye_mask & (m | np.roll(m,1,0) | np.roll(m,-1,0) | np.roll(m,1,1) | np.roll(m,-1,1))
    return m

def selftest():
    rng = np.random.default_rng(3)
    img = np.full((64,64,3), 210, np.uint8)
    eye = np.zeros((64,64), bool); eye[20:44,20:44] = True
    img[eye] = 245  # canon white
    img[28:36,28:36] = rng.integers(0,255,(8,8,3))  # shards
    m = shard_mask(img, eye); fixed = inpaint(img, m)
    print('shard texels', int(m.sum()), 'fixed mean', fixed[28:36,28:36].mean().round(1))
    assert m.sum() > 20 and fixed[28:36,28:36].mean() > 200
    print('eye texture selftest OK')

if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    else:
        from PIL import Image
        img = np.array(Image.open(sys.argv[1]).convert('RGB'))
        eye = np.array(Image.open(sys.argv[2]).convert('L')) > 127
        Image.fromarray(inpaint(img, shard_mask(img, eye))).save(sys.argv[3])
        print('wrote', sys.argv[3])
