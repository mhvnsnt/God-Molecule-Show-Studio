import bpy,bmesh,os
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_finish.blend')
me=bpy.data.objects['Peanut'].data
for it in range(5):
    cnt=defaultdict(list)
    for p in me.polygons:
        vs=list(p.vertices)
        for a,b in zip(vs,vs[1:]+vs[:1]): cnt[tuple(sorted((a,b)))].append(p.index)
    bad=[e for e,fs in cnt.items() if len(fs)>2]
    print('iter',it,'nonman',bad)
    if not bad: break
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill=set(min(cnt[e],key=lambda i:bm.faces[i].calc_area()) for e in bad)
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in kill],context='FACES_ONLY')
    bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_finish.blend'))
