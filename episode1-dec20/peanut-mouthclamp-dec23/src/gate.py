import numpy as np, json, math
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
d=np.load(f'{OUT}/extract.npz'); s=np.load(f'{OUT}/solve.npz'); meta=json.load(open(f'{OUT}/extract_meta.json'))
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
POSES={'rest':{},'jaw1':{'jaw_open':1},'AA':{'mouth_AA':1},'talk':{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'nostril_flare':.7,'brow_lower':.5},
 'OH':{'mouth_OH':1,'jaw_open':.4},'OO':{'mouth_OO':1,'jaw_open':.25,'cheek_suck':.6},'EE':{'mouth_EE':1},
 'MM':{'mouth_MM':1},'FV':{'mouth_FV':1},'smile':{'smile':1,'mouth_EE':.5},'upperlip':{'upper_lip_raise':1},
 'blink':{'blink_L':1,'blink_R':1}}
class Rig:
    def __init__(self,after):
        self.after=after
        if after:
            self.basis=s['skin_basis']; self.w=s['skin_w_jaw']
            self.delta={k:s[f'skin_delta_{k}'] for k in meta['Peanut']['keys'] if k!='Basis'}
            self.don={n:(s[f'{n}_basis'],s[f'{n}_w_jaw'],{k:s[f'{n}_delta_{k}'] for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO'] if f'{n}_delta_{k}' in s}) for n in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']}
            self.don['GNM_Tongue']=(s['GNM_Tongue_basis'],s['GNM_Tongue_w_jaw'],{k:s[f'GNM_Tongue_delta_{k}'] for k in meta['GNM_Tongue']['keys'] if k!='Basis'})
        else:
            self.basis=d['Peanut_basis']; self.w=d['Peanut_w_jaw']
            self.delta={k:d[f'Peanut_delta_{k}'] for k in meta['Peanut']['keys'] if k!='Basis'}
            self.don={}
            for n in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']:
                self.don[n]=(d[f'{n}_basis'],d[f'{n}_w_jaw'],{k:d[f'{n}_delta_{k}'] for k in meta[n]['keys'] if k!='Basis'})
    def skin(self,pose):
        p=self.basis.copy()
        for k,v in pose.items():
            if k in self.delta: p=p+v*self.delta[k]
        for k in self.delta:
            if k.startswith('coll_'):
                v=coll_val(k,pose)
                if v: p=p+v*self.delta[k]
        return bone(p,self.w,jaw_s(pose))
    def donor(self,n,pose):
        b,w,dl=self.don[n]; p=b.copy()
        for k,v in pose.items():
            if k in dl: p=p+v*dl[k]
        return bone(p,w,jaw_s(pose))
def edges_of(tris):
    e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]); return np.unique(np.sort(e,axis=1),axis=0)
def stretch(p0,p1,e,mask,minlen=0.001):
    ee=e[mask[e[:,0]]&mask[e[:,1]]]
    l0=np.linalg.norm(p0[ee[:,0]]-p0[ee[:,1]],axis=1); keep=l0>minlen; ee,l0=ee[keep],l0[keep]
    r=np.linalg.norm(p1[ee[:,0]]-p1[ee[:,1]],axis=1)/l0
    return {'edges':int(len(ee)),'p50':round(float(np.percentile(r,50)),3),'p95':round(float(np.percentile(r,95)),3),
            'p5':round(float(np.percentile(r,5)),3),'frac_gt1.5':round(float((r>1.5).mean()),4),'frac_lt0.67':round(float((r<0.67).mean()),4)}
def aspect(p,tris,mask):
    t=tris[mask[tris].all(1)]; a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18)
    return {'tris':int(len(t)),'p50':round(float(np.percentile(asp,50)),2),'p95':round(float(np.percentile(asp,95)),2),
            'sliver_gt4_frac':round(float((asp>4).mean()),4)}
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
pos=d['Peanut_basis']; tris=d['Peanut_tris']; e=edges_of(tris)
corner=(np.abs(np.abs(pos[:,0])-0.11)<0.05)&(pos[:,1]<-0.24)&(pos[:,2]>-0.35)&(pos[:,2]<-0.19)
lip=(np.abs(pos[:,0])<0.15)&(pos[:,1]<-0.26)&(pos[:,2]>-0.36)&(pos[:,2]<-0.18)
mouth_ellipse=((pos[:,0]/0.13)**2+((pos[:,2]+0.27)/0.055)**2<1)&(pos[:,1]<-0.24)
chin=(np.abs(pos[:,0])<0.03)&(pos[:,1]<-0.25)&(pos[:,2]<-0.38)
out={}
for label,after in [('before',False),('after',True)]:
    rig=Rig(after); R={'poses':{}}
    rest=rig.skin({})
    for pn,pose in POSES.items():
        p=rig.skin(pose); entry={'corner_stretch':stretch(rest,p,e,corner),'lip_stretch':stretch(rest,p,e,lip),
                                 'corner_aspect':aspect(p,tris,corner)}
        # penetration: lip skin verts vs teeth/gums/tongue front surface
        pen=np.full(mouth_ellipse.sum(),-np.inf)
        for dn in ['GNM_Teeth','GNM_Gums','GNM_Tongue']:
            dv=rig.donor(dn,pose); fy=front_y(p[mouth_ellipse],dv,d[f'{dn}_tris'])
            pen=np.maximum(pen,(p[mouth_ellipse][:,1]-fy)*1000)
        finite=pen[np.isfinite(pen)]
        entry['lip_pen']={'verts_gt_0p5mm':int((finite>0.5).sum()),'max_mm':round(float(finite.max()),2) if len(finite) else None}
        # upper gum/teeth displacement, lower stretch, sock stretch
        for dn in ['GNM_Gums','GNM_Teeth']:
            b,w,_=rig.don[dn]; dv=rig.donor(dn,pose); de=edges_of(d[f'{dn}_tris'])
            entry[dn]={'upper_disp_max_mm':round(float(np.linalg.norm(dv[w<0.5]-b[w<0.5],axis=1).max()*1000),3),
                       'lower_stretch':stretch(b,dv,de,w>=0.5,minlen=0.0005)}
        b,w,_=rig.don['GNM_MouthSock']; dv=rig.donor('GNM_MouthSock',pose)
        entry['sock_stretch']=stretch(b,dv,edges_of(d['GNM_MouthSock_tris']),np.ones(len(b),bool),minlen=0.0005)
        b,w,_=rig.don['GNM_Tongue']; dv=rig.donor('GNM_Tongue',pose)
        entry['tongue_stretch']=stretch(b,dv,edges_of(d['GNM_Tongue_tris']),np.ones(len(b),bool),minlen=0.0005)
        R['poses'][pn]=entry
    # chin travel jaw1 + talk; blink delta max in eye ROI
    for pn in ['jaw1','talk']:
        p=rig.skin(POSES[pn]); R[f'chin_travel_{pn}_mm']=((p[chin].mean(0)-rest[chin].mean(0))*1000).round(2).tolist()
    R['teeth_bbox_mm']=((rig.don['GNM_Teeth'][0].max(0)-rig.don['GNM_Teeth'][0].min(0))*1000).round(2).tolist()
    out[label]=R; print(label,'done',flush=True)
json.dump(out,open(f'{OUT}/gate.json','w'),indent=1)
for pn in POSES:
    b,a=out['before']['poses'][pn],out['after']['poses'][pn]
    print(pn,'corner p95 stretch',b['corner_stretch']['p95'],'->',a['corner_stretch']['p95'],
          '| sliver',b['corner_aspect']['sliver_gt4_frac'],'->',a['corner_aspect']['sliver_gt4_frac'],
          '| pen>0.5',b['lip_pen']['verts_gt_0p5mm'],'->',a['lip_pen']['verts_gt_0p5mm'],
          '| gumLo p95',b['GNM_Gums']['lower_stretch']['p95'],'->',a['GNM_Gums']['lower_stretch']['p95'],
          '| sock p95',b['sock_stretch']['p95'],'->',a['sock_stretch']['p95'])
print('chin jaw1',out['before']['chin_travel_jaw1_mm'],out['after']['chin_travel_jaw1_mm'])
print('chin talk',out['before']['chin_travel_talk_mm'],out['after']['chin_travel_talk_mm'])
print('teeth bbox',out['before']['teeth_bbox_mm'],out['after']['teeth_bbox_mm'])
