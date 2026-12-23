import sys,json; sys.path.insert(0,'/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src')
exec(open('/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src/diag.py').read().split('out={}')[0])
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
PIV=np.array([0,0.03,-0.14]); TH=0.111; TR=np.array([0,-0.013,-0.003])
def bone(p,w,s):
    th=TH*s; R=np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]])
    # sign: chin down/back: point below/front pivot (y-0.3,z-0.2 rel) rotate +x: y'=cy-sz, z'=sy+cz -> z decreases? sy negative => z down yes
    q=(p-PIV)@R.T+PIV+TR*s
    return p*(1-w[:,None])+q*w[:,None]
def stretch(p0,p1,idx,mask=None):
    e=np.unique(np.sort(np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),axis=1),axis=0)
    if mask is not None: e=e[mask[e[:,0]]&mask[e[:,1]]]
    l0=np.linalg.norm(p0[e[:,0]]-p0[e[:,1]],axis=1); l1=np.linalg.norm(p1[e[:,0]]-p1[e[:,1]],axis=1)
    r=l1/np.maximum(l0,1e-9)
    return {'edges':len(e),'p50':round(float(np.percentile(r,50)),3),'p95':round(float(np.percentile(r,95)),3),
            'p5':round(float(np.percentile(r,5)),3),'max':round(float(r.max()),3),'min':round(float(r.min()),3)}
for name in ['GNM_Gums','GNM_Teeth','GNM_MouthSock','GNM_Tongue']:
    pos,idx,W,tg=get(name); w=W[:,4]
    print(name)
    for pose,coef,s in [('jaw1',{'jaw_open':1},1),('talk',{'jaw_open':.6,'mouth_AA':.9},.6+.85*.9),('AA',{'mouth_AA':1},.85),('OO',{'mouth_OO':1,'jaw_open':.25},.25+.18)]:
        p=pos.copy()
        for k,v in coef.items(): p=p+v*tg[k]
        pb=bone(p,w,s)
        print(' ',pose,'upper(headW) disp mm',round(float(np.linalg.norm(pb[w<0.5]-pos[w<0.5],axis=1).max()*1000),3) if (w<0.5).any() else -1,
              'lower stretch',stretch(pos,pb,idx,w>=0.5),'all stretch',stretch(pos,pb,idx))
pos,idx,W,tg=get('Peanut')
e=np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]])
n,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
sizes=np.bincount(lab); print('skin components',n,'top',sorted(sizes,reverse=True)[:10],'small<50 verts total',int(sizes[sizes<50].sum()))
# duplicate positions
key=np.round(pos/1e-5).astype(np.int64); _,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True)
print('dup position groups >1:',int((cnt>1).sum()),'verts in dup groups',int(cnt[cnt>1].sum()),'max dup',int(cnt.max()))
# boundary edges
es=np.sort(e,axis=1); ue,ec=np.unique(es,axis=0,return_counts=True); bnd=ue[ec==1]
print('boundary edges',len(bnd))
bp=np.unique(bnd.ravel()); mouth_b=bp[(np.abs(pos[bp,0])<0.16)&(pos[bp,1]<-0.2)&(pos[bp,2]>-0.36)&(pos[bp,2]<-0.18)]
print('mouth ROI boundary verts',len(mouth_b),'x range',pos[mouth_b,0].min(),pos[mouth_b,0].max(),'z',pos[mouth_b,2].min(),pos[mouth_b,2].max())
# skin combined talk stretch corner ROI tighter: front surface y<-0.28
corner=(np.abs(np.abs(pos[:,0])-0.11)<0.045)&(pos[:,1]<-0.26)&(pos[:,2]>-0.34)&(pos[:,2]<-0.20)
lip=(np.abs(pos[:,0])<0.15)&(pos[:,1]<-0.28)&(pos[:,2]>-0.36)&(pos[:,2]<-0.19)
print('corner front verts',corner.sum(),'lip verts',lip.sum())
for pose,coef,s in [('rest',{},0),('talk',{'jaw_open':.6,'mouth_AA':.9,'jawline':.5},1.365),('AA',{'mouth_AA':1},.85),('OO',{'mouth_OO':1,'jaw_open':.25,'cheek_suck':.6},.43),('EEsmile',{'mouth_EE':1,'smile':1},0),('MM',{'mouth_MM':1},0),('FV',{'mouth_FV':1},0),('OH',{'mouth_OH':1,'jaw_open':.4},.95)]:
    p=pos.copy()
    for k,v in coef.items():
        if k in tg: p=p+v*tg[k]
    pb=bone(p,W[:,4],s)
    print(pose,'corner stretch',stretch(pos,pb,idx,corner),'lip stretch',stretch(pos,pb,idx,lip))
