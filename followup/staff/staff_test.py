import sys,re,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from grammar.position import collect,parse,read,sign

def load(letter):
    source=Path(sys.argv[1])/(letter+'.html')
    raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==json.loads((here/'sha.json').read_text())[letter]
    rows={}
    for name,body in re.findall(r'<LI><A href="#TOP">([A-Za-z]+\d+)</A>(.*?)</LI>',raw.decode('latin1'),re.S|re.I):
        line=re.sub(r'0(?=\d$)','',name) if name[-2]=='0' else name
        rows[line]=re.sub(r'<[^>]+>|\s','',body).rstrip('*').split('-')
    return rows

def valid(x):
    p=parse(x)
    return () if ':' in x or 999 in p else p

rows,_,exclude=collect(True)
train=defaultdict(Counter)
for (f,p),c in rows.items():train[p].update(c)

def order(lines):
    cases=defaultdict(Counter)
    for raw in lines.values():
        for x in raw:
            p=valid(x)
            k=tuple(sorted(p))
            if len(set(p))==len(p)==2 and k not in exclude:
                cases[k][p==k]+=1
    def pref(a,k):
        vals=[(c[a==p[0]]-c[a!=p[0]])/c.total() for p,c in train.items() if a in p and p!=k]
        return sum(vals)/(len(vals)+2),len(vals)
    out={}
    for label,keys in [('all',list(cases)),('other',[k for k in cases if 76 not in k]),('76',[k for k in cases if 76 in k])]:
        scores=[]
        for k in keys:
            (a,n),(b,m)=[pref(x,k) for x in k]
            c=cases[k]
            y=(c[True]-c[False])/c.total()
            scores.append([(1+sign(a-b)*y)/2,(1-y)/2,(1+sign(m-n)*y)/2])
        out[label]=dict(types=len(keys),tokens=sum(cases[k].total() for k in keys),
                        scores=[round(mean(col),4) for col in zip(*scores)])
    return out

def intervals(lines):
    events=[]
    for line,words in lines.items():
        last=None
        for i,w in enumerate(words):
            p=valid(w)
            if not p or (76 in p and (p[-1]!=76 or p.count(76)!=1)):
                last=None
                continue
            if 76 not in p:continue
            free=p==(76,)
            if last:
                j,prev=last
                events.append((line,j,i,prev,free,i-j,i-j-free,i-j-prev))
            last=i,free
    def summary(ev):
        return dict(n=len(ev),raw=Counter(r[5] for r in ev),preceding=Counter(r[6] for r in ev),following=Counter(r[7] for r in ev))
    return dict(all=summary(events),end_free=summary([r for r in events if r[4]]),
                end_linked=summary([r for r in events if not r[4]]),
                transitions={a+b:summary([r for r in events if r[3:5]==(a=='F',b=='F')]) for a in 'FL' for b in 'FL'},
                events=events)

if __name__=='__main__':
    out={}
    for t in 'it':
        lines=load(t)
        out[t]=dict(lines=len(lines),order=order(lines),spacing=intervals(lines))
        print(t,len(lines),out[t]['order'])
        for k,v in out[t]['spacing']['transitions'].items(): print(k,v['n'],v['raw'].most_common(5))
    for t in 'es':
        lines=load(t)
        old=read('rongorongo/snapshot/ga_lstm/tablets/tablets.json')[t.upper()]
        def dots(seq):
            return Counter(p for w in seq if len(p:=valid(w))==2)
        out[t]={l:dict(ceipp=dots(w).total(),old=dots(old[l].split('-')).total(),
                       shared=(dots(w)&dots(old[l].split('-'))).total()) for l,w in lines.items() if l in old}
        print(t,len(lines),[sum(r[k] for r in out[t].values()) for k in ('ceipp','old','shared')])
    (here/'results.json').write_text(json.dumps(out,indent=1)+'\n')
