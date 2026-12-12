"""Project validated saved studies into lazy-loaded, source-bound review files."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'website'
def dump(p,x):p.write_text(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
a=json.loads((ROOT/'results/analysis.json').read_text());assert json.loads((ROOT/'results/analysis-validation.json').read_text())['state']=='pass'
refs=[]
for p in sorted((ROOT/'results/runs').glob('*.json')):
 r=json.loads(p.read_text());ref=f'runs/{p.name}';v={'dataset':r['dataset'],'seed':r['seed'],'source_run_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'features':r['features'],'target':r['scaled_target'],'raw_target':r['raw_target'],'target_scale':r['target_scale'],'group_labels':r['group_labels'],'group_masks':r['group_masks'],'group_bounds':r['group_bounds'],'constants':r['constants'],'split':r['split'],'validation_order':r['validation_order'],'test_ids':r['test_ids'],'candidates':r['candidates'],'budgets':[row for row in a['rows'] if row['dataset']==r['dataset'] and row['seed']==r['seed']]};dump(OUT/ref,v);refs.append({'dataset':r['dataset'],'seed':r['seed'],'file':ref,'sha256':hashlib.sha256((OUT/ref).read_bytes()).hexdigest()})
dump(OUT/'index.json',{'source_pin':'e9d35e356f46bff950bc756398015e55376558cd','primary':a['primary'],'caps':a['source_cap_reached_fits'],'runs':refs})
print('Projected',len(refs),'independently validated saved runs')
