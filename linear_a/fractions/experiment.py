#!/usr/bin/env python3
"""Raw glyph fraction equations; stdlib only. No conventional values as input."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
import hashlib,json,random,re,unicodedata
P=Path(__file__).resolve().parent
SEED=20261024
MARKERS={'𐙂𐘁':'KURO','𐘸𐘁':'KIRO','𐘊𐘄𐙂𐘁':'POTOKURO'}
FGLYPHS={chr(i) for i in range(0x10740,0x10756)}
DAMAGE={'𐝫','𐝬','�','?','[',']'}
NL={'\\n','\n'}
def integer(c):
    if 0x10107<=ord(c)<=0x10133:
        return int(unicodedata.numeric(c))
    return None

def quantity_token(token):
    cs=[c for c in token if not c.isspace()]
    hasnum=any(integer(c) is not None or c in FGLYPHS for c in cs)
    if not hasnum:return None
    return {'integer':sum(integer(c) or 0 for c in cs),'fraction_occurrences':[c for c in cs if c in FGLYPHS],'uncertain':any(integer(c) is None and c not in FGLYPHS for c in cs),'raw':token}

def raw_groups(d):
    ts=d.get('words',[]);groups=[];i=0
    while i<len(ts):
        q=quantity_token(ts[i])
        if q is None:i+=1;continue
        start=i;pieces=[]
        while i<len(ts) and quantity_token(ts[i]) is not None:
            pieces.append(quantity_token(ts[i]));i+=1
        groups.append({'start':start,'end':i,'integer':sum(p['integer'] for p in pieces),'fraction_occurrences':sum((p['fraction_occurrences'] for p in pieces),[]),'uncertain':any(p['uncertain'] for p in pieces),'raw_tokens':[p['raw'] for p in pieces]})
    return groups

def markers(d):
    ms=[]
    for i,t in enumerate(d.get('words',[])):
        clean=''.join(c for c in t if c not in DAMAGE)
        if clean in MARKERS:ms.append({'index':i,'role':MARKERS[clean],'uncertain':clean!=t,'raw':t})
    return ms

def equations(corpus,model):
    audit=[]
    for d in corpus:
        if d.get('support')!='Tablet':continue
        ts=d.get('words',[]);gs=raw_groups(d);ms=markers(d)
        previous_end=0
        for m in ms:
            if m['role']!='KURO':continue
            later=[g for g in gs if g['start']>m['index']]
            if not later:
                audit.append({'id':d['name'],'marker_index':m['index'],'eligible':False,'reasons':['no_total_quantity']});continue
            total=later[0];start=previous_end
            if model=='M1':
                resets=[v['index']+1 for v in ms if v['role']=='KIRO' and start<=v['index']<m['index']]
                if resets:start=max(resets)
            entries=[g for g in gs if start<=g['start']<m['index']]
            reasons=[]
            if len(entries)<2:reasons.append('fewer_than_two_entries')
            if m['uncertain']:reasons.append('uncertain_KURO')
            if any(g['uncertain'] for g in entries+[total]):reasons.append('uncertain_quantity')
            if any(v['role']=='POTOKURO' and start<=v['index']<=total['start'] for v in ms):reasons.append('grand_total_in_scope')
            if any(v['index']>m['index'] and v['index']<total['start'] for v in ms):reasons.append('another_marker_before_total')
            # Fully unreadable token may be a missing quantity. Embedded damage in a
            # recognisable nonnumeric label is retained as label uncertainty.
            if any(t and set(t)<=DAMAGE for t in ts[start:total['end']]):reasons.append('unresolved_standalone_damage')
            occurrences=[(c,1) for g in entries for c in g['fraction_occurrences']]+[(c,-1) for c in total['fraction_occurrences']]
            a=Counter()
            for c,sign in occurrences:a[c]+=sign
            a={c:v for c,v in a.items() if v}
            b=total['integer']-sum(g['integer'] for g in entries)
            row={'id':d['name'],'base':re.sub(r'[a-z]+$','',d['name']),'site':d.get('site'),'marker_index':m['index'],'scope_start':start,'eligible':not reasons,'reasons':reasons,'entries':entries,'total':total,'fraction_coefficients':a,'fraction_occurrences':occurrences,'b':b,'has_fraction':bool(occurrences),'raw_scope':ts[start:total['end']]}
            audit.append(row);previous_end=total['end']
    return audit

def solve(eq):
    vs=sorted({c for e in eq for c in e['fraction_coefficients']});n=len(vs)
    rows=[[F(e['fraction_coefficients'].get(c,0)) for c in vs]+[F(e['b'])] for e in eq]
    cert=[[F(int(i==j)) for j in range(len(eq))] for i in range(len(eq))]
    rank=0;pivots=[]
    for col in range(n):
        idx=next((i for i in range(rank,len(rows)) if rows[i][col]),None)
        if idx is None:continue
        rows[rank],rows[idx]=rows[idx],rows[rank];cert[rank],cert[idx]=cert[idx],cert[rank]
        s=rows[rank][col];rows[rank]=[v/s for v in rows[rank]];cert[rank]=[v/s for v in cert[rank]]
        for i in range(len(rows)):
            if i!=rank and rows[i][col]:
                q=rows[i][col];rows[i]=[v-q*w for v,w in zip(rows[i],rows[rank])];cert[i]=[v-q*w for v,w in zip(cert[i],cert[rank])]
        pivots.append(col);rank+=1
    bad=[i for i,row in enumerate(rows) if not any(row[:-1]) and row[-1]]
    unique={}
    if not bad:
        for i,col in enumerate(pivots):
            if not any(rows[i][j] for j in range(n) if j!=col):unique[vs[col]]=str(rows[i][-1])
    return {'variables':vs,'rank':rank,'equations':len(eq),'consistent':not bad,'unique_values':unique,'unique_values_in_unit_interval':{c:0<F(v)<1 for c,v in unique.items()},'free_variables':[c for j,c in enumerate(vs) if j not in pivots],'rref':[[str(x) for x in r] for r in rows],'contradiction_certificates':[{'residual':str(rows[i][-1]),'combination':[{'equation':eq[j]['id']+':'+str(eq[j]['marker_index']),'weight':str(w)} for j,w in enumerate(cert[i]) if w]} for i in bad],'_rows':rows,'_pivots':pivots}

def public(sol):return {k:v for k,v in sol.items() if not k.startswith('_')}
def positive_impossibility(eq):
    out=[]
    for e in eq:
        a=e['fraction_coefficients'];b=e['b']
        if a and ((all(v>=0 for v in a.values()) and b<=0) or (all(v<=0 for v in a.values()) and b>=0)):
            out.append({'id':e['id'],'marker_index':e['marker_index'],'coefficients':a,'b':b,'certificate':'All nonzero coefficients have the same sign, so no strictly positive glyph values can give the opposite-sign or zero residual.'})
    return out

def predict(e,sol):
    if not sol['consistent']:return {'status':'training_inconsistent'}
    if any(c not in sol['variables'] for c in e['fraction_coefficients']):return {'status':'unseen_fraction_glyph'}
    a=[F(e['fraction_coefficients'].get(c,0)) for c in sol['variables']];value=F(0)
    for row,col in zip(sol['_rows'],sol['_pivots']):
        q=a[col];value+=q*row[-1];a=[v-q*w for v,w in zip(a,row[:-1])]
    if any(a):return {'status':'underdetermined'}
    return {'status':'predicted','predicted_fraction_sum':str(value),'observed_integer_residual':e['b'],'error':str(value-e['b']),'exact':value==e['b']}
def loo(eq):
    out=[]
    for base in sorted({e['base'] for e in eq}):
        train=[e for e in eq if e['base']!=base];test=[e for e in eq if e['base']==base];sol=solve(train)
        for e in test:out.append({'id':e['id'],'base':base,'marker_index':e['marker_index'],**predict(e,sol)})
    return out

def synthetic():
    def numeral(v):
        return {1:'𐄇',2:'𐄈',3:'𐄉',4:'𐄊',5:'𐄋',6:'𐄌',7:'𐄍',8:'𐄎',9:'𐄏',10:'𐄐',11:'𐄐𐄇',12:'𐄐𐄈',15:'𐄐𐄋',18:'𐄐𐄎'}[v]
    ds=[]
    for i,(j,e) in enumerate([(2,0),(0,4),(2,4),(6,0),(0,8)]):
        fs=['𐝆']*j+['𐝃']*e;words=[]
        for c in fs:words.extend(['𐘇','𐄇',c,'\\n'])
        total=len(fs)+j//2+e//4;words.extend(['𐙂𐘁',numeral(total)])
        ds.append({'name':'SYN'+str(i),'site':'synthetic','support':'Tablet','words':words})
    es=[e for e in equations(ds,'M0') if e['eligible']];sol=solve(es)
    assert sol['consistent'] and sol['unique_values']=={'𐝃':'1/4','𐝆':'1/2'},public(sol)
    corrupted=json.loads(json.dumps(ds));corrupted[-1]['words'][-1]='𐄐𐄉' # actual10 ->13
    bad=solve([e for e in equations(corrupted,'M0') if e['eligible']]);assert not bad['consistent']
    return {'positive':public(sol),'positive_leave_tablet_out':loo(es),'corrupted_total_detected':not bad['consistent']}

def main():
    source=P.parent/'corpus_snapshot.json';corpus=json.loads(source.read_text());out={'settings':{'seed':SEED,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'fraction_numerical_transliteration_read':False,'controls':1000},'models':{},'synthetic':synthetic()}
    for model in ['M0','M1']:
        audit=equations(corpus,model);eq=[e for e in audit if e['eligible'] and e.get('has_fraction')];ints=[e for e in audit if e['eligible'] and not e.get('has_fraction')];sol=solve(eq)
        anchor=[e for e in eq if e['id']=='HT104'];anchorsol=solve(anchor)
        rng=random.Random(SEED);pool=[c for e in eq for c,s in e['fraction_occurrences']];consistent=0;positive_impossible=0;summarycounts=Counter()
        for _ in range(1000):
            shuffled=pool[:];rng.shuffle(shuffled);at=0;control=[]
            for e in eq:
                counts=Counter();occ=[]
                for c,sign in e['fraction_occurrences']:
                    nc=shuffled[at];at+=1;counts[nc]+=sign;occ.append((nc,sign))
                ne=dict(e,fraction_coefficients={c:v for c,v in counts.items() if v},fraction_occurrences=occ);control.append(ne)
            cs=solve(control);consistent+=cs['consistent'];positive_impossible+=bool(positive_impossibility(control));summarycounts[(cs['consistent'],cs['rank'])]+=1
        out['models'][model]={'summary':{'candidate_scopes':len(audit),'eligible_fraction_equations':len(eq),'eligible_integer_equations':len(ints),'integer_exact':sum(e['b']==0 for e in ints),'sites':dict(Counter(e['site'] for e in eq))},'fraction_system':public(sol),'positive_impossibility_certificates':positive_impossibility(eq),'leave_tablet_out':loo(eq),'HT104_anchor_predictions':[{'id':e['id'],'marker_index':e['marker_index'],**predict(e,anchorsol)} for e in eq if e['id']!='HT104'],'shuffle_control':{'consistent':consistent,'obvious_positive_impossibility':positive_impossible,'n':1000,'consistency_rank_counts':{str(k):v for k,v in summarycounts.items()},'interpretation':'Consistency is not a success statistic if the observed full system is inconsistent or empty.'},'fraction_equations':eq,'integer_diagnostics':ints,'full_audit':audit}
    out['glyph_inventory']={c:{'codepoint':f'U+{ord(c):05X}','name':unicodedata.name(c,'unassigned')} for c in sorted({c for d in corpus for t in d.get('words',[]) for c in t if c in FGLYPHS})}
    (P/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    for m,x in out['models'].items():print(m,json.dumps(x['summary']));print(json.dumps(x['fraction_system'],ensure_ascii=False));print('LOO',x['leave_tablet_out']);print('ANCHOR',x['HT104_anchor_predictions'])
if __name__=='__main__':main()
