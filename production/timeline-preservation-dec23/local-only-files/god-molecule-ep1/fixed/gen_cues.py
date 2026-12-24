import json,re,os
# viseme by letter group: A=closed B=ee C=eh D=aa E=oh F=oo G=fv H=th/l X=silence
def vis(ch):
 if ch in 'bmp': return 'A'
 if ch in 'fv': return 'G'
 if ch in 'ouw': return 'F'
 if ch in 'a': return 'D'
 if ch in 'ei y'.replace(' ',''): return 'B'
 if ch in 'tdnlsz': return 'H'
 return 'C'
for name in ['lines','back']:
 d=json.load(open(f'/home/hatch/workspace/god-molecule-ep1/work/{name}_base.json'))
 cues=[]; shift=12.0 if name=='back' else 0.0
 for s in d['segments']:
  for w in s['words']:
   a,b=w['start']-shift,w['end']-shift
   if b<=0: continue
   a=max(a,0); txt=re.sub(r'[^a-z]','',w['w'].lower())
   if not txt: continue
   # compress to max 4 visemes per word
   vs=[vis(c) for c in txt]
   if len(vs)>4:
    idx=[round(i*(len(vs)-1)/3) for i in range(4)]; vs=[vs[i] for i in idx]
   dur=(b-a)/len(vs)
   for i,v in enumerate(vs): cues.append({"start":round(a+i*dur,3),"end":round(a+(i+1)*dur,3),"value":v})
 json.dump({"mouthCues":cues},open(f'/home/hatch/workspace/god-molecule-ep1/fixed/{name}_cues.json','w'))
 print(name,len(cues))
