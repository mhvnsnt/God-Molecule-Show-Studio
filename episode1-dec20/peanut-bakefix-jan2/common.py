import bpy, numpy as np, hashlib, json, collections, math
LOCKED=['GNM_MouthSock','GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_Eye_L','GNM_Eye_R']
def verts(o):
 v=np.empty(len(o.data.vertices)*3,dtype=np.float64); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)
def keyverts(o,k):
 v=np.empty(len(o.data.vertices)*3,dtype=np.float64); k.data.foreach_get('co',v); return v.reshape(-1,3)
def hashes():
 out={}
 for n in LOCKED:
  o=bpy.data.objects[n]; h=hashlib.sha256()
  h.update(np.round(verts(o),6).tobytes())
  if o.data.shape_keys:
   for k in o.data.shape_keys.key_blocks[1:]:
    h.update(k.name.encode()); h.update(np.round(keyverts(o,k),6).tobytes())
  out[n]=h.hexdigest()
 return out
def set_pose(pose):
 for o in bpy.data.objects:
  if o.type=='MESH' and o.data.shape_keys:
   ad=o.data.shape_keys.animation_data
   if ad:
    for d in ad.drivers: d.mute=True
   for k in o.data.shape_keys.key_blocks[1:]:
    v=pose.get(k.name,0.0)
    if k.name.startswith('coll_'):
     parts=k.name[5:].replace('_b','').split('_x_')
     # coll key active when its base pose keys active (approx product, min)
     vals=[pose.get(x,0.0) for x in parts]
     v=min(vals) if vals else 0.0
    k.value=v
 rig=bpy.data.objects['PeanutRig']
 if rig.animation_data:
  for d in rig.animation_data.drivers: d.mute=True
 jaw=rig.pose.bones['jaw']; amt=min(max(pose.get('jaw_open',0)+0.85*pose.get('mouth_AA',0)+0.55*pose.get('mouth_OH',0)+0.18*pose.get('mouth_OO',0),-0.2),1.25)
 jaw.rotation_euler=(0.111*amt,0,0); jaw.location=(0.012*(pose.get('jaw_side_L',0)-pose.get('jaw_side_R',0)),0.012672476856812385*amt,-0.0041723299898692775*amt)
 bpy.context.view_layer.update()
def evaluated(name):
 dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects[name].evaluated_get(dg)
 me=o.to_mesh(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).copy()
 polys=[tuple(p.vertices) for p in me.polygons]; o.to_mesh_clear(); return v,polys
def metrics(label):
 o=bpy.data.objects['Peanut']; base=verts(o)
 # ROI mouth
 roi=np.where((np.abs(base[:,0])<0.16)&(base[:,1]<-0.20)&(base[:,2]>-0.36)&(base[:,2]<-0.16))[0]
 roiset=set(roi.tolist())
 edges=collections.Counter(); sharp=0; sliver=0; tris=0
 for p in o.data.polygons:
  vs=list(p.vertices)
  if not any(v in roiset for v in vs): continue
  for i in range(len(vs)): edges[tuple(sorted((vs[i],vs[(i+1)%len(vs)])))]+=1
  if len(vs)==3:
   tris+=1; a,b,c=[base[i] for i in vs]
   angs=[]
   for x,y,z in [(a,b,c),(b,c,a),(c,a,b)]:
    u=y-x; w=z-x; angs.append(math.degrees(math.acos(max(-1,min(1,np.dot(u,w)/(np.linalg.norm(u)*np.linalg.norm(w)+1e-12))))))
   if min(angs)<10: sharp+=1
   area=np.linalg.norm(np.cross(b-a,c-a))/2; per=sum(np.linalg.norm(x-y) for x,y in [(a,b),(b,c),(c,a)])
   if per>0 and area/(per*per)<0.01: sliver+=1
 boundary=[e for e,c in edges.items() if c==1]; nonman=[e for e,c in edges.items() if c>2]
 # aperture boundary near mouth opening: boundary verts y<-0.28 z -0.33..-0.19 |x|<0.14
 ap=[e for e in boundary if all(abs(base[i,0])<0.14 and base[i,1]<-0.26 and -0.34<base[i,2]<-0.18 for i in e)]
 elens=[np.linalg.norm(base[a]-base[b])*1000 for a,b in ap]
 # dent deep: compare basis to Laplacian-smoothed ROI (neighbor avg iterations) in dent boxes
 adj=collections.defaultdict(set)
 for e in edges: adj[e[0]].add(e[1]); adj[e[1]].add(e[0])
 sm=base.copy()
 for _ in range(30):
  new=sm.copy()
  for i in roi:
   nb=[j for j in adj[i] if j in roiset]
   if nb: new[i]=sm[i]*0.5+sm[nb].mean(0)*0.5
  sm=new
 dent={}
 for side,cond in [('R',(base[:,0]>0.10)&(base[:,0]<0.13)),('L',(base[:,0]<-0.10)&(base[:,0]>-0.13))]:
  idx=np.where(cond&(base[:,1]<-0.28)&(base[:,2]>-0.245)&(base[:,2]<-0.22))[0]
  depth=np.linalg.norm(base[idx]-sm[idx],axis=1)*1000
  dent[side]={'deep_gt1.5mm':int((depth>1.5).sum()),'max_mm':round(float(depth.max()),2) if len(depth) else 0,'verts':int(len(idx))}
 # talk stretch/jumps ROI
 set_pose({'jaw_open':1,'mouth_AA':1}); tv,_=evaluated('Peanut'); set_pose({})
 stretch=[]; jumps=[]
 for (a,b),c in edges.items():
  l0=np.linalg.norm(base[a]-base[b]); l1=np.linalg.norm(tv[a]-tv[b])
  if l0>1e-6: stretch.append(l1/l0)
  jumps.append(abs(np.linalg.norm(tv[a]-base[a])-np.linalg.norm(tv[b]-base[b]))*1000)
 m={'label':label,'roi_verts':int(len(roi)),'boundary_roi':len(boundary),'nonmanifold_roi':len(nonman),
 'aperture_edges':len(ap),'aperture_edge_mm_mean':round(float(np.mean(elens)),2) if elens else 0,
 'aperture_edge_cv':round(float(np.std(elens)/np.mean(elens)),3) if elens else 0,
 'sharp_tris_roi':sharp,'sliver_roi':sliver,'roi_tris':tris,'dent':dent,
 'talk_stretch_p95':round(float(np.percentile(stretch,95)),3),'talk_stretch_max':round(float(np.max(stretch)),2),
 'talk_jump_gt5mm':int((np.array(jumps)>5).sum()),'talk_jump_max_mm':round(float(np.max(jumps)),2)}
 print(json.dumps(m)); return m
