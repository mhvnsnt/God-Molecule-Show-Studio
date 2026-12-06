#!/usr/bin/env python3
"""Extract embedded texture images from a GLB (own code; read-only on source).
Usage: extract_glb_images.py <source.glb> <out_dir>
Writes one file per image: <name>.<ext>, plus images.json manifest.
"""
import base64
import hashlib
import json
import struct
import sys
from pathlib import Path


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def main():
    src = Path(sys.argv[1]).resolve()
    out_dir = Path(sys.argv[2]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    data = src.read_bytes()
    assert data[:4] == b"glTF", "not a GLB"
    total_len, = struct.unpack("<I", data[8:12])
    chunk_len, = struct.unpack("<I", data[12:16])
    assert data[16:20] == b"JSON"
    gltf = json.loads(data[20:20 + chunk_len].decode("utf-8"))
    # Chunk 1 (BIN) starts right after JSON chunk + 8-byte header
    bin_off = 20 + chunk_len + 8
    bin_len, = struct.unpack("<I", data[20 + chunk_len:24 + chunk_len])
    assert data[24 + chunk_len:28 + chunk_len] == b"BIN\x00"
    bin_data = data[bin_off:bin_off + bin_len]
    manifest = []
    for i, im in enumerate(gltf.get("images", [])):
        name = im.get("name", f"image_{i}")
        mime = im.get("mimeType", "image/jpeg")
        ext = {"image/jpeg": "jpg", "image/png": "png"}.get(mime, "bin")
        bv = gltf["bufferViews"][im["bufferView"]]
        off = bv.get("byteOffset", 0)
        length = bv["byteLength"]
        blob = bin_data[off:off + length]
        fname = f"{name}.{ext}"
        (out_dir / fname).write_bytes(blob)
        manifest.append({"index": i, "name": name, "mimeType": mime,
                         "file": fname, "size_bytes": len(blob),
                         "sha256": sha256_bytes(blob)})
        print(f"{fname} {len(blob)} bytes sha256={sha256_bytes(blob)}")
    (out_dir / "images.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"EXTRACTED {len(manifest)} images -> {out_dir}")


if __name__ == "__main__":
    main()
