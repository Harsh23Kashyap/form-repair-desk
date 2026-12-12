"""Import pinned source with a narrowly documented font-resource resolver."""
import hashlib,json,sys
from pathlib import Path
from PIL import ImageFont
ROOT=Path(__file__).resolve().parents[1];UP=ROOT/'sources/upstream'
def load(adapt_font=True):
 m=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())
 for f,sha in m['files'].items():assert hashlib.sha256((UP/f).read_bytes()).hexdigest()==sha,f
 sys.path.insert(0,str(UP));original=ImageFont.truetype
 font=ROOT/'sources/DejaVuSerif.ttf'
 if adapt_font:
  def resolve(name,*args,**kwargs):return original(str(font) if name=='/usr/share/fonts/truetype/DejaVuSerif.ttf' else name,*args,**kwargs)
  ImageFont.truetype=resolve
 try:
  import actions,fields,user_features,annotations,doc_state,utils
 finally:ImageFont.truetype=original
 return actions,fields,user_features,annotations,doc_state,utils
