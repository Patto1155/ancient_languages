#!/usr/bin/env python3
"""Independent whole-face coefficient check for the two named anchors.
Counts raw codepoints directly; no fraction-value labels or investigator parser.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import json,unicodedata
P=Path(__file__).resolve().parent
D={d['name']:d for d in json.loads((P/'linear_a/corpus_snapshot.json').read_text())}
K='𐙂𐘁';J='𐝆';E='𐝃';JE='𐝕'
def intsum(s):
 return sum(int(unicodedata.numeric(c)) for c in s if 0x10107<=ord(c)<=0x10133)
def eq(s):
 assert s.count(K)==1
 left,right=s.split(K)
 a=Counter(c for c in left if 0x10740<=ord(c)<=0x10755)
 a.subtract(c for c in right if 0x10740<=ord(c)<=0x10755)
 return {'coefficients':{c:v for c,v in a.items() if v},'integer_residual':intsum(right)-intsum(left)}
out={}
for representation in ['words','transcription']:
 rows={n:eq(''.join(D[n][representation]) if representation=='words' else D[n][representation]) for n in ['HT104','HT9a']}
 assert rows['HT104']=={'coefficients':{J:2},'integer_residual':1}
 j=Fraction(1,2)
 assert rows['HT9a']['integer_residual']==2
 c=rows['HT9a']['coefficients']
 if representation=='words':
  assert c=={J:2,E:1};forced=Fraction(2)-2*j;name=E
 else:
  assert c=={J:1,JE:1};forced=Fraction(2)-j;name=JE
 assert forced>=1
 out[representation]={'equations':rows,'HT104_conditional_J':str(j),
   'HT9a_other_fraction_glyph':name,'forced_value':str(forced),
   'proper_fraction_model_feasible':False}
out['interpretation']='Both received representations reject this whole-face additive model with every fraction in (0,1). They do not establish the forced bad values as actual readings. Scope, units, transcription and scribal error remain alternatives.'
(P/'lead_followup_verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2))
