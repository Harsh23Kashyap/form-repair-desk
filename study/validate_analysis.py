import json
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results';a=json.loads((OUT/'analysis.json').read_text());counts={};total=0;reference=0
for path in sorted((OUT/'cases').glob('*.json')):
 doc=path.stem.rsplit('-p',1)[0];d=counts.setdefault(doc,{p:[0,0] for p in a['policies']})
 for c in json.loads(path.read_text()):
  reference+=c['policies']['revision_ledger']['target_marks']!=c['policies']['max_revision_reference']['target_marks']
  for p,o in c['policies'].items():d[p][0]+=bool(o['logical_revision_correct']);d[p][1]+=1;total+=1
means={}
for p in a['policies']:
 vals=[]
 for doc,d in counts.items():
  n,m=d[p];v=Fraction(n,m);assert abs(float(v)-a['per_document'][doc][p])<1e-15;vals.append(v)
 means[p]=sum(vals,Fraction())/len(vals);assert abs(float(means[p])-a['document_macro_rates'][p])<1e-15
assert abs(float(means['revision_ledger']-means['arrival_replace'])-a['primary_ledger_minus_arrival'])<1e-15
assert total==106320 and reference==a['ledger_vs_max_revision_mark_disagreements']
for s,policies in a['per_scenario'].items():
 for p,row in policies.items():
  actual=[c['policies'][p] for path in (OUT/'cases').glob('*.json') for c in json.loads(path.read_text()) if c['scenario']==s];assert len(actual)==row['n'];assert sum(o['logical_revision_correct'] for o in actual)==row['logical_correct'];assert sum(o['source_evaluator_accepts'] is True for o in actual)==row['source_accepted'];assert sum(o['source_evaluator_error'] is not None for o in actual)==row['semantic_errors']
(OUT/'analysis-validation.json').write_text(json.dumps({'state':'pass','case_policies':total,'independent_exact_fraction_document_aggregation':True,'all_scenario_logical_and_source_acceptance_counts_match':True,'reference_disagreements_match':True},indent=2)+'\n');print('Independent finite-census arithmetic matches')
