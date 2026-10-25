#!/usr/bin/env python3
import json
from pathlib import Path
from experiment import MARKERS,FGLYPHS,DAMAGE,integer,equations,solve,public,loo
P=Path(__file__).resolve().parent

def tokens(s):
    out=[];i=0;markers=sorted(MARKERS,key=len,reverse=True)
    while i<len(s):
        marker=next((m for m in markers if s.startswith(m,i)),None)
        if marker:out.append(marker);i+=len(marker);continue
        c=s[i]
        if integer(c) is not None or c in FGLYPHS or c in DAMAGE:
            j=i+1
            while j<len(s) and (integer(s[j]) is not None or s[j] in FGLYPHS or s[j] in DAMAGE):j+=1
            out.append(s[i:j]);i=j
        else:
            out.append(c);i+=1
    return out
corpus=json.loads((P.parent/'corpus_snapshot.json').read_text());rs=[]
for d in corpus:
    nd={k:v for k,v in d.items() if k not in ['words','transliteratedWords','parsedInscription']};nd['words']=tokens(d.get('transcription',''));rs.append(nd)
out={'label':'POSTHOC continuous-transcription representation sensitivity','models':{}}
for m in ['M0','M1']:
    audit=equations(rs,m);eq=[e for e in audit if e['eligible'] and e.get('has_fraction')];ints=[e for e in audit if e['eligible'] and not e.get('has_fraction')]
    out['models'][m]={'fraction_system':public(solve(eq)),'fraction_equations':eq,'leave_tablet_out':loo(eq),'integer_equations':len(ints),'integer_closures':sum(e['b']==0 for e in ints),'full_audit':audit}
(P/'representation_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for m,x in out['models'].items():print(m,json.dumps(x['fraction_system'],ensure_ascii=False));print([(e['id'],e['fraction_coefficients'],e['b']) for e in x['fraction_equations']])
