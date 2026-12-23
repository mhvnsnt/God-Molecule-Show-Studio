import struct,json,io
import numpy as np
from PIL import Image
p='/home/hatch/workspace/god-molecule-peanut-dec22/model/peanut_production.glb'
buf=open(p,'rb').read(); jl=struct.unpack('<I',buf[12:16])[0]
g=json.loads(buf[20:20+jl]); bin=buf[20+jl+8:]
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]
    off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    dt={5126:'f4',5125:'u4',5120:'i1'}[a['componentType']]
    comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    stride=bv.get('byteStride')
    if stride and stride!=np.dtype(dt).itemsize*comp:
        raw=np.frombuffer(bin,dtype='u1',count=a['count']*stride,offset=off).reshape(a['count'],stride)
        return raw[:,:np.dtype(dt).itemsize*comp].copy().view(dt).reshape(a['count'],comp)
    return np.frombuffer(bin,dtype=dt,count=a['count']*comp,offset=off).reshape(a['count'],comp)
prim=g['meshes'][0]['primitives'][0]
pos=acc(prim['attributes']['POSITION']).astype('f8')  # glTF: x=forward? , y=up, z=side
uv=acc(prim['attributes']['TEXCOORD_0']).astype('f8')
nrm=acc(prim['attributes']['NORMAL']).astype('f8')/127
print('pos min',pos.min(0),'max',pos.max(0))
# base color image
im=g['images'][0]; bv=g['bufferViews'][im['bufferView']]
img=Image.open(io.BytesIO(bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB')
print('tex',img.size)
tex=np.asarray(img).astype('f8')/255
H,W=tex.shape[:2]
u=np.clip((uv[:,0]%1*W).astype(int),0,W-1); v=np.clip(((1-uv[:,1]%1)*H).astype(int),0,H-1)
col=tex[v,u]
mx=col.max(1); mn=col.min(1); sat=(mx-mn)/np.maximum(mx,1e-6)
front=nrm[:,0]>0.55
# white eyes: bright low sat, front, upper half y in [-0.1,0.25]
eye=front&(mx>0.72)&(sat<0.28)&(pos[:,1]>-0.15)&(pos[:,1]<0.30)
for side,m in [('z>0',eye&(pos[:,2]>0.03)),('z<0',eye&(pos[:,2]<-0.03))]:
    q=pos[m]; print('eye',side,'count',m.sum(),'center',q.mean(0).round(3),'min',q.min(0).round(3),'max',q.max(0).round(3))
# dark forehead dots: dark, front, y>0.18, |z|<0.12
dots=front&(mx<0.32)&(pos[:,1]>0.15)&(np.abs(pos[:,2])<0.14)
q=pos[dots]; print('forehead dark count',dots.sum(),'center',q.mean(0).round(3) if len(q) else None,'min',q.min(0).round(3) if len(q) else None,'max',q.max(0).round(3) if len(q) else None)
# lips: redder/darker than skin: R>G>B with lower value, front, y in [-0.42,-0.15], |z|<0.16
lip=front&(pos[:,1]>-0.45)&(pos[:,1]<-0.12)&(np.abs(pos[:,2])<0.17)&(col[:,0]>col[:,1]+0.08)&(mx<0.62)
q=pos[lip]; print('lip-ish count',lip.sum(),'center',q.mean(0).round(3) if len(q) else None,'min',q.min(0).round(3) if len(q) else None,'max',q.max(0).round(3) if len(q) else None)
# nose tip: max x in y[-0.15,0.05], |z|<0.05
m=(pos[:,1]>-0.18)&(pos[:,1]<0.08)&(np.abs(pos[:,2])<0.06)
i=np.argmax(np.where(m,pos[:,0],-9)); print('nose tip',pos[i].round(3))
# chin: min y front |z|<0.08, x>0.1
m=(np.abs(pos[:,2])<0.08)&(pos[:,0]>0.05)
i=np.argmin(np.where(m,pos[:,1],9)); print('chin/front bottom',pos[i].round(3))
# mouth line: front center strip, find x profile vs y (lip protrusion / seam dip)
for y0 in np.arange(-0.45,0.31,0.05):
    m=(np.abs(pos[:,2])<0.03)&(pos[:,1]>=y0)&(pos[:,1]<y0+0.05)
    if m.sum(): print(f'y {y0:.2f} maxX {pos[m,0].max():.3f} meanCol {col[m].mean(0).round(2)} n {m.sum()}')
np.savez('/home/hatch/workspace/god-molecule-peanut-dec22/landmark_arrays.npz',pos=pos,uv=uv,col=col,nrm=nrm)
