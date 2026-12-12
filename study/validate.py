"""Independent event-state reduction; never imports runner or policy helpers."""
import hashlib,json
from pathlib import Path
from PIL import ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results';font=ImageFont.truetype(str(ROOT/'sources/DejaVuSerif.ttf'),12)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 m=json.loads((OUT/'terminal-manifest.json').read_text());assert m['case_policies']==106320
 for f,h in m['files'].items():assert hashlib.sha256((OUT/f).read_bytes()).hexdigest()==h,f
 count=0;maxerr=0
 for path in sorted((OUT/'cases').glob('*.json')):
  w=json.loads((OUT/'worlds'/path.name).read_text());cases=json.loads(path.read_text());initial=w['initial_marks'];byid={r['id']:r for r in w['fields']}
  for case in cases:
   r=byid[case['target_id']];neighbors=[x for x in initial if x['target_id']!=r['id']];highest=max(x['revision'] for x in case['operations']);desired=next(x for x in case['operations'] if x['revision']==highest)
   for policy,out in case['policies'].items():
    if policy=='source_append':chosen=case['operations']
    elif policy=='operation_cache':
     seen=set();chosen=[]
     for op in case['operations']:
      if op['operation_id'] not in seen:chosen.append(op)
      seen.add(op['operation_id'])
    elif policy=='arrival_replace':chosen=[case['operations'][-1]]
    else:chosen=[desired]
    assert len(out['target_marks'])==len(chosen)
    for mark,op in zip(out['target_marks'],chosen):
     assert mark['value']==op['value'];assert mark['action']==('Sign' if op['action']=='SignOrInitial' else 'PlaceText');b=r['bbox'];cx=b['x']+b['w']/2;cy=b['y']+b['h']/2;assert mark['cx']==cx and mark['cy']==cy
     x0,y0,x1,y1=font.getbbox(op['value']);tw=(x1-x0)/w['width'];th=(y1-y0)/w['height'];expected={'x':cx-tw/2,'y':cy-th/2,'width':tw,'height':th};assert mark['bbox']==expected
    expected_correct=len(chosen)==1 and chosen[0]['value']==r['value'] and chosen[0]['action']==r['action'];assert out['logical_revision_correct']==expected_correct
    assert out['non_target_marks_unchanged'] and out['non_target_sha256']==digest(neighbors)
    b=r['bbox'];inside=[mark['value'] for mark in neighbors+out['target_marks'] if b['x']<=mark['cx']<=b['x']+b['w'] and b['y']<=mark['cy']<=b['y']+b['h']];assert inside==out['source_inside_values']
    count+=1
  print('Validated',path.name,flush=True)
 assert count==106320
 (OUT/'validation.json').write_text(json.dumps({'state':'pass','case_policies':count,'independent_reduction_and_bbox_geometry':True,'all_source_admissions_and_non_target_hashes_match':True,'source_semantic_evaluator':'Original source evaluator outcomes retained; not independently reimplemented across all domain-specific field classes','all_original_terminal_hashes_match':True},indent=2)+'\n');print('Independent integration validation passed',count,flush=True)
if __name__=='__main__':main()
