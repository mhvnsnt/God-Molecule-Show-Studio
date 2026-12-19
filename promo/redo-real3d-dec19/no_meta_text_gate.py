"""Gate: no production/meta text on screen. Scans promo.ass dialogue lines."""
import re,sys,os
path=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),"promo.ass")
bad=re.compile(r"episode 1 reuses|reuses these|promo\s*—|production|dev ?log|wave ?\d|pending|verdict|render",re.I)
fails=[]
for ln in open(path):
    if ln.startswith("Dialogue:"):
        text=ln.split(",",9)[-1]
        if bad.search(text): fails.append(ln.strip())
print("NO-META-TEXT GATE", "FAIL" if fails else "PASS", path)
for f in fails: print(f)
sys.exit(1 if fails else 0)
