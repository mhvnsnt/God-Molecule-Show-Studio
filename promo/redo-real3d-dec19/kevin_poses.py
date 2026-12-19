import bpy, json, math
from mathutils import Matrix, Vector
rig=bpy.data.objects["KEVIN_rig"]; PB=rig.pose.bones
AWi=rig.matrix_world.to_3x3().inverted()
for b in PB:
    if b.name!="Jaw": b.rotation_mode='QUATERNION'
def reset():
    for b in PB:
        if b.name!="Jaw": b.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.update()
def rot(bn,axis,ang):
    if abs(ang)<1e-7: return
    pb=PB[bn]; M=pb.matrix.copy(); p=M.translation.copy()
    ax=(AWi@Vector(axis)).normalized()
    pb.matrix=Matrix.Translation(p)@Matrix.Rotation(ang,4,ax)@Matrix.Translation(-p)@M
    bpy.context.view_layer.update()
def pose(down,gest,head_yaw=0.0,head_pitch=0.0,spine=0.0):
    reset()
    for side,sg in (("Left",1),("Right",-1)):
        rot(side+"Arm",(1,0,0),sg*down); rot(side+"Arm",(0,0,1),sg*0.12)
        rot(side+"ForeArm",(0,1,0),-(0.25+(gest if side=="Right" else 0)))
    if head_yaw: rot("Head",(0,0,1),head_yaw)
    if head_pitch: rot("Head",(0,1,0),head_pitch)
    if spine: rot("Spine2",(0,1,0),spine)
    # channel eulers: M = chan_inv @ parent_pose_inv @ pose ; chan=parent_rest_inv@rest
    out={}
    for b in rig.data.bones:
        pb=PB[b.name]
        chan=(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local
        parent_pose=PB[b.parent.name].matrix if b.parent else Matrix.Identity(4)
        M=chan.inverted()@parent_pose.inverted()@pb.matrix
        e=M.to_euler('XYZ')
        if max(abs(e.x),abs(e.y),abs(e.z))>1e-4 or M.translation.length>1e-4:
            out[b.name]=[e.x,e.y,e.z]
    return out
poses={
 "down":pose(1.0,0.0),
 "relaxed":pose(0.62,0.0),
 "gesture":pose(0.62,0.35),
 "loom":pose(0.85,0.1,head_yaw=0.15,head_pitch=0.12,spine=0.08),
 "small":pose(0.7,0.2,head_yaw=-0.2),
}
print("POSES",json.dumps(poses))
