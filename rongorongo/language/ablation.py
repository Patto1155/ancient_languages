"""Is ABXC eligibility preserved without splitting catalogue codes or units?"""
import json
from collections import Counter
from itertools import groupby
from transfer import runs, LANG_DIR, GRAPHEME_MAP
from phrase_grammar import extract_frames, filter_eligible


def variants():
    mapping = {e['code']:e['graphemes'] for e in json.loads(GRAPHEME_MAP.read_text())['tier1']}
    for t,l,r in runs():
        if t=='I':
            continue
        raw = [x for x,_,_ in r]
        units = [tuple(x for x,_,_ in block) for _,block in groupby(r,key=lambda a:a[1])]
        expanded = [(g,u,k) for x,u,k in r for g in mapping.get(x,[f'b{x}'])]
        yield t,dict(raw=raw,units=units,tier=[a[0] for a in expanded]),expanded


def main():
    data = list(variants())
    out = {}
    for name in ('raw','units','tier'):
        lines = [dict(item=t,t1=v[name]) for t,v,_ in data]
        frames = filter_eligible(extract_frames(lines,'ABXC'))
        out[name] = [dict(frame=k,n=v['tokens'],objects=sorted(v['tablets']))
                     for k,v in sorted(frames.items())]
    edges = Counter()
    prefixes = Counter()
    for _,_,s in data:
        for a,b,x,c in zip(s,s[1:],s[2:],s[3:]):
            if (a[0],b[0],c[0]) in frames:
                edges['internal' if a[2]==b[2] else 'joined' if a[1]==b[1] else 'across']+=1
                prefixes[a[0]+' '+b[0]]+=1
    out.update(edges=edges,prefixes=prefixes)
    (LANG_DIR/'ablation.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
