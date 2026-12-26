#!/usr/bin/env python3
"""Vertex-cluster decimation for held glTF/glb (ship + Pond) so llvmpipe can render live.
Keeps nodes/materials/skins; per-primitive attributes take first vertex per cluster."""
import struct, json, sys
import numpy as np

COMP = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def read_accessor(g, buf, idx):
    a = g['accessors'][idx]
    v = g['bufferViews'][a['bufferView']]
    dt = np.dtype(COMP[a['componentType']])
    n = NCOMP[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride')
    if stride and stride != dt.itemsize * n:
        raw = np.frombuffer(buf, dtype=np.uint8, count=stride * a['count'], offset=off)
        raw = raw.reshape(a['count'], stride)[:, :dt.itemsize * n]
        return np.ascontiguousarray(raw).view(dt).reshape(a['count'], n)
    return np.frombuffer(buf, dtype=dt, count=a['count'] * n, offset=off).reshape(a['count'], n).copy()

def decimate(g, buf, grid):
    # collect new buffer: copy non-mesh-attribute views verbatim later via accessor rewrite
    new_buf = bytearray()
    new_views = []
    new_accessors = []
    cache = {}

    def add_accessor(arr, comp_type, typ, normalized=False):
        nonlocal new_buf
        while len(new_buf) % 4:
            new_buf.append(0)
        data = arr.tobytes()
        new_views.append({'buffer': 0, 'byteOffset': len(new_buf), 'byteLength': len(data)})
        new_buf += data
        acc = {'bufferView': len(new_views) - 1, 'componentType': comp_type,
               'count': int(arr.shape[0]), 'type': typ}
        if normalized:
            acc['normalized'] = True
        if typ == 'VEC3' and comp_type == 5126:
            acc['min'] = arr.min(axis=0).tolist()
            acc['max'] = arr.max(axis=0).tolist()
        new_accessors.append(acc)
        return len(new_accessors) - 1

    def copy_accessor(idx):
        if idx in cache:
            return cache[idx]
        a = g['accessors'][idx]
        arr = read_accessor(g, buf, idx)
        if arr.shape[1] == 1:
            arr = arr.reshape(-1, 1)
        r = add_accessor(np.ascontiguousarray(arr), a['componentType'], a['type'],
                         a.get('normalized', False))
        cache[idx] = r
        return r

    total_old = total_new = 0
    for mesh in g['meshes']:
        for prim in mesh['primitives']:
            pos = read_accessor(g, buf, prim['attributes']['POSITION']).astype(np.float64)
            if 'indices' in prim:
                idx = read_accessor(g, buf, prim['indices']).reshape(-1).astype(np.int64)
            else:
                idx = np.arange(len(pos))
            total_old += len(idx) // 3
            keys = np.round(pos / grid).astype(np.int64)
            # unique clusters, first vertex representative
            _, first, inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
            order = np.argsort(first)
            # remap cluster ids to representative order
            remap = np.empty(len(first), dtype=np.int64)
            remap[order] = np.arange(len(first))
            reps = first[order]
            new_idx = remap[inverse][idx].reshape(-1, 3)
            keep = (new_idx[:, 0] != new_idx[:, 1]) & (new_idx[:, 1] != new_idx[:, 2]) & (new_idx[:, 0] != new_idx[:, 2])
            new_idx = new_idx[keep]
            if len(new_idx) == 0:  # tiny prim: keep original
                for name, ai in list(prim['attributes'].items()):
                    prim['attributes'][name] = copy_accessor(ai)
                if 'indices' in prim:
                    prim['indices'] = copy_accessor(prim['indices'])
                total_new += len(idx) // 3
                continue
            total_new += len(new_idx)
            for name, ai in list(prim['attributes'].items()):
                a = g['accessors'][ai]
                arr = read_accessor(g, buf, ai)[reps]
                prim['attributes'][name] = add_accessor(
                    np.ascontiguousarray(arr), a['componentType'], a['type'], a.get('normalized', False))
            prim['indices'] = add_accessor(new_idx.reshape(-1, 1).astype(np.uint32), 5125, 'SCALAR')
            prim.pop('targets', None)
    # copy remaining referenced accessors: skins, animations, images handled via views
    for skin in g.get('skins', []):
        if 'inverseBindMatrices' in skin:
            skin['inverseBindMatrices'] = copy_accessor(skin['inverseBindMatrices'])
    for anim in g.get('animations', []):
        for samp in anim['samplers']:
            samp['input'] = copy_accessor(samp['input'])
            samp['output'] = copy_accessor(samp['output'])
    # images: copy their bufferViews
    for img in g.get('images', []):
        if 'bufferView' in img:
            v = g['bufferViews'][img['bufferView']]
            start = v.get('byteOffset', 0)
            chunk = buf[start:start + v['byteLength']]
            while len(new_buf) % 4:
                new_buf.append(0)
            new_views.append({'buffer': 0, 'byteOffset': len(new_buf), 'byteLength': len(chunk)})
            new_buf += chunk
            img['bufferView'] = len(new_views) - 1
    g['bufferViews'] = new_views
    g['accessors'] = new_accessors
    g['buffers'] = [{'byteLength': len(new_buf)}]
    print(f"tris {total_old} -> {total_new}")
    return bytes(new_buf)

def main():
    inp, outp, grid = sys.argv[1], sys.argv[2], float(sys.argv[3])
    data = open(inp, 'rb').read()
    if data[:4] == b'glTF':
        ln = struct.unpack('<I', data[12:16])[0]
        g = json.loads(data[20:20 + ln])
        off = 20 + ln
        bln = struct.unpack('<I', data[off:off + 4])[0]
        buf = data[off + 8:off + 8 + bln]
        new_buf = decimate(g, buf, grid)
        js = json.dumps(g).encode()
        while len(js) % 4:
            js += b' '
        nb = bytearray(new_buf)
        while len(nb) % 4:
            nb.append(0)
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(nb)) \
            + struct.pack('<I', len(js)) + b'JSON' + js \
            + struct.pack('<I', len(nb)) + b'BIN\x00' + bytes(nb)
        open(outp, 'wb').write(out)
    else:
        g = json.loads(data)
        import os
        buf = open(os.path.join(os.path.dirname(inp), g['buffers'][0]['uri']), 'rb').read()
        # drop backdrop/black/diffuse nodes' meshes
        for node in g['nodes']:
            if any(k in node.get('name', '') for k in ('Backdrop', '07_Black', 'diffuse_00')):
                node.pop('mesh', None)
        new_buf = decimate(g, buf, grid)
        g['buffers'] = [{'byteLength': len(new_buf), 'uri': 'ship_lite.bin'}]
        json.dump(g, open(outp, 'w'))
        open(os.path.join(os.path.dirname(outp), 'ship_lite.bin'), 'wb').write(new_buf)
    print("wrote", outp)

if __name__ == '__main__':
    main()
