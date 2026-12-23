"""Land peanut mouthclamp pack into mhvnsnt/God-Molecule-Show-Studio main as
ONE batched commit via GitHub git-data API. No per-file connector writes."""
import base64, json, os, subprocess, sys
REPO='mhvnsnt/God-Molecule-Show-Studio'
BASE='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
DEST='episode1-dec20/peanut-mouthclamp-dec23'
FILES=['PEANUT_MOUTHCLAMP_DEC23.md','MANIFEST.sha256','gate.json','solve_report.json','clamp2.json',
 'proof/contact_sheet.png','src/extract.py','src/solve.py','src/refine.py','src/clamp2.py','src/clamp3.py',
 'src/gate.py','src/apply.py','src/proof.py','src/proof_anim.py','src/contact.py','src/land_pack.py','src/diag.py','src/diag2.py','src/glb.py']
def gh(*args,inp=None):
    r=subprocess.run(['gh','api',*args],input=inp,capture_output=True,text=True)
    if r.returncode!=0: print('GH FAIL',args,r.stderr[:500]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh(f'repos/{REPO}/git/ref/heads/main'); head=ref['object']['sha']
tree_sha=gh(f'repos/{REPO}/git/commits/{head}')['tree']['sha']
print('main head',head)
entries=[]
for rel in FILES:
    path=os.path.join(BASE,rel)
    if not os.path.exists(path): print('skip missing',rel); continue
    data=open(path,'rb').read()
    blob=gh(f'repos/{REPO}/git/blobs','-X','POST','--input','-',
            inp=json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
    entries.append({'path':f'{DEST}/{rel}','mode':'100644','type':'blob','sha':blob['sha']})
    print('blob',rel,len(data),blob['sha'][:10])
tree=gh(f'repos/{REPO}/git/trees','-X','POST','--input','-',
        inp=json.dumps({'base_tree':tree_sha,'tree':entries}))
nc=gh(f'repos/{REPO}/git/commits','-X','POST','--input','-',
      inp=json.dumps({'message':'Peanut mouth clamp: welded-graph lip/corner delta+weight smoothing, rigid lower teeth/gums, sock reweight+corner seal, eye+brain/skull merged, gate+proof',
                      'tree':tree['sha'],'parents':[head]}))
print('new commit',nc['sha'])
ref2=gh(f'repos/{REPO}/git/ref/heads/main')
if ref2['object']['sha']!=head: print('main moved',ref2['object']['sha'],'abort'); sys.exit(2)
gh(f'repos/{REPO}/git/refs/heads/main','-X','PATCH','--input','-',
   inp=json.dumps({'sha':nc['sha'],'force':False}))
print('LANDED',nc['sha'])
chk=gh(f'repos/{REPO}/contents/{DEST}/PEANUT_MOUTHCLAMP_DEC23.md?ref=main')
print('verify',chk['path'],chk['sha'][:10],chk['size'])
json.dump({'commit':nc['sha'],'parent':head,'dest':DEST,'files':[e['path'] for e in entries]},
          open(os.path.join(BASE,'landed.json'),'w'),indent=1)
