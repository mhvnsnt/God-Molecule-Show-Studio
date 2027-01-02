import bpy,bmesh,sys,collections
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']; me=o.data
bm=bmesh.new(); bm.from_mesh(me)
bnd=[e for e in bm.edges if e.is_boundary]
adj=collections.defaultdict(list)
for e in bnd:
    adj[e.verts[0]].append(e); adj[e.verts[1]].append(e)
seen=set(); filled=0
for e in bnd:
    if e in seen: continue
    stack=[e]; comp=[]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); comp.append(u)
        for v in u.verts: stack+=adj[v]
    print('loop edges',len(comp))
    if len(comp)<=8:
        r=bmesh.ops.holes_fill(bm,edges=comp,sides=0); filled+=len(r['faces'])
print('filled faces',filled)
bm.to_mesh(me); bm.free(); me.update()
print('verts',len(me.vertices),'polys',len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out)
