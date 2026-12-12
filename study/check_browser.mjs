import fs from 'node:fs';
import assert from 'node:assert/strict';
import {scoresFor,rulePath,comparisonExport} from '../website/selection.mjs';
const root=new URL('../',import.meta.url),read=p=>JSON.parse(fs.readFileSync(new URL(p,root),'utf8'));
const index=read('website/index.json');let paths=0,selections=0;
for(const ref of index.runs){const run=read('website/'+ref.file);for(const budget of ['16','32','all']){const b=scoresFor(run,budget);for(const criterion of ['global','worst','shrink','ucb']){const ci=b.selected[criterion].candidate;for(const row of run.test_ids){const path=rulePath(run,ci,row);assert.equal(path.at(-1).prediction,run.candidates[ci].predictions[row]);paths++;}const e=comparisonExport(run,budget,criterion,run.test_ids[0]);assert.deepEqual(e.selected,b.selected[criterion]);selections++;}}}
assert.throws(()=>scoresFor({budgets:[]},'invalid'));
console.log(JSON.stringify({state:'pass',saved_runs:32,criterion_budget_exports:selections,selected_case_rule_paths:paths,scope:'Actual browser rule-path/export functions versus independently validated saved predictions and selection records'}));
