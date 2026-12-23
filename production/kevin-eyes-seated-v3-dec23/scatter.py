import numpy as np, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float)
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
fig,ax=plt.subplots(1,2,figsize=(14,7))
# front projection face region, color by vertex color (gamma)
m=(head[:,0]>0.05)&(np.abs(head[:,1])<0.11)&(head[:,2]>0.62)&(head[:,2]<0.91)
ax[0].scatter(head[m,1]*1000,head[m,2]*1000,s=2,c=np.clip(vc[m]**0.45,0,1))
ax[0].set_aspect('equal'); ax[0].grid(alpha=.3); ax[0].set_title("Kevin front proj vertex colors (y mm, z mm)")
# eye band classification
m2=(head[:,0]>0.06)&(np.abs(head[:,1])<0.075)&(head[:,2]>0.745)&(head[:,2]<0.815)
dark=m2&(vc.max(1)<0.08); light=m2&(vc.max(1)>0.20)&(vc.max(1)-vc.min(1)<0.10)
ax[1].scatter(head[m2,1]*1000,head[m2,2]*1000,s=3,c=np.clip(vc[m2]**0.45,0,1))
ax[1].scatter(head[dark,1]*1000,head[dark,2]*1000,s=14,facecolors='none',edgecolors='red',label='dark<0.08')
ax[1].scatter(head[light,1]*1000,head[light,2]*1000,s=30,facecolors='none',edgecolors='cyan',label='light neutral')
for y,z,lab in [(27.2,776.9,'v2 L'),(-35.4,775.8,'v2 R')]:
    ax[1].plot(y,z,'x',ms=14,mew=3,color='yellow'); ax[1].annotate(lab,(y,z))
ax[1].set_aspect('equal'); ax[1].grid(alpha=.3); ax[1].legend(); ax[1].set_title("eye band")
plt.tight_layout(); plt.savefig("/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23/proof/measure_scatter.png",dpi=110)
print("dark n",dark.sum(),"light n",light.sum())
# GNM landmarks
donor=np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz",allow_pickle=True)
g=donor["gnm_verts"].astype(float)  # x lat y up z fwd
for name,used in [("mouth_sock","donor_mouth_sock_used"),("teeth","donor_teeth_used"),("lidL","donor_lid_L_used"),("lidR","donor_lid_R_used")]:
    v=g[donor[used]]; print("GNM",name,"center",v.mean(0).round(4),"bbox y",v[:,1].min().round(4),v[:,1].max().round(4),"x",v[:,0].min().round(4),v[:,0].max().round(4))
i=np.argmax(g[:,2]); print("GNM nose/frontmost",g[i].round(4))
front=g[g[:,2]>0.08]; print("GNM front chin lowest",front[np.argmin(front[:,1])].round(4),"crown",g[:,1].max())
for y in np.arange(0.10,0.41,0.05):
    m=np.abs(g[:,1]-y)<0.025; print(f"GNM y{y:.2f} width {(g[m,0].max()-g[m,0].min()):.3f} zmax {g[m,2].max():.3f}")
