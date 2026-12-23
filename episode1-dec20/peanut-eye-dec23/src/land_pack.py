"""Land peanut eye pack into mhvnsnt/God-Molecule-Show-Studio main as ONE
batched commit via GitHub git-data API (blobs -> tree -> commit -> ref).
No per-file connector writes."""
import base64, json, os, subprocess, sys

REPO = 'mhvnsnt/God-Molecule-Show-Studio'
BASE = '/home/hatch/workspace/god-molecule-peanut-eye-dec23'
DEST = 'episode1-dec20/peanut-eye-dec23'
FILES = ['PEANUT_EYE_CAVITY.md', 'MANIFEST.sha256', 'apply_report.json',
         'gate_before.json', 'gate_after.json', 'gate_jaw.json',
         'measure_before.json', 'proof/contact_sheet.png',
         'src/apply_eye.py', 'src/gate_disc.py', 'src/gate_jaw.py',
         'src/closeup.py', 'src/proof_anim.py', 'src/measure_before.py',
         'src/land_pack.py']

def gh(*args, inp=None):
    r = subprocess.run(['gh', 'api', *args], input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        print('GH FAIL', args, r.stderr[:500]); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip() else {}

ref = gh(f'repos/{REPO}/git/ref/heads/main')
head = ref['object']['sha']
commit = gh(f'repos/{REPO}/git/commits/{head}')
tree_sha = commit['tree']['sha']
print('main head', head, 'tree', tree_sha)

entries = []
for rel in FILES:
    path = os.path.join(BASE, rel)
    if not os.path.exists(path):
        print('skip missing', rel); continue
    data = open(path, 'rb').read()
    blob = gh(f'repos/{REPO}/git/blobs', '-X', 'POST', '--input', '-',
              inp=json.dumps({'content': base64.b64encode(data).decode(), 'encoding': 'base64'}))
    entries.append({'path': f'{DEST}/{rel}', 'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
    print('blob', rel, len(data), blob['sha'][:10])

tree = gh(f'repos/{REPO}/git/trees', '-X', 'POST', '--input', '-',
          inp=json.dumps({'base_tree': tree_sha, 'tree': entries}))
new_commit = gh(f'repos/{REPO}/git/commits', '-X', 'POST', '--input', '-',
                inp=json.dumps({'message': 'Peanut eye cavity fill: socket filler + globe reseat, aperture gate, proof',
                                'tree': tree['sha'], 'parents': [head]}))
print('new commit', new_commit['sha'])
# re-check main hasn't moved; fast-forward update
ref2 = gh(f'repos/{REPO}/git/ref/heads/main')
if ref2['object']['sha'] != head:
    print('main moved to', ref2['object']['sha'], '- abort, re-run'); sys.exit(2)
gh(f'repos/{REPO}/git/refs/heads/main', '-X', 'PATCH', '--input', '-',
   inp=json.dumps({'sha': new_commit['sha'], 'force': False}))
print('LANDED', new_commit['sha'])
# verify read-back
chk = gh(f'repos/{REPO}/contents/{DEST}/PEANUT_EYE_CAVITY.md?ref=main')
print('verify', chk['path'], chk['sha'][:10], chk['size'])
json.dump({'commit': new_commit['sha'], 'parent': head, 'dest': DEST,
           'files': [e['path'] for e in entries]},
          open(os.path.join(BASE, 'landed.json'), 'w'), indent=1)
