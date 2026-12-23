import bpy, numpy as np
tongue=bpy.data.objects['GNM_Tongue']
sk=tongue.data.shape_keys; n=len(tongue.data.vertices)
def get(kb):
    c=np.empty(n*3); kb.data.foreach_get('co',c); return c.reshape(-1,3)
basis=get(sk.key_blocks['Basis'])
PAL=[(-0.345,-0.242,0.078,0.010),(-0.320,-0.232,0.088,0.020),(-0.280,-0.226,0.090,0.024),
     (-0.240,-0.224,0.088,0.024),(-0.200,-0.226,0.084,0.022),(-0.160,-0.230,0.078,0.018),
     (-0.120,-0.238,0.070,0.012),(-0.090,-0.248,0.062,0.008),(-0.065,-0.258,0.052,0.004)]
def clamp(p):
    p=p.copy()
    for i in range(len(p)):
        if -0.36<p[i,1]<-0.05:
            ys=np.array([s[0] for s in PAL])
            ze=np.interp(p[i,1],ys,[s[1] for s in PAL]); hw=np.interp(p[i,1],ys,[s[2] for s in PAL]); va=np.interp(p[i,1],ys,[s[3] for s in PAL])
            u=min(abs(p[i,0])/hw,1); pz=ze+va*(1-u*u)-0.004
            if p[i,2]>pz: p[i,2]=pz
    return p
for name,factor in [('tongue_raise',1.38),('tongue_bulge',1.42),('tongue_curl',1.18)]:
    kb=sk.key_blocks[name]; delta=get(kb)-basis
    kb.data.foreach_set('co',clamp(basis+delta*factor).ravel())
    print(name,'max dz mm',round(float((get(kb)-basis)[:,2].max()*1000),1))
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/god-molecule-interior-dec23/rig/peanut_interior_rig.blend')
