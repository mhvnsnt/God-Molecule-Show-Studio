"""Kevin skin-hole fix proof: proper per-pixel z-buffer, no tri subsample,
double-sided skin. Reuses v3 pose/object builders, replaces painter render."""
import sys, math, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23")
import render_v3 as R
from PIL import Image, ImageDraw

def render_z(objects, cam_pos, center, size=(900,720), fov_deg=36, bg=(38,42,54)):
    Wd,Ht=size; cam=np.array(cam_pos,float); ctr=np.array(center,float)
    fwd=ctr-cam; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,0,1.0]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
    focal=(Ht/2)/math.tan(math.radians(fov_deg/2))
    img=np.tile(np.array(bg,np.uint8),(Ht,Wd,1)); zbuf=np.full((Ht,Wd),1e9)
    for obj in objects:
        verts,faces,c=obj[:3]
        rel=verts-cam; depth=rel@fwd
        sx=Wd/2+focal*(rel@right)/np.maximum(depth,1e-6)
        sy=Ht/2-focal*(rel@up)/np.maximum(depth,1e-6)
        tv=verts[faces]; nrm=np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0])
        ln=np.linalg.norm(nrm,axis=1,keepdims=True); nrm=nrm/np.maximum(ln,1e-12)
        view=cam-tv.mean(1); view/=np.linalg.norm(view,axis=1,keepdims=True)
        facing=np.einsum("ij,ij->i",nrm,view)
        nrm=np.where(facing[:,None]<0,-nrm,nrm)  # double-sided lighting
        shade=0.34+0.78*np.clip(nrm@R.LIGHT,0,1)+0.22*np.clip(nrm@R.LIGHT2,0,1)
        tc=c[faces].mean(1); col=np.clip((tc**0.48)*shade[:,None],0,1)
        dmean=depth[faces].mean(1)
        order=np.argsort(-dmean)  # far first, z-test still decides per pixel
        for i in order:
            if dmean[i]<=0.02: continue
            f=faces[i]; xs=sx[f]; ys=sy[f]; ds=depth[f]
            x0,x1=int(max(0,math.floor(xs.min()))),int(min(Wd-1,math.ceil(xs.max())))
            y0,y1=int(max(0,math.floor(ys.min()))),int(min(Ht-1,math.ceil(ys.max())))
            if x1<x0 or y1<y0: continue
            yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
            den=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(den)<1e-9: continue
            a=((ys[1]-ys[2])*(xx-xs[2])+(xs[2]-xs[1])*(yy-ys[2]))/den
            b=((ys[2]-ys[0])*(xx-xs[2])+(xs[0]-xs[2])*(yy-ys[2]))/den
            g=1-a-b; m=(a>=-0.001)&(b>=-0.001)&(g>=-0.001)
            if not m.any(): continue
            z=a*ds[0]+b*ds[1]+g*ds[2]
            sub=zbuf[y0:y1+1,x0:x1+1]; hit=m&(z<sub)
            if hit.any():
                sub[hit]=z[hit]
                img[y0:y1+1,x0:x1+1][hit]=(col[i]*255).astype(np.uint8)
    return Image.fromarray(img), zbuf

if __name__=="__main__":
    out="/home/hatch/workspace/god-molecule-kevin-skinfix-dec23/proof"
    shots=[
      ("rest", R.head_pose(seal=0.4), {}, [0.62,-0.004,0.775],[0.02,-0.004,0.745],36),
      ("blink", R.head_pose(blink=1,seal=0.4), {"blink":1}, [0.62,-0.004,0.775],[0.02,-0.004,0.745],36),
      ("talk", R.head_pose(aa=0.85,jaw=0.22,squint=0.35,cheek=0.5,nostril=0.5,jawline=0.5),
       {"jaw":0.22,"tongue_key":"tongue_up"}, [0.62,-0.004,0.755],[0.02,-0.004,0.725],36),
      ("side", R.head_pose(seal=0.4), {}, [0.28,0.52,0.80],[0.03,-0.01,0.75],34),
    ]
    panels=[]
    for name,hp,kw,cam,ctr,fov in shots:
        img,_=render_z(R.face_objects(hp,**kw),cam,ctr,(720,576),fov)
        img.save(f"{out}/kevin_skinfix_{name}.png"); panels.append((name,img)); print(name)
    bp=R.body_pose(ph=1.1,breathe=0.6,gesture=0.4)
    objs=[(bp,R.body_faces,R.bvc)]+R.face_objects(R.head_pose(seal=0.4))[:5]  # ALL body tris
    img,_=render_z(objs,[3.4,0.9,0.15],[0,0,0.02],(576,720),40)
    img.save(f"{out}/kevin_skinfix_walk.png"); panels.append(("walk full body all tris",img)); print("walk")
    # contact
    Wd=sum(p[1].width for p in panels[:4]); Ht=576+28
    contact=Image.new("RGB",(Wd,Ht),(10,12,20)); dr=ImageDraw.Draw(contact); x=0
    for name,img in panels[:4]:
        contact.paste(img,(x,28)); dr.text((x+8,8),f"KEVIN SKINFIX z-buffer {name} NOT APPROVED",fill=(255,230,120)); x+=img.width
    contact.save("/home/hatch/workspace/your_files/god-molecule-kevin-skinfix-dec23-contact.jpg",quality=90)
    print("contact saved")
