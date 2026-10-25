#!/usr/bin/env python3
"""Independent checks from raw encodings. Python standard library only.

Does not fit meanings. Unicode integer values are independently decoded rather
than summing the experiment's Latin transliteration fields.
"""
import ast, collections, hashlib, json, pathlib, re, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent
la = {d['name']: d for d in json.loads((ROOT/'linear_a/corpus_snapshot.json').read_text())}
expected = {
    'HT11b': ([40,30,50,30,30,180],0),
    'HT85a': ([12,12,6,24,5,3,4,66],0),
    'HT102': ([976,33,33,10,3,10,5,1060],-10),
    'HT119': ([34,68,13,10,7,7,10,2,8,160],1),
}
checks = []
for name,(want,residual) in expected.items():
    values=[]
    for word in la[name]['words']:
        ns=[unicodedata.numeric(c) for c in word if 0x10107 <= ord(c) <= 0x10133]
        if ns: values.append(int(sum(ns)))
    assert values == want, (name,values,want)
    assert values[-1]-sum(values[:-1]) == residual
    checks.append({'tablet':name,'raw_unicode_integers':values,'residual':residual,
                   'warning':'Damage retained in source; equality does not establish completeness.'})
# Fractions do not have Unicode numeric values; use only the conventional J=1/2
# sensitivity, explicitly. Read its raw glyph identity without translatedWords.
frac=[]
for name in ['HT104','HT13']:
    pairs=[{'glyph':w,'label':t} for w,t in zip(la[name]['words'],la[name]['transliteratedWords'])
           if '/' in t or '⁄' in t]
    frac.append({'tablet':name,'fraction_tokens':pairs})
# Recompute the absence of exact 200 optionality without the investigator's
# index/scoring functions. Only normalization is reused, because that is exactly
# the fixed representation under audit.
import importlib.util
spec=importlib.util.spec_from_file_location('rr_check',ROOT/'rongorongo/experiment.py')
rr=importlib.util.module_from_spec(spec);spec.loader.exec_module(rr)
lines=rr.corpus('horley',True)
dev={'A','B'}
gaps={}
for tab,line,ts in lines:
    vals=[t[0] for t in ts]
    for i in range(3,len(vals)-2):
        ctx=tuple(vals[i-3:i]+vals[i:i+3])
        if None not in ctx and len(set(ctx))>=3:gaps.setdefault(ctx,[]).append(tab)
found=set()
for tab,line,ts in lines:
    vals=[t[0] for t in ts]
    for i,v in enumerate(vals):
        if v!='200' or i<3 or i+3>=len(vals):continue
        ctx=tuple(vals[i-3:i]+vals[i+1:i+4])
        if None in ctx or len(set(ctx))<3:continue
        if any((t in dev)!=(tab in dev) for t in gaps.get(ctx,[])):found.add(ctx)
assert not found, found
# Check normalization merges orientation categories, without assuming these
# categories are linguistic graphemes or all refer to nights.
assert [rr.MAP[str(i)] for i in [40,41,42,43]] == ['40']*4
raw=rr.raw
components=[]
for name in ['Ca6','Ca7','Ca8']:
    for s in re.split(r'[-.:]',raw['C'][name]):
        m=re.match(r'0*(\d+)',s)
        if m:components.append(int(m[1]))
assert components.count(40)==23 and components.count(41)==15
out={'independent_integer_checks':checks,'fraction_identity_audit':frac,
     'rr_independent_optional_contexts_width3':len(found),
     'mamari_Ca6_8_numeric_components':{'40':23,'41':15},
     'scope':'Verifies execution and encoding consequences, not a decipherment or newly independent corpus.'}
(ROOT/'lead_verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2))
