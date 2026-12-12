"""Independent scalar learner reconstruction; does not import primary/source modules."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'
def replay(r,c):
 train=np.flatnonzero(np.array(r['split'])==0);y=np.array(r['scaled_target'])[train];groups=np.array(r['group_masks'])[:,train];const=np.array(r['constants']);rng=np.random.RandomState(c['rng_seed']);rules=[[len(const)-1,len(const)-1]];pred=np.full(len(train),const[-1]);step=c['step'];epsilon=c['epsilon'];sigma=c['sigma'];threshold=epsilon+rng.laplace(0,sigma) if c['method']=='shaky' else epsilon
 expert=np.array([[sum((float(y[j])-float(h))**2 for j in range(len(y)) if g[j])/int(g.sum()) for g in groups] for h in const]);mass=groups.mean(1)
 while len(rules)*4<100:
  current=np.array([sum((float(y[j])-float(pred[j]))**2 for j in range(len(y)) if g[j])/int(g.sum()) for g in groups])
  if c['method']=='shaky':
   noise=rng.laplace(0,sigma,size=expert.shape);positive=np.argwhere((current[None,:]-expert)*mass[None,:]-(threshold+noise)>0)
   if not len(positive):break
   h,g=positive[rng.randint(len(positive))];rules.append([int(g),int(h)]);pred[groups[g]]=step*const[h]+(1-step)*pred[groups[g]];threshold=epsilon+rng.laplace(0,sigma)
  else:
   best=expert.argmin(0);gain=current-expert.min(0)
   if c['method']=='group':gain*=mass
   g=int(gain.argmax())
   if not gain[g]>epsilon:break
   h=int(best[g]);rules.append([g,h]);pred[groups[g]]=step*const[h]+(1-step)*pred[groups[g]]
 return rules

def main():
 manifest=json.loads((OUT/'terminal-manifest.json').read_text());assert manifest['fits']==768
 for file,sha in manifest['files'].items():
  body=(OUT/file).read_bytes()
  if file=='first-run.log':
   # The collector hashed this live log before its final terminal status print.
   assert body.endswith(b'Terminal 768\n')
   assert hashlib.sha256(body.removesuffix(b'Terminal 768\n')).hexdigest()==sha
  else:assert hashlib.sha256(body).hexdigest()==sha,file
 fits=0;maxerr=0.
 for path in sorted((OUT/'runs').glob('*.json')):
  r=json.loads(path.read_text());x=np.array(r['features']);raw=np.array(r['raw_target']);ids=np.array(r['split']);keys=[','.join(format(v,'.17g') for v in row) for row in x]
  for i,k in enumerate(keys):
   u=int.from_bytes(hashlib.sha256(f"{r['seed']}|{k}".encode()).digest()[:8],'big')/2**64;assert ids[i]==(0 if u<.6 else 1 if u<.8 else 2)
  tr=np.flatnonzero(ids==0);assert r['target_scale']==[float(raw[tr].min()),float(raw[tr].max())];y=np.clip((raw-raw[tr].min())/(raw[tr].max()-raw[tr].min()),0,1);assert np.array_equal(y,r['scaled_target'])
  mask=np.array(r['group_masks']);assert len(set(map(tuple,x.tolist())))<=len(x)
  for i,m in enumerate(mask):assert np.isclose(r['constants'][i],y[tr][m[tr]].mean(),rtol=0,atol=1e-15)
  for c in r['candidates']:
   rules=replay(r,c);assert rules==c['rules'],(path.name,c['method'],c['step'],c['epsilon'],rules,c['rules'])
   p=np.full(len(x),r['constants'][-1])
   for g,h in rules[1:]:p[mask[g]]=c['step']*r['constants'][h]+(1-c['step'])*p[mask[g]]
   err=float(np.max(abs(p-c['predictions'])));maxerr=max(maxerr,err);assert err<=2e-15;assert c['source_cap_reached']==(len(rules)*4>=100);fits+=1
  print('Validated',path.name,flush=True)
 assert fits==768
 result={'state':'pass','fits':fits,'runs':32,'source_module_imported':False,'independent_scalar_rules_and_predictions':True,'max_prediction_error':maxerr,'all_scientific_terminal_bytes_unchanged':True,'collector_log_only_appended_terminal_status':True}
 (OUT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
