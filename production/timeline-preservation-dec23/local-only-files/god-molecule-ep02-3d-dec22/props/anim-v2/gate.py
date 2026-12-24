import sys, glob, os
from PIL import Image
import numpy as np
for prop in sys.argv[1:]:
    d=os.path.expanduser(f'~/workspace/god-molecule-ep02-3d-dec22/props/anim-v2/{prop}-loop')
    files=sorted(glob.glob(d+'/frame_*.png'))
    print(f'== {prop} files={len(files)}')
    worst={'l':9999,'r':9999,'t':9999,'b':9999}; maxedge=0; corners_bad=0; sizes=set(); modes=set()
    for f in files:
        im=Image.open(f); sizes.add(im.size); modes.add(im.mode)
        a=np.array(im)[:,:,3]
        ys,xs=np.where(a>0)
        if len(xs)==0: print(' EMPTY',f); continue
        l,r,t,b=int(xs.min()),int(853-xs.max()),int(ys.min()),int(479-ys.max())
        worst['l']=min(worst['l'],l); worst['r']=min(worst['r'],r); worst['t']=min(worst['t'],t); worst['b']=min(worst['b'],b)
        edge=int((a[0,:]>0).sum()+(a[-1,:]>0).sum()+(a[:,0]>0).sum()+(a[:,-1]>0).sum())
        maxedge=max(maxedge,edge)
        corners=[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])]
        if any(corners): corners_bad+=1
        print(f' {os.path.basename(f)} bbox=({xs.min()},{ys.min()},{xs.max()+1},{ys.max()+1}) margins L{l} R{r} T{t} B{b} edge_px={edge} corners={corners}')
    print(f' WORST margins {worst} max_edge_px={maxedge} corners_bad_frames={corners_bad} sizes={sizes} modes={modes}')
    print(' GATE', 'PASS' if len(files)==24 and min(worst.values())>=20 and maxedge==0 and corners_bad==0 and sizes=={(854,480)} else 'FAIL')
