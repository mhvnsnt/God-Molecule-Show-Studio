import numpy as np, json, math
src=open('/home/hatch/workspace/god-molecule-peanut-collision-dec22/src/solve.py').read()
exec(src.split("# basis corrective at rest")[0])
sol=np.load(f'{OUT}/collision_solve.npz'); spec=json.load(open(f'{OUT}/collision_spec.json'))
basis_delta=sol['basis_delta'].astype(float)
# resid_skin jawline etc already from exec; correctives from npz with sqrt combo drivers
correctives=[]
for name in spec['correctives']:
    f=sol[f'corr_{name}'].astype(float); rest=name[5:]
    if '_x_' in rest:
        a,b=rest.split('_x_')
        correctives.append((name,f,(lambda a,b:(lambda p: math.sqrt(max(p.get(a,0)*p.get(b,0),0))))(a,b)))
    else:
        correctives.append((name,f,(lambda r:(lambda p:p.get(r,0.0)))(rest)))
EXTRA=[('jaw_open','mouth_EE'),('jaw_open','mouth_MM'),('jaw_open','mouth_FV'),
 ('mouth_AA','smile'),('mouth_OH','upper_lip_raise'),('jaw_open','upper_lip_raise'),
 ('mouth_AA','cheek_suck'),('mouth_OO','smile'),('jaw_open','cheek_suck'),('mouth_EE','dimpler')]
for a,b in EXTRA:
    f=solve_push({a:1.0,b:1.0},correctives,basis_delta)
    correctives.append((f'coll_{a}_x_{b}',f,(lambda a,b:(lambda p: math.sqrt(max(p.get(a,0)*p.get(b,0),0))))(a,b)))
    print('extra combo',a,b,'max push mm',round(float(-f[:,1].min())*1000,2),flush=True)
# second pass: re-solve existing combos residual under sqrt scaling at mid pose 0.7/0.7, add as _b correctives driven sqrt
for a,b in [('jaw_open','mouth_OO'),('jaw_open','mouth_AA'),('jaw_open','mouth_OH'),('jaw_open','smile')]:
    f=solve_push({a:0.7,b:0.7},correctives,basis_delta)
    if -f[:,1].min()>0.0005:
        f=f/0.7
        correctives.append((f'coll_{a}_x_{b}_b',f,(lambda a,b:(lambda p: math.sqrt(max(p.get(a,0)*p.get(b,0),0))))(a,b)))
        print('mid combo residual',a,b,'max push mm',round(float(-f[:,1].min())*1000,2),flush=True)
exec(src.split("# ---- gate:")[1].split("gate(None")[0].replace("def gate","def gate",1)) if False else None
# gate (copy)
def gate(correctives,basis_delta,label):
    poses=[{},{'jaw_open':1},{'mouth_AA':1},{'jaw_open':0.6,'mouth_AA':0.9},{'mouth_OH':1,'jaw_open':0.7},
     {'mouth_OO':1,'jaw_open':0.25},{'mouth_EE':0.9},{'mouth_MM':1},{'mouth_FV':1},{'smile':0.8},
     {'upper_lip_raise':1},{'mouth_AA':1,'upper_lip_raise':1},{'jaw_open':1,'mouth_AA':1},
     {'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
     {'mouth_EE':0.9,'smile':0.8,'cheek_raise':0.6},{'mouth_MM':1,'cheek_puff':0.7}]
    rng2=np.random.default_rng(7)
    for _ in range(60):
        vis=rng2.choice(['mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV',None])
        p={'jaw_open':float(rng2.uniform(0,0.9))}
        if vis: p[vis]=float(rng2.uniform(0.4,1.0))
        for extra in ['smile','upper_lip_raise','lower_lip_depress','dimpler','cheek_puff','jawline']:
            if rng2.random()<0.3: p[extra]=float(rng2.uniform(0,0.8))
        poses.append(p)
    worst=0;wp=None;tot=0
    for p in poses:
        pen,cov,_=penetration(p,correctives,basis_delta)
        m=pen[cov].max()*1000;tot+=(pen[cov]>0.0005).sum()
        if m>worst: worst=m;wp=p
    print(label,'poses',len(poses),'worst pen mm',round(float(worst),3),'verts>0.5mm',int(tot),'worst',wp,flush=True)
    return worst,tot
gate(correctives,basis_delta,'AFTER refine sqrt combos')
# save merged
data={k:sol[k] for k in sol.files}
for name,f,_ in correctives: data[f'corr_{name}']=f.astype(np.float32)
np.savez_compressed(f'{OUT}/collision_solve.npz',**data)
spec['correctives']=[n for n,_,_ in correctives]; spec['combo_driver']='sqrt(a*b)'
json.dump(spec,open(f'{OUT}/collision_spec.json','w'),indent=1)
print('SAVED refined',len(correctives),'correctives')
