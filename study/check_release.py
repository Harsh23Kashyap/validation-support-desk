"""Standard-library binding of public projection to immutable validated science."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads(p.read_text())
a=read(ROOT/'results/analysis.json');index=read(ROOT/'website/index.json');assert index['primary']==a['primary']
manifest=read(ROOT/'results/terminal-manifest.json')
for file,sha in manifest['files'].items():
 body=(ROOT/'results'/file).read_bytes()
 if file=='first-run.log':assert body.endswith(b'Terminal 768\n');body=body.removesuffix(b'Terminal 768\n')
 assert hashlib.sha256(body).hexdigest()==sha,file
for ref in index['runs']:
 p=ROOT/'website'/ref['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256'];w=read(p);source=ROOT/'results'/ref['file'];r=read(source);assert w['source_run_sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
 for field in ['features','raw_target','target_scale','group_labels','group_masks','group_bounds','constants','split','validation_order','test_ids','candidates']:assert w[field]==r[field],field
 assert w['target']==r['scaled_target'];assert w['budgets']==[row for row in a['rows'] if row['dataset']==r['dataset'] and row['seed']==r['seed']]
assert len(index['runs'])==32
assert read(ROOT/'results/validation.json')['state']=='pass';assert read(ROOT/'results/analysis-validation.json')['state']=='pass'
print('All32saved run projections, selected outcomes and first scientific hashes match; no retraining')
