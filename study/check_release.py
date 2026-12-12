"""Bind every public projection and first scientific output with standard library only."""
import hashlib,json,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];read=lambda p:json.loads(gzip.decompress(p.read_bytes())) if p.suffix=='.gz' else json.loads(p.read_text());index=read(ROOT/'website/index.json');a=read(ROOT/'results/analysis.json');assert index['analysis']==a
for file,h in read(ROOT/'results/terminal-manifest.json')['files'].items():assert hashlib.sha256((ROOT/'results'/file).read_bytes()).hexdigest()==h,file
keys=['action','value','cx','cy','bbox'];compact=lambda m:{k:m[k] for k in keys}
cases=0
for ref in index['worlds']:
 p=ROOT/'website'/ref['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==ref['sha256'];w=read(p);source=ROOT/'results'/ref['file'].removesuffix('.gz');r=read(source);cpath=ROOT/'results/cases'/p.name.removesuffix('.gz');c=read(cpath);assert w['world_source_sha256']==hashlib.sha256(source.read_bytes()).hexdigest();assert w['case_source_sha256']==hashlib.sha256(cpath.read_bytes()).hexdigest()
 for k in ['doc','persona','width','height','fields','annotation_sha256']:assert w[k]==r[k],k
 assert len(w['cases'])==len(c)
 for wc,sc in zip(w['cases'],c):
  for k in ['field_index','target_id','scenario','operations']:assert wc[k]==sc[k]
  for policy,o in sc['policies'].items():
   wo=wc['policies'][policy]
   for k in ['logical_revision_correct','source_evaluator_accepts','source_evaluator_error','source_inside_values','non_target_marks_unchanged']:assert wo[k]==o[k],k
   assert wo['final_marks']==[compact(m) for m in o['target_marks']]
   assert wo['events']==[{'status':e['status'],'operation':e['operation'],'marks':[compact(m) for m in e['target_marks_after']]} for e in o['events']]
   assert wo['undo_snapshots']==[[compact(m) for m in marks] for marks in o['undo_snapshots']]
  cases+=1
assert len(index['worlds'])==40 and cases==21264
assert read(ROOT/'results/validation.json')['state']=='pass' and read(ROOT/'results/analysis-validation.json')['state']=='pass'
print('All40worlds/21264cases/106320policy projections and original scientific hashes match')
