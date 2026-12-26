CHAIN={"Hips":0.30,"Spine":0.10,"Spine1":0.10,"Spine2":0.12,"Neck":0.14,"Head":0.24}
def apply_turn(pose,yaw):
    p={k:list(v) for k,v in pose.items()}
    for b,f in CHAIN.items():
        e=p.get(b,[0,0,0]); e[1]+=f*yaw; p[b]=e
    return {k:tuple(v) for k,v in p.items()}
