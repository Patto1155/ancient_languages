#!/usr/bin/env python3
import json,re
from pathlib import Path
from collections import Counter
from experiment import raw_groups,markers
P=Path(__file__).resolve().parent
corpus=json.loads((P.parent/'corpus_snapshot.json').read_text())
bybase={}
for d in corpus:bybase.setdefault(re.sub(r'[a-z]+$','',d['name']),[]).append(d)
out=[]
for d in corpus:
 for gt in [m for m in markers(d) if m['role']=='POTOKURO']:
    base=re.sub(r'[a-z]+$','',d['name']);gs=raw_groups(d);nxt=[g for g in gs if g['start']>gt['index']]
    if not nxt:out.append({'id':d['name'],'status':'no_grand_total_quantity'});continue
    total=nxt[0];subtotals=[];tails=[];uncertain=gt['uncertain'] or total['uncertain'];faces=[]
    for face in sorted(bybase[base],key=lambda x:x['name']):
      fgs=raw_groups(face);fms=markers(face)
      kms=[m for m in fms if m['role']=='KURO' and (face['name']!=d['name'] or m['index']<gt['index'])]
      subt=[]
      for km in kms:
        q=next((g for g in fgs if g['start']>km['index']),None)
        if q is not None:
          subt.append(dict(q,face=face['name'],marker_index=km['index']));uncertain|=km['uncertain'] or q['uncertain']
      subtotals.extend(subt)
      if subt:
        end=max(g['end'] for g in subt)
        tail=[dict(g,face=face['name']) for g in fgs if g['start']>=end and (face['name']!=d['name'] or g['start']<gt['index'])]
        tails.extend(tail)
        uncertain|=any(g['uncertain'] for g in tail)
      faces.append({'id':face['name'],'KURO_totals':subt})
    models={}
    for model,quantities in [('G0',subtotals),('G1',subtotals+tails)]:
      delta=Counter(c for g in quantities for c in g['fraction_occurrences']);delta.subtract(total['fraction_occurrences']);delta={c:v for c,v in delta.items() if v}
      rhs=total['integer']-sum(g['integer'] for g in quantities)
      models[model]={'sum_integers':sum(g['integer'] for g in quantities),'grand_total_integer':total['integer'],'fraction_difference':delta,'integer_residual':rhs,'exact_scalar':not delta and rhs==0}
    out.append({'id':d['name'],'base':base,'development':base=='HT122','component_subtotals':subtotals,'postsubtotal_entries':tails,'grand_total':total,'quantity_uncertainty':bool(uncertain),'sufficient_components':len(subtotals)>=2,'models':models,'faces':faces})
(P/'grand_total_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False,indent=2))
