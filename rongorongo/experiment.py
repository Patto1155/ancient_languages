#!/usr/bin/env python3
"""Optional-component assay. Python stdlib only. See protocol.json before running."""
import ast, collections, hashlib, json, pathlib, random, re
HERE=pathlib.Path(__file__).resolve().parent
SOURCE=HERE/'snapshot'
if not SOURCE.exists(): SOURCE=HERE.parent/'sources/rongopy'
DATA=SOURCE/'ga_lstm/tablets/tablets.json'
raw=json.loads(DATA.read_text())
module=ast.parse((SOURCE/'horley_encoding.py').read_text())
MAP=ast.literal_eval(module.body[0].value)
DEV={'A','B'}

def family(t): return 'HPQ' if t in {'H','P','Q'} else t

def clean_component(s):
    for c in 'bcdeghijkostxy!*?()':s=s.replace(c,'')
    return s.lstrip('0').lower() or None

def corpus(encoding='horley', strict=True):
    lines=[]
    for tablet,ls in raw.items():
      for line,text in ls.items():
        toks=[]
        for pos,mol in enumerate(text.split('-')):
          damaged=('?' in mol or '!' in mol or re.search(r'(?<!\d)000(?!\d)',mol))
          if (strict and damaged) or re.fullmatch(r'[?*!\s]+',mol):
            toks.append((None,line,pos,mol));continue
          if encoding=='barthel_molecules':
            unit=mol.rstrip('*').lstrip('0').lower()
            toks.append((unit or None,line,pos,mol));continue
          # Barthel colon convention reverses component order, as in upstream clean_char.
          pieces=[]
          for chunk in mol.rstrip('*').split('.'):
            if ':' in chunk:pieces.extend(reversed(chunk.split(':')))
            else:pieces.append(chunk)
          for p in pieces:
            if encoding=='barthel_numeric_components':
              m=re.match(r'0*(\d+)',p); values=[str(int(m[1]))] if m else [None]
            else:
              unit=clean_component(p)
              mapped=MAP.get(unit)
              if mapped is None and unit: mapped=MAP.get(re.sub('[a-z]','',unit),unit)
              values=mapped.split() if mapped else [None]
            for v in values:
              toks.append((v if v not in {'?','0','000'} else None,line,pos,mol))
        lines.append((tablet,line,toks))
    return lines

def slots(lines,k=3):
    empty=collections.defaultdict(set);center=[]
    for tab,line,toks in lines:
      vals=[t[0] for t in toks]
      for i in range(k,len(vals)-k+1):
        flank=tuple(vals[i-k:i]+vals[i:i+k])
        if None not in flank and len(set(flank))>=3:
          empty[flank].add((tab,line,i))
      for i in range(k,len(vals)-k):
        flank=tuple(vals[i-k:i]+vals[i+1:i+k+1])
        if vals[i] is not None and None not in flank and len(set(flank))>=3:
          center.append((vals[i],flank,tab,line,i,toks[i][2],toks[i][3]))
    return empty,center

def eligible(empty,c):
    _,flank,tab,*_=c
    return [(t,l,i) for t,l,i in empty.get(flank,[]) if (t in DEV)!=(tab in DEV) and family(t)!=family(tab)]

def score(empty,centers,labels=None):
    freqs=collections.Counter();hits=collections.defaultdict(set);examples=collections.defaultdict(list)
    for idx,c in enumerate(centers):
      sign=labels[idx] if labels else c[0];freqs[sign]+=1
      match=eligible(empty,c)
      if match:
        hits[sign].add(c[1]);examples[sign].append({'center':list(c[2:]),'flank':c[1],'absent_at':sorted(match)})
    # sign count >=20 fixed eligibility; normalize proportion by denominator = all center opportunities.
    scores={s:len(hits[s])/n for s,n in freqs.items() if n>=20}
    return freqs,hits,examples,scores

def run_case(enc,strict,k,nperm=999,shuffles=99):
    lines=corpus(enc,strict);empty,centers=slots(lines,k)
    freq,hits,examples,scores=score(empty,centers)
    rng=random.Random(271828); labels=[c[0] for c in centers]
    target=scores.get('200',0); null=[]; maxnull=[]
    for _ in range(nperm):
      rng.shuffle(labels);_,_,_,sc=score(empty,centers,labels)
      null.append(sc.get('200',0));maxnull.append(max(sc.values(),default=0))
    shuffle=[]
    for _ in range(shuffles):
      randomized=[]
      for tab,line,toks in lines:
        # keep damage boundaries fixed; shuffle non-boundaries within each line.
        vals=[t[0] for t in toks if t[0] is not None];rng.shuffle(vals);it=iter(vals)
        new=[((next(it) if t[0] is not None else None),)+t[1:] for t in toks]
        randomized.append((tab,line,new))
      em,ce=slots(randomized,k);_,hh,_,_=score(em,ce);shuffle.append(len(hh['200']))
    withheld_fams=sorted({family(e['center'][0]) for e in examples['200'] if e['center'][0] not in DEV}|{family(a[0]) for e in examples['200'] for a in e['absent_at'] if a[0] not in DEV})
    rows=sorted([{'sign':s,'frequency':freq[s],'optional_contexts':len(hits[s]),'rate':scores[s]} for s in scores],key=lambda x:(-x['rate'],-x['optional_contexts'],x['sign']))
    return {'encoding':enc,'strict_damage':strict,'context_width':k,'line_count':len(lines),'token_count':sum(t[0] is not None for _,_,ts in lines for t in ts),'inventory_size':len({t[0] for _,_,ts in lines for t in ts if t[0] is not None}),'eligible_center_slots':len(centers),'sign200_frequency':freq['200'],'sign200_contexts':len(hits['200']),'withheld_families':withheld_fams,'sign200_rate':target,'label_permutation_p':(1+sum(v>=target for v in null))/(nperm+1),'maxT_p':(1+sum(v>=target for v in maxnull))/(nperm+1),'null_200_mean_rate':sum(null)/max(len(null),1),'line_shuffle_mean_contexts':sum(shuffle)/max(len(shuffle),1),'line_shuffle_max_contexts':max(shuffle,default=0),'sign_ranking':rows,'examples200':examples['200'],'null_rates_200':null,'null_max_rates':maxnull,'line_shuffle_counts_200':shuffle}

def synthetic():
    rng=random.Random(141421); lines=[]
    for n in range(80):
      base=[f'G{rng.randrange(20)}' for _ in range(12)]
      for tab,seq in [('A',base[:6]+['200']+base[6:]),('C',base)]:
        toks=[(v,f'{tab}{n}',i,v) for i,v in enumerate(seq)]
        lines.append((tab,f'{tab}{n}',toks))
    em,cs=slots(lines,3);freq,hits,ex,sc=score(em,cs)
    return {'optional_200_contexts':len(hits['200']),'marker_frequency':freq['200'],'other_sign_max_contexts':max((len(v) for s,v in hits.items() if s!='200'),default=0),'pass':len(hits['200'])==80}

if __name__=='__main__':
    cases=[('horley',True,3),('barthel_numeric_components',True,3),('horley',False,3),('horley',True,2),('horley',True,4),('barthel_molecules',True,3)]
    out={'protocol_sha256':hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),'cases':[],'positive_control':synthetic()}
    for enc,strict,k in cases:
      print('RUN',enc,strict,k,flush=True);r=run_case(enc,strict,k);out['cases'].append(r)
      (HERE/'results.json').write_text(json.dumps(out,indent=2))
      print({x:r[x] for x in ['sign200_frequency','sign200_contexts','withheld_families','label_permutation_p','maxT_p','line_shuffle_mean_contexts']},flush=True)
