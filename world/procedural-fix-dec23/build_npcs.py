import bpy, math, os
from mathutils import Vector
OUT=os.path.expanduser("~/workspace/god-molecule-procedural-fix-dec23/project/assets/npc")
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,color,rough=0.6,metal=0.0,tex=None,alpha=None,emis=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    if emis:
        bs.inputs["Emission Color"].default_value=(*emis,1); bs.inputs["Emission Strength"].default_value=2.2
    if alpha is not None:
        bs.inputs["Alpha"].default_value=alpha
        m.surface_render_method='BLENDED'
    if tex:
        t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(OUT,tex))
        m.node_tree.links.new(t.outputs["Color"],bs.inputs["Base Color"])
        if alpha is not None: m.node_tree.links.new(t.outputs["Alpha"],bs.inputs["Alpha"])
    return m
def finish(o,m=None,smooth=True):
    if m: o.data.materials.append(m)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    return o
def sphere(name,loc,scale,m,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(8,seg//2),location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; return finish(o,m)
def cyl(name,loc,r1,r2,h,m,rot=(0,0,0),verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=h,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; return finish(o,m)
def torus(name,loc,major,minor,m,rot=(0,0,0),scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=40,minor_segments=12,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; return finish(o,m)
def lathe(name,profile,m,seg=40,loc=(0,0,0),scale=(1,1,1)):
    # profile [(r,z)...] revolve around Z, with UVs
    verts=[]; faces=[]; uvs=[]
    for j,(r,z) in enumerate(profile):
        for i in range(seg):
            a=i/seg*math.tau; verts.append((r*math.cos(a),r*math.sin(a),z)); uvs.append((i/seg,j/max(1,len(profile)-1)))
    for j in range(len(profile)-1):
        for i in range(seg):
            a=j*seg+i; b=j*seg+(i+1)%seg; c=(j+1)*seg+(i+1)%seg; d=(j+1)*seg+i
            faces.append((a,b,c,d))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name="UV")
    for loop in me.loops: uv.data[loop.index].uv=uvs[loop.vertex_index]
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc; o.scale=scale
    return finish(o,m)
def tube(name,points,r,m,bevel_res=3):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=bevel_res
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp,p in zip(sp.bezier_points,points):
        bp.co=p; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.name=name
    return finish(o,m)
def eye(x,y,z,s,iris=(0.15,0.35,0.6)):
    sphere("EyeWhite",(x,y,z),(s,s*0.55,s*1.15),mat("eyeW",(0.97,0.95,0.9),0.25))
    sphere("Iris",(x,y-s*0.48,z),(s*0.48,s*0.25,s*0.55),mat("iris",iris,0.2))
    sphere("Pupil",(x,y-s*0.68,z),(s*0.22,s*0.14,s*0.26),mat("pupil",(0.03,0.03,0.05),0.15))
    sphere("Glint",(x+s*0.18,y-s*0.78,z+s*0.3),(s*0.1,s*0.06,s*0.1),mat("glint",(1,1,1),0.1,emis=(1,1,1)))
def arms_feet(body_m,skin_m,shoe_m,ax=0.62,az=1.25,spread=0.95):
    for s in (-1,1):
        tube("Arm",[(s*ax,0,az),(s*(ax+0.28),-0.08,az-0.35),(s*spread,-0.22,az-0.68)],0.085,body_m)
        sphere("Hand",(s*spread,-0.24,az-0.74),(0.13,0.11,0.15),skin_m)
        for f in range(3):
            tube("Finger",[(s*spread+(f-1)*0.07,-0.3,az-0.82),(s*spread+(f-1)*0.09,-0.38,az-0.98)],0.028,skin_m)
        cyl("Leg",(s*0.3,0,0.28),0.11,0.09,0.55,body_m)
        sphere("Shoe",(s*0.32,-0.14,0.1),(0.17,0.3,0.11),shoe_m)
        torus("ShoeCuff",(s*0.3,0,0.2),0.13,0.035,shoe_m)
def export(name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,name+".glb"),export_format='GLB',export_apply=True)
    print("EXPORTED",name,sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))

# ---------- DOOR TENDER ----------
clear()
wood=mat("Wood",(0.55,0.36,0.2),0.65,tex="wood.jpg"); wood_d=mat("WoodDark",(0.36,0.22,0.12),0.7,tex="wood.jpg")
brass=mat("Brass",(0.85,0.62,0.22),0.3,0.9); iron=mat("Iron",(0.22,0.22,0.26),0.45,0.8)
# arched door slab: extruded profile
outline=[]
for i in range(13):
    a=math.pi*i/12; outline.append((0.62*math.cos(a),2.05+0.62*math.sin(a)))
outline += [(-0.62,0.35),(0.62,0.35)]
verts=[(x,-0.11,z) for x,z in outline]+[(x,0.11,z) for x,z in outline]
n=len(outline); faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
for i in range(n):
    j=(i+1)%n; faces.append((i,j,n+j,n+i))
me=bpy.data.meshes.new("DoorSlab"); me.from_pydata(verts,[],faces); me.update()
uv=me.uv_layers.new(name="UV")
for loop in me.loops:
    v=verts[loop.vertex_index]; uv.data[loop.index].uv=((v[0]+0.62)/1.24,(v[2]-0.35)/2.32)
door=bpy.data.objects.new("DoorSlab",me); bpy.context.collection.objects.link(door); finish(door,wood,False)
bev=door.modifiers.new("bev","BEVEL"); bev.width=0.035; bev.segments=3
bpy.context.view_layer.objects.active=door; bpy.ops.object.modifier_apply(modifier="bev")
# frame posts + arch tube
for s in (-1,1):
    cyl("FramePost",(s*0.72,0,1.25),0.11,0.09,2.5,wood_d)
    sphere("PostCap",(s*0.72,0,2.52),(0.14,0.14,0.14),wood_d)
    cyl("PostFoot",(s*0.72,0,0.42),0.16,0.19,0.24,wood_d)
arch=[(0.72*math.cos(math.pi*i/16),0,2.05+0.72*math.sin(math.pi*i/16)) for i in range(17)]
tube("FrameArch",arch,0.1,wood_d)
# recessed panels: moulding rings (rounded rect tubes) + inset panel
def panel(cx,cz,w,h):
    pts=[]
    for i in range(25):
        a=i/24*math.tau
        # superellipse rounded rectangle
        c,s=math.cos(a),math.sin(a)
        pts.append((cx+w*math.copysign(abs(c)**0.55,c),-0.14,cz+h*math.copysign(abs(s)**0.55,s)))
    tube("PanelMould",pts,0.045,wood_d)
    sphere("PanelInset",(cx,-0.1,cz),(w*0.92,0.05,h*0.92),wood)
panel(0,1.62,0.4,0.34); panel(-0.3,0.95,0.22,0.34); panel(0.3,0.95,0.22,0.34); panel(0,0.55,0.4,0.13)
# hinges + knob + keyhole, front is -Y
for hz in (0.75,1.85):
    cyl("HingeBarrel",(-0.64,-0.16,hz),0.055,0.055,0.34,iron)
    sphere("HingePlate",(-0.5,-0.15,hz),(0.16,0.03,0.13),iron)
    for dx in (-0.08,0.08):
        sphere("Screw",(-0.5+dx,-0.19,hz),(0.025,0.015,0.025),brass)
torus("KnobRosette",(0.44,-0.16,1.28),0.11,0.03,brass,rot=(math.pi/2,0,0))
cyl("KnobStem",(0.44,-0.22,1.28),0.04,0.04,0.14,brass,rot=(math.pi/2,0,0))
sphere("Knob",(0.44,-0.34,1.28),(0.11,0.11,0.11),brass)
sphere("Keyhole",(0.44,-0.16,1.05),(0.035,0.02,0.06),iron)
eye(0,-0.14,1.98,0.17,(0.45,0.25,0.1))
tube("Mouth",[(-0.18,-0.17,1.38),(0,-0.2,1.3),(0.18,-0.17,1.38)],0.028,wood_d)
arms_feet(wood_d,mat("Skin",(0.85,0.62,0.45),0.6),mat("Boot",(0.25,0.15,0.1),0.5),ax=0.68,az=1.45,spread=1.02)
export("door_tender")

# ---------- RAIN CARRIER ----------
clear()
cer=mat("RainCeramic",(0.3,0.55,0.85),0.25,tex="rain_ceramic.jpg")
glass=mat("RainGlass",(0.55,0.8,1.0),0.1,alpha=0.55)
red=mat("Umbrella",(0.72,0.2,0.24),0.55); cream=mat("Cream",(0.95,0.9,0.78),0.6)
lathe("VesselBody",[(0.01,0.35),(0.42,0.38),(0.58,0.65),(0.62,1.05),(0.52,1.45),(0.3,1.68),(0.28,1.88),(0.4,1.98),(0.42,2.06),(0.3,2.1)],cer)
torus("VesselRim",(0,0,2.07),0.36,0.05,cream)
lathe("WaterTop",[(0.01,2.02),(0.3,2.02),(0.33,2.06)],mat("Water",(0.2,0.55,0.9),0.08))
for s in (-1,1):
    tube("Handle",[(s*0.5,0,1.55),(s*0.82,0,1.3),(s*0.58,0,0.95)],0.055,cer)
eye(-0.2,-0.52,1.32,0.11); eye(0.2,-0.52,1.32,0.11)
tube("Mouth",[(-0.13,-0.6,1.05),(0,-0.63,0.98),(0.13,-0.6,1.05)],0.024,mat("Dark",(0.1,0.12,0.2),0.5))
sphere("CheekL",(-0.36,-0.5,1.08),(0.09,0.04,0.07),mat("Cheek",(0.95,0.55,0.55),0.6))
sphere("CheekR",(0.36,-0.5,1.08),(0.09,0.04,0.07),mat("Cheek2",(0.95,0.55,0.55),0.6))
# scalloped umbrella canopy (lathe + scallop rim drops + ribs)
canopy=lathe("UmbrellaCanopy",[(0.02,3.05),(0.45,2.92),(0.85,2.72),(1.15,2.5),(1.28,2.36)],red,seg=48)
for i in range(12):
    a=i/12*math.tau; x,y=1.28*math.cos(a),1.28*math.sin(a)
    sphere("Scallop",(x,y,2.34),(0.14,0.14,0.09),cream)
    tube("Rib",[(0,0,3.02),(x*0.55,y*0.55,2.78),(x,y,2.38)],0.022,wood_d if False else mat("RibM",(0.3,0.2,0.14),0.5))
    if i%2==0:
        tube("RainString",[(x,y,2.3),(x,y,2.02)],0.008,cream)
        sphere("RainDrop",(x,y,1.92),(0.05,0.05,0.1),glass)
cyl("UmbrellaPole",(0.18,0.1,2.45),0.035,0.035,1.15,mat("Pole",(0.35,0.24,0.16),0.5))
sphere("Finial",(0,0,3.14),(0.07,0.07,0.12),cream)
# bucket in front
lathe("Bucket",[(0.2,0.32),(0.3,0.36),(0.36,0.72),(0.38,0.78)],mat("BucketM",(0.55,0.58,0.62),0.35,0.85),loc=(0.75,-0.55,0))
torus("BucketRim",(0.75,-0.55,0.78),0.37,0.03,mat("BucketR",(0.7,0.72,0.75),0.3,0.9))
arms_feet(cer,mat("Skin2",(0.6,0.78,0.95),0.5),mat("Boot2",(0.2,0.3,0.55),0.45),ax=0.55,az=1.2,spread=0.88)
export("rain_carrier")

# ---------- BELL COUSIN ----------
clear()
bell_m=mat("BellBrass",(0.88,0.66,0.25),0.28,0.92); bell_d=mat("BellDark",(0.62,0.44,0.16),0.35,0.9)
lathe("BellBody",[(0.78,0.55),(0.8,0.68),(0.68,0.78),(0.6,1.15),(0.55,1.55),(0.42,1.88),(0.24,2.05),(0.1,2.12)],bell_m,seg=48)
for z,r in [(0.66,0.8),(1.02,0.625),(1.62,0.53),(1.95,0.32)]:
    torus("BellBand",(0,0,z),r,0.035,bell_d)
for i in range(16):
    a=i/16*math.tau; sphere("BellStud",(0.63*math.cos(a),0.63*math.sin(a),1.32),(0.04,0.04,0.04),bell_d)
torus("CrownLoop",(0,0,2.3),0.17,0.045,bell_d,rot=(0,math.pi/2,0))
cyl("ClapperRod",(0,0,0.62),0.035,0.035,0.5,bell_d)
sphere("Clapper",(0,0,0.36),(0.16,0.16,0.16),mat("ClapperM",(0.35,0.25,0.18),0.4,0.6))
tube("Rope",[(0.16,0,2.42),(0.55,-0.15,2.0),(0.72,-0.3,1.45),(0.66,-0.42,1.0)],0.04,mat("RopeM",(0.72,0.6,0.42),0.85))
for i in range(5):
    tube("Tassel",[(0.66,-0.42,1.0),(0.6+i*0.03,-0.46,0.78)],0.016,mat("TasselM",(0.72,0.25,0.22),0.7))
eye(-0.22,-0.52,1.45,0.12,(0.5,0.3,0.08)); eye(0.22,-0.52,1.45,0.12,(0.5,0.3,0.08))
tube("Mouth",[(-0.15,-0.6,1.18),(0,-0.64,1.1),(0.15,-0.6,1.18)],0.026,bell_d)
sphere("Cap",(0,0,2.12),(0.2,0.2,0.12),mat("CapM",(0.72,0.22,0.24),0.55))
arms_feet(bell_d,mat("Skin3",(0.9,0.72,0.45),0.5),mat("Boot3",(0.4,0.28,0.14),0.5),ax=0.58,az=1.25,spread=0.92)
export("bell_cousin")

# ---------- LANTERN KEEPER ----------
clear()
iron2=mat("LanternIron",(0.2,0.22,0.28),0.4,0.85); brass2=mat("LanternBrass",(0.8,0.6,0.25),0.3,0.9)
glow=mat("Flame",(1.0,0.72,0.3),0.4,emis=(1.0,0.62,0.22))
lathe("LanternBase",[(0.52,0.42),(0.56,0.52),(0.44,0.62),(0.4,0.72)],iron2,seg=40)
lathe("LanternTop",[(0.4,1.78),(0.52,1.9),(0.46,2.05),(0.2,2.22),(0.08,2.3)],iron2,seg=40)
torus("BaseRing",(0,0,0.56),0.54,0.04,brass2); torus("TopRing",(0,0,1.86),0.5,0.04,brass2)
lathe("Glass",[(0.42,0.7),(0.47,1.05),(0.47,1.45),(0.42,1.8)],mat("GlassM",(1.0,0.82,0.5),0.12,alpha=0.38),seg=40)
lathe("FlameBody",[(0.01,0.85),(0.2,0.95),(0.26,1.2),(0.16,1.5),(0.01,1.72)],glow,seg=32)
for i in range(6):
    a=i/6*math.tau+0.26
    tube("CageRib",[(0.44*math.cos(a),0.44*math.sin(a),0.66),(0.53*math.cos(a),0.53*math.sin(a),1.25),(0.44*math.cos(a),0.44*math.sin(a),1.84)],0.032,iron2)
torus("Handle",(0,0,2.52),0.26,0.04,iron2,rot=(0,math.pi/2,0))
cyl("Chimney",(0,0,2.32),0.09,0.12,0.18,brass2)
eye(-0.18,-0.44,1.42,0.1,(0.6,0.35,0.08)); eye(0.18,-0.44,1.42,0.1,(0.6,0.35,0.08))
tube("Mouth",[(-0.12,-0.48,1.16),(0,-0.5,1.09),(0.12,-0.48,1.16)],0.022,iron2)
arms_feet(iron2,mat("Skin4",(0.95,0.78,0.5),0.5),mat("Boot4",(0.18,0.18,0.22),0.5),ax=0.5,az=1.2,spread=0.85)
export("lantern_keeper")

# ---------- DRAGONFLY (wings separate named objects) ----------
clear()
body_m=mat("DragonBody",(0.08,0.5,0.58),0.3,0.35); dark_m=mat("DragonDark",(0.05,0.22,0.3),0.4)
# abdomen: segmented lathe along Y via rotated lathe
abd=lathe("Abdomen",[(0.02,0),(0.09,0.12),(0.11,0.35),(0.1,0.6),(0.08,0.85),(0.05,1.05),(0.015,1.18)],body_m,seg=24)
abd.rotation_euler=(math.pi/2,0,0); abd.location=(0,0.12,0)
for i in range(6):
    torus("AbdRing",(0,0.28+i*0.16,0),0.105-i*0.008,0.014,dark_m,rot=(math.pi/2,0,0))
sphere("Thorax",(0,-0.08,0.02),(0.16,0.24,0.17),body_m)
sphere("Head",(0,-0.36,0.04),(0.15,0.13,0.14),dark_m)
for s in (-1,1):
    sphere("CompoundEye",(s*0.1,-0.42,0.1),(0.09,0.08,0.1),mat("EyeM",(0.35,0.15,0.45),0.18,0.3))
    tube("Antenna",[(s*0.05,-0.46,0.12),(s*0.12,-0.62,0.2)],0.012,dark_m)
    for li in range(3):
        tube("Leg",[(s*0.1,-0.2+li*0.14,-0.08),(s*0.3,-0.24+li*0.16,-0.28),(s*0.38,-0.18+li*0.18,-0.48)],0.018,dark_m)
wing_m=mat("WingM",(0.8,0.92,1.0),0.15,tex="wing.png",alpha=0.75)
def wing(name,sx,back):
    # shaped wing outline (pointed oval) in XZ-> XY plane, origin at root
    pts=[]
    for i in range(17):
        t=i/16; x=sx*(0.08+1.05*t); y=back+0.34*math.sin(math.pi*t)*(1-t*0.35); pts.append((x,y,0.1))
    for i in range(15,-1,-1):
        t=i/16; x=sx*(0.08+1.05*t); y=back-0.2*math.sin(math.pi*t); pts.append((x,y,0.1))
    faces=[tuple(range(len(pts)))]
    me=bpy.data.meshes.new(name); me.from_pydata(pts,[],faces); me.update()
    uv=me.uv_layers.new(name="UV")
    for loop in me.loops:
        v=pts[loop.vertex_index]; uv.data[loop.index].uv=((abs(v[0])-0.08)/1.05,(v[1]-back+0.2)/0.54)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); finish(o,wing_m,False)
    sol=o.modifiers.new("sol","SOLIDIFY"); sol.thickness=0.006
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="sol")
    return o
wing("WingFL",-1,-0.12); wing("WingFR",1,-0.12); wing("WingBL",-1,0.14); wing("WingBR",1,0.14)
export("dragonfly")
print("NPC BUILD DONE")
