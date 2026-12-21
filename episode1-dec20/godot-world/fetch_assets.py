import json,hashlib,os,subprocess,sys
ROOT=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(ROOT,"assets_src"); PROJ=os.path.join(ROOT,"project","assets")
os.makedirs(SRC,exist_ok=True); os.makedirs(PROJ,exist_ok=True)
def get(url,dest,md5=None):
    if not os.path.exists(dest):
        subprocess.run(["curl","-sL","-A","Mozilla/5.0","--max-time","120",url,"-o",dest],check=True)
    h=hashlib.md5(open(dest,'rb').read()).hexdigest()
    ok=(md5 is None or h==md5)
    print(os.path.basename(dest),os.path.getsize(dest),"md5",h,"OK" if ok else f"MISMATCH exp {md5}")
    return ok
def api(slug):
    p=os.path.join(SRC,slug+".json")
    if not os.path.exists(p):
        subprocess.run(["curl","-s","-A","Mozilla/5.0","--max-time","30",f"https://api.polyhaven.com/files/{slug}","-o",p],check=True)
    return json.load(open(p))
manifest=[]
# PBR ground 1K jpg: grass + rock diffuse/normal_gl/rough
for slug in ["grass_ground","rock_face_03"]:
    d=api(slug)
    for key in ["Diffuse","nor_gl","Rough"]:
        e=d[key]["1k"]["jpg"]; dest=os.path.join(PROJ,os.path.basename(e["url"]))
        manifest.append((slug,e["url"],e["md5"],get(e["url"],dest,e["md5"])))
# Real CC0 tree glTF 1K + includes (bin + referenced textures only as listed)
slug="island_tree_02"; d=api(slug); e=d["gltf"]["1k"]["gltf"]
tree_dir=os.path.join(PROJ,slug); os.makedirs(tree_dir,exist_ok=True)
manifest.append((slug,e["url"],e["md5"],get(e["url"],os.path.join(tree_dir,os.path.basename(e["url"])),e["md5"])))
for rel,inc in e.get("include",{}).items():
    dest=os.path.join(tree_dir,rel); os.makedirs(os.path.dirname(dest),exist_ok=True)
    manifest.append((slug,inc["url"],inc["md5"],get(inc["url"],dest,inc["md5"])))
json.dump(manifest,open(os.path.join(SRC,"fetch_manifest.json"),"w"),indent=1)
print("ALL_OK",all(m[3] for m in manifest),"files",len(manifest))
