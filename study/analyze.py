"""Registered finite-census aggregation; no population interval."""
import json,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'
def main():
 assert json.loads((OUT/'validation.json').read_text())['state']=='pass'
 if (OUT/'analysis.json').exists():raise SystemExit('Refusing first analysis overwrite')
 policies=['source_append','operation_cache','arrival_replace','revision_ledger','max_revision_reference'];scenarios=['clean','exact_retry','new_id_retry','correction','delayed_retry','out_of_order'];documents={};by_scenario={s:{p:{'n':0,'logical_correct':0,'source_accepted':0,'semantic_errors':0,'collateral_changes':0} for p in policies} for s in scenarios};reference_disagreements=0;errors=[]
 for path in sorted((OUT/'cases').glob('*.json')):
  cases=json.loads(path.read_text());doc=path.stem.rsplit('-p',1)[0];d=documents.setdefault(doc,{p:[] for p in policies})
  for c in cases:
   ledger=c['policies']['revision_ledger'];ref=c['policies']['max_revision_reference'];reference_disagreements+=ledger['target_marks']!=ref['target_marks']
   for p,o in c['policies'].items():
    d[p].append(int(o['logical_revision_correct']));b=by_scenario[c['scenario']][p];b['n']+=1;b['logical_correct']+=o['logical_revision_correct'];b['source_accepted']+=o['source_evaluator_accepts'] is True;b['semantic_errors']+=o['source_evaluator_error'] is not None;b['collateral_changes']+=not o['non_target_marks_unchanged']
    if o['source_evaluator_error']:errors.append({'file':path.name,'field':c['target_id'],'scenario':c['scenario'],'policy':p,'error':o['source_evaluator_error']})
 docrates={doc:{p:statistics.mean(v) for p,v in d.items()} for doc,d in documents.items()};means={p:statistics.mean(d[p] for d in docrates.values()) for p in policies};result={'scope':'Finite authored retry/correction census with privileged annotated centers; not observed model errors or FieldFinder improvement','field_personas':3544,'schedules':21264,'case_policies':106320,'policies':policies,'document_macro_rates':means,'primary_ledger_minus_arrival':means['revision_ledger']-means['arrival_replace'],'per_document':docrates,'per_scenario':by_scenario,'ledger_vs_max_revision_mark_disagreements':reference_disagreements,'semantic_errors':errors,'confidence_interval':None,'uncertainty_note':'A complete finite census of authored faults; no population confidence interval or natural failure prevalence claim.'};(OUT/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print('First analysis saved; independent check before inspection')
if __name__=='__main__':main()
