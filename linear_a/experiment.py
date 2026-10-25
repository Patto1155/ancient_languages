#!/usr/bin/env python3
"""Fixed total-marker test. Stdlib only; see PREREGISTRATION.md."""
import csv,hashlib,json,random,re
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent
SEED=20261024; N=10000
DEV={'HT9a','HT9b','HT13'}
SUP=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄','01234567890123456789/')
PUNCT={'𐄁','—','|','.',',','', '\\n','\n'}
def number(x):
    z=x.translate(SUP)
    if re.fullmatch(r'\d+',z):return Fraction(z)
    if re.fullmatch(r'\d+/\d+',z):return Fraction(z)
    return None

def extract(d):
    ts=d.get('transliteratedWords',[]); groups=[]; i=0
    while i<len(ts):
        n=number(ts[i])
        if n is None:i+=1;continue
        start=i;v=n;fraction='/' in ts[i].translate(SUP);i+=1
        while i<len(ts) and number(ts[i]) is not None:
            v+=number(ts[i]);fraction|='/' in ts[i].translate(SUP);i+=1
        j=start-1
        while j>=0 and ts[j] in PUNCT:j-=1
        label=ts[j] if j>=0 else None
        groups.append({'start':start,'stop':i,'value':v,'fraction':fraction,'label':label})
    return groups

def base(name):
    return re.sub(r'[a-z]+$','',name)

def evaluate(d,label,damage=False,fractions=False):
    ts=d.get('transliteratedWords',[]);gs=extract(d); reasons=[]
    if d.get('support')!='Tablet':reasons.append('not_tablet')
    if d['name'] in DEV:reasons.append('development')
    if ts.count(label)!=1:reasons.append('marker_not_unique')
    if not gs or gs[-1]['label']!=label:reasons.append('marker_not_terminal_quantity_label')
    if len(gs)<3:reasons.append('fewer_than_two_preceding_quantities')
    text=' '.join([d.get('transcription','')]+d.get('words',[])+ts)
    if not damage and re.search(r'[𐝫�\[\]?]',text):reasons.append('damage_or_uncertainty')
    if not fractions and any(g['fraction'] for g in gs):reasons.append('fraction_assumption_excluded')
    if gs:
        laststart=gs[-1]['start']; prior=ts[:laststart]
        # Prior final label itself excluded from nested-marker check.
        idx=laststart-1
        while idx>=0 and ts[idx] in PUNCT:idx-=1
        prior=ts[:idx]
        if any(t in {'KU-RO','KI-RO'} for t in prior):reasons.append('nested_total_or_kiro')
        if any(number(t) is None and t not in PUNCT for t in ts[gs[-1]['stop']:]):reasons.append('trailing_nonquantity_text')
    vals=[g['value'] for g in gs]
    return {'id':d['name'],'base':base(d['name']),'site':d.get('site'),'marker':label,'eligible':not reasons,'reasons':reasons,'values':[str(v) for v in vals], 'sum_preceding':str(sum(vals[:-1],Fraction(0))) if vals else None,'total':str(vals[-1]) if vals else None,'residual':str(vals[-1]-sum(vals[:-1],Fraction(0))) if vals else None,'closure':bool(vals and vals[-1]==sum(vals[:-1],Fraction(0))),'null_probability':sum(v==sum(vals,Fraction(0))-v for v in vals)/len(vals) if vals else 0,'has_fraction':any(g['fraction'] for g in gs)}

def collapse(rs):
    # Union same physical tablet and exactly duplicated numerical templates,
    # then use lexicographically first representative, without outcome selection.
    parent=list(range(len(rs)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(i,j):parent[root(i)]=root(j)
    for i in range(len(rs)):
        for j in range(i):
            if rs[i]['base']==rs[j]['base'] or rs[i]['values']==rs[j]['values']:union(i,j)
    clusters=defaultdict(list)
    for i,r in enumerate(rs):clusters[root(i)].append(r)
    reps=[sorted(v,key=lambda r:r['id'])[0] for v in clusters.values()]
    return reps,[sorted(r['id'] for r in v) for v in clusters.values()]

def summary(rs):
    reps,clusters=collapse(rs);obs=sum(r['closure'] for r in reps)
    rng=random.Random(SEED)
    sims=[sum(rng.random()<r['null_probability'] for r in reps) for _ in range(N)]
    # Exact upper-tail Poisson-binomial (same fixed-record quantity-position null).
    dp=[1.0]
    for r in reps:
        q=r['null_probability'];nxt=[0.]*(len(dp)+1)
        for k,p in enumerate(dp):nxt[k]+=p*(1-q);nxt[k+1]+=p*q
        dp=nxt
    return {'records':len(rs),'raw_closures':sum(r['closure'] for r in rs),'clusters':len(reps),'cluster_closures':obs,'cluster_representatives':[r['id'] for r in reps],'cluster_members':clusters,'exact_position_null_upper_tail':sum(dp[obs:]),'monte_carlo_p_plus_one':(1+sum(s>=obs for s in sims))/(N+1),'mean_null_closures':sum(r['null_probability'] for r in reps),'sites':dict(Counter(r['site'] for r in reps))}

def main():
    corpus=json.loads((P/'corpus_snapshot.json').read_text());result={'settings':{'seed':SEED,'replicates':N,'development':sorted(DEV),'corpus_sha256':hashlib.sha256((P/'corpus_snapshot.json').read_bytes()).hexdigest()},'variants':{}}
    all_audits=[]
    for name,damage,frac in [('strict_integer',False,False),('strict_fraction',False,True),('damage_integer',True,False),('damage_fraction',True,True)]:
        audit=[evaluate(d,'KU-RO',damage,frac) for d in corpus if 'KU-RO' in d.get('transliteratedWords',[])]
        result['variants'][name]={'summary':summary([r for r in audit if r['eligible']]),'audit':audit}
        all_audits.extend(dict(r,variant=name) for r in audit)
    # All terminal-label competitors. No meaning fields used; no selected best reported alone.
    labels=Counter()
    for d in corpus:
        if d.get('support')=='Tablet':
            gs=extract(d)
            if gs and gs[-1]['label']:labels[gs[-1]['label']]+=1
    compare={}; reps_by_label={}
    for label,count in sorted(labels.items()):
        # Frequency band: terminal attestation count 2 or more. Exhaustive list.
        if count<2 or label in PUNCT:continue
        rr=[evaluate(d,label) for d in corpus if label in d.get('transliteratedWords',[])]
        rr=[r for r in rr if r['eligible']]
        if rr:compare[label]=dict(summary(rr),terminal_frequency=count);reps_by_label[label]=collapse(rr)[0]
    result['comparators_strict_integer']=compare
    # Familywise max-count reference preserves each tested label's record quantities;
    # draws independent across labels, conservative upper-bound union also supplied.
    rng=random.Random(SEED+1);maxs=[]
    for _ in range(N):maxs.append(max([sum(rng.random()<r['null_probability'] for r in rr) for rr in reps_by_label.values()] or [0]))
    for label,ss in compare.items():
        ss['familywise_max_count_mc_p_plus_one']=(1+sum(m>=ss['cluster_closures'] for m in maxs))/(N+1)
        ss['bonferroni_exact_p']=min(1,ss['exact_position_null_upper_tail']*len(compare))
    rng=random.Random(SEED);pos=[];neg=[]
    def synthetic_record(values,name):
        tokens=[]
        for i,v in enumerate(values):
            tokens.extend(['KU-RO' if i==len(values)-1 else 'ENTRY_'+str(i),str(v),'\\n'])
        return {'name':name,'support':'Tablet','site':'synthetic','transcription':'','words':tokens[:],'transliteratedWords':tokens}
    for i in range(100):
        vals=[Fraction(rng.randint(1,99)) for _ in range(rng.randint(2,8))];allv=vals+[sum(vals)]
        control=evaluate(synthetic_record(allv,'SYN'+str(i)),'KU-RO')
        assert control['eligible'];pos.append(control['closure'])
        rng.shuffle(allv)
        control=evaluate(synthetic_record(allv,'NEG'+str(i)),'KU-RO')
        assert control['eligible'];neg.append(control['closure'])
    result['synthetic_control']={'positive':sum(pos),'negative_random_total_position':sum(neg),'n':100,'language_content':False}
    result['inventory']={'representations':len(corpus),'supports':dict(Counter(d.get('support') for d in corpus)),'kuro_records':len(result['variants']['strict_integer']['audit']),'fraction_tokens':dict(Counter(t for d in corpus for t in d.get('transliteratedWords',[]) if '/' in t.translate(SUP) and number(t) is not None)),'misaligned_arrays':[d['name'] for d in corpus if len(d.get('words',[]))!=len(d.get('transliteratedWords',[]))]}
    (P/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    with (P/'audit.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['variant','id','base','site','marker','eligible','reasons','values','sum_preceding','total','residual','closure','null_probability','has_fraction']);w.writeheader();w.writerows(all_audits)
    print(json.dumps({k:v['summary'] for k,v in result['variants'].items()},indent=2));print('comparators',json.dumps(compare,ensure_ascii=False));print('controls',result['synthetic_control'])
if __name__=='__main__':main()
