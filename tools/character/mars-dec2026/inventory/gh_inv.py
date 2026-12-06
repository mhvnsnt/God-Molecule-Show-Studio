#!/usr/bin/env python3
"""Read-only GitHub inventory helper via /opt/hatch/bin/github MCP."""
import json, subprocess, sys, os
OUT = os.path.expanduser("~/workspace/god-molecule/stream2/derived/inventory/raw")
os.makedirs(OUT, exist_ok=True)

def call(name, args):
    out = subprocess.run(["/opt/hatch/bin/github","call-read-tool","--name",name,
        "--arguments-json", json.dumps(args)], capture_output=True, text=True, timeout=180)
    try:
        d = json.loads(out.stdout)
        parts = d["result"]["content"]
        texts = []
        for p in parts:
            if "text" in p: texts.append(p["text"])
            if "resource" in p and "text" in p["resource"]: texts.append(p["resource"]["text"])
        return "\n".join(texts)
    except Exception as e:
        return f"ERR {e} stdout={out.stdout[:1500]} stderr={out.stderr[:500]}"

def save(tag, text):
    tag = tag.replace("/", "_")
    p = os.path.join(OUT, tag + ".json")
    with open(p, "w") as f: f.write(text if isinstance(text,str) else json.dumps(text))
    print(tag, "->", p, len(text))

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "repos":
        # paginate search_repositories
        all_items=[]
        for page in range(1,4):
            t = call("search_repositories", {"query":"user:mhvnsnt","page":page,"perPage":100})
            try:
                d=json.loads(t); items=d.get("items",[]); all_items+=items
                print("page",page,"count",len(items),"total",d.get("total_count"))
                if len(items)<100: break
            except Exception as e:
                print("parse err", e, t[:500]); break
        save("repos_all", json.dumps([{"name":i["name"],"full_name":i["full_name"],"private":i["private"],"description":i.get("description"),"language":i.get("language"),"updated_at":i.get("updated_at")} for i in all_items], indent=1))
        print("TOTAL", len(all_items))
    elif mode == "search":
        q = sys.argv[2]; tag = sys.argv[3]
        t = call("search_code", {"query": q})
        save(tag, t)
        try:
            d=json.loads(t); print(tag, "total_count", d.get("total_count"), "incomplete", d.get("incomplete_results"), "items", len(d.get("items",[])))
            for it in d.get("items",[])[:40]:
                print(" ", it.get("repository",{}).get("full_name"), it.get("path"))
        except Exception as e:
            print("parse err", e, t[:800])
    elif mode == "read":
        owner, repo, path = sys.argv[2], sys.argv[3], sys.argv[4]
        n = int(sys.argv[5]) if len(sys.argv) > 5 else 6000
        t = call("get_file_contents", {"owner": owner, "repo": repo, "path": path})
        if t.lstrip().startswith("{"):
            try:
                d = json.loads(t)
                import base64
                content = base64.b64decode(d.get("content","")).decode("utf-8", "replace")
                print(f"--- {repo}/{path} ({d.get('size')} bytes) ---")
                print(content[:n])
            except Exception as e:
                print("ERR", e, t[:600])
        else:
            print(f"--- {repo}/{path} (raw text) ---")
            print(t[:n])
    elif mode == "list":
        owner, repo, path = sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv)>4 else ""
        tag = sys.argv[5] if len(sys.argv)>5 else f"list_{repo}_{path or 'root'}".replace("/","_")
        t = call("get_file_contents", {"owner":owner,"repo":repo,"path":path})
        save(tag, t)
        try:
            d=json.loads(t)
            if isinstance(d, list):
                for e in d: print(f"  {e['type']:4} {e['size']:>10}  {e['path']}")
            else:
                print("FILE", d.get("name"), d.get("size"))
        except Exception as e:
            print("parse err", e, t[:800])
