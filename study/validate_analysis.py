"""Independent row-wise selection and held-out arithmetic."""
import json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'
a=json.loads((OUT/'analysis.json').read_text());checked=0;primary={}
for row in a['rows']:
 r=json.loads((OUT/'runs'/f"{row['dataset']}-{row['seed']}.json").read_text());y=r['scaled_target'];v=r['validation_order'] if row['validation_budget']=='all' else r['validation_order'][:int(row['validation_budget'])];groups=r['group_masks'];scores={k:[] for k in ['global','worst','shrink','ucb']}
 for c in r['candidates']:
  losses=[(p-t)**2 for p,t in zip(c['predictions'],y)];glob=math.fsum(losses[i] for i in v)/len(v);conditional=[];shrink=[];ucb=[]
  for g in groups:
   active=[i for i in v if g[i]];n=len(active);total=math.fsum(losses[i] for i in active)
   if n:conditional.append(total/n)
   shrink.append((total+32*glob)/(n+32));ucb.append(min(1,total/n+math.sqrt(math.log(2*24*len(groups)/.05)/(2*n))) if n else 1.)
  for k,val in [('global',glob),('worst',max(conditional)),('shrink',max(shrink)),('ucb',max(ucb))]:scores[k].append(val)
 for k,vals in scores.items():
  assert np.allclose(vals,row['validation_scores'][k],rtol=1e-12,atol=1e-15)
  best=min(range(24),key=lambda i:vals[i]);saved=row['selected'][k];assert best==saved['candidate'],(row['dataset'],row['seed'],k,best,saved['candidate'])
  c=r['candidates'][best];losses=[(p-t)**2 for p,t in zip(c['predictions'],y)];test=r['test_ids'];gl=[math.fsum(losses[i] for i in test if g[i])/sum(g[i] for i in test) for g in groups];assert np.allclose(gl,saved['test_group_losses'],rtol=1e-12,atol=1e-15);assert math.isclose(max(gl),saved['test_worst'],rel_tol=1e-12,abs_tol=1e-15);checked+=1
 if row['validation_budget']=='16':primary.setdefault(row['dataset'],[]).append(row['selected']['shrink']['test_worst']-row['selected']['worst']['test_worst'])
per={k:math.fsum(v)/len(v) for k,v in primary.items()};assert np.allclose(list(per.values()),list(a['primary']['per_dataset_delta'].values()),rtol=1e-12,atol=1e-15)
vals=np.array([per[k] for k in sorted(per)]);boot=np.random.default_rng(20261212).choice(vals,size=(10000,4),replace=True).mean(1);assert np.allclose(np.quantile(boot,[.025,.975]),a['primary']['dataset_cluster_percentile95'],rtol=1e-12,atol=1e-15)
(OUT/'analysis-validation.json').write_text(json.dumps({'state':'pass','criterion_selections':checked,'source_helper_imported':False,'all_saved_selection_and_test_arithmetic_match':True,'dataset_cluster_bootstrap_match':True},indent=2)+'\n');print('Independent analysis passed',checked)
