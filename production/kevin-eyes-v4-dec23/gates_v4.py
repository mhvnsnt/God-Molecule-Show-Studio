import numpy as np, json
W="/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float); tri=d["p1_tri"]; V=lv[tri]
vc=np.zeros((len(head),3));cnt=np.zeros(len(head));np.add.at(vc,lv,cols);np.add.at(cnt,lv,1);vc/=cnt[:,None]
add=np.load(f"{W}/kevin_v4_additions.npz"); rep=json.load(open(f"{W}/report_v4.json"))
vc2=vc.copy(); vc2[add["head_col_override_idx"]]=add["head_col_override_cols"].astype(float)
cut=set(add["head_aperture_cut_tris"].tolist())
g={}
for side in "LR":
    cen=add[f"eye_{side}_center"].astype(float)*1000
    fiss=rep["painted_fissure"][side]
    g[f"{side}_center_vs_painted_mm"]={"dy":round(float(cen[1]-fiss["center_y_mm"]),3),
        "dz":round(float(cen[2]-fiss["center_z_mm"]),3)}
    # painted fissure verts covered: inside aperture ellipse or inpainted
    ell=((head[:,1]*1000-cen[1])/16.5)**2+((head[:,2]*1000-(cen[2]-0.5))/5.25)**2
    s=1 if side=="L" else -1
    pm=(np.sign(head[:,1]+0.0036)==s)&(head[:,0]>0.06)&(np.abs(head[:,1]+0.0036)>0.010)&(np.abs(head[:,1]+0.0036)<0.070)&(head[:,2]>0.764)&(head[:,2]<0.778)&((vc.max(1)<0.08)|((vc.max(1)>0.20)&(vc.max(1)-vc.min(1)<0.10)))
    covered=(ell[pm]<1.15)|(vc2[pm].max(1)>=0.16)
    g[f"{side}_painted_fissure_covered_frac"]=round(float(covered.mean()),4)
    # residual dark eye paint visible outside aperture, below brow, in expanded ellipse
    ell2=((head[:,1]*1000-cen[1])/19.5)**2+((head[:,2]*1000-(cen[2]-0.5))/7.5)**2
    resid=(ell2<1.0)&(head[:,0]>0.075)&(head[:,2]<0.7795)&(vc2.max(1)<0.16)
    # exclude verts whose all tris are cut (not rendered)
    rendered=np.zeros(len(head),bool)
    for i in range(len(tri)):
        if i not in cut: rendered[V[i]]=True
    g[f"{side}_residual_dark_painted_eye_verts_rendered"]=int((resid&rendered).sum())
    g[f"{side}_iris_color_linear"]=rep[f"eye_{side}"]["iris_color_linear"]
g["ipd_mm"]=round(rep["target"]["ipd_mm"],2); g["eye_z_mm"]=round(rep["target"]["eye_z_mm"],2)
g["eye_height_frac_chin_crown"]=round(rep["target"]["eye_height_frac_chin_crown"],4)
g["aperture_mm"]=rep["fissure_cut_mm"]; g["cut_tris"]=rep["eye_aperture_cut_tris"]
g["inpaint_verts"]=rep["inpaint_total_verts"]
g["blink_travel_mm"]=[round(rep["blink_L_max_travel_mm"],2),round(rep["blink_R_max_travel_mm"],2)]
g["four_eyes_gate"]="PASS" if all(g[f"{s}_residual_dark_painted_eye_verts_rendered"]<25 and abs(g[f"{s}_center_vs_painted_mm"]["dy"])<1 and abs(g[f"{s}_center_vs_painted_mm"]["dz"])<1 for s in "LR") else "FAIL"
json.dump(g,open(f"{W}/gates_v4.json","w"),indent=1); print(json.dumps(g,indent=1))
