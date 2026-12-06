#!/usr/bin/env python3
"""Fallback UV transfer: nearest-source-vertex UVs (own code).
Used ONLY if the Blender Data Transfer pass fails or stalls: for each LOD2
vertex, copy the UV of the nearest Tripo source vertex (cKDTree).
Quality is lower than Blender's interpolated transfer (seam smearing
possible); the Blender pass remains the preferred route.
Usage: uv_transfer_fallback.py <source.glb> <lod2_untextured.glb> <out.glb>
"""
import sys
from pathlib import Path

import numpy as np
import trimesh


def main():
    src_path, lod_path, out_path = (Path(a) for a in sys.argv[1:4])
    from scipy.spatial import cKDTree

    src = trimesh.load(str(src_path), process=False)
    if isinstance(src, trimesh.Scene):
        src = next(g for g in src.geometry.values() if hasattr(g, "vertices"))
    lod = trimesh.load(str(lod_path), process=False)
    if isinstance(lod, trimesh.Scene):
        lod = next(g for g in lod.geometry.values() if hasattr(g, "vertices"))
    print(f"SRC verts={len(src.vertices)} uv={src.visual.uv is not None}")
    print(f"LOD verts={len(lod.vertices)} faces={len(lod.faces)}")
    tree = cKDTree(src.vertices)
    dist, idx = tree.query(lod.vertices, workers=-1)
    uv = np.asarray(src.visual.uv)[idx]
    print(f"nearest-vertex distance: mean={dist.mean():.6f} max={dist.max():.6f} "
          f"p99={np.percentile(dist, 99):.6f}")
    lod.visual = trimesh.visual.TextureVisuals(uv=uv)
    # Carry the source PBR material (baseColor + normal + metallicRoughness,
    # all 4096x4096 JPEGs) so the export re-embeds the textures.
    if hasattr(src.visual, "material") and src.visual.material is not None:
        lod.visual.material = src.visual.material
    lod.export(str(out_path))
    print(f"EXPORTED {out_path}")


if __name__ == "__main__":
    main()
