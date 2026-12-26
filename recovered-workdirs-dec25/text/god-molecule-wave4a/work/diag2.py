import bpy
arm=bpy.data.objects["MARS_rig_v2"]
if arm.animation_data:
    for d in arm.animation_data.drivers:
        print("driver",d.data_path,d.array_index,d.driver.expression,[(v.name,v.type,getattr(v.targets[0],'data_path','')) for v in d.driver.variables])
for pb in arm.pose.bones:
    print("pb",pb.name,"rotmode",pb.rotation_mode,"constraints",[(c.type,c.name) for c in pb.constraints])
# Kevin similarly quick via file? no
