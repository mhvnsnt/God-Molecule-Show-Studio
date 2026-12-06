#!/usr/bin/env python3
"""Read-only GLB inspection with trimesh (own code; does not run repo scripts).
Usage: inspect_glb.py <path.glb> [<path2.glb> ...]
Prints: size, sha256, JSON header (meshes/materials/textures/images),
vertex/face counts, bounds, extents, watertight, UV presence.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def glb_json(path):
    with open(path, "rb") as f:
        magic = f.read(4)
        if magic != b"glTF":
            return None
        f.read(4)
        f.read(4)
        chunk_len, = struct.unpack("<I", f.read(4))
        chunk_type = f.read(4)
        if chunk_type != b"JSON":
            return None
        return json.loads(f.read(chunk_len).decode("utf-8"))


def inspect(path):
    p = Path(path)
    print(f"== {p} ==")
    print(f"size_bytes={p.stat().st_size}")
    print(f"sha256={sha256(p)}")
    g = glb_json(p)
    if g is None:
        print("glb_json=PARSE_FAIL")
        return
    print("meshes=" + json.dumps([
        {"name": m.get("name"), "primitives": len(m.get("primitives", []))}
        for m in g.get("meshes", [])]))
    print("materials=" + json.dumps([m.get("name") for m in g.get("materials", [])]))
    print("textures=" + json.dumps(g.get("textures", [])))
    print("images=" + json.dumps([
        {k: im.get(k) for k in ("name", "mimeType", "bufferView") if k in im}
        for im in g.get("images", [])]))
    print(f"skins={len(g.get('skins', []))} nodes={len(g.get('nodes', []))} "
          f"accessors={len(g.get('accessors', []))} bufferViews={len(g.get('bufferViews', []))}")
    print(f"extensionsUsed={g.get('extensionsUsed', [])}")
    try:
        import trimesh
        m = trimesh.load(str(p), process=False)
        if isinstance(m, trimesh.Scene):
            geoms = [gg for gg in m.geometry.values() if hasattr(gg, "vertices")]
            print(f"scene_geometries={len(geoms)}")
            print(f"total_vertices={sum(len(gg.vertices) for gg in geoms)}")
            print(f"total_faces={sum(len(gg.faces) for gg in geoms)}")
            print(f"bounds={m.bounds.tolist() if m.bounds is not None else None}")
            print(f"extents={m.extents.tolist() if m.extents is not None else None}")
            for name, gg in m.geometry.items():
                uv = hasattr(gg.visual, "uv") and gg.visual.uv is not None and len(gg.visual.uv) > 0
                print(f"  geom {name}: verts={len(gg.vertices)} faces={len(gg.faces)} "
                      f"watertight={gg.is_watertight} has_uv={uv}")
        else:
            uv = hasattr(m.visual, "uv") and m.visual.uv is not None and len(m.visual.uv) > 0
            print(f"vertices={len(m.vertices)} faces={len(m.faces)} "
                  f"watertight={m.is_watertight} has_uv={uv}")
            print(f"bounds={m.bounds.tolist() if m.bounds is not None else None}")
            print(f"extents={m.extents.tolist() if m.extents is not None else None}")
    except Exception as e:
        print(f"trimesh=FAIL {type(e).__name__}: {e}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        inspect(arg)
