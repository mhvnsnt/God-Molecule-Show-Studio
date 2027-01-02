import numpy as np
from scipy.interpolate import RBFInterpolator
z=np.load('gnm_openxr_head.npz',allow_pickle=True)
v=z['template_vertex_positions'].astype(float)
g={n:i for i,n in enumerate(z['vertex_group_names'])}
skin=z['vertex_groups'][g['skin']]>0.5
quads=z['quads']; quv=z['quad_uvs']
# faces fully skin
mask=skin[quads].all(1); quads=quads[mask]; quv=quv[mask]
used=np.unique(quads); remap=-np.ones(len(v),int); remap[used]=np.arange(len(used))
quads=remap[quads]; gv=v[used]
print('skin verts',len(gv),'quads',len(quads))
# affine bounds align GNM (x,y up,z fwd) -> Peanut (x, y fwd=-, z up)
# GNM bounds x -.128..128 y .066..407 z -.092..147 ; Peanut x -.320..320 y -.406..406 z -.490..490
def affine(p):
    p=np.atleast_2d(p).astype(float); out=np.empty_like(p)
    out[:,0]=p[:,0]*(0.64/0.2554)
    out[:,1]=-(p[:,2]-0.0273)*(0.812/0.2387)
    out[:,2]=(p[:,1]-0.2363)*(0.981/0.3415)
    return out
base=affine(gv)
# landmarks GNM -> Peanut measured/estimated from source profile
# GNM points: eye centers, mouth corners/center, nose tip, chin, forehead, temples, jaw, crown, ears approx extremes
def grp_center(name):
    m=z['vertex_groups'][g[name]]>0.5; return v[m].mean(0)
def extreme(name,axis,sign):
    m=np.flatnonzero(z['vertex_groups'][g[name]]>0.5); return v[m[np.argmax(sign*v[m,axis])]]
pairs=[]
def add(gnm,peanut): pairs.append((affine(gnm)[0],np.array(peanut,float)))
add(grp_center('left_eye'),(0.1276,-0.2425,0.0164))
add(grp_center('right_eye'),(-0.1414,-0.2381,0.0185))
add(extreme('upper_lip',0,1),(0.120,-0.340,-0.267))
add(extreme('upper_lip',0,-1),(-0.120,-0.340,-0.267))
add(grp_center('upper_lip'),(0,-0.376,-0.255))
add(grp_center('lower_lip'),(0,-0.376,-0.280))
add(extreme('nose_region',2,1),(0,-0.406,-0.125))
add(grp_center('chin_region'),(0,-0.343,-0.430))
add(grp_center('forehead_region'),(0,-0.300,0.240))
add(extreme('left_temple_region',0,1),(0.285,-0.150,0.100))
add(extreme('right_temple_region',0,-1),(-0.285,-0.150,0.100))
add(extreme('left_cheek_region',0,1),(0.310,-0.200,-0.120))
add(extreme('right_cheek_region',0,-1),(-0.310,-0.200,-0.120))
add(extreme('skin',1,1),(0,0.0,0.490))
add(extreme('skin',1,-1),(0,0.0,-0.490))
add(extreme('skin',2,-1),(0,0.406,0.050))
add(extreme('ears',0,1),(0.320,0.050,0.0))
add(extreme('ears',0,-1),(-0.320,0.050,0.0))
src=np.array([p[0] for p in pairs]); dst=np.array([p[1] for p in pairs])
# identity anchors on bounding box to stop TPS extrapolation
anch=[]
for x in (-0.32,0,0.32):
 for y in (-0.41,0,0.41):
  for zz in (-0.49,0,0.49): anch.append((x,y,zz))
anch=np.array(anch,float); src=np.vstack([src,anch]); dst=np.vstack([dst,anch])
# TPS displacement
rbf=RBFInterpolator(src,dst-src,kernel='thin_plate_spline',smoothing=0.001)
warped=base+rbf(base)
print('landmark err mm',np.linalg.norm((src+rbf(src))-dst,axis=1)*1000)
# expression deltas for skin verts, transform axes+scale (approx affine scale, TPS jacobian ignored pilot)
expr={}
enames=list(z['expression_names']); basis=z['expression_basis'].astype(float)
for name in enames:
    d=basis[enames.index(name)][used]
    out=np.empty_like(d); out[:,0]=d[:,0]*(0.64/0.2554); out[:,1]=-d[:,2]*(0.812/0.2387); out[:,2]=d[:,1]*(0.981/0.3415)
    expr[str(name)]=out.astype(np.float32)
np.savez('wrap_prep.npz',verts=warped.astype(np.float32),base=base.astype(np.float32),quads=quads,quad_uvs=quv,used=used,
         skinning=z['skinning_weights'][:,used], **{f'expr_{k}':v for k,v in expr.items()})
print('warped bounds',warped.min(0),warped.max(0))
