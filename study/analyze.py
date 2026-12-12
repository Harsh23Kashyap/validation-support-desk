"""Registered selection comparisons; immutable first analysis."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'

def main():
 assert json.loads((OUT/'validation.json').read_text())['state']=='pass'
 if (OUT/'analysis.json').exists():raise SystemExit('Refusing to overwrite first analysis')
 rows=[];caps=0
 for path in sorted((OUT/'runs').glob('*.json')):
  r=json.loads(path.read_text());y=np.array(r['scaled_target']);mask=np.array(r['group_masks']);pred=np.array([c['predictions'] for c in r['candidates']]);loss=(pred-y)**2;test=np.array(r['test_ids']);test_global=loss[:,test].mean(1);test_group=np.array([loss[:,test][:,g[test]].mean(1) if g[test].any() else np.full(24,np.nan) for g in mask]).T
  assert np.isfinite(test_group).all(),'Empty test audit group: do not silently drop'
  caps+=sum(c['source_cap_reached'] for c in r['candidates'])
  constants=np.array(r['constants']);expertloss=(constants[:,None]-y[None,:])**2;expert_test=np.array([expertloss[:,test][:,g[test]].mean(1).min() for g in mask]);excess=(test_group-expert_test).max(1)
  for size in ['16','32','all']:
   v=np.array(r['validation_order'] if size=='all' else r['validation_order'][:int(size)]);global_loss=loss[:,v].mean(1);counts=mask[:,v].sum(1);conditional=np.array([loss[:,v][:,g[v]].mean(1) if g[v].any() else np.zeros(24) for g in mask]).T
   shrink=(conditional*counts[None,:]+32*global_loss[:,None])/(counts[None,:]+32)
   radius=np.sqrt(np.log(2*24*len(mask)/.05)/(2*np.maximum(counts,1)));ucb=np.minimum(1,conditional+radius);ucb[:,counts==0]=1
   scores={'global':global_loss,'worst':conditional[:,counts>0].max(1),'shrink':shrink.max(1),'ucb':ucb.max(1)}
   selected={}
   for criterion,s in scores.items():
    i=int(s.argmin());selected[criterion]={'candidate':i,'validation_score':float(s[i]),'test_global':float(test_global[i]),'test_worst':float(test_group[i].max()),'test_worst_excess':float(excess[i]),'test_group_losses':test_group[i].tolist()}
   rows.append({'dataset':r['dataset'],'seed':r['seed'],'validation_budget':size,'actual_validation_rows':len(v),'group_counts':counts.tolist(),'empty_validation_groups':int(sum(counts==0)),'validation_scores':{k:v.tolist() for k,v in scores.items()},'selected':selected})
 primary=[r for r in rows if r['validation_budget']=='16'];names=sorted(set(r['dataset'] for r in primary));per={n:float(np.mean([r['selected']['shrink']['test_worst']-r['selected']['worst']['test_worst'] for r in primary if r['dataset']==n])) for n in names};values=np.array(list(per.values()));boot=np.random.default_rng(20261212).choice(values,size=(10000,4),replace=True).mean(1);delta=np.array([r['selected']['shrink']['test_worst']-r['selected']['worst']['test_worst'] for r in primary]);result={'scope':'Four real engineering datasets; finite constant experts and released-code behavior; not paper figure replication or privacy guarantee','fits':768,'runs':32,'selected_comparisons':len(rows),'source_cap_reached_fits':caps,'primary':{'validation_budget':16,'endpoint':'shrink minus raw worst validation selection; held-out worst-group squared loss','delta':float(values.mean()),'dataset_cluster_percentile95':np.quantile(boot,[.025,.975]).tolist(),'per_dataset_delta':per,'improved_pairs':int(sum(delta<0)),'tied_pairs':int(sum(delta==0)),'worse_pairs':int(sum(delta>0))},'rows':rows};(OUT/'analysis.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n');print('First analysis saved; inspect only after independent arithmetic validation',flush=True)
if __name__=='__main__':main()
