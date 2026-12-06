#!/usr/bin/env python3
"""Derive MARS_LOD2.glb from the Tripo source (own code; does not run repo scripts).

Method mirrors the v1 rig path documented in tools/character/RIG-REPORT.md:
decimate outside Blender with trimesh (the full mesh OOM-killed Blender),
target 100,000 faces (~58k verts). The source GLB is only read, never edited.

Usage: derive_mars_lod2.py <source.glb> <out_dir>
Writes: <out_dir>/MARS_LOD2.glb and <out_dir>/MARS_LOD2.manifest.json
"""
import hashlib
import json
import sys
import time
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    src = Path(sys.argv[1]).resolve()
    out_dir = Path(sys.argv[2]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_glb = out_dir / "MARS_LOD2.glb"
    out_manifest = out_dir / "MARS_LOD2.manifest.json"

    import trimesh

    t0 = time.time()
    print(f"SRC={src} size={src.stat().st_size} sha256={sha256(src)}")
    scene = trimesh.load(str(src), process=False)
    if isinstance(scene, trimesh.Scene):
        geoms = [g for g in scene.geometry.values() if hasattr(g, "vertices")]
        assert len(geoms) == 1, f"expected 1 geometry, got {len(geoms)}"
        mesh = geoms[0]
    else:
        mesh = scene
    src_verts = len(mesh.vertices)
    src_faces = len(mesh.faces)
    src_bounds = mesh.bounds.tolist()
    src_uv = hasattr(mesh.visual, "uv") and mesh.visual.uv is not None
    print(f"SOURCE verts={src_verts} faces={src_faces} bounds={src_bounds} has_uv={src_uv}")
    print(f"SOURCE visual={type(mesh.visual).__name__} material={getattr(mesh.visual, 'material', None)}")

    target_faces = 100_000
    print(f"DECIMATING to {target_faces} faces ...")
    lod = mesh.simplify_quadric_decimation(face_count=target_faces)
    print(f"LOD2 verts={len(lod.vertices)} faces={len(lod.faces)} "
          f"bounds={lod.bounds.tolist()} in {time.time() - t0:.1f}s")
    lod_uv = hasattr(lod.visual, "uv") and lod.visual.uv is not None
    print(f"LOD2 has_uv={lod_uv} visual={type(lod.visual).__name__}")
    if lod_uv:
        print(f"LOD2 uv_len={len(lod.visual.uv)} uv_range="
              f"{lod.visual.uv.min(axis=0).tolist()}..{lod.visual.uv.max(axis=0).tolist()}")

    print(f"EXPORTING {out_glb} ...")
    lod.export(str(out_glb))
    print(f"EXPORTED size={out_glb.stat().st_size} sha256={sha256(out_glb)}")

    # Re-inspect the exported file: textures / UVs must have survived.
    check = trimesh.load(str(out_glb), process=False)
    if isinstance(check, trimesh.Scene):
        cgeoms = [g for g in check.geometry.values() if hasattr(g, "vertices")]
        cverts = sum(len(g.vertices) for g in cgeoms)
        cfaces = sum(len(g.faces) for g in cgeoms)
        cuv = any(hasattr(g.visual, "uv") and g.visual.uv is not None for g in cgeoms)
    else:
        cverts, cfaces = len(check.vertices), len(check.faces)
        cuv = hasattr(check.visual, "uv") and check.visual.uv is not None

    import struct as _s

    def glb_json(p):
        with open(p, "rb") as f:
            assert f.read(4) == b"glTF"
            f.read(8)
            cl, = _s.unpack("<I", f.read(4))
            assert f.read(4) == b"JSON"
            return json.loads(f.read(cl).decode("utf-8"))

    gj = glb_json(out_glb)
    manifest = {
        "schema": "god-molecule.mars-lod2.v1",
        "asset": "MARS_LOD2.glb",
        "required_path": "assets/source_models/MARS_LOD2.glb",
        "derived_from": {
            "file": "tools/character/Marshead_Tripo_63779a1f.glb",
            "size_bytes": src.stat().st_size,
            "sha256": sha256(src),
            "vertices": src_verts,
            "faces": src_faces,
            "bounds": src_bounds,
        },
        "method": "trimesh simplify_quadric_decimation (fast-simplification) outside Blender; "
                  "source GLB untouched; target 100000 faces (same target as v1 rig decimation). "
                  "KNOWN LIMIT: fast-simplification drops UVs and the PBR material, so this v1 "
                  "export has 0 textures / has_uv=false (same UV loss as the v1 rig decimation). "
                  "UVs + textures are restored in the Blender pass (Data Transfer from source).",
        "result": {
            "size_bytes": out_glb.stat().st_size,
            "sha256": sha256(out_glb),
            "vertices": int(cverts),
            "faces": int(cfaces),
            "has_uv": bool(cuv),
            "materials": [m.get("name") for m in gj.get("materials", [])],
            "textures": len(gj.get("textures", [])),
            "images": [im.get("name") for im in gj.get("images", [])],
            "bounds": lod.bounds.tolist(),
            "skins": len(gj.get("skins", [])),
        },
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tool": "trimesh + fast-simplification (venv), Blender 5.2.4 LTS available for next steps",
        "notes": "No rig, no morphs in this file: LOD2 is the decimated canonical mesh. "
                 "Rig/eyes/oral work layers on top of it. v1 export is UNTEXTURED (UVs dropped "
                 "by the simplifier); textured v2 comes from the Blender UV-transfer pass.",
    }
    out_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    print("MARS_LOD2: DERIVED")


if __name__ == "__main__":
    main()
