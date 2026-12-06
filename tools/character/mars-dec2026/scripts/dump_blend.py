"""Read-only dump of a .blend (own code): objects, armatures, materials, textures.
Run: blender -b <blend> --python dump_blend.py -- --json <out.json>
Prints a JSON summary to stdout as well.
"""
import argparse
import json
import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("--json", default="")
    a = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=a.blend)
    out = {
        "blend": a.blend,
        "blender_version": ".".join(str(x) for x in bpy.app.version),
        "objects": [],
        "materials": [],
        "images": [],
        "armatures": [],
        "scenes": [s.name for s in bpy.data.scenes],
    }
    for o in bpy.data.objects:
        d = {"name": o.name, "type": o.type}
        if o.type == "MESH":
            d["vertices"] = len(o.data.vertices)
            d["faces"] = len(o.data.polygons)
            d["materials"] = [m.name if m else None for m in o.data.materials]
            d["has_uv"] = len(o.data.uv_layers) > 0
            d["shape_keys"] = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
            d["vertex_groups"] = [g.name for g in o.vertex_groups]
            d["dimensions"] = [round(x, 4) for x in o.dimensions]
        if o.type == "ARMATURE":
            d["bones"] = [b.name for b in o.data.bones]
            out["armatures"].append({"object": o.name, "bones": d["bones"],
                                      "pose_bones": [p.name for p in o.pose.bones]})
        out["objects"].append(d)
    for m in bpy.data.materials:
        md = {"name": m.name, "use_nodes": m.use_nodes, "nodes": []}
        if m.use_nodes:
            for n in m.node_tree.nodes:
                nd = {"type": n.bl_idname, "name": n.name}
                if n.bl_idname == "ShaderNodeTexImage":
                    nd["image"] = n.image.name if n.image else None
                    nd["filepath"] = n.image.filepath if n.image else None
                if n.bl_idname == "ShaderNodeBsdfPrincipled":
                    nd["base_color"] = list(n.inputs["Base Color"].default_value)
                md["nodes"].append(nd)
        out["materials"].append(md)
    for im in bpy.data.images:
        out["images"].append({"name": im.name, "filepath": im.filepath,
                              "size": list(im.size), "packed": im.packed_file is not None,
                              "source": im.source})
    print(json.dumps(out, indent=2))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
