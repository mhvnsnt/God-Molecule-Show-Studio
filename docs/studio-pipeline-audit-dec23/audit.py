import json,os,collections,re,subprocess
W=os.path.expanduser("~/workspace/god-molecule-studio-audit-dec23")
tree=json.load(open(f"{W}/repo_tree.json"))
items=[t for t in tree["tree"] if t["type"]=="blob"]
print("truncated",tree.get("truncated"),"blobs",len(items),"bytes",sum(t.get("size",0) for t in items))
ext=collections.Counter(); extb=collections.Counter(); top=collections.Counter(); topb=collections.Counter()
for t in items:
 p=t["path"]; e=os.path.splitext(p)[1].lower() or "(none)"; ext[e]+=1; extb[e]+=t.get("size",0)
 top[p.split("/")[0]]+=1; topb[p.split("/")[0]]+=t.get("size",0)
print("TOP",[(k,top[k],round(topb[k]/1e6,1)) for k,_ in top.most_common(30)])
print("EXT",[(k,ext[k],round(extb[k]/1e6,1)) for k,_ in ext.most_common(40)])
def show(label,pat,lim=120):
 rx=re.compile(pat,re.I); hits=[t for t in items if rx.search(t["path"])]
 print(f"\n=={label} {len(hits)} files {sum(t.get('size',0) for t in hits)/1e6:.1f}MB")
 for t in sorted(hits,key=lambda x:x["path"])[:lim]: print(f" {t.get('size',0):>10} {t['path']}")
 if len(hits)>lim: print(" ...",len(hits)-lim,"more")
show("EP1",r"(ep1|ep01|episode.?1|coherent)")
show("EP2",r"(ep2|ep02|episode.?2)")
show("TIMELINE_EDL",r"(timeline|edl|\.srt$|\.ass$|\.vtt$|subtitle|concat|assembly|chunk.*\.(py|json|txt|md)$)")
show("BLEND_GODOT",r"(\.blend$|project\.godot$|\.tscn$|\.tres$)")
show("AUDIO",r"\.(wav|mp3|m4a|ogg|flac|aac)$")
show("VIDEO",r"\.(mp4|mov|mkv|webm)$")
show("RENDER_EDIT_SCRIPTS",r"(render|ffmpeg|assemble|build_|master|export).*\.(py|sh)$",80)
# largest
print("\nLARGEST")
for t in sorted(items,key=lambda x:-x.get("size",0))[:30]: print(t.get("size"),t["path"])
json.dump({"blobs":len(items),"bytes":sum(t.get("size",0) for t in items),
 "top":{k:[top[k],topb[k]] for k in top},"ext":{k:[ext[k],extb[k]] for k in ext}},
 open(f"{W}/repo_summary.json","w"),indent=1)
