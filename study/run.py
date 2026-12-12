"""Single frozen source-action integration census. No model inference."""
import hashlib,json,subprocess,sys
from pathlib import Path
from types import SimpleNamespace
from PIL import Image
from source import load,ROOT,UP
OUT=ROOT/'results';POLICIES=['source_append','operation_cache','arrival_replace','revision_ledger','max_revision_reference'];SCENARIOS=['clean','exact_retry','new_id_retry','correction','delayed_retry','out_of_order']
def dump(p,x):p.write_text(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def schedules(record):
 canonical=record['value'];alternate='' if record['kind']=='checkbox' and canonical else 'x' if record['kind']=='checkbox' else '999999' if record['kind']=='numeric' else 'Review Person Two' if record['kind']=='signature' else 'REVIEW_VALUE_2'
 def op(oid,rev,value):return {'operation_id':oid,'revision':rev,'value':value,'action':record['action'],'target_id':record['id']}
 a=op('v1',1,canonical);old=op('old',1,alternate);new=op('new',2,canonical)
 return [[a],[a,a],[a,op('v1-retry-newid',1,canonical)],[old,new],[old,new,old],[new,op('old-fresh-id',1,alternate)]]
def main():
 if (OUT/'execution-start.json').exists():raise SystemExit('Refusing replacement of first execution')
 pre=json.loads((OUT/'preflight.json').read_text());assert pre['state']=='pass' and len(pre['records'])==3544
 actions,fields,users,annotations,doc_state,utils=load(True);features={name for name,c in users.UserAttributeMeta.registry.items() if isinstance(getattr(c,'options',None),list) and len(c.options)>0}
 dump(OUT/'execution-start.json',{'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'python':sys.version,'source_pin':'541d2761326d9738dc82444d8ebffba49aa4b0b4','field_personas':3544,'scenarios':6,'policies':5,'expected_case_policies':106320,'scope':'Authored fault census on source layouts and canonical synthetic personas; annotated-center privilege; no neural result'})
 (OUT/'worlds').mkdir(exist_ok=True);(OUT/'cases').mkdir(exist_ok=True);count=0
 for doc in range(10):
  docid=f'al_{doc}_0';raw=json.loads((UP/'annotations'/f'{docid}.json').read_text());slot=raw['item']['slots'][0];ann=annotations.read_annotations(str(UP/'annotations'/f'{docid}.json'))
  for persona in range(4):
   recs=[r for r in pre['records'] if r['doc']==docid and r['persona']==persona];user=users.UserProfile(persona,features);width,height=slot['width'],slot['height'];byid={r['id']:r for r in recs};state=doc_state.DocState(ann,Image.new('RGB',(width,height),'white'),docid)
   def place(record,value):
    b=record['bbox'];before=len(state.marks);getattr(actions,record['action']).act(state,cx=b['x']+b['w']/2,cy=b['y']+b['h']/2,value=value);assert len(state.marks)==before+1;state.marks[-1]['target_id']=record['id'];return state.marks[-1]
   for record in recs:place(record,record['value'])
   initial=list(state.marks);dump(OUT/'worlds'/f'{docid}-p{persona}.json',{'doc':docid,'persona':persona,'width':width,'height':height,'fields':recs,'initial_marks':initial,'annotation_sha256':hashlib.sha256((UP/'annotations'/f'{docid}.json').read_bytes()).hexdigest()})
   cases=[]
   for fieldindex,record in enumerate(recs):
    neighbors=[m for m in initial if m['target_id']!=record['id']];neighbor_hash=digest(neighbors);cls=fields.FieldMeta.registry[record['name']];obj=cls(**record['bbox']);profile=cls.get_profile_info(user)
    for scenario,operations in zip(SCENARIOS,schedules(record)):
     outputs={}
     for policy in POLICIES:
      state.marks=list(neighbors);seen=set();revision=-1;current_value=None;events=[];undo=[]
      execution=operations
      if policy=='max_revision_reference':execution=[max(enumerate(operations),key=lambda pair:(pair[1]['revision'],-pair[0]))[1]]
      for operation in execution:
       status='applied';rev=operation['revision'];value=operation['value']
       if policy=='operation_cache' and operation['operation_id'] in seen:status='duplicate_id'
       elif policy=='revision_ledger' and rev<revision:status='stale_revision'
       elif policy=='revision_ledger' and rev==revision:status='idempotent_retry' if value==current_value else 'revision_conflict'
       if status=='applied':
        if policy in ['arrival_replace','revision_ledger','max_revision_reference']:
         prior=[m for m in state.marks if m.get('target_id')==record['id']];undo.append(prior);state.marks=[m for m in state.marks if m.get('target_id')!=record['id']]
        mark=place(record,value);revision=rev;current_value=value
       seen.add(operation['operation_id']);events.append({'operation':operation,'status':status,'target_marks_after':[m for m in state.marks if m.get('target_id')==record['id']]})
      target=[m for m in state.marks if m.get('target_id')==record['id']];other=[m for m in state.marks if m.get('target_id')!=record['id']];inside=fields.get_inputs_inside_field(obj,state.marks)
      try:accepted=bool(obj.is_correct(inside,profile));error=None
      except Exception as e:accepted=None;error=repr(e)
      logical=len(target)==1 and target[0]['value']==record['value'] and target[0]['action']==('Sign' if record['action']=='SignOrInitial' else 'PlaceText')
      outputs[policy]={'logical_revision_correct':logical,'source_evaluator_accepts':accepted,'source_evaluator_error':error,'source_inside_values':[m['value'] for m in inside],'target_marks':target,'non_target_marks_unchanged':digest(other)==neighbor_hash,'non_target_sha256':digest(other),'events':events,'undo_snapshots':undo if policy=='revision_ledger' else []};count+=1
     cases.append({'field_index':fieldindex,'target_id':record['id'],'scenario':scenario,'operations':operations,'policies':outputs})
   dump(OUT/'cases'/f'{docid}-p{persona}.json',cases);print('Completed',docid,persona,'case-policies',count,flush=True)
 files={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='first-run.log'};dump(OUT/'terminal-manifest.json',{'state':'terminal','case_policies':count,'files':files});print('Terminal',count,flush=True)
if __name__=='__main__':main()
