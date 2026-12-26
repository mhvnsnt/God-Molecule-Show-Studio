# God Molecule lane D: Leonida textured upgrade, SAME beats/framing as gapC chunk01
# (ship side -> back-3/4 -> straight back -> side opposite over Leonida city).
# Held truth: Leonida layout/footprints/roads only (40,750 footprints, leonida.npz).
# NO GTA meshes/textures held or claimed. Buildings = held footprints + original
# PBR facade maps; streets = held road graph + CC0 Poly Haven asphalt_03 PBR, wet.
# Ship = held CC0 hero ship glTF. Peds = held Pond model clones (placeholder casting).
import bpy, json, math, random, sys, os
import numpy as np
from mathutils import Vector
W="/home/hatch/workspace/god-molecule-upgradeD2-dec20/"
TEX="/home/hatch/workspace/god-molecule-leonida-laneD-dec20/"
OLD="/home/hatch/workspace/so-real-leonida/work/"
PULL="/home/hatch/workspace/god-molecule-pulls/"
d=np.load(OLD+"leonida.npz"); lines=json.load(open(OLD+"lines.json"))
CX,CY=-1042.0,-890.0
FPS=24; NF=432  # 18.0s native 24fps LIVE in-world, exact chunk beats 0-6/6-9/9-12/12-18
random.seed(40750)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.unit_settings.system='METRIC'
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=8
sc.eevee.use_raytracing=False  # OOM under parallel load Dec20; wet coat+emissive carry reflections
try:
    sc.eevee.ray_tracing_options.resolution_scale='1'
except Exception: pass
sc.render.resolution_x=854; sc.render.resolution_y=480; sc.render.fps=FPS
sc.render.image_settings.file_format='PNG'; sc.render.filepath=W+"frames/f_"
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
sc.frame_start=int(argv[0]) if len(argv)>0 else 1
sc.frame_end=int(argv[1]) if len(argv)>1 else NF
# dusk world, same mood as before chunk (purple-pink horizon), gradient sky
world=bpy.data.worlds.new("W"); sc.world=world; world.use_nodes=True
nt=world.node_tree; bg=nt.nodes["Background"]
tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ")
ramp=nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position=0.42; ramp.color_ramp.elements[0].color=(0.98,0.55,0.38,1)
ramp.color_ramp.elements[1].position=0.72; ramp.color_ramp.elements[1].color=(0.16,0.14,0.38,1)
e=ramp.color_ramp.elements.new(0.55); e.color=(0.55,0.32,0.55,1)
nt.links.new(tc.outputs["Generated"],sep.inputs[0]); nt.links.new(sep.outputs["Z"],ramp.inputs[0])
nt.links.new(ramp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0.85
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun",'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler=(math.radians(78),0,math.radians(-115)); sun.data.energy=2.6
sun.data.color=(1.0,0.62,0.42); sun.data.angle=math.radians(2)
fill=bpy.data.objects.new("fill",bpy.data.lights.new("fill",'SUN')); sc.collection.objects.link(fill)
fill.rotation_euler=(math.radians(50),0,math.radians(60)); fill.data.energy=0.35; fill.data.color=(0.55,0.65,1.0)

def img(path,cs='sRGB'):
    i=bpy.data.images.load(path); i.colorspace_settings.name=cs; return i
def pbr(name,diff,rough=None,nor=None,emis=None,emis_str=1.2,tile=24.0,wet=0.0,tint=None,box=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes["Principled BSDF"]
    tc=n.nodes.new("ShaderNodeTexCoord"); mp=n.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value=(1/tile,1/tile,1/tile)
    src=tc.outputs["Object"] if box else tc.outputs["UV"]
    if not box: mp.inputs["Scale"].default_value=(1,1,1)
    n.links.new(src,mp.inputs["Vector"])
    def tex(path,cs='sRGB'):
        t=n.nodes.new("ShaderNodeTexImage"); t.image=img(path,cs); t.extension='REPEAT'
        if box: t.projection='BOX'; t.projection_blend=0.35
        n.links.new(mp.outputs["Vector"],t.inputs["Vector"]); return t
    td=tex(diff)
    if tint:
        vc=n.nodes.new("ShaderNodeVertexColor"); mix=n.nodes.new("ShaderNodeMixRGB")
        mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1.0
        n.links.new(td.outputs["Color"],mix.inputs[1]); n.links.new(vc.outputs["Color"],mix.inputs[2])
        n.links.new(mix.outputs["Color"],b.inputs["Base Color"])
    else: n.links.new(td.outputs["Color"],b.inputs["Base Color"])
    if rough:
        tr=tex(rough,'Non-Color')
        if wet>0:
            mul=n.nodes.new("ShaderNodeMath"); mul.operation='MULTIPLY'; mul.inputs[1].default_value=1-wet*0.72
            n.links.new(tr.outputs["Color"],mul.inputs[0]); n.links.new(mul.outputs[0],b.inputs["Roughness"])
        else: n.links.new(tr.outputs["Color"],b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value=0.85
    if nor:
        tn=tex(nor,'Non-Color'); nm=n.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value=0.9
        n.links.new(tn.outputs["Color"],nm.inputs["Color"]); n.links.new(nm.outputs["Normal"],b.inputs["Normal"])
    if emis:
        te=tex(emis); n.links.new(te.outputs["Color"],b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value=emis_str
    if wet>0:
        b.inputs["Coat Weight"].default_value=0.85; b.inputs["Coat Roughness"].default_value=0.08
    return m
def col_mat(name,col,rough=0.8,metal=0.0,emis=0.0,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    if emis: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=emis
    if coat: b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.06
    return m
# triplanar (box-projection) PBR: wet CC0 asphalt streets, concrete roofs/sidewalk
ASPH=pbr("wet asphalt_03 CC0 triplanar",TEX+"tex/asphalt_diff.jpg",
         TEX+"tex/asphalt_rough.jpg",TEX+"tex/asphalt_nor.jpg",
         tile=7.0,wet=1.0,box=True)
CONC=pbr("wet concrete triplanar (rocky_terrain_03 CC0)",TEX+"tex/concrete_diff.jpg",
         TEX+"tex/concrete_rough.jpg",TEX+"tex/concrete_nor.jpg",
         tile=9.0,wet=0.75,box=True)
FACADES=[pbr(f"facade {c} PBR lit windows",TEX+f"tex/facade_{c}_diff.jpg",TEX+f"tex/facade_{c}_rough.jpg",
             TEX+f"tex/facade_{c}_nor.jpg",TEX+f"tex/facade_{c}_emis.jpg",emis_str=1.5,tint=True,tile=26.0,box=True,wet=0.35) for c in "abc"]
STORE=pbr("storefront PBR neon band",TEX+"tex/store_diff.jpg",None,None,TEX+"tex/store_emis.jpg",emis_str=1.8,tint=True,tile=18.0,box=True,wet=0.4)
ROOF=CONC
def mesh_obj(name,verts,faces,mats,uvs=None,colors=None,mat_idx=None):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if mat_idx:
        for p,i in zip(me.polygons,mat_idx): p.material_index=i
    if uvs:
        uv=me.uv_layers.new(name="UVMap")
        for loop in me.loops: uv.data[loop.index].uv=uvs[loop.vertex_index]
    if colors:
        ca=me.color_attributes.new(name="Col",type='FLOAT_COLOR',domain='POINT')
        for i,c in enumerate(colors): ca.data[i].color=(*c,1)
    return o
# ground: held land.webp true scale (darkened wet dusk via tint in material is vertexless; keep exact)
LAND=pbr("Leonida land.webp held", "/home/hatch/workspace/chimera-save-garage/save-garage-src/ui/map/land.webp")
for n in LAND.node_tree.nodes:
    if n.type=='TEX_IMAGE': n.extension='EXTEND'
R=1600; verts=[(-R,-R,-0.4),(R,-R,-0.4),(R,R,-0.4),(-R,R,-0.4)]
def land_uv(x,y): return ((CX+x+11344)/15416.0,(CY+y+9680)/20896.0)
mesh_obj("ground land held",verts,[(0,1,2,3)],[LAND],uvs=[land_uv(x,y) for x,y,z in verts])
# buildings: held footprints/heights, facade UV metres (tile 24m wide x 30m tall, 8x10 windows)
PALETTE=[(1.0,0.88,0.78),(0.92,0.96,1.0),(1.0,0.80,0.72),(0.85,0.95,0.92),(0.98,0.90,0.70),(0.90,0.85,1.0)]
mask=(np.abs(d["bx"]-CX)<520)&(np.abs(d["by"]-CY)<520)
bx,by,bw,bd,bh,bgz=[d[k][mask] for k in ("bx","by","bw","bd","bh","bgz")]
print("buildings in crop",len(bx),flush=True)
verts=[];faces=[];uvs=[];cols=[];midx=[];ROOFTOPS=[]
def quad(p1,p2,p3,p4,uv1,uv2,uv3,uv4,col,mi):
    i=len(verts); verts.extend([p1,p2,p3,p4]); faces.append((i,i+1,i+2,i+3))
    uvs.extend([uv1,uv2,uv3,uv4]); cols.extend([col]*4); midx.append(mi)
for x,y,w,dep,h,g in zip(bx,by,bw,bd,bh,bgz):
    x0,x1=x-CX,x+w-CX; y1,y0=y-CY,y-dep-CY; roof=g+h; base=min(g,1.0)
    if roof<3: continue
    col=PALETTE[hash((int(x),int(y)))%len(PALETTE)]; fi=hash((int(x)*7,int(y)))%3
    near=abs(x-CX)<300 and abs(y-CY)<300
    store_h=4.2 if (roof-base>9 and near) else 0.0
    sides=[((x0,y0),(x1,y0),w),((x1,y0),(x1,y1),dep),((x1,y1),(x0,y1),w),((x0,y1),(x0,y0),dep)]
    for (ax,ay),(bbx,bby),wid in sides:
        z=base
        if store_h:
            quad((ax,ay,z),(bbx,bby,z),(bbx,bby,z+store_h),(ax,ay,z+store_h),
                 (0,0),(wid/18,0),(wid/18,1),(0,1),col,3); z+=store_h
        quad((ax,ay,z),(bbx,bby,z),(bbx,bby,roof),(ax,ay,roof),
             (0,0),(wid/24,0),(wid/24,(roof-z)/30),(0,(roof-z)/30),col,fi)
    quad((x0,y0,roof),(x1,y0,roof),(x1,y1,roof),(x0,y1,roof),
         (0,0),(w/24,0),(w/24,dep/24),(0,dep/24),(0.55,0.55,0.58),4)
    if near and roof>14: ROOFTOPS.append((x0,y0,x1,y1,roof))
mesh_obj("Leonida buildings held footprints textured",verts,faces,FACADES+[STORE,ROOF],uvs=uvs,colors=cols,mat_idx=midx)
print("GATE buildings_in_crop",len(bx),"building_quads",len(faces),"rooftops_near",len(ROOFTOPS),flush=True)
_roof_objs=0
for (x0,y0,x1,y1,roof) in ROOFTOPS[:90]:
    w_,d_=x1-x0,y1-y0
    if w_<6 or d_<6: continue
    for (cx,cy,dx,dy) in [((x0+x1)/2,y0+0.3,w_,0.6),((x0+x1)/2,y1-0.3,w_,0.6),(x0+0.3,(y0+y1)/2,0.6,d_),(x1-0.3,(y0+y1)/2,0.6,d_)]:
        bpy.ops.mesh.primitive_cube_add(location=(cx,cy,roof+0.45))
        o=bpy.context.object; o.dimensions=(dx,dy,0.9); o.data.materials.append(ROOF); _roof_objs+=1
    for k in range(2):
        bpy.ops.mesh.primitive_cube_add(location=(x0+w_*(0.3+0.4*k),y0+d_*0.5,roof+0.8))
        o=bpy.context.object; o.dimensions=(2.2,1.6,1.6); o.data.materials.append(ROOF); _roof_objs+=1
print("GATE rooftop_parapet_ac_objects",_roof_objs,flush=True)
# roads + sidewalks: held graph, wet PBR triplanar; lane paint emissive strips
WIDTHS={0:22,1:14,2:10,3:6}
for extra,mat,zoff,nm in [(7,CONC,0.01,"sidewalks wet concrete"),(0,ASPH,0.03,"roads wet asphalt")]:
    verts=[];faces=[]
    for kind,ls in lines["roads"]:
        if kind>2: continue
        wid=(WIDTHS[kind]+extra)/2
        for pts in ls:
            for (x1,y1,z1),(x2,y2,z2) in zip(pts,pts[1:]):
                if abs(x1-CX)>620 or abs(y1-CY)>620: continue
                dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
                if L<0.5: continue
                px,py=-dy/L*wid,dx/L*wid; i=len(verts)
                verts+=[(x1-CX+px,y1-CY+py,max(z1,0.2)+zoff),(x1-CX-px,y1-CY-py,max(z1,0.2)+zoff),
                        (x2-CX-px,y2-CY-py,max(z2,0.2)+zoff),(x2-CX+px,y2-CY+py,max(z2,0.2)+zoff)]
                faces.append((i,i+1,i+2,i+3))
    mesh_obj(nm,verts,faces,[mat])
    print(nm,len(faces),flush=True)
# hero street = same road as v4 (DIR), ground surface approx 2.53
DIR=(18/45.7,42/45.7); PERP=(DIR[1],-DIR[0]); GZ=2.53
def road_pos(s,off): return (DIR[0]*s+PERP[0]*off, DIR[1]*s+PERP[1]*off)
def box(name,loc,dim,mat,rz=0,bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name
    o.dimensions=dim; o.rotation_euler=(0,0,rz); o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("bev",'BEVEL'); mod.width=bevel; mod.segments=2
    return o
# lane dashes + streetlights with real point lights (limited count)
dashm=col_mat("lane paint wet",(0.9,0.85,0.6),0.35,emis=0.25)
yaw_road=math.atan2(DIR[0],DIR[1])
for s in range(-70,75,6):
    x,y=road_pos(s,0); box("dash",(x,y,GZ+0.06),(0.18,3.0,0.02),dashm,rz=-yaw_road)
lampm=col_mat("lamp post",(0.12,0.13,0.16),0.5,0.6); bulbm=col_mat("lamp bulb",(1.0,0.75,0.45),0.3,emis=6.0)
for i,s in enumerate(range(-60,70,18)):
    for off in (8.2,-8.2):
        x,y=road_pos(s,off)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=6.0,location=(x,y,GZ+3))
        bpy.context.object.data.materials.append(lampm)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16,location=(x,y,GZ+6.05))
        bpy.context.object.data.materials.append(bulbm)
        if i%2==0:
            li=bpy.data.objects.new("streetlight",bpy.data.lights.new("sl",'POINT'))
            sc.collection.objects.link(li); li.location=(x,y,GZ+5.9)
            li.data.energy=260; li.data.color=(1.0,0.72,0.42); li.data.shadow_soft_size=0.4
# puddles: near-mirror wet discs on hero street/sidewalks
pudm=col_mat("puddle mirror wet",(0.10,0.14,0.22),0.03,0.1,coat=1.0)
_pud=0
for s_ in range(-66,72,7):
    for off in (3.8,-3.8,6.8,-6.8):
        x,y=road_pos(s_+random.uniform(-2,2),off+random.uniform(-0.8,0.8))
        bpy.ops.mesh.primitive_circle_add(radius=random.uniform(0.9,1.9),fill_type='NGON',location=(x,y,GZ+0.055))
        o=bpy.context.object; o.scale=(1,random.uniform(1.4,2.2),1); o.rotation_euler=(0,0,-yaw_road)
        o.data.materials.append(pudm); _pud+=1
print("GATE puddles",_pud,flush=True)
# palms (Vice City) dark wet silhouettes
trunkm=col_mat("palm trunk wet",(0.16,0.12,0.09),0.55); leafm=col_mat("palm leaf wet",(0.03,0.16,0.07),0.5)
for s in range(-55,65,13):
    for off in (9.5,-9.5):
        x,y=road_pos(s+random.uniform(-2,2),off)
        bpy.ops.mesh.primitive_cone_add(radius1=0.17,radius2=0.09,depth=7.5,location=(x,y,GZ+3.75))
        bpy.context.object.data.materials.append(trunkm)
        for k in range(8):
            a=k/8*6.28
            bpy.ops.mesh.primitive_cone_add(radius1=0.02,radius2=0.3,depth=3.0,
              location=(x+math.cos(a)*1.25,y+math.sin(a)*1.25,GZ+7.7),
              rotation=(math.radians(108),0,-a+math.radians(90)))
            bpy.context.object.data.materials.append(leafm)
# traffic: beveled wet-paint cars, emissive head/tail, moving both lanes
glass=col_mat("car glass wet",(0.05,0.09,0.14),0.08,0.4,coat=1.0); tyre=col_mat("tyre wet",(0.015,0.015,0.015),0.4)
CARCOLS=[(0.55,0.05,0.05),(0.05,0.16,0.5),(0.85,0.85,0.88),(0.03,0.03,0.04),(0.8,0.5,0.04),(0.04,0.45,0.4),(0.6,0.6,0.65),(0.3,0.05,0.4)]
cars=[]
for i,(lane,s0,sp) in enumerate([(1,-68,9),(1,-48,8),(1,-30,9.5),(1,-12,8.5),(1,8,9),(1,30,8.2),(1,54,9.3),
                                 (-1,66,9),(-1,46,8.2),(-1,26,9.2),(-1,6,8.6),(-1,-16,9),(-1,-38,8.4),(-1,-60,9.1)]):
    m=col_mat(f"car paint wet {i}",CARCOLS[i%len(CARCOLS)],0.22,0.25,coat=1.0)
    tail=col_mat(f"tail {i}",(1,0.04,0.03),0.3,emis=5.0); head=col_mat(f"head {i}",(1,0.93,0.75),0.3,emis=7.0)
    smear=col_mat(f"wet smear {i}",CARCOLS[i%len(CARCOLS)],0.05,emis=0.35,coat=1.0)
    parts=[(box(f"car{i} smear",(0,0,-10),(1.7,6.4,0.02),smear),0,0,0.045),
           (box(f"car{i} body",(0,0,-10),(1.9,4.8,0.72),m,bevel=0.14),0,0,0.56),
           (box(f"car{i} cabin",(0,0,-10),(1.68,2.35,0.55),glass,bevel=0.16),0,-0.18,1.12),
           (box(f"car{i} tail",(0,0,-10),(1.5,0.07,0.16),tail),0,-2.41,0.72),
           (box(f"car{i} head",(0,0,-10),(1.5,0.07,0.15),head),0,2.41,0.66)]
    wheels=[]
    for dx,dy in [(0.85,1.6),(-0.85,1.6),(0.85,-1.6),(-0.85,-1.6)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.34,depth=0.24,location=(0,0,-10),rotation=(0,math.radians(90),0))
        wo=bpy.context.object; wo.data.materials.append(tyre); wheels.append((wo,dx,dy))
    cars.append((lane,s0,sp,parts,wheels))
for f in range(1,NF+1):
    t=(f-1)/FPS
    for lane,s0,sp,parts,wheels in cars:
        s=((s0+lane*sp*t+75)%150)-75; cx,cy=road_pos(s,2.6*lane)
        hd=(DIR[0]*lane,DIR[1]*lane); yaw=math.atan2(hd[0],hd[1])
        for o,ox,oy,oz in parts:
            o.location=(cx+ox*math.cos(yaw)+oy*math.sin(yaw),cy-ox*math.sin(yaw)+oy*math.cos(yaw),GZ+oz)
            o.rotation_euler=(0,0,-yaw); o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f)
        for o,ox,oy in wheels:
            o.location=(cx+ox*math.cos(yaw)+oy*math.sin(yaw),cy-ox*math.sin(yaw)+oy*math.cos(yaw),GZ+0.34)
            o.rotation_euler=(s*lane/0.34,math.radians(90),-yaw)
            o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f)
print("GATE traffic_cars_moving",len(cars),flush=True)
# pedestrians: held Pond clones walking sidewalks (placeholder casting, named)
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/3d-show-casting/pond-bikini-topfix/work/pond-bikini-topfix-bob.glb")
for o in list(sc.objects):
    if o not in before and o.name=="Icosphere": bpy.data.objects.remove(o,do_unlink=True)
POND=[o for o in sc.objects if o not in before]; arm=bpy.data.objects["tsuyu rig"]
def clone_pond(name,height):
    mp={}
    for o in POND:
        n=o.copy(); n.name=name+"_"+o.name; sc.collection.objects.link(n); mp[o]=n
    for o,n in mp.items():
        if n.animation_data: n.animation_data_clear()
        if o.parent in mp: n.parent=mp[o.parent]
        for mod in n.modifiers:
            if mod.type=='ARMATURE' and mod.object in mp: mod.object=mp[mod.object]
    a=mp[arm]; s_=height/4.312; a.scale=(s_,s_,s_); return a
def sb(a,name,rx=0,ry=0,rz=0):
    pb=a.pose.bones.get(name)
    if pb: pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz))
PEDDEF=[(f"ped{i+1}",1.60+0.03*(i%6),(7.6 if i%2==0 else -7.6)+(0.9 if i%4<2 else -0.9),
         -62+8.5*i,(1 if i%3 else -1)) for i in range(16)]
peds=[(clone_pond(n,h),off,s0,sgn) for n,h,off,s0,sgn in PEDDEF]
arm.hide_render=True
for o in POND: o.hide_render=True
for f in range(1,NF+1,2):
    t=(f-1)/FPS
    for idx,(a,off,s0,sgn) in enumerate(peds):
        s=((s0+sgn*1.35*t+72)%144)-72; x,y=road_pos(s,off); phase=t*1.35/1.3*2*math.pi+idx*1.7
        for side,ph in (("L",phase),("R",phase+math.pi)):
            swing=math.sin(ph)*30; knee=max(0.0,-math.sin(ph-0.6))*34+2
            sb(a,f"thigh.{side}",-swing); sb(a,f"shin.{side}",knee); sb(a,f"foot.{side}",swing-knee+4)
            sb(a,f"upper_arm.{side}",-66+math.sin(ph+math.pi)*20); sb(a,f"forearm.{side}",-14)
            for bn in (f"thigh.{side}",f"shin.{side}",f"foot.{side}",f"upper_arm.{side}",f"forearm.{side}"):
                pb=a.pose.bones.get(bn)
                if pb: pb.keyframe_insert("rotation_euler",frame=f)
        hd=(DIR[0]*sgn,DIR[1]*sgn)
        a.rotation_euler=(0,0,math.atan2(hd[0],-hd[1]))
        a.location=(x,y,GZ+0.55+abs(math.sin(phase))*0.02)
        a.keyframe_insert("location",frame=f); a.keyframe_insert("rotation_euler",frame=f)
print("GATE crowd_rigged_walkers",len(peds),flush=True)
# rain: instanced streak mesh falling loop around hero street
rainm=col_mat("rain streaks",(0.75,0.85,1.0),0.1,emis=0.55)
verts=[];faces=[]
for i in range(2400):
    x,y=road_pos(random.uniform(-80,80),random.uniform(-45,45)); z=random.uniform(0,42)
    L=random.uniform(0.55,1.0); wdt=0.008; sl=0.14
    j=len(verts); verts+=[(x-wdt,y,z),(x+wdt,y,z),(x+wdt+sl,y,z+L),(x-wdt+sl,y,z+L)]; faces.append((j,j+1,j+2,j+3))
rain=mesh_obj("rain 2400 streaks",verts,faces,[rainm]); rainm.blend_method='BLEND' if hasattr(rainm,'blend_method') else None
for f in range(1,NF+1):
    t=(f-1)/FPS; rain.location=( -((t*3.2)%3.0),0,GZ-((t*17.0)%14.0))
    rain.keyframe_insert("location",frame=f)
# hero ship held CC0 glTF, hide backdrop nodes, same beats as before chunk
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=PULL+"ship/hero-4060b-spaceship/spaceship_core.gltf")
ship_objs=[o for o in sc.objects if o not in before]
for o in ship_objs:
    if any(k in o.name for k in ("Backdrop","07_Black","diffuse_00")): o.hide_render=True
for o in ship_objs:
    if o.type=='MESH' and len(o.data.polygons)>4000:
        dm=o.modifiers.new("dec",'DECIMATE'); dm.ratio=0.35
roots=[o for o in ship_objs if o.parent is None]
print("ship roots",[o.name for o in roots],flush=True)
ship_root=bpy.data.objects.new("SHIP_ROOT",None); sc.collection.objects.link(ship_root)
for o in roots: o.parent=ship_root
# measure + scale to 16m length, centre at origin
bpy.context.view_layer.update()
mins=[1e9]*3; maxs=[-1e9]*3
for o in ship_objs:
    if o.type=='MESH' and not o.hide_render:
        for c in o.bound_box:
            v=o.matrix_world@Vector(c)
            for i in range(3): mins[i]=min(mins[i],v[i]); maxs[i]=max(maxs[i],v[i])
ext=[maxs[i]-mins[i] for i in range(3)]; print("ship extent raw",ext,flush=True)
S=16.0/max(ext); ship_root.scale=(S,S,S)
ctr=[(mins[i]+maxs[i])/2*S for i in range(3)]
# engine glow
glowm=col_mat("engine glow",(0.35,0.85,1.0),0.2,emis=9.0)
glows=[]
for dy in (-1.6,1.6):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55,location=(0,0,-50))
    g=bpy.context.object; g.data.materials.append(glowm); glows.append((g,dy))
# camera beats EXACT as before chunk order: side, back-3/4, straight back, side opposite
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.clip_end=6000; cam.data.lens=32
def look(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def smooth(u): return u*u*(3-2*u)
def ship_pose(t):
    # exact chunk beats: side 0-6, back-3/4 6-9, straight back 9-12, side opposite 12-18
    if t<6.0:
        u=smooth(t/6.0); return ((-52+104*u, 30, 36+3*math.sin(t*1.4)), -90)
    if t<9.0:
        u=smooth((t-6)/3.0); return ((-30+36*u, 8+56*u, 31+10*u), -38)
    if t<12.0:
        u=smooth((t-9)/3.0); return ((6-3*u, 32+64*u, 37+13*u), 0)
    u=smooth((t-12)/6.0)
    return ((54-108*u, 20, 27+2*math.sin(t*1.6)), 90)
# TRAVERSAL camera: continuous dolly through the street (parallax vs lamps/palms/
# crowd/traffic/buildings), descending to street level for the last beat. No plates,
# no static push-in. Look target blends ship and street ahead so both stay framed.
CAMKEYS=[(0.0,-58,-30,26),(6.0,-34,-26,22),(9.0,-14,-22,19),(12.0,2,-20,15),(18.0,26,-17,9)]
def cam_pose(t,ship):
    for (t0,s0,o0,z0),(t1,s1,o1,z1) in zip(CAMKEYS,CAMKEYS[1:]):
        if t<=t1 or t1==CAMKEYS[-1][0]:
            u=smooth(max(0.0,min(1.0,(t-t0)/(t1-t0))))
            cs,co,cz=s0+(s1-s0)*u,o0+(o1-o0)*u,z0+(z1-z0)*u
            break
    cx,cy=road_pos(cs,co)
    ax,ay=road_pos(cs+46,0)
    tgt=(ship[0]*0.55+ax*0.45, ship[1]*0.55+ay*0.45, ship[2]*0.62+ (GZ+4)*0.38)
    return ((cx,cy,cz),tgt)
for f in range(1,NF+1):
    t=(f-1)/FPS; (px,py,pz),yaw=ship_pose(t)
    ship_root.location=(px-ctr[0],py-ctr[1],pz-ctr[2])
    ship_root.rotation_euler=(math.radians(4*math.sin(t*1.3)),math.radians(6*math.sin(t*0.9)),math.radians(yaw))
    ship_root.keyframe_insert("location",frame=f); ship_root.keyframe_insert("rotation_euler",frame=f)
    back=Vector((math.sin(math.radians(yaw)),-math.cos(math.radians(yaw)),0))
    side=Vector((math.cos(math.radians(yaw)),math.sin(math.radians(yaw)),0))
    for g,dy in glows:
        p=Vector((px,py,pz))+back*7.2+side*dy; g.location=tuple(p)
        g.keyframe_insert("location",frame=f)
    cl,ct=cam_pose(t,(px,py,pz)); cam.location=cl; look(cam,ct)
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f)
sc.frame_set(72); bpy.context.view_layer.update()
print("FIG ship",tuple(round(v,1) for v in ship_root.location),"cam",tuple(round(v,1) for v in cam.location),flush=True)
if sc.frame_start==1:
    bpy.ops.wm.save_as_mainfile(filepath=W+"leonida_live_D2.blend")
bpy.ops.render.render(animation=True)
print("DONE")
