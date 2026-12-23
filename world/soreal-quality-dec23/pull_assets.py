# Fresh CC0 pull, Poly Haven API, MD5-verified. So Real v17 method.
import urllib.request, json, hashlib, os
HDR={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"project","assets")
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers=HDR),timeout=120).read()
def save(url,path,md5):
    data=get(url); h=hashlib.md5(data).hexdigest()
    assert h==md5, f"MD5 mismatch {path} {h} != {md5}"
    os.makedirs(os.path.dirname(path),exist_ok=True)
    open(path,"wb").write(data); return len(data)
manifest=[]
# HDRI 2k
slug="kloofendal_48d_partly_cloudy_puresky"
d=json.loads(get(f"https://api.polyhaven.com/files/{slug}"))
e=d["hdri"]["2k"]["hdr"]
n=save(e["url"],os.path.join(BASE,"sky_hdri_2k.hdr"),e["md5"])
manifest.append({"slug":slug,"kind":"hdri_2k","file":"assets/sky_hdri_2k.hdr","bytes":n,"md5":e["md5"],"license":"CC0-1.0 Poly Haven"})
print(slug,n,e["md5"])
for slug in ["fern_02","grass_medium_01","rock_moss_set_01","dead_tree_trunk_02"]:
    d=json.loads(get(f"https://api.polyhaven.com/files/{slug}"))
    g=d["gltf"]["1k"]["gltf"]; total=0; files=[]
    rel=f"{slug}/{slug}_1k.gltf"
    total+=save(g["url"],os.path.join(BASE,rel),g["md5"]); files.append(rel)
    for inc_path,inc in g.get("include",{}).items():
        rel=f"{slug}/{inc_path}"
        total+=save(inc["url"],os.path.join(BASE,rel),inc["md5"]); files.append(rel)
    manifest.append({"slug":slug,"kind":"model_gltf_1k","dir":f"assets/{slug}","files":files,"bytes":total,"license":"CC0-1.0 Poly Haven"})
    print(slug,total,files)
json.dump(manifest,open(os.path.join(os.path.dirname(BASE),"..","pull_manifest.json"),"w"),indent=1)
print("OK",sum(m["bytes"] for m in manifest))

# Ground PBR texture sets (unpacked Diffuse/nor_gl/Rough 1k).
# Terrain3D alpha-packed PNGs rendered blue in a plain shader; these
# fresh CC0 sibling maps replaced them (measured, eye-checked).
for slug in ["grass_ground", "rock_face_03"]:
    d = json.loads(get(f"https://api.polyhaven.com/files/{slug}"))
    files = []; total = 0
    for kind in ["Diffuse", "nor_gl", "Rough"]:
        e = d[kind]["1k"]["jpg"]
        name = e["url"].split("/")[-1]
        total += save(e["url"], os.path.join(BASE, name), e["md5"])
        files.append(name)
    manifest.append({"slug": slug, "kind": "texture_pbr_1k", "dir": "assets",
                     "files": files, "bytes": total, "license": "CC0-1.0 Poly Haven"})
    print(slug, total, files)
json.dump(manifest, open(os.path.join(os.path.dirname(BASE), "..", "pull_manifest.json"), "w"), indent=1)
