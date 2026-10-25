#!/usr/bin/env python3
"""Explicit posthoc sensitivity; does not replace frozen primary results."""
import json,re
from pathlib import Path
from collections import Counter
from experiment import evaluate,extract,number,summary
P=Path(__file__).resolve().parent
DAMAGE=re.compile('[𐝫�\\[\\]?]')
def raw_uncertainty(d):
    ts=d.get('transliteratedWords',[]);ws=d.get('words',[]);result=[]
    for i,(t,w) in enumerate(zip(ts,ws)):
        if DAMAGE.search(t+w):
            role='quantity' if number(t) is not None else 'total_marker' if t=='KU-RO' else 'other_label'
            result.append({'index':i,'conventional_label':t,'raw':w,'role':role})
    return result

def main():
    corpus=json.loads((P/'corpus_snapshot.json').read_text());audits=[]
    for d in corpus:
        if 'KU-RO' not in d.get('transliteratedWords',[]):continue
        r=evaluate(d,'KU-RO',True,True);r['uncertainty']=raw_uncertainty(d)
        if any(u['role'] in {'quantity','total_marker'} for u in r['uncertainty']):r['reasons'].append('damaged_numeric_or_marker_token')
        if len(d.get('words',[]))!=len(d.get('transliteratedWords',[])):r['reasons'].append('alignment_error')
        r['eligible']=not r['reasons'];r['posthoc']=True;audits.append(r)
    kiro=[]
    for d in corpus:
        if 'KI-RO' in d.get('transliteratedWords',[]):kiro.append(evaluate(d,'KI-RO',True,True))
    # Exhaustive relaxed comparator sensitivity, never used to replace primary.
    labels=Counter()
    for d in corpus:
        if d.get('support')=='Tablet':
            g=extract(d)
            if g and g[-1]['label']:labels[g[-1]['label']]+=1
    comp={}
    for label,count in sorted(labels.items()):
        if count<2:continue
        rr=[evaluate(d,label,True,True) for d in corpus if label in d.get('transliteratedWords',[])]
        rr=[r for r in rr if r['eligible']]
        if rr:comp[label]=dict(summary(rr),terminal_frequency=count)
    m=len(comp)
    for ss in comp.values():ss['bonferroni_all_labels_and_four_sensitivities_p']=min(1,ss['exact_position_null_upper_tail']*m*4)
    out={'label':'POSTHOC quantity-only uncertainty sensitivity; no blind validation','rule':'Keep prespecified damage+fraction structure rules, but reject uncertainty only inside quantity and KU-RO marker raw word tokens. Unknown commodity/header classifications permitted. Fractions remain conventional assumptions.','audit':audits,'summary':summary([r for r in audits if r['eligible']]),'KI-RO_audit_damage_fraction':kiro,'KI-RO_summary_damage_fraction':summary([r for r in kiro if r['eligible']]),'posthoc_comparators_damage_fraction':comp,'all_candidate_labels_searched':dict(labels)}
    (P/'posthoc_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out['summary'],indent=2));print('KIRO',out['KI-RO_summary_damage_fraction']);print('comp',m,comp.get('KU-RO'))
if __name__=='__main__':main()
