"""One frozen collection using unchanged released learner functions."""
import contextlib,hashlib,json,os,subprocess,sys
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('MPLBACKEND','Agg')
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results';UP=ROOT/'sources/upstream'
sys.path.insert(0,str(UP))
from src.prepend import prepend_constant_epsilon,prepend_group_epsilon
from src.shaky_prepend import shaky_prepend
from utils import get_f
NAMES=['concrete','energy','airfoil','yacht']
METHODS=[('prepend',prepend_constant_epsilon),('group',prepend_group_epsilon),('shaky',shaky_prepend)]
def dump(p,x):p.write_text(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def keyed(key):return int.from_bytes(hashlib.sha256(key.encode()).digest()[:4],'big')
def load(name):
 p=ROOT/'sources'/name
 if name=='concrete':a=pd.read_excel(p/'Concrete_Data.xls').to_numpy(float)
 elif name=='energy':a=pd.read_excel(p/'ENB2012_data.xlsx').dropna(how='all').to_numpy(float)[:,:9]
 elif name=='airfoil':a=np.loadtxt(p/'airfoil_self_noise.dat')
 else:a=np.loadtxt(p/'yacht_hydrodynamics.data')
 assert np.isfinite(a).all();return a[:,:-1],a[:,-1]
def split(x,seed):
 keys=[','.join(format(v,'.17g') for v in row) for row in x]
 u=np.array([int.from_bytes(hashlib.sha256(f'{seed}|{k}'.encode()).digest()[:8],'big')/2**64 for k in keys]);return np.where(u<.6,0,np.where(u<.8,1,2)),keys
def main():
 if (OUT/'execution-start.json').exists():raise SystemExit('First execution already exists')
 manifest=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())
 for f,h in manifest['files'].items():assert sha(UP/f)==h,f
 data_manifest=json.loads((ROOT/'DATA_MANIFEST.json').read_text())
 for name in NAMES:
  for f,h in data_manifest[name]['files'].items():assert sha(ROOT/'sources'/name/f)==h
 dump(OUT/'execution-start.json',{'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'python':sys.version,'numpy':np.__version__,'expected_fits':768})
 (OUT/'runs').mkdir(exist_ok=True);fits=0
 for name in NAMES:
  x,raw=load(name)
  for seed in range(8):
   ids,keys=split(x,seed);tr=np.flatnonzero(ids==0);va=np.flatnonzero(ids==1);te=np.flatnonzero(ids==2);assert min(map(len,[tr,va,te]))>=32
   low,high=float(raw[tr].min()),float(raw[tr].max());assert high>low;y=np.clip((raw-low)/(high-low),0,1)
   bounds=[np.quantile(x[tr,j],[.25,.5,.75]) for j in range(2)];labels=[];masks=[]
   for j in range(2):
    b=np.searchsorted(bounds[j],x[:,j],side='right')
    for k in range(4):
     if np.any(b[tr]==k):labels.append(f'feature{j}-quartile{k}');masks.append(b==k)
   labels.append('global');masks.append(np.ones(len(x),dtype=bool));mask=np.asarray(masks)
   # x passed to the unchanged learner is row identity; frozen indicator closures map it to the actual feature bins.
   G=[lambda rows,m=m:m[np.asarray(rows,dtype=int)] for m in mask]
   constants=[float(y[tr][m[tr]].mean()) for m in mask]
   H=[lambda rows,c=c:np.full(np.asarray(rows).shape,c,dtype=float) for c in constants]
   order=sorted(va.tolist(),key=lambda i:hashlib.sha256(f'validation-order:{seed}:{keys[i]}'.encode()).digest())
   candidates=[]
   for method,fn in METHODS:
    for step in [1.,.5]:
     for epsilon in [.1,.01,.001,.0001]:
      rng_seed=keyed(f'validation-support-v1:{name}:{seed}:{method}:{step}:{epsilon}');np.random.seed(rng_seed)
      args={'max_updates':100,'step_size':step}
      if method=='shaky':args['sigma']=epsilon/10
      with open(OUT/'source-learner.log','a') as log,contextlib.redirect_stdout(log):f=fn(tr,y[tr],H,G,epsilon,**args)
      rules=[[next(i for i,g in enumerate(G) if g is f[j]),next(i for i,h in enumerate(H) if h is f[j+1])] for j in range(0,len(f),2)]
      pred=get_f(f,step)(np.arange(len(x)));assert np.isfinite(pred).all() and np.all((pred>=0)&(pred<=1))
      losses=(y-pred)**2;trainloss=[float(losses[tr][m[tr]].mean()) for m in mask];expertloss=np.array([[float(((y[tr]-c)**2)[m[tr]].mean()) for m in mask] for c in constants]);gaps=np.array(trainloss)-expertloss.min(0);weighted=gaps*mask[:,tr].mean(1)
      candidates.append({'method':method,'step':step,'epsilon':epsilon,'sigma':epsilon/10 if method=='shaky' else 0.,'rng_seed':rng_seed,'rules':rules,'predictions':pred.tolist(),'source_cap_reached':len(f)*2>=100,'final_max_full_expert_gap':float(gaps.max()),'final_max_weighted_gap':float(weighted.max())});fits+=1
   run={'dataset':name,'seed':seed,'features':x.tolist(),'raw_target':raw.tolist(),'scaled_target':y.tolist(),'target_scale':[low,high],'clipped_rows':np.flatnonzero((raw<low)|(raw>high)).tolist(),'split':ids.tolist(),'validation_order':order,'test_ids':te.tolist(),'group_labels':labels,'group_bounds':[b.tolist() for b in bounds],'group_masks':mask.tolist(),'constants':constants,'candidates':candidates}
   dump(OUT/'runs'/f'{name}-{seed}.json',run);print('Completed',name,seed,'fits',fits,flush=True)
 files={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file()};dump(OUT/'terminal-manifest.json',{'state':'terminal','fits':fits,'runs':32,'files':files});print('Terminal',fits,flush=True)
if __name__=='__main__':main()
