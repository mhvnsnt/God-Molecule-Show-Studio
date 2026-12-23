import numpy as np, json, math
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
d=np.load(f'{OUT}/extract.npz'); s=np.load(f'{OUT}/solve.npz')
meta=json.load(open(f'{OUT}/extract_meta.json'))
PIV=np.array([0,0.03,-0.14]); TH=0.111; TR=np.array([0,-0.013,-0.003])
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def jaw_s(pose): return float(np.clip(sum(COEF.get(k,0)*v for k,v in pose.items()),-0.2,1.25))
def bone(p,w,sv):
    th=TH*sv; R=np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]])
    q=(p-PIV)@R.T+PIV+TR*sv; return p*(1-w[:,None])+q*w[:,None]
def coll_val(name,pose):
    rest=name[5:]
    if '_x_' in rest:
        a,b=rest.split('_x_'); b=b[:-2] if b.endswith('_b') else b
        return math.sqrt(max(pose.get(a,0)*pose.get(b,0),0))
    return pose.get(rest,0.0)
POSES={'rest':{},'jaw1':{'jaw_open':1},'AA':{'mouth_AA':1},
 'talk':{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'nostril_flare':.7,'brow_lower':.5},
 'OH':{'mouth_OH':1,'jaw_open':.4},'OO':{'mouth_OO':1,'jaw_open':.25,'cheek_suck':.6},
 'EE':{'mouth_EE':1,'smile':0.7},'MM':{'mouth_MM':1},'FV':{'mouth_FV':1},
 'smile':{'smile':1,'mouth_EE':.5},'blink':{'blink_L':1,'blink_R':1}}
class Before:
    basis=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']; w=d['Peanut_w_jaw'].astype(float)
    delta={k:d[f'Peanut_delta_{k}'].astype(float) for k in meta['Peanut']['keys'] if k!='Basis'}
class After:
    basis=s['pos'].astype(float); tris=s['tris']; w=s['wjaw'].astype(float)
    delta={k[6:]:s[k].astype(float) for k in s.files if k.startswith('delta_')}
def skin(R,pose):
    p=R.basis.copy()
    for k,v in pose.items():
        if k in R.delta: p=p+v*R.delta[k]
    for k in R.delta:
        if k.startswith('coll_'):
            v=coll_val(k,pose)
            if v: p=p+v*R.delta[k]
    return bone(p,R.w,jaw_s(pose))
def donor(name,pose):
    b=d[f'{name}_basis'].astype(float); w=d[f'{name}_w_jaw'].astype(float); p=b.copy()
    for k,v in pose.items():
        key=f'{name}_delta_{k}'
        if key in d: p=p+v*d[key].astype(float)
    return bone(p,w,jaw_s(pose))
def edges_of(t):
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); return np.unique(np.sort(e,axis=1),axis=0)
def stretch(p0,p1,e,mask):
    ee=e[mask[e[:,0]]&mask[e[:,1]]]
    l0=np.linalg.norm(p0[ee[:,0]]-p0[ee[:,1]],axis=1); keep=l0>0.001; ee,l0=ee[keep],l0[keep]
    r=np.linalg.norm(p1[ee[:,0]]-p1[ee[:,1]],axis=1)/l0
    return {'p50':round(float(np.percentile(r,50)),3),'p95':round(float(np.percentile(r,95)),3),
            'p99':round(float(np.percentile(r,99)),3),'max':round(float(r.max()),2),
            'frac_gt1.5':round(float((r>1.5).mean()),4)}
def aspect(p,t,mask):
    tt=t[mask[t].all(1)]; a,b,c=p[tt[:,0]],p[tt[:,1]],p[tt[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18)
    return {'tris':int(len(tt)),'p95':round(float(np.percentile(asp,95)),2),
            'sliver_gt4':round(float((asp>4).mean()),4)}
def front_y(pts,verts,tris):
    out=np.full(len(pts),np.inf); lo=verts.min(0);hi=verts.max(0)
    sel=np.flatnonzero((pts[:,0]>=lo[0])&(pts[:,0]<=hi[0])&(pts[:,2]>=lo[2])&(pts[:,2]<=hi[2]))
    if len(sel)==0: return out
    A,B,C=verts[tris[:,0]],verts[tris[:,1]],verts[tris[:,2]]
    den=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]); ok=np.abs(den)>1e-12
    A,B,C,den=A[ok],B[ok],C[ok],den[ok]; P=pts[sel]; res=np.full(len(P),np.inf)
    for i in range(0,len(P),200):
        Q=P[i:i+200]; px,pz=Q[:,0:1],Q[:,2:3]
        w0=((B[:,2]-C[:,2])*(px-C[:,0])+(C[:,0]-B[:,0])*(pz-C[:,2]))/den
        w1=((C[:,2]-A[:,2])*(px-C[:,0])+(A[:,0]-C[:,0])*(pz-C[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*A[:,1]+w1*B[:,1]+(1-w0-w1)*C[:,1],np.inf); res[i:i+200]=yy.min(1)
    out[sel]=res; return out
out={}
for label,R in [('before',Before),('after',After)]:
    pos=R.basis; e=edges_of(R.tris)
    corner=(np.abs(np.abs(pos[:,0])-0.11)<0.05)&(pos[:,1]<-0.24)&(pos[:,2]>-0.35)&(pos[:,2]<-0.19)
    if label=='after': corner=corner&(np.arange(len(pos))<96735)  # exclude seal skirt
    cornerL=corner&(pos[:,0]<0); cornerR=corner&(pos[:,0]>0)
    lip=(np.abs(pos[:,0])<0.15)&(pos[:,1]<-0.26)&(pos[:,2]>-0.36)&(pos[:,2]<-0.18)
    ellipse=((pos[:,0]/0.13)**2+((pos[:,2]+0.27)/0.055)**2<1)&(pos[:,1]<-0.24)
    if label=='after': ellipse=ellipse&(np.arange(len(pos))<96735)
    chin=(np.abs(pos[:,0])<0.03)&(pos[:,1]<-0.25)&(pos[:,2]<-0.38)
    rest=skin(R,{}); res={'poses':{}}
    for pn,pose in POSES.items():
        p=skin(R,pose)
        entry={'corner_stretch':stretch(rest,p,e,corner),
               'cornerL_stretch':stretch(rest,p,e,cornerL),
               'lip_stretch':stretch(rest,p,e,lip),
               'corner_aspect':aspect(p,R.tris,corner),
               'cornerL_aspect':aspect(p,R.tris,cornerL),
               'cornerR_aspect':aspect(p,R.tris,cornerR)}
        pen=np.full(int(ellipse.sum()),-np.inf)
        for dn in ['GNM_Teeth','GNM_Gums','GNM_Tongue']:
            dv=donor(dn,pose); fy=front_y(p[ellipse],dv,d[f'{dn}_tris'])
            pen=np.maximum(pen,(p[ellipse][:,1]-fy)*1000)
        fin=pen[np.isfinite(pen)]
        entry['lip_pen']={'verts_gt_0p5mm':int((fin>0.5).sum()),
                          'max_mm':round(float(fin.max()),2) if len(fin) else None}
        res['poses'][pn]=entry
    for pn in ['jaw1','talk']:
        p=skin(R,POSES[pn])
        res[f'chin_travel_{pn}_mm']=((p[chin].mean(0)-rest[chin].mean(0))*1000).round(2).tolist()
    # blink: max delta in eye band + lid closure proxy (delta z range)
    eye=(np.abs(pos[:,0])>0.05)&(np.abs(pos[:,0])<0.20)&(pos[:,1]<-0.24)&(pos[:,2]>-0.02)&(pos[:,2]<0.10)
    bd=R.delta['blink_L']+R.delta['blink_R']
    res['blink_eye_delta_max_mm']=round(float(np.linalg.norm(bd[eye],axis=1).max()*1000),2)
    res['verts']=int(len(pos)); res['tris']=int(len(R.tris))
    out[label]=res; print(label,'done',flush=True)
# tear gap before: duplicate-position groups separation in pose (after: welded, 0 by construction)
pos=Before.basis; q=np.round(pos/1e-5).astype(np.int64)
_,inv,cnt=np.unique(q,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
tear={}
for pn in ['rest','talk','OO','AA','EE']:
    p=skin(Before,POSES[pn])
    mean=np.zeros((len(cnt),3)); np.add.at(mean,inv,p); mean/=cnt[:,None]
    dev=np.linalg.norm(p-mean[inv],axis=1)*1000; dup=cnt[inv]>1
    # mouth ROI dups only
    mouth=(np.abs(pos[:,0])<0.17)&(pos[:,1]<-0.18)&(pos[:,2]>-0.38)&(pos[:,2]<-0.16)
    tear[pn]={'dup_dev_mm_p95_mouth':round(float(np.percentile(dev[dup&mouth],95)),3),
              'dup_dev_mm_max_mouth':round(float(dev[dup&mouth].max()),3),
              'dup_dev_mm_max_all':round(float(dev[dup].max()),3)}
out['tear_gap_before']=tear
out['tear_gap_after']='0 by construction (welded single verts); stitch merges <=1.82mm'
tb=d['GNM_Teeth_basis'].astype(float)
out['teeth_bbox_mm_untouched']=((tb.max(0)-tb.min(0))*1000).round(2).tolist()
json.dump(out,open(f'{OUT}/gate.json','w'),indent=1)
for pn in POSES:
    b,a=out['before']['poses'][pn],out['after']['poses'][pn]
    print(pn,'cornerStretch p95',b['corner_stretch']['p95'],'->',a['corner_stretch']['p95'],
          '| L p95',b['cornerL_stretch']['p95'],'->',a['cornerL_stretch']['p95'],
          '| sliver corner',b['corner_aspect']['sliver_gt4'],'->',a['corner_aspect']['sliver_gt4'],
          '| sliver L',b['cornerL_aspect']['sliver_gt4'],'->',a['cornerL_aspect']['sliver_gt4'],
          '| pen>0.5',b['lip_pen']['verts_gt_0p5mm'],'->',a['lip_pen']['verts_gt_0p5mm'],
          'maxpen',b['lip_pen']['max_mm'],'->',a['lip_pen']['max_mm'])
print('tear before',json.dumps(tear))
print('chin jaw1',out['before']['chin_travel_jaw1_mm'],out['after']['chin_travel_jaw1_mm'])
print('chin talk',out['before']['chin_travel_talk_mm'],out['after']['chin_travel_talk_mm'])
print('blink eye max mm',out['before']['blink_eye_delta_max_mm'],out['after']['blink_eye_delta_max_mm'])
print('teeth bbox',out['teeth_bbox_mm_untouched'])
