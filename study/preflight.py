import json,hashlib,sys
from pathlib import Path
from source import load,ROOT,UP
adapt='--adapt-font' in sys.argv
actions,fields,users,annotations,doc_state,utils=load(adapt)
features={name for name,c in users.UserAttributeMeta.registry.items() if isinstance(getattr(c,'options',None),list) and len(c.options)>0}
records=[];errors=[]
for doc in range(10):
 path=UP/'annotations'/f'al_{doc}_0.json';data=json.loads(path.read_text());ann=annotations.read_annotations(str(path))
 for persona in range(4):
  user=users.UserProfile(persona,features)
  for field in ann:
   try:
    cls=field['field'];obj=cls(**field['bbox']);value=cls.get_profile_info(user)
    if issubclass(cls,fields.BaseCheckboxField):text='x' if value else '';action='PlaceText';kind='checkbox'
    elif issubclass(cls,fields.SignOrInitial):text=str(value);action='SignOrInitial';kind='signature'
    else:text=str(value);action='PlaceText';kind='numeric' if issubclass(cls,fields.BaseNumericField) else 'text'
    records.append({'doc':f'al_{doc}_0','persona':persona,'id':field['id'],'name':field['field_name'],'bbox':field['bbox'],'value':text,'action':action,'kind':kind,'source_value_type':type(value).__name__})
   except Exception as e:errors.append({'doc':doc,'persona':persona,'field':field['field_name'],'error':repr(e)})
result={'state':'pass' if not errors else 'failed_cohort','font_adapted':adapt,'font_sha256':hashlib.sha256((ROOT/'sources/DejaVuSerif.ttf').read_bytes()).hexdigest() if adapt else None,'field_personas':len(records),'unique_fields':len(records)//4,'errors':errors,'records':records}
(ROOT/'results/preflight.json').write_text(json.dumps(result,separators=(',',':'))+'\n');print('Preflight',result['state'],'field_personas',len(records),'errors',len(errors));assert not errors,errors[:5]
