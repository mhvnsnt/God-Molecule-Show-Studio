"""Wave4A pass2: eye-check of prior proof showed flat red gum block still
visible at mouth corners (18mm recess not enough) + over-bright flat gum
colour. Stronger auto corner recess/tuck on gums+sock, slight teeth taper,
deepen oral material colours. Usage: blender -b IN --python this -- OUT LOG"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
OUT, LOGP = a[0], a[1]
log = {}
for name, dy_max, tuck, start in [("MARS_GUMS_UPPER", .030, .22, .35),
                                  ("MARS_GUMS_LOWER", .030, .22, .35),
                                  ("MARS_MOUTH_SOCK", .034, .24, .30),
                                  ("MARS_TEETH_UPPER", .006, .05, .70),
                                  ("MARS_TEETH_LOWER", .006, .05, .70)]:
    o = bpy.data.objects[name]; me = o.data
    V = np.array([v.co[:] for v in me.vertices], float)
    cx = .5*(V[:,0].min()+V[:,0].max()); half = .5*(V[:,0].max()-V[:,0].min())
    u = np.clip((np.abs(V[:,0]-cx)/max(half,1e-9)-start)/(1-start), 0, 1)
    fall = u*u*(3-2*u); dy = dy_max*fall
    def xf(A):
        B = A.copy(); B[:,1] += dy
        B[:,0] = cx + (A[:,0]-cx)*(1-tuck*fall); return B
    me.vertices.foreach_set("co", xf(V).ravel()); me.update()
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            A = np.array([v.co[:] for v in kb.data], float)
            kb.data.foreach_set("co", xf(A).ravel())
    log[name] = dict(half_width_mm=round(float(half*1000),1),
                     extra_recess_mm=round(float(dy.max()*1000),1),
                     tuck=float(tuck), moved=int((fall>0).sum()))
# deepen oral colours (flat bright red read as plastic block at corners)
targets = {"GUM": (0.28,0.05,0.06), "SOCK": (0.16,0.03,0.04),
           "TONGUE": (0.42,0.14,0.15), "MOUTH": (0.16,0.03,0.04)}
cols = {}
for name in ("MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_MOUTH_SOCK","MARS_TONGUE"):
    for m in bpy.data.objects[name].data.materials:
        if not m or not m.node_tree: continue
        key = next((k for k in targets if k in (name+m.name).upper()), None)
        if not key: continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                old = tuple(round(x,3) for x in n.inputs['Base Color'].default_value[:3])
                n.inputs['Base Color'].default_value = (*targets[key], 1)
                cols[m.name] = dict(before=old, after=targets[key])
log["oral_colours"] = cols
log["gate_result"] = "PASS" if cols and all(v["extra_recess_mm"]>=6 for v in log.values() if isinstance(v,dict) and "extra_recess_mm" in v) else "FAIL"
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
json.dump(log, open(LOGP,"w"), indent=1)
print("PASS2", json.dumps(log))
