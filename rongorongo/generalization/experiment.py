#!/usr/bin/env python3
"""Frozen HPQ-to-new-context structural generalization experiment. stdlib only."""
import collections, hashlib, itertools, json, math, pathlib, random, re
HERE=pathlib.Path(__file__).resolve().parent
SOURCE=HERE.parent/'snapshot/ga_lstm/tablets/tablets.json'
DEV={'H','P','Q'}
K=3

def parse(raw,mode='molecule'):
    lines=[]
    for tab,ls in raw.items():
      for line,text in ls.items():
        toks=[]
        for pos,mol in enumerate(text.split('-')):
          if any(c in mol for c in '?!()') or re.search(r'(?<!\d)000(?!\d)',mol):
            toks.append({'value':None,'line':line,'pos':pos,'raw':mol});continue
          components=[]
          for chunk in mol.rstrip('*').split('.'):
            pieces=chunk.split(':')
            if len(pieces)>1:pieces=list(reversed(pieces))
            for p in pieces:
              m=re.fullmatch(r'0*(\d+)([a-zA-Z]*)',p)
              if not m:components.append(None)
              else:components.append((int(m[1]),m[2].lower()) if mode=='exact' else int(m[1]))
          if None in components or not components:values=[None]
          elif mode=='components':values=[(v,) for v in components]
          else:values=[tuple(components)]
          for v in values:toks.append({'value':v,'line':line,'pos':pos,'raw':mol})
        lines.append((tab,line,toks))
    return lines

def flatten(interior,exact=False):
    if any(v is None for v in interior):return None
    nums=[]
    for molecule in interior:
      for component in molecule:nums.append(component[0] if exact else component)
    return tuple(nums)

def rule(a,b):
    if a is None or b is None or a==b:return None
    if len(a)==1 and len(b)==1:return ('eq',max(a[0],b[0]),(min(a[0],b[0]),))
    if len(a)==1 and len(b)==2 and a[0] not in b:return ('split',a[0],b)
    if len(b)==1 and len(a)==2 and b[0] not in a:return ('split',b[0],a)
    return None

def label(r):return f'{r[1]} ~ '+'.'.join(map(str,r[2]))
def encode(r):return [r[0],r[1],list(r[2])]

def extract(lines,exact=False):
    contexts=collections.defaultdict(list)
    for tab,line,toks in lines:
      vals=[t['value'] for t in toks]
      for n in (1,2):
       for i in range(K,len(vals)-K-n+1):
        window=vals[i-K:i+n+K]
        if any(v is None for v in window):continue
        interior=tuple(vals[i:i+n]); flat=flatten(interior,exact)
        if len(flat)>2:continue
        flank=tuple(vals[i-K:i]+vals[i+n:i+n+K])
        if len(set(flank))<3:continue
        contexts[flank].append({'tab':tab,'line':line,'center':i,'n':n,'start':i-K,'end':i+n+K,'window':tuple(window),'interior':interior,'flat':flat,'raw_positions':[t['pos'] for t in toks[i:i+n]],'raw':[t['raw'] for t in toks[i:i+n]]})
    contrasts=[]; grouping_only=0
    for flank,occs in contexts.items():
      pairs=[]
      for a,b in itertools.combinations(occs,2):
        if a['tab']==b['tab']:continue
        r=rule(a['flat'],b['flat'])
        if not r:
          if a['flat']==b['flat'] and a['interior']!=b['interior']:grouping_only+=1
          continue
        pairs.append({'rule':r,'a':a,'b':b})
      if pairs:contrasts.append({'flank':flank,'pairs':pairs})
    return contrasts,grouping_only

class DSU:
    def __init__(self,n):self.p=list(range(n))
    def find(self,i):
      while self.p[i]!=i:self.p[i]=self.p[self.p[i]];i=self.p[i]
      return i
    def union(self,a,b):
      a,b=self.find(a),self.find(b)
      if a!=b:self.p[b]=a

def grams(seq,n):return [tuple(seq[i:i+n]) for i in range(len(seq)-n+1)]
def occurrences(c):
    out={}
    for p in c['pairs']:
      for a in [p['a'],p['b']]:out[(a['tab'],a['line'],a['start'],a['end'])]=a
    return list(out.values())

def family_groups(contrasts):
    ds=DSU(len(contrasts)); gram_index={};locs=collections.defaultdict(list)
    for j,c in enumerate(contrasts):
      for a in occurrences(c):
        for g in grams(a['window'],4):
          if g in gram_index:ds.union(j,gram_index[g])
          else:gram_index[g]=j
        locs[(a['tab'],a['line'])].append((a['start'],a['end'],j))
    for ranges in locs.values():
      ranges.sort()
      for i,(s,t,j) in enumerate(ranges):
        for s2,t2,k in ranges[i+1:]:
          if s2>=t:break
          ds.union(j,k)
    return [ds.find(i) for i in range(len(contrasts))]

def train(contrasts):
    # Each rule's center occurrences must not simply be overlapping windows.
    seen=collections.defaultdict(list);contexts=collections.defaultdict(set)
    for j,c in enumerate(contrasts):
      for p in c['pairs']:
        r=p['rule'];contexts[r].add(j)
        seen[r].append((j,p))
    candidates=[]
    for r,items in seen.items():
      chosen=[];occupied=collections.defaultdict(list)
      for j,p in sorted(items,key=lambda x:(x[0],x[1]['a']['tab'],x[1]['a']['line'],x[1]['a']['center'])):
        if j in chosen:continue
        pair=[p['a'],p['b']]
        if any(any(not (a['center']+a['n']<=s or a['center']>=t) for s,t in occupied[(a['tab'],a['line'])]) for a in pair):continue
        chosen.append(j)
        for a in pair:occupied[(a['tab'],a['line'])].append((a['center'],a['center']+a['n']))
      candidates.append({'rule':r,'nonoverlap_contexts':len(chosen),'all_contexts':len(contexts[r]),'examples':[items[0][1]]})
    candidates.sort(key=lambda x:(-x['nonoverlap_contexts'],-x['all_contexts'],str(x['rule'])))
    selected=[c for c in candidates if c['nonoverlap_contexts']>=2][:10]
    return candidates,selected

def levenshtein_leq2(a,b):
    if abs(len(a)-len(b))>2:return False
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
      cur=[i]
      for j,y in enumerate(b,1):cur.append(min(prev[j]+1,cur[-1]+1,prev[j-1]+(x!=y)))
      if min(cur)>2:return False
      prev=cur
    return prev[-1]<=2

class HoldoutFilter:
    def __init__(self,lines):
      self.g4=set();self.windows=[];self.g2=collections.defaultdict(set)
      for tab,line,toks in lines:
        vals=[t['value'] for t in toks]
        self.g4.update(g for g in grams(vals,4) if None not in g)
        for n in (7,8):
          for i in range(len(vals)-n+1):
            seq=tuple(vals[i:i+n])
            if None in seq:continue
            ix=len(self.windows);self.windows.append(seq)
            for g in set(grams(seq,2)):self.g2[g].add(ix)
      self.cache={}
    def reason(self,seq):
      if seq in self.cache:return self.cache[seq]
      if any(g in self.g4 for g in grams(seq,4)):reason='shared_4gram'
      else:
        ids=set().union(*(self.g2.get(g,set()) for g in grams(seq,2)))
        reason='near_duplicate' if any(levenshtein_leq2(seq,self.windows[i]) for i in ids) else None
      self.cache[seq]=reason;return reason

def filter_contrasts(contrasts,hf):
    out=[];counts=collections.Counter()
    for c in contrasts:
      pairs=[]
      for p in c['pairs']:
        reasons=[hf.reason(p['a']['window']),hf.reason(p['b']['window'])]
        reason=next((x for x in reasons if x),None)
        if reason:counts[reason]+=1
        else:pairs.append(p)
      if pairs:out.append({'flank':c['flank'],'pairs':pairs})
    counts['retained_contexts']=len(out);return out,dict(counts)

def rule_stats(contrasts,group_ids):
    groups=collections.defaultdict(set);pairs=collections.defaultdict(set);ncontexts=collections.Counter();examples=collections.defaultdict(list)
    for j,c in enumerate(contrasts):
      byrule=collections.defaultdict(list)
      for p in c['pairs']:byrule[p['rule']].append(p)
      for r,ps in byrule.items():
        groups[r].add(group_ids[j]);ncontexts[r]+=1
        for p in ps:pairs[r].add(tuple(sorted([p['a']['tab'],p['b']['tab']])))
        examples[r].append({'group':group_ids[j],'flank':c['flank'],'pairs':ps})
    return groups,pairs,ncontexts,examples

def cost(r):return 1 if r[0]=='eq' else 2

def base_freq(lines,exact=False):
    return collections.Counter(v for _,_,ts in lines for t in ts if t['value'] is not None for v in flatten((t['value'],),exact))

def rand_rule(r,freq,rng):
    pools=[]
    for x in r[2]:
      target=freq[x]
      pool=[v for v,n in freq.items() if n>0 and target>0 and int(math.log2(n))==int(math.log2(target)) and v!=r[1]]
      pools.append(pool)
    if any(not p for p in pools):return None,[len(p) for p in pools]
    for _ in range(30):
      rhs=tuple(rng.choice(p) for p in pools)
      if len(rhs)==2 and ((rhs[0]==rhs[1])!=(r[2][0]==r[2][1])):continue
      if len(rhs)==1:return rule((r[1],),rhs),[len(p) for p in pools]
      return ('split',r[1],rhs),[len(p) for p in pools]
    return None,[len(p) for p in pools]

def serial(obj):
    if isinstance(obj,dict):return {str(k):serial(v) for k,v in obj.items()}
    if isinstance(obj,(set,tuple,list)):return [serial(x) for x in obj]
    return obj

def evaluate(raw,mode,selected,shuffles=False):
    lines=parse(raw,mode);dev=[x for x in lines if x[0] in DEV];ev=[x for x in lines if x[0] not in DEV]
    cs,book=extract(ev,exact=mode=='exact');hf=HoldoutFilter(dev);kept,filtercounts=filter_contrasts(cs,hf);ids=family_groups(kept)
    groups,pairs,ncontexts,examples=rule_stats(kept,ids);freq=base_freq(ev,mode=='exact')
    rows=[]
    for item in selected:
      r=item['rule'];rows.append({'rule':encode(r),'label':label(r),'development_nonoverlap_contexts':item['nonoverlap_contexts'],'test_contexts':ncontexts[r],'test_families':len(groups[r]),'test_artifact_pair_types':sorted(pairs[r]),'penalized_support':len(groups[r])-cost(r),'examples':examples[r]})
    result={'mode':mode,'all_test_contrast_contexts':len(cs),'retained_test_contrast_contexts':len(kept),'retained_test_families':len(set(ids)),'filter_counts':filtercounts,'bookkeeping_same_flattening_pairs':book,'retained_test_contrasts':kept,'rules':rows,'all_test_rules':[{'rule':encode(r),'families':len(g),'contexts':ncontexts[r]} for r,g in sorted(groups.items(),key=lambda x:(-len(x[1]),str(x[0])))]}
    if mode=='molecule':
      rng=random.Random(577215);nulls=[[] for _ in selected];maxnull=[];poolsizes={}
      for _ in range(999):
        vals=[]
        for j,item in enumerate(selected):
          r=item['rule'];rr,ps=rand_rule(r,freq,rng);poolsizes[label(r)]=ps
          val=len(groups[rr])-cost(r) if rr else -cost(r)
          vals.append(val);nulls[j].append(val)
        maxnull.append(max(vals,default=0))
      for j,row in enumerate(rows):
        obs=row['penalized_support'];row['null_p']=(1+sum(v>=obs for v in nulls[j]))/1000;row['maxT_p']=(1+sum(v>=obs for v in maxnull))/1000
        row['randomized_rhs_pool_sizes']=poolsizes[row['label']]
        row['null_penalized_support']=nulls[j]
      result['null_max_penalized_support']=maxnull
      if shuffles:
        counts=[[] for _ in selected]
        for it in range(99):
          randomized=[]
          for tab,line,toks in ev:
            vals=[t['value'] for t in toks if t['value'] is not None];rng.shuffle(vals);values=iter(vals)
            randomized.append((tab,line,[dict(t,value=next(values)) if t['value'] is not None else t for t in toks]))
          cc,_=extract(randomized);kk,_=filter_contrasts(cc,hf);gg=family_groups(kk);g,_,_,_=rule_stats(kk,gg)
          for j,item in enumerate(selected):counts[j].append(len(g[item['rule']]))
          if (it+1)%20==0:print('shuffle',it+1,flush=True)
        for j,row in enumerate(rows):row['line_shuffle_family_counts']=counts[j]
    return result

def synthetic():
    # No prose translation or sound values: hidden rewriting system only.
    rng=random.Random(123456);data={t:{} for t in ['H','P','Q','A','B','C','E','G','R']}
    used=set();rulex=300;rhs=(10,20)
    # 5 independent development contrasts; three wholly new evaluation pairs.
    for n,(a,b) in enumerate([('H','P')]*5+[('A','B'),('C','E'),('G','R')]):
      left=tuple(rng.sample(range(40,250),3));right=tuple(rng.sample(range(400,650),3))
      data[a][f'{a}{n}']='-'.join(map(str,left+(rulex,)+right))
      # explicit two-component compound keeps both graphic stream lengths equal.
      data[b][f'{b}{n}']='-'.join(map(str,left))+'-10.20-'+'-'.join(map(str,right))
    dev=[x for x in parse(data) if x[0] in DEV];cs,_=extract(dev);cand,sel=train(cs)
    res=evaluate(data,'molecule',sel)
    return {'selected':[encode(x['rule']) for x in sel],'rules':res['rules'],'pass':any(r['label']=='300 ~ 10.20' and r['test_families']==3 and r['penalized_support']>0 for r in res['rules'])}

if __name__=='__main__':
    raw=json.loads(SOURCE.read_text());dev=[x for x in parse(raw) if x[0] in DEV];cs,book=extract(dev);candidates,selected=train(cs)
    learned={'development_contrast_contexts':len(cs),'same_flattening_bookkeeping_pairs':book,'all_candidates':candidates,'selected':selected}
    (HERE/'learned_rules.json').write_text(json.dumps(serial(learned),indent=2))
    print('discovery contexts',len(cs),'candidate rules',len(candidates),'selected',[label(c['rule']) for c in selected],flush=True)
    out={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'protocol_sha256':hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest(),'results':[]}
    for mode in ['molecule','exact','components']:
      print('EVALUATE',mode,flush=True);res=evaluate(raw,mode,selected,shuffles=mode=='molecule');out['results'].append(res)
      (HERE/'results.json').write_text(json.dumps(serial(out),indent=2))
      print('retained contexts/families',res['retained_test_contrast_contexts'],res['retained_test_families'],[(r['label'],r['test_contexts'],r['test_families'],r.get('maxT_p')) for r in res['rules']],flush=True)
    out['positive_control']=synthetic();(HERE/'results.json').write_text(json.dumps(serial(out),indent=2))
    print('synthetic',out['positive_control']['pass'],flush=True)
