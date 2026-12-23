"""Land peanut topology pack into mhvnsnt/God-Molecule-Show-Studio main as
ONE batched commit via GitHub git-data API. Includes AGENT_COMMS.md and
HANDOFF.md appends in the same commit. Binaries local-active: hashes in
MANIFEST.sha256 + rebuild route in report (not chunked)."""
import base64, json, os, subprocess, sys
REPO='mhvnsnt/God-Molecule-Show-Studio'
BASE='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
DEST='episode1-dec20/peanut-topology-dec23'
FILES=['PEANUT_TOPOLOGY_DEC23.md','MANIFEST.sha256','gate.json','solve_report.json',
 'proof/contact_before_after.png','proof/peanut_topology_talk.mp4',
 'src/extract.py','src/diag.py','src/diag2.py','src/solve.py','src/solve2.py',
 'src/solve3_repair.py','src/solve4_holefill.py','src/solve5_orient_psd.py',
 'src/solve6_skirt.py','src/gate.py','src/apply.py','src/proof.py',
 'src/proof_anim.py','src/proof_anim2.py','src/engine_test.py','src/contact.py','src/land_pack.py']
COMMS="""
## 2026-12-23 — Peanut topology cure candidate NOT APPROVED (owner verdict pending)
Skin soup cured measured: weld 106,164->96,946 verts, components 211->2 (main + closed side piece), left mouth patch stitched 181 pairs <=1.82mm, lip-slit strip deleted, 3,163 Delaunay flips + tangential relax cap 0.5mm, 459 winding flips repaired, 14 holes filled, delta/weight smoothing on welded graph, PSD OO penetration 0, mouth seal skirt added. Corner slivers talk 5.96->1.88%, OO 8.02->2.09%; tear gap talk max 5.18mm/OO 7.50mm -> 0 by construction; lip-teeth penetration 0 all poses; teeth 179.37x163.68x56.16mm unchanged; blink/chin travel preserved. REMAINING DEFECTS named: black corner gap still opens in talk, wrinkly upper-lip corner outline in extreme closeup, OO cheek slit lines. Pack `episode1-dec20/peanut-topology-dec23/` report+gate+proof+scripts+manifest (binaries local-active, hashes+rebuild route). Episode 1 untouched, voice unassigned.
"""
HANDOFF="""
## Peanut topology Dec 23 (candidate, NOT APPROVED)
- Pack: `episode1-dec20/peanut-topology-dec23/PEANUT_TOPOLOGY_DEC23.md` — weld/stitch/flips/orientation/seal-skirt cure, gate + before/after contact + talk video, binaries local-active with MANIFEST.sha256 hashes and rebuild route.
- Remaining: black mouth-corner gap in talk + wrinkly corner outline extreme closeup; next cure = corner seam re-bridge if owner wants it gone. Teeth size perfect/unchanged, do not resize. Episode 1 untouched.
"""
def gh(*args,inp=None):
    r=subprocess.run(['gh','api',*args],input=inp,capture_output=True,text=True)
    if r.returncode!=0: print('GH FAIL',args,r.stderr[:800]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh(f'repos/{REPO}/git/ref/heads/main'); head=ref['object']['sha']
tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
print('main head',head)
entries=[]
def add_blob(path,data):
    blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
            inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
    entries.append({'path':path,'mode':'100644','type':'blob','sha':blob['sha']})
    print('blob',path,len(data),blob['sha'][:10])
for rel in FILES:
    path=os.path.join(BASE,rel)
    if not os.path.exists(path): print('skip missing',rel); continue
    add_blob(f'{DEST}/{rel}',open(path,'rb').read())
for fname,appendix in [('AGENT_COMMS.md',COMMS),('HANDOFF.md',HANDOFF)]:
    cur=gh(f'repos/{REPO}/contents/{fname}?ref=main')
    text=base64.b64decode(cur['content']).decode()
    if 'Peanut topology cure candidate' in text or 'Peanut topology Dec 23' in text:
        print(fname,'already has entry, skip'); continue
    add_blob(fname,(text.rstrip()+'\n'+appendix).encode())
tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
        inp=json.dumps({'base_tree':tree_sha,'tree':entries}))
nc=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
      inp=json.dumps({'message':'Peanut topology cure candidate: weld 211->2 components, patch stitch, Delaunay flips, winding repair, hole fill, PSD OO, seal skirt, gate+proof+report (NOT APPROVED, corner gap remains named, talk video included)',
                      'tree':tree['sha'],'parents':[head]}))
print('new commit',nc['sha'])
ref2=gh(f'repos/{REPO}/git/ref/heads/main')
if ref2['object']['sha']!=head: print('main moved',ref2['object']['sha'],'abort'); sys.exit(2)
gh(f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-',
   inp=json.dumps({'sha':nc['sha'],'force':False}))
print('LANDED',nc['sha'])
chk=gh(f'repos/{REPO}/contents/{DEST}/PEANUT_TOPOLOGY_DEC23.md?ref=main')
print('verify',chk['path'],chk['sha'][:10],chk['size'])
ref3=gh(f'repos/{REPO}/git/ref/heads/main')
print('origin/main now',ref3['object']['sha'])
json.dump({'commit':nc['sha'],'parent':head,'dest':DEST,'files':[e['path'] for e in entries]},
          open(os.path.join(BASE,'landed.json'),'w'),indent=1)
