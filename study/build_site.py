"""Bind compact review payloads to original validated source-action outcomes."""
import hashlib,json,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'website'
def dump(p,x):p.write_text(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
assert json.loads((ROOT/'results/analysis-validation.json').read_text())['state']=='pass'
a=json.loads((ROOT/'results/analysis.json').read_text());refs=[]
for path in sorted((ROOT/'results/worlds').glob('*.json')):
 w=json.loads(path.read_text());cpath=ROOT/'results/cases'/path.name;cases=json.loads(cpath.read_text());compact=[]
 for c in cases:
  pol={}
  for p,o in c['policies'].items():
   pol[p]={'logical_revision_correct':o['logical_revision_correct'],'source_evaluator_accepts':o['source_evaluator_accepts'],'source_evaluator_error':o['source_evaluator_error'],'source_inside_values':o['source_inside_values'],'non_target_marks_unchanged':o['non_target_marks_unchanged'],'final_marks':[{k:m[k] for k in ['action','value','cx','cy','bbox']} for m in o['target_marks']],'events':[{'status':e['status'],'operation':e['operation'],'marks':[{'action':m['action'],'value':m['value'],'cx':m['cx'],'cy':m['cy'],'bbox':m['bbox']} for m in e['target_marks_after']]} for e in o['events']],'undo_snapshots':[[{'action':m['action'],'value':m['value'],'cx':m['cx'],'cy':m['cy'],'bbox':m['bbox']} for m in marks] for marks in o['undo_snapshots']]}
  compact.append({'field_index':c['field_index'],'target_id':c['target_id'],'scenario':c['scenario'],'operations':c['operations'],'policies':pol})
 data={'doc':w['doc'],'persona':w['persona'],'width':w['width'],'height':w['height'],'fields':w['fields'],'cases':compact,'world_source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'case_source_sha256':hashlib.sha256(cpath.read_bytes()).hexdigest(),'annotation_sha256':w['annotation_sha256']};file=f'worlds/{path.name}.gz';payload=(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n').encode();(OUT/file).write_bytes(gzip.compress(payload,mtime=0));refs.append({'doc':w['doc'],'persona':w['persona'],'file':file,'sha256':hashlib.sha256((OUT/file).read_bytes()).hexdigest(),'bytes':(OUT/file).stat().st_size})
dump(OUT/'index.json',{'source_pin':'541d2761326d9738dc82444d8ebffba49aa4b0b4','scope':a['scope'],'analysis':a,'worlds':refs});print('Projected',len(refs),'saved worlds',sum(r['bytes'] for r in refs),'bytes')
