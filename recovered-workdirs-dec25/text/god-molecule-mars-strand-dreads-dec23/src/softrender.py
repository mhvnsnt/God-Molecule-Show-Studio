import ctypes, numpy as np, math
_lib=ctypes.CDLL("/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23/src/raster.so")
_lib.render.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]*2+[ctypes.c_void_p]*4+[ctypes.c_double]*2+[ctypes.c_int]*2+[ctypes.c_void_p]*2
def render(pos,col,tri,cam,target,W=640,H=640,lens=42.0,bg=(13,12,20)):
    pos=np.ascontiguousarray(pos,dtype=np.float32); col=np.ascontiguousarray(col,dtype=np.float32)
    tri=np.ascontiguousarray(tri,dtype=np.int32)
    cam=np.array(cam,float); tgt=np.array(target,float)
    fwd=tgt-cam; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,0,1.0]); right/=np.linalg.norm(right)
    up=np.cross(right,fwd)
    tanHalf=(12.0/lens)  # 24mm sensor height/2 / lens
    out=np.zeros((H,W,3),np.uint8); bgv=np.array(bg,np.uint8)
    _lib.render(pos.ctypes.data,col.ctypes.data,tri.ctypes.data,len(pos),len(tri),
      cam.ctypes.data,right.ctypes.data,up.ctypes.data,fwd.ctypes.data,
      tanHalf,W/H,W,H,bgv.ctypes.data,out.ctypes.data)
    return out
