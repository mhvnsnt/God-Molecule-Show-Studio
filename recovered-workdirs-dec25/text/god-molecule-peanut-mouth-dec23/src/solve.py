import numpy as np, json, math
from collections import defaultdict
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
d=np.load(f'{OUT}/extract.npz')
skin=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']; N=len(skin)
wjaw=d['Peanut_wjaw'].astype(float)
def skey(n): return d[f'Peanut_key_{n}'].astype(float)
# graph + dup avg
edges=set()
for a,b,c in tris:
    edges.add((a,b));edges.add((b,c));edges.add((c,a))
adj=[[] for _ in range(N)]
for a,b in edges: adj[a].append(b);adj[b].append(a)
adj=[np.array(x) for x in adj]
groups=defaultdict(list)
for i,p in enumerate(np.round(skin,5)): groups[tuple(p)].append(i)
_gid=np.arange(N)
for g in groups.values():
    if len(g)>1: _gid[g]=g[0]
_uniq,_inv=np.unique(_gid,return_inverse=True)
from scipy import sparse
_G=sparse.csr_matrix((np.ones(N),(_inv,np.arange(N))),shape=(len(_uniq),N))
_G=_G.multiply(1.0/np.asarray(_G.sum(1)).ravel()[:,None]).tocsr()
def dup_avg(f): return (_G@f)[_inv]
_ei=np.array([i for i in range(N) for _ in adj[i]]); _ej=np.concatenate(adj)
A=sparse.csr_matrix((np.ones(len(_ei)),(_ei,_ej)),shape=(N,N))
A=A.multiply(1.0/np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]).tocsr()
def smooth(f,iters,mask=None):
    f=f.copy()
    for _ in range(iters):
        nf=0.5*f+0.5*(A@f)
        if mask is not None: nf[~mask]=f[~mask]
        f=dup_avg(nf)
    return f
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
x,y,z=skin.T; ZC=-0.267
# ---------- 4. REST SEAL: bake measured mouth_MM delta, lip-masked ----------
d_ell=np.sqrt((x/0.165)**2+((z-ZC)/0.090)**2)
mask_seal=ss((1.12-d_ell)/0.45)*ss((-y-0.16)/0.14)
mask_seal=smooth(mask_seal.reshape(-1,1),8)[:,0]; mask_seal=np.clip(mask_seal,0,1)
seal=skey('mouth_MM')*mask_seal[:,None]
seal=dup_avg(seal)
basis1=skin+seal
print('seal max mm',np.linalg.norm(seal,axis=1).max()*1000,'verts>1mm',(np.linalg.norm(seal,axis=1)>0.001).sum(),
      'eye ROI seal max mm',np.linalg.norm(seal[(np.abs(z-0.02)<0.09)&(y<-0.1)],axis=1).max()*1000)
def center_gap(pts,label):
    m=(np.abs(pts[:,0])<0.02)&(pts[:,1]<-0.30)&(pts[:,2]>-0.36)&(pts[:,2]<-0.18)
    p=pts[m]; p=p[np.argsort(p[:,2])]; gaps=np.diff(p[:,2]); i=np.argmax(gaps)
    print(label,'center gap mm',round(gaps[i]*1000,1),'z',round(p[i,2],3),round(p[i+1,2],3))
    return gaps[i]*1000
center_gap(skin,'rest BEFORE'); center_gap(basis1,'rest AFTER seal')
for k in ['mouth_AA','mouth_EE','mouth_OH','smile','mouth_FV']:
    center_gap(basis1+skey(k),f'sealed+{k}')
# ---------- 2. CORNER SMOOTHING (Taubin, corner ROI) ----------
corner_w=np.zeros(N)
for sx in (-0.115,0.115):
    dist=np.sqrt((x-sx)**2+(y+0.31)**2+(z-ZC)**2)
    corner_w=np.maximum(corner_w,ss((0.075-dist)/0.045))
corner_w=smooth(corner_w.reshape(-1,1),6)[:,0]; corner_w=np.clip(corner_w,0,1)
def taubin(pts,w,iters=14):
    p=pts.copy()
    for it in range(iters):
        for lam in (0.5,-0.53):
            avg=A@p; p=p+w[:,None]*lam*(avg-p); p=dup_avg(p)
    return p
basis2=taubin(basis1,corner_w)
corner_delta=basis2-basis1
_mag=np.linalg.norm(corner_delta,axis=1); _cap=np.minimum(1,0.008/np.maximum(_mag,1e-9))
corner_delta=corner_delta*_cap[:,None]; basis2=basis1+corner_delta
print('corner smooth max move mm',np.linalg.norm(corner_delta,axis=1).max()*1000,
      'mean move corner verts mm',np.linalg.norm(corner_delta[corner_w>0.5],axis=1).mean()*1000)
center_gap(basis2,'rest AFTER seal+corner')
# seal2: lower lip rim forward/up to meet upper rim (measured 20mm recess, 1.5mm slit)
_ll=ss((z+0.315)/0.03)*ss((-0.258-z)/0.02)*ss((0.14-np.abs(x))/0.05)*ss((-basis2[:,1]-0.26)/0.08)
_ll=smooth(_ll.reshape(-1,1),8)[:,0]
seal2=np.zeros_like(basis2); seal2[:,1]=-0.013*_ll; seal2[:,2]=0.007*_ll
_ul=ss((z+0.275)/0.025)*ss((-0.228-z)/0.02)*ss((0.14-np.abs(x))/0.05)*ss((-basis2[:,1]-0.26)/0.08)
_ul=smooth(_ul.reshape(-1,1),8)[:,0]
seal2[:,1]+=-0.004*_ul; seal2[:,2]+=-0.006*_ul
basis2=basis2+dup_avg(seal2)
print('seal2 max mm',round(float(np.linalg.norm(seal2,axis=1).max())*1000,1))
# smooth talk-key deltas in corner ROI
TALK_KEYS=['jaw_open','mouth_AA','mouth_OH','mouth_EE','mouth_FV','smile','upper_lip_raise','lower_lip_depress','dimpler','lip_tighten']
new_deltas={}
for k in TALK_KEYS:
    dk=skey(k); sm=smooth(dk,10)
    new_deltas[k]=dup_avg(dk*(1-0.75*corner_w[:,None])+sm*(0.75*corner_w[:,None]))
# MM residual: extra press only
new_deltas['mouth_MM']=dup_avg(0.25*seal)
# ---------- 5. OO REBUILD: measured purse ----------
d_ell2=np.sqrt((x/0.155)**2+((z-ZC)/0.064)**2)
w_oo=ss((1.10-d_ell2)/0.40)*ss((-y-0.16)/0.14)
w_oo=w_oo*ss((-0.208-z)/0.025)
w_oo=smooth(w_oo.reshape(-1,1),8)[:,0]; w_oo=np.clip(w_oo,0,1)
inner=ss((1.0-d_ell2)/0.35)
frontness=ss((-basis2[:,1]-0.29)/0.05)
a=np.clip(ss((1.05-d_ell2)/0.25)*(0.55+0.45*frontness),0,1)*ss((-0.208-z)/0.025)
target=basis2.copy()
target[:,0]=basis2[:,0]*0.26
target[:,2]=ZC+(basis2[:,2]-ZC)*0.92
target[:,1]=basis2[:,1]-0.014*inner-0.002  # protrusion/eversion
oo_pos=basis2*(1-a[:,None])+target*a[:,None]
# blend to old OO outside ROI (cheeks keep old motion)
old_oo_pos=basis2+skey('mouth_OO')
oo_pos=oo_pos*w_oo[:,None]+old_oo_pos*(1-w_oo[:,None])
oo_pos=dup_avg(oo_pos)

# OO anatomical clamp: pursed lips must sit in front of teeth/gums front surface
def _front_y(pts,verts,tris_):
    out=np.full(len(pts),np.inf)
    Av=verts[tris_[:,0]];Bv=verts[tris_[:,1]];Cv=verts[tris_[:,2]]
    den=(Bv[:,2]-Cv[:,2])*(Av[:,0]-Cv[:,0])+(Cv[:,0]-Bv[:,0])*(Av[:,2]-Cv[:,2])
    ok=np.abs(den)>1e-12; Av,Bv,Cv,den=Av[ok],Bv[ok],Cv[ok],den[ok]
    for s0 in range(0,len(pts),200):
        Q=pts[s0:s0+200]; px=Q[:,0:1];pz=Q[:,2:3]
        w0=((Bv[:,2]-Cv[:,2])*(px-Cv[:,0])+(Cv[:,0]-Bv[:,0])*(pz-Cv[:,2]))/den
        w1=((Cv[:,2]-Av[:,2])*(px-Cv[:,0])+(Av[:,0]-Cv[:,0])*(pz-Cv[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*Av[:,1]+w1*Bv[:,1]+(1-w0-w1)*Cv[:,1],np.inf)
        out[s0:s0+200]=yy.min(1)
    return out
_te=d['GNM_Teeth_basis'].astype(float); _gu=d['GNM_Gums_basis'].astype(float)
_roi=np.flatnonzero(w_oo>0.05)
_fy=np.minimum(_front_y(oo_pos[_roi],_te,d['GNM_Teeth_tris']),_front_y(oo_pos[_roi],_gu,d['GNM_Gums_tris']))
_clamped=np.minimum(oo_pos[_roi,1],_fy-0.005)
print('OO y-clamp verts',int((_clamped<oo_pos[_roi,1]-0.001).sum()),'max clamp mm',round(float((oo_pos[_roi,1]-_clamped).max())*1000,1))
oo_pos[_roi,1]=np.where(np.isfinite(_fy),_clamped,oo_pos[_roi,1])
oo_pos=dup_avg(oo_pos)
# light smooth of OO delta in lip ROI for anatomical smoothness
oo_delta=oo_pos-basis2
sm=smooth(oo_delta,6); lipm=w_oo>0.05
oo_delta=np.where(lipm[:,None],0.7*oo_delta+0.3*sm,oo_delta); oo_delta=dup_avg(oo_delta)
new_deltas['mouth_OO']=oo_delta
def aperture(pts,label):
    m=(np.abs(pts[:,2]-ZC)<0.02)&(pts[:,1]<-0.28)
    # corner extent among lip band front verts
    print(label,'mouth-band x extent',round(pts[m,0].min(),3),round(pts[m,0].max(),3),
          'front y',round(pts[m,1].min(),3))
    center_gap(pts,label)
aperture(skin+skey('mouth_OO'),'OO BEFORE (old basis+old OO)')
aperture(basis2+oo_delta,'OO AFTER (sealed basis+new OO)')
aperture(basis2,'REST sealed')
# ---------- donors ----------
def donor_abs(o): return d[o+'_basis'].astype(float)
donor_new={}
# 3. tongue seat/scale
to=donor_abs('GNM_Tongue'); c=np.array([0,-0.215,-0.314]); sc=np.array([0.72,0.85,0.72]); tr=np.array([0,0.040,-0.020])
def tongue_T(p): return c+(p-c)*sc+tr
donor_new['GNM_Tongue']={'basis':tongue_T(to),
  'keys':{k:tongue_T(to+d[f'GNM_Tongue_key_{k}'].astype(float))-tongue_T(to) for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO','tongue_out']}}
print('tongue bbox before',to.min(0).round(3),to.max(0).round(3),'after',tongue_T(to).min(0).round(3),tongue_T(to).max(0).round(3))
# 1a. gums narrow + seat back
gu=donor_abs('GNM_Gums')
def gum_T(p):
    q=p.copy(); q[:,0]*=0.84; q[:,1]+=0.010; return q
donor_new['GNM_Gums']={'basis':gum_T(gu),
  'keys':{k:gum_T(gu+d[f'GNM_Gums_key_{k}'].astype(float))-gum_T(gu) for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']}}
print('gums x before',gu[:,0].min(),gu[:,0].max(),'after',gum_T(gu)[:,0].min(),gum_T(gu)[:,0].max())
# teeth seat back 1mm
te=donor_abs('GNM_Teeth')
def teeth_T(p):
    q=p.copy(); q[:,1]+=0.005; return q
donor_new['GNM_Teeth']={'basis':teeth_T(te),
  'keys':{k:teeth_T(te+d[f'GNM_Teeth_key_{k}'].astype(float))-teeth_T(te) for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']}}
# 1b. sock expand/deepen
so=donor_abs('GNM_MouthSock')
def sock_T(p):
    q=p.copy(); q[:,0]*=1.34; q[:,2]=-0.257+(p[:,2]+0.257)*1.20
    q[:,1]=p[:,1]+np.maximum(p[:,1]+0.362,0)*0.60
    return q
# new oral-cavity loft sealed behind lip opening (old sock side wall sat 100mm back)
_NA=56; _rings=[(0.118,0.056,None),(0.117,0.055,-0.28),(0.112,0.053,-0.22),(0.104,0.050,-0.16),(0.094,0.046,-0.11),(0.080,0.040,-0.07)]
_verts=[]
for _rx,_rz,_ry in _rings:
    for _i in range(_NA):
        _th=2*np.pi*_i/_NA; _cx,_sz=np.cos(_th),np.sin(_th)
        _y=(-0.348+0.045*abs(_cx)) if _ry is None else _ry
        _verts.append([_rx*_cx,_y,-0.270+_rz*_sz])
_verts=np.array(_verts); _tris=[]
for _r in range(len(_rings)-1):
    for _i in range(_NA):
        _a=_r*_NA+_i; _b=_r*_NA+(_i+1)%_NA; _c=(_r+1)*_NA+_i; _e=(_r+1)*_NA+(_i+1)%_NA
        _tris += [[_a,_c,_b],[_b,_c,_e]]
_cap=len(_verts); _verts=np.vstack([_verts,[0,-0.045,-0.270]])
_base=(len(_rings)-1)*_NA
for _i in range(_NA): _tris.append([_base+_i,_cap,_base+(_i+1)%_NA])
sock_verts=_verts; sock_tris=np.array(_tris)
# clamp every sock vert behind skin front surface (+4mm) so rim never silhouettes on cheek
_fy2=_front_y(sock_verts,basis2,tris)
_behind=np.where(np.isfinite(_fy2),_fy2+0.004,-np.inf)
_cl=np.minimum(np.maximum(sock_verts[:,1],_behind),sock_verts[:,1]+0.025)
print('sock clamp verts',int((_cl>sock_verts[:,1]+0.001).sum()),'max mm',round(float((_cl-sock_verts[:,1]).max())*1000,1))
sock_verts[:,1]=_cl
sock_wjaw=ss((-0.267-sock_verts[:,2])/0.03)
donor_new['GNM_MouthSock']={'basis':sock_verts,
  'keys':{k:np.zeros_like(sock_verts) for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']}}
print('sock loft verts',len(sock_verts),'tris',len(sock_tris))
print('sock bbox before',so.min(0).round(3),so.max(0).round(3),'after',sock_T(so).min(0).round(3),sock_T(so).max(0).round(3))
np.savez_compressed(f'{OUT}/solve_stage1.npz',basis_new=basis2.astype(np.float32),seal=seal.astype(np.float32),
  corner_delta=corner_delta.astype(np.float32),corner_w=corner_w.astype(np.float32),
  **{f'newdelta_{k}':v.astype(np.float32) for k,v in new_deltas.items()},
  **{f'donor_{o}_basis':donor_new[o]['basis'].astype(np.float32) for o in donor_new},
  **{f'donor_{o}_key_{k}':v.astype(np.float32) for o in donor_new for k,v in donor_new[o]['keys'].items()},
  sock_tris=sock_tris,sock_wjaw=sock_wjaw.astype(np.float32))
print('SAVED stage1, new deltas',list(new_deltas.keys()))
