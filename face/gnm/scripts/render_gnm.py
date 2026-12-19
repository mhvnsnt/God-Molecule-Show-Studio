#!/usr/bin/env python3
"""Real GNM v4 OpenXR mesh proof renders (software painter raster, no fake geometry).
Native dials come straight from expression_basis. Nostril dials are AUTHORED here
(GNM/OpenXR has no AU38 nostril dilator; only nose_wrinkler) as a measured
displacement field masked by GNM's own nose_region vertex group, so the same
recipe transfers to Mars via region correspondence. Labelled authored everywhere.
"""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/god-molecule-wave5-gnm")
z=np.load(f"{ROOT}/data/gnm_openxr_head.npz",allow_pickle=False)
V=z['template_vertex_positions'].astype(np.float64); T=z['triangles']
EN=list(z['expression_names'].astype(str)); EB=z['expression_basis'].astype(np.float64)
GN=list(z['vertex_group_names'].astype(str)); G=z['vertex_groups'].astype(np.float64)
def grp(n): return G[GN.index(n)]
# ---- authored nostril dials (AU38 dilator / AU39 compressor family) ----
def nostril(side, mode):
    # side +1 = GNM left (x>0), -1 = right. Wing/alar centre measured from template.
    c=np.array([side*0.0185,0.258,0.126])
    d=np.linalg.norm((V-c)*np.array([1.0,1.15,0.8]),axis=1)
    w=np.exp(-(d/0.0095)**2)*grp('nose_region')
    w*= (grp('left') if side>0 else grp('right'))
    # keep bridge/tip centre still: fade near midline and high on bridge
    w*=np.clip((np.abs(V[:,0])-0.004)/0.008,0,1)*np.clip((0.282-V[:,1])/0.02,0,1)
    if mode=='flare':   vec=np.array([side*0.0042,0.0016,0.0012])   # out+up+fwd
    elif mode=='widen': vec=np.array([side*0.0050,0.0002,0.0004])   # pure lateral widen
    elif mode=='open':  vec=np.array([side*0.0028,0.0032,0.0016])   # lift rim = opening taller
    elif mode=='extend':vec=np.array([side*0.0018,-0.0012,0.0038])  # alar lengthen forward
    elif mode=='compress':vec=np.array([-side*0.0030,-0.0008,-0.0006]) # AU39 inward
    return w[:,None]*vec[None,:]
AUTHORED={}
for mode in ['flare','widen','open','extend','compress']:
    AUTHORED[f'nostril_{mode}_l']=nostril(+1,mode)
    AUTHORED[f'nostril_{mode}_r']=nostril(-1,mode)
def pose(weights):
    v=V.copy()
    for k,w in weights.items():
        if k in AUTHORED: v+=w*AUTHORED[k]
        else: v+=w*EB[EN.index(k)]
    return v
# ---- component colours per triangle ----
def tri_mask(name):
    m=grp(name)>0.5; return m[T].sum(1)>=2
COL=np.tile(np.array([196,150,124.]),(len(T),1))          # skin
COL[tri_mask('scleras')]=[238,238,235]; COL[tri_mask('irises')]=[70,45,30]
COL[tri_mask('pupils')]=[15,15,15]; COL[tri_mask('teeth')]=[240,235,220]
COL[tri_mask('gums')]=[170,90,95]; COL[tri_mask('tongue')]=[175,85,90]
KEEP=tri_mask('skin')|tri_mask('eyes')|tri_mask('teeth')|tri_mask('gums')|tri_mask('tongue')
TK=T[KEEP]; CK=COL[KEEP]
print("kept tris",len(TK),"of",len(T))
def render(v,size=560,crop=None,yaw=0.0,pitch=0.0,bg=(24,24,30)):
    vv=v.copy(); c=np.array([0,0.265,0.03]); vv-=c
    cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pitch),np.sin(pitch)
    Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
    vv=vv@Ry.T@Rx.T
    tri=vv[TK]
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); ln=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; n/=ln
    light=np.array([-0.35,0.55,0.76]); light/=np.linalg.norm(light)
    shade=np.clip(0.32+0.78*np.abs(n@light),0,1)
    cols=(CK*shade[:,None]).clip(0,255).astype(int)
    if crop: x0,x1,y0,y1=crop
    else: x0,x1,y0,y1=-0.105,0.105,-0.185,0.155
    px=(tri[:,:,0]-x0)/(x1-x0)*size; py=size-(tri[:,:,1]-y0)/(y1-y0)*size
    depth=tri[:,:,2].mean(1); order=np.argsort(depth)  # far first
    img=Image.new('RGB',(size,size),bg); dr=ImageDraw.Draw(img)
    for i in order:
        dr.polygon([(px[i,0],py[i,0]),(px[i,1],py[i,1]),(px[i,2],py[i,2])],fill=tuple(cols[i]))
    return img
def font(s=20):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default()
PANELS=[
 ("NEUTRAL (template)",{}),
 ("BROW LIFT inner+outer",{'inner_brow_raiser_l':1,'inner_brow_raiser_r':1,'outer_brow_raiser_l':1,'outer_brow_raiser_r':1}),
 ("BROW FURROW / lowerer",{'brow_lowerer_l':1,'brow_lowerer_r':1}),
 ("NOSTRIL FLARE *authored AU38",{'nostril_flare_l':1,'nostril_flare_r':1}),
 ("NOSE WRINKLER (native AU9)",{'nose_wrinkler_l':1,'nose_wrinkler_r':1}),
 ("CHEEK RAISE + LIP CORNER",{'cheek_raiser_l':1,'cheek_raiser_r':1,'lip_corner_puller_l':0.8,'lip_corner_puller_r':0.8}),
 ("JAW DROP + tongue",{'jaw_drop':0.85,'tongue_out':0.6}),
 ("BLINK / eyes closed",{'eyes_closed_l':1,'eyes_closed_r':1}),
]
S=460; sheet=Image.new('RGB',(S*4,(S+44)*2),(18,18,22)); dr=ImageDraw.Draw(sheet)
for i,(label,w) in enumerate(PANELS):
    im=render(pose(w),size=S); x,y=(i%4)*S,(i//4)*(S+44)
    sheet.paste(im,(x,y)); dr.text((x+12,y+S+10),label,fill=(240,240,240),font=font(19))
sheet.save(f"{ROOT}/proof/gnm_expression_sheet.png"); print("sheet",sheet.size)
# nostril close-up strip: neutral / flare / widen / open / wrinkler
CROP=(-0.045,0.045,-0.055,0.045); S2=420
strip=[("NEUTRAL",{}),("FLARE *auth",{'nostril_flare_l':1,'nostril_flare_r':1}),
 ("WIDEN *auth",{'nostril_widen_l':1,'nostril_widen_r':1}),
 ("OPEN *auth",{'nostril_open_l':1,'nostril_open_r':1}),
 ("WRINKLER native",{'nose_wrinkler_l':1,'nose_wrinkler_r':1})]
img=Image.new('RGB',(S2*5,S2+44),(18,18,22)); dr=ImageDraw.Draw(img)
for i,(label,w) in enumerate(strip):
    img.paste(render(pose(w),size=S2,crop=CROP),(i*S2,0)); dr.text((i*S2+12,S2+10),label,fill=(240,240,240),font=font(20))
img.save(f"{ROOT}/proof/gnm_nostril_closeup.png"); print("closeup",img.size)
# turntable-ish neutral 3/4 + side to prove real 3D mesh
img=Image.new('RGB',(S*3,S+44),(18,18,22)); dr=ImageDraw.Draw(img)
for i,(label,yaw) in enumerate([("FRONT",0),("3/4",0.6),("SIDE",1.35)]):
    img.paste(render(pose({'jaw_drop':0.25}),size=S,yaw=yaw),(i*S,0)); dr.text((i*S+12,S+10),label,fill=(240,240,240),font=font(20))
img.save(f"{ROOT}/proof/gnm_neutral_views.png")
# measurements for registry/README
meas={}
for k in EN:
    d=np.linalg.norm(EB[EN.index(k)],axis=1); meas[k]={'max_disp_mm':round(float(d.max()*1000),2)}
for k,vv in AUTHORED.items():
    d=np.linalg.norm(vv,axis=1); meas[k]={'max_disp_mm':round(float(d.max()*1000),2),'authored':True}
# nostril wing width neutral vs flare (max |x| of nose_region verts y in [.25,.27])
m=(grp('nose_region')>0.5)&(V[:,1]>0.248)&(V[:,1]<0.272)
for label,w in [('neutral',{}),('flare',{'nostril_flare_l':1,'nostril_flare_r':1}),('widen',{'nostril_widen_l':1,'nostril_widen_r':1})]:
    vv=pose(w); meas[f'nostril_wing_width_{label}_mm']=round(float((vv[m,0].max()-vv[m,0].min())*1000),2)
json.dump(meas,open(f"{ROOT}/proof/gnm_measurements.json","w"),indent=1)
print(json.dumps({k:meas[k] for k in meas if 'nostril' in k or k in
 ['nose_wrinkler_l','outer_brow_raiser_l','jaw_drop','eyes_closed_l']},indent=1))
# ---- video frames: dial performance sequence ----
os.makedirs(f"{ROOT}/proof/frames",exist_ok=True)
seq=[('brow lift',{'inner_brow_raiser_l':1,'inner_brow_raiser_r':1,'outer_brow_raiser_l':1,'outer_brow_raiser_r':1}),
 ('nostril flare *authored AU38',{'nostril_flare_l':1,'nostril_flare_r':1}),
 ('nose wrinkler + brow furrow',{'nose_wrinkler_l':1,'nose_wrinkler_r':1,'brow_lowerer_l':0.8,'brow_lowerer_r':0.8}),
 ('cheek raise + smile',{'cheek_raiser_l':1,'cheek_raiser_r':1,'lip_corner_puller_l':0.9,'lip_corner_puller_r':0.9}),
 ('jaw drop / talk',{'jaw_drop':0.8,'tongue_out':0.4}),
 ('blink',{'eyes_closed_l':1,'eyes_closed_r':1})]
N=18; f=0
for label,w in seq:
    for j in range(N):
        t=j/(N-1); a=np.sin(np.pi*t)  # in-out
        im=render(pose({k:val*a for k,val in w.items()}),size=640,crop=(-0.095,0.095,-0.14,0.14))
        dr=ImageDraw.Draw(im); dr.rectangle([0,600,640,640],fill=(10,10,14))
        dr.text((16,608),f"GNM v4 real mesh - {label}  {a:.2f}",fill=(255,255,255),font=font(22))
        im.save(f"{ROOT}/proof/frames/f{f:04d}.png"); f+=1
print("frames",f)
