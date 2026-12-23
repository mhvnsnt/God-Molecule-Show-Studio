import bpy, numpy as np, json
out={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=len(o.data.vertices); co=np.empty(n*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); w=co@M[:3,:3].T+M[:3,3]
    out[o.name]={'n':n,'min':w.min(0).round(3).tolist(),'max':w.max(0).round(3).tolist(),'mean':w.mean(0).round(3).tolist(),'matrix_loc':[round(v,3) for v in o.matrix_world.translation]}
    if o.name=='Peanut':
        for zlo,zhi in [(-0.6,-0.3),(-0.3,-0.15),(-0.15,0.0),(0.0,0.15),(0.15,0.3),(0.3,0.6)]:
            m=(w[:,2]>=zlo)&(w[:,2]<zhi)
            if m.sum(): out[f'skin_z{zlo}_{zhi}']={'n':int(m.sum()),'xmin':round(float(w[m,0].min()),3),'xmax':round(float(w[m,0].max()),3),'ymin':round(float(w[m,1].min()),3),'ymax':round(float(w[m,1].max()),3)}
        # mouth region skin: |x|<0.12, z -0.35..-0.18, front y min per z
print(json.dumps(out,indent=1))
