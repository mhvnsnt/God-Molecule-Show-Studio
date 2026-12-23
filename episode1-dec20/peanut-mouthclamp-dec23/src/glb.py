import struct,json,numpy as np
def load(p):
    d=open(p,'rb').read(); ln=struct.unpack('<I',d[12:16])[0]
    g=json.loads(d[20:20+ln]); off=20+ln
    bln=struct.unpack('<I',d[off:off+4])[0]; buf=d[off+8:off+8+bln]
    DT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}
    def raw(bvi,dt,count,n,ao=0):
        bv=g['bufferViews'][bvi]; o=bv.get('byteOffset',0)+ao
        return np.frombuffer(buf,dtype=dt,count=count*n,offset=o).reshape(count,n).copy()
    def acc(i):
        a=g['accessors'][i]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        if 'bufferView' in a: out=raw(a['bufferView'],DT[a['componentType']],a['count'],n,a.get('byteOffset',0))
        else: out=np.zeros((a['count'],n),dtype=DT[a['componentType']])
        if 'sparse' in a:
            s=a['sparse']; idx=raw(s['indices']['bufferView'],DT[s['indices']['componentType']],s['count'],1,s['indices'].get('byteOffset',0)).ravel()
            val=raw(s['values']['bufferView'],DT[a['componentType']],s['count'],n,s['values'].get('byteOffset',0))
            out[idx]=val
        return out
    return g,acc
