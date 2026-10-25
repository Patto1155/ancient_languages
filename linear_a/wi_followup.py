#!/usr/bin/env python3
import json
from pathlib import Path
from fractions import Fraction
from experiment import evaluate,extract
P=Path(__file__).resolve().parent
corpus=json.loads((P/'corpus_snapshot.json').read_text());out=[]
for d in corpus:
    if 'WI' not in d.get('transliteratedWords',[]):continue
    row={'id':d['name'],'site':d.get('site'),'has_KURO':'KU-RO' in d.get('transliteratedWords',[])}
    g=extract(d);wi=[v for v in g if v['label']=='WI'];row['WI_quantities']=[str(v['value']) for v in wi]
    if row['has_KURO']:
        e=evaluate(d,'KU-RO',True,True);row.update(e)
        if d['name']=='HT102':row['reasons'].append('motivating_account')
        if not wi:row['reasons'].append('no_direct_WI_quantity')
        row['eligible']=not row['reasons']
        row['residual_after_WI_exclusion']=str(Fraction(row['residual'])+sum((v['value'] for v in wi),Fraction(0))) if row['residual'] is not None else None
    else:row['eligible']=False;row['reasons']=['no_KURO']
    out.append(row)
result={'protocol':'WI_FOLLOWUP_PROTOCOL.md','standalone_WI_records':len(out),'audit':out,'eligible_independent_tablets':len(set(r.get('base',r['id']) for r in out if r['eligible']))}
result['decision']='insufficient coverage' if result['eligible_independent_tablets']<2 else 'evaluate individual residuals'
(P/'wi_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
