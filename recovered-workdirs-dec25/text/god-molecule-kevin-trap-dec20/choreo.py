# Closeup choreo: arms down -> raise -> lower -> head turn -> shrug -> raise+turn.
# Same pose both sides; B2 solver push-out delta tapers with raise amount,
# B2 clavicle follow -0.18 kept (swept: 0/-0.10/-0.18/-0.25/-0.35/+0.10,
# -0.18 best balanced p99/frac on new weights). Neck-follow corrective was
# tested (0.4x head yaw) and rejected: head-turn stretch got worse.
import math, copy
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
FPS=24; DUR=10.0
def pose_at(t,poses):
    kp={k:tuple(v) for k,v in poses["down"].items()}
    raise_amt=1.35*(smooth((t-1.0)/1.5)-smooth((t-3.5)/1.0)
                    +smooth((t-7.5)/1.0)-smooth((t-9.0)/0.8))
    delta=0.25*max(0.0,1.0-raise_amt/1.35)  # B2 arms-down push-out
    for s in ["Left","Right"]:
        e=list(kp[s+"Arm"]); e[0]+=raise_amt+delta; kp[s+"Arm"]=tuple(e)
        e=list(kp[s+"ForeArm"]); e[0]+=delta; kp[s+"ForeArm"]=tuple(e)
        armx=kp[s+"Arm"][0]
        kp[s+"Shoulder"]=(-0.18*min(1.0,max(0.0,armx+0.62)),0,0)
    # head turn yaw (comp1) 4.5-6.5s, shrug 6.5-7.5s, turn during 2nd raise
    yaw=0.55*(smooth((t-4.5)/0.7)-2*smooth((t-5.4)/0.7)+smooth((t-6.1)/0.6)) \
        +0.45*(smooth((t-7.8)/0.7)-smooth((t-8.9)/0.7))
    kp["Head"]=(0,yaw,0); kp["Jaw"]=(0.02,0,0)
    shrug=0.30*(smooth((t-6.5)/0.35)-smooth((t-7.0)/0.35))
    if shrug:
        for s in ["Left","Right"]:
            e=list(kp[s+"Shoulder"]); e[0]+=shrug; kp[s+"Shoulder"]=tuple(e)
    return kp
